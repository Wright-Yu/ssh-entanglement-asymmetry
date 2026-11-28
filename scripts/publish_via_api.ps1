# Publish the repository through the GitHub API (no git push needed).
# Use when direct git HTTPS access to github.com is blocked but api.github.com
# is reachable.  Reads the token from $env:GITHUB_TOKEN or .github_token.
#
# The repository must exist (empty or not).  Strategy:
#   1. if the repo has no commits, create an initial commit with the Contents API
#   2. upload every tracked file as a Git blob
#   3. create one tree + commit authored by "DeepSeek Harness (AI)"
#   4. move the default branch to that commit
#   5. create release v0.2.0 and verify the online files
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
New-Item -ItemType Directory -Force -Path dist | Out-Null

$token = $env:GITHUB_TOKEN
if (-not $token -and (Test-Path '.github_token')) { $token = (Get-Content '.github_token' -Raw).Trim() }
if (-not $token) { throw 'No GitHub token found.' }
$repoName = 'ssh-entanglement-asymmetry'
$headers = @{
    Authorization          = "Bearer $token"
    Accept                 = 'application/vnd.github+json'
    'X-GitHub-Api-Version' = '2022-11-28'
}
function Api($method, $uri, $body) {
    if ($null -eq $body) {
        return Invoke-RestMethod -Method $method -Uri $uri -Headers $headers
    }
    return Invoke-RestMethod -Method $method -Uri $uri -Headers $headers -Body ($body | ConvertTo-Json -Depth 20 -Compress) -ContentType 'application/json'
}

$user = Api 'Get' 'https://api.github.com/user' $null
$login = $user.login
Write-Host "Authenticated as: $login"
$repoApi = "https://api.github.com/repos/$login/$repoName"
$repo = Api 'Get' $repoApi $null
Write-Host "Repository: $($repo.full_name) (private=$($repo.private), default=$($repo.default_branch))"

$ai = @{ name = 'DeepSeek Harness (AI)'; email = 'ai@deepseek-harness.invalid' }
$branch = $repo.default_branch
if (-not $branch) { $branch = 'main' }

# --- make sure the repository has at least one commit -----------------------
$parentSha = $null
try {
    $ref = Api 'Get' "$repoApi/git/ref/heads/$branch" $null
    $parentSha = $ref.object.sha
    Write-Host "Existing branch $branch at $parentSha"
} catch {
    $init = Api 'Put' "$repoApi/contents/.gitkeep" @{
        message   = 'initialize repository for the AI-led research note'
        content   = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("init`n"))
        author    = $ai
        committer = $ai
    }
    $parentSha = $init.commit.sha
    $repo = Api 'Get' $repoApi $null
    $branch = $repo.default_branch
    Write-Host "Created initial commit $parentSha on branch $branch"
}

# --- upload every tracked file as a blob -----------------------------------
$files = git ls-files
if (-not $files) { throw 'No tracked files found.' }
$tree = @()
$i = 0
foreach ($rel in $files) {
    $i++
    $path = Join-Path $root ($rel -replace '/', '\')
    $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($path))
    $blob = Api 'Post' "$repoApi/git/blobs" @{ content = $b64; encoding = 'base64' }
    $tree += @{ path = ($rel -replace '\\', '/'); mode = '100644'; type = 'blob'; sha = $blob.sha }
    if ($i % 10 -eq 0) { Write-Host "  uploaded $i / $($files.Count) blobs" }
}
Write-Host "Created $($tree.Count) blobs"

$newTree = Api 'Post' "$repoApi/git/trees" @{ tree = $tree }
$date = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
$commit = Api 'Post' "$repoApi/git/commits" @{
    message   = 'v0.2.0: fully AI-led research note -- detecting topological edge modes with local entanglement asymmetry'
    tree      = $newTree.sha
    parents   = @($parentSha)
    author    = @{ name = $ai.name; email = $ai.email; date = $date }
    committer = @{ name = $ai.name; email = $ai.email; date = $date }
}
Write-Host "Created commit $($commit.sha) (author: $($ai.name))"

Api 'Patch' "$repoApi/git/refs/heads/$branch" @{ sha = $commit.sha; force = $true } | Out-Null
Write-Host "Updated branch $branch"

# --- release v0.2.0 --------------------------------------------------------
try {
    Api 'Post' "$repoApi/releases" @{
        tag_name         = 'v0.2.0'
        target_commitish = $commit.sha
        name             = 'v0.2.0'
        body             = 'Fully AI-led research note (author: DeepSeek Harness, AI research agent). No human co-author is claimed. Repository contains the paper, code, data, figures, Lean 4 kernel checks and Z3 proofs.'
        draft            = $false
        prerelease       = $false
    } | Out-Null
    Write-Host 'Release v0.2.0 created'
} catch { Write-Host "Release creation failed: $($_.Exception.Message)" }

# --- verify ----------------------------------------------------------------
$url = "https://github.com/$login/$repoName"
$result = @{ url = $url; account = $login; commit = $commit.sha; verified = @{} }
try {
    $r = Api 'Get' $repoApi $null
    $result.verified.full_name = $r.full_name
    $result.verified.default_branch = $r.default_branch
    $result.verified.private = $r.private
} catch { $result.verified.repo_error = $_.Exception.Message }
foreach ($f in @('paper/main.pdf', 'AI_PROVENANCE.md', 'README.md', 'formal/lean/SshVerification.lean')) {
    try {
        $c = Api 'Get' "$repoApi/contents/$f" $null
        $result.verified[$f] = $c.size
    } catch { $result.verified["$f" + '_error'] = $_.Exception.Message }
}
$result | ConvertTo-Json -Depth 6 | Out-File (Join-Path $root 'dist\publish_result.json')
Write-Host ''
Write-Host "PUBLISHED_URL=$url"
