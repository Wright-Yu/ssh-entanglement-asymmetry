# Publish this AI-led repository to GitHub using a classic PAT.
#
# Token sources (checked in this order):
#   $env:GITHUB_TOKEN    or    .github_token in the repository root
#
# The token is used only for this run, is never printed, and the token file is
# deleted at the end (whether the publication succeeds or fails).
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
New-Item -ItemType Directory -Force -Path dist | Out-Null

$token = $env:GITHUB_TOKEN
$tokenFile = Join-Path $root '.github_token'
if (-not $token -and (Test-Path $tokenFile)) {
    $token = (Get-Content $tokenFile -Raw).Trim()
}
if (-not $token) {
    throw "No token found. Save a classic PAT (scope: repo) to .github_token or set `$env:GITHUB_TOKEN."
}
if ($token -notmatch '^(ghp_|github_pat_)') {
    Write-Host "Warning: token does not look like a classic/fine-grained PAT (expected ghp_ or github_pat_)."
}

$repoName = 'ssh-entanglement-asymmetry'
$headers = @{
    Authorization          = "Bearer $token"
    Accept                 = 'application/vnd.github+json'
    'X-GitHub-Api-Version' = '2022-11-28'
}

try {
    $user = Invoke-RestMethod -Uri 'https://api.github.com/user' -Headers $headers
    $login = $user.login
    Write-Host "Authenticated as: $login"

    # create the repository if it does not exist
    $exists = $true
    try { Invoke-RestMethod -Uri "https://api.github.com/repos/$login/$repoName" -Headers $headers | Out-Null }
    catch { $exists = $false }
    if (-not $exists) {
        $body = @{
            name        = $repoName
            description = 'Fully AI-led research note: detecting topological edge modes with local entanglement asymmetry'
            private     = $false
            has_issues  = $true
            auto_init   = $false
        } | ConvertTo-Json
        Invoke-RestMethod -Uri 'https://api.github.com/user/repos' -Method Post -Headers $headers -Body $body -ContentType 'application/json' | Out-Null
        Write-Host "Created public repository $login/$repoName"
    } else {
        Write-Host "Repository $login/$repoName already exists; pushing"
    }

    $cur = (git rev-parse --abbrev-ref HEAD).Trim()
    if ($cur -ne 'main') { git branch -M main }
    $url = "https://github.com/$login/$repoName"
    $pushUrl = "https://x-access-token:$token@github.com/$login/$repoName.git"

    # update CITATION.cff with the real URL
    $cit = Get-Content 'CITATION.cff' -Raw
    if ($cit -match 'repository-code:') {
        $cit = [regex]::Replace($cit, 'repository-code: .*', "repository-code: `"$url`"")
    } else {
        $cit = $cit -replace '(license: MIT\r?\n)', "`$1repository-code: `"$url`"`r`n"
    }
    Set-Content 'CITATION.cff' -Value $cit -NoNewline

    # update README / PUBLISH status with the public URL
    $readme = Get-Content 'README.md' -Raw
    if ($readme -notmatch '\[GitHub repository\]') {
        $readme = $readme -replace '(\[AI provenance\]\(AI_PROVENANCE\.md\))', "`$1 · [GitHub repository]($url)"
    }
    $readme = $readme -replace 'The repository is \*\*content-complete and ready to push\*\*', "The repository is **published at $url**"
    Set-Content 'README.md' -Value $readme -NoNewline
    $pub = Get-Content 'docs/PUBLISH.md' -Raw
    $pub = $pub -replace '\*\*Status:\*\* the repository is content-complete and \*\*not yet uploaded\*\*\.', "**Status:** published at $url."
    Set-Content 'docs/PUBLISH.md' -Value $pub -NoNewline

    git add -A
    git commit --amend -q -m 'v0.2.1: fully AI-led research note -- detecting topological edge modes with local entanglement asymmetry'
    git push $pushUrl 'main:main' --force
    if ($LASTEXITCODE -ne 0) { throw 'git push failed' }
    Write-Host "Pushed to $url"

    # release v0.2.1 (enables a future Zenodo DOI)
    $relBody = @{
        tag_name         = 'v0.2.1'
        target_commitish = 'main'
        name             = 'v0.2.1'
        body             = 'Fully AI-led research note (author: DeepSeek Harness, AI research agent). No human co-author is claimed. Repository contains the paper, code, data, figures, Lean 4 kernel checks and Z3 proofs.'
        draft            = $false
        prerelease       = $false
    } | ConvertTo-Json
    try {
        Invoke-RestMethod -Uri "https://api.github.com/repos/$login/$repoName/releases" -Method Post -Headers $headers -Body $relBody -ContentType 'application/json' | Out-Null
        Write-Host 'Release v0.2.1 created'
    } catch {
        Write-Host "Release creation failed: $($_.Exception.Message)"
    }

    # verify the online repository
    $result = @{ url = $url; account = $login; verified = @{} }
    try {
        $r = Invoke-RestMethod -Uri "https://api.github.com/repos/$login/$repoName" -Headers $headers
        $result.verified.full_name = $r.full_name
        $result.verified.default_branch = $r.default_branch
        $result.verified.private = $r.private
    } catch { $result.verified.repo_error = $_.Exception.Message }
    try {
        $c = Invoke-RestMethod -Uri "https://api.github.com/repos/$login/$repoName/contents/paper/main.pdf" -Headers $headers
        $result.verified.paper_pdf_size = $c.size
    } catch { $result.verified.paper_error = $_.Exception.Message }
    try {
        $c = Invoke-RestMethod -Uri "https://api.github.com/repos/$login/$repoName/contents/AI_PROVENANCE.md" -Headers $headers
        $result.verified.provenance_size = $c.size
    } catch { $result.verified.provenance_error = $_.Exception.Message }
    $result | ConvertTo-Json -Depth 5 | Out-File (Join-Path $root 'dist\publish_result.json')
    Write-Host ''
    Write-Host "PUBLISHED_URL=$url"
}
finally {
    Remove-Item $tokenFile -ErrorAction SilentlyContinue
    Write-Host 'Temporary token file deleted.'
}
