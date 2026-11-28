# Publish this repository to GitHub (AI-led publication helper).
#
# Token is read from $env:GITHUB_TOKEN, or from a repository-local .github_token
# file (gitignored).  The script creates the public repository if needed, pushes
# the current branch, and prints the public URL.  It never prints the token.
#
# Usage:
#   $env:GITHUB_TOKEN = "ghp_..."        # or save to .github_token
#   powershell -File scripts/publish_github.ps1
param(
    [string]$RepoName = "ssh-entanglement-asymmetry",
    [string]$Branch = "main"
)

$ErrorActionPreference = "Stop"

$token = $env:GITHUB_TOKEN
if (-not $token -and (Test-Path ".github_token")) {
    $token = (Get-Content ".github_token" -Raw).Trim()
}
if (-not $token) {
    throw "No GitHub token found. Set `$env:GITHUB_TOKEN or create .github_token (gitignored)."
}

$headers = @{
    Authorization          = "Bearer $token"
    Accept                 = "application/vnd.github+json"
    "X-GitHub-Api-Version" = "2022-11-28"
}

# who is the token's account?
$user = Invoke-RestMethod -Uri "https://api.github.com/user" -Headers $headers
$login = $user.login
Write-Host "Authenticated as GitHub account: $login"

# create the repository if it does not exist yet
$exists = $true
try {
    Invoke-RestMethod -Uri "https://api.github.com/repos/$login/$RepoName" -Headers $headers | Out-Null
} catch {
    $exists = $false
}
if (-not $exists) {
    $body = @{
        name        = $RepoName
        description = "Fully AI-led research note: detecting topological edge modes with local entanglement asymmetry"
        private     = $false
        has_issues  = $true
        auto_init   = $false
    } | ConvertTo-Json
    Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $headers -Body $body -ContentType "application/json" | Out-Null
    Write-Host "Created public repository $login/$RepoName"
} else {
    Write-Host "Repository $login/$RepoName already exists; pushing to it"
}

# push (token is passed via the URL for this single command only; no remote is stored)
$url = "https://x-access-token:$token@github.com/$login/$RepoName.git"
git push $url "$Branch`:$Branch" --force
if ($LASTEXITCODE -ne 0) { throw "git push failed" }

Write-Host ""
Write-Host "Published: https://github.com/$login/$RepoName"
