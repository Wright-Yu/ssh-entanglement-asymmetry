# Fully automated GitHub publication for a fully AI-led research note.
#
# Flow:
#   1. start GitHub device-flow authorization (official GitHub CLI public client id)
#   2. print the one-time code and wait for the account holder to approve it
#   3. create the public repository, push main, create release v0.2.1
#   4. update repository URL in README/CITATION, re-push
#   5. verify the online repository through the GitHub API
#   6. delete the temporary token file and print the public URL
#
# The token is never printed and is deleted at the end.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
New-Item -ItemType Directory -Force -Path dist | Out-Null

$clientId = 'Iv1.b507a08c87ecfe98'   # public GitHub CLI OAuth client id
$scope = 'repo read:user'             # repo scope is required to CREATE a repository
$repoName = 'ssh-entanglement-asymmetry'

$device = Invoke-RestMethod -Method Post -Uri 'https://github.com/login/device/code' `
    -Headers @{ Accept = 'application/json' } `
    -Body @{ client_id = $clientId; scope = $scope } `
    -ContentType 'application/x-www-form-urlencoded'

$deviceCode = $device.device_code
$userCode = $device.user_code
$verify = $device.verification_uri
$interval = [int]$device.interval
$deadline = (Get-Date).AddSeconds([int]$device.expires_in - 10)

$instructions = @"
GITHUB DEVICE AUTHORIZATION
  1. In the browser, make sure you are logged into the BLANK / desired GitHub account.
  2. Open:  $verify
  3. Enter: $userCode
  Then approve the 'GitHub CLI' authorization request.
Waiting for authorization (up to ~15 minutes)...
"@
$instructions | Tee-Object -FilePath (Join-Path $root 'dist\device_auth.txt') | Write-Host

$token = $null
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds $interval
    $resp = $null
    try {
        $resp = Invoke-RestMethod -Method Post -Uri 'https://github.com/login/oauth/access_token' `
            -Headers @{ Accept = 'application/json' } `
            -Body @{ client_id = $clientId; device_code = $deviceCode; grant_type = 'urn:ietf:params:oauth:grant-type:device_code' } `
            -ContentType 'application/x-www-form-urlencoded'
    } catch {
        if ($_.ErrorDetails.Message) {
            try { $resp = $_.ErrorDetails.Message | ConvertFrom-Json } catch { }
        }
    }
    if ($resp -and $resp.access_token) { $token = $resp.access_token; break }
    if ($resp -and $resp.error -eq 'authorization_pending') { continue }
    if ($resp -and $resp.error -eq 'slow_down') { $interval += 5; continue }
    if ($resp -and $resp.error -eq 'expired_token') { throw 'The device code expired; rerun to get a new one.' }
    if ($resp -and $resp.error) { throw "Device-flow error: $($resp.error)" }
}
if (-not $token) { throw 'Authorization timed out. Run the script again for a new code.' }
Set-Content -Path (Join-Path $root '.github_token') -Value $token -NoNewline
Write-Host 'AUTHORIZED: temporary token saved'

try {
    $headers = @{
        Authorization          = "Bearer $token"
        Accept                 = 'application/vnd.github+json'
        'X-GitHub-Api-Version' = '2022-11-28'
    }
    $user = Invoke-RestMethod -Uri 'https://api.github.com/user' -Headers $headers
    $login = $user.login
    Write-Host "Authenticated as: $login"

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
    $pushUrl = "https://x-access-token:$token@github.com/$login/$repoName.git"
    git push $pushUrl 'main:main' --force
    if ($LASTEXITCODE -ne 0) { throw 'initial git push failed' }
    $url = "https://github.com/$login/$repoName"

    # update CITATION.cff with the real repository URL
    $cit = Get-Content 'CITATION.cff' -Raw
    if ($cit -match 'repository-code:') {
        $cit = [regex]::Replace($cit, 'repository-code: .*', "repository-code: `"$url`"")
    } else {
        $cit = $cit -replace '(license: MIT\r?\n)', "`$1repository-code: `"$url`"`r`n"
    }
    Set-Content 'CITATION.cff' -Value $cit -NoNewline

    # update README with the public link and publication status
    $readme = Get-Content 'README.md' -Raw
    if ($readme -notmatch '\[GitHub repository\]') {
        $readme = $readme -replace '(\[AI provenance\]\(AI_PROVENANCE\.md\))', "`$1 · [GitHub repository]($url)"
    }
    $readme = $readme -replace 'The repository is \*\*content-complete and ready to push\*\*', "The repository is **published at $url**"
    Set-Content 'README.md' -Value $readme -NoNewline

    # update the publication status in docs/PUBLISH.md
    $pub = Get-Content 'docs/PUBLISH.md' -Raw
    $pub = $pub -replace '\*\*Status:\*\* the repository is content-complete and \*\*not yet uploaded\*\*\.', "**Status:** published at $url."
    Set-Content 'docs/PUBLISH.md' -Value $pub -NoNewline

    git add -A
    git commit --amend -q -m 'v0.2.1: fully AI-led research note -- detecting topological edge modes with local entanglement asymmetry'
    git push $pushUrl 'main:main' --force
    if ($LASTEXITCODE -ne 0) { throw 'second git push failed' }

    # create release v0.2.1 (enables a future Zenodo DOI)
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
    Remove-Item (Join-Path $root '.github_token') -ErrorAction SilentlyContinue
    Write-Host 'Temporary token file deleted.'
}
