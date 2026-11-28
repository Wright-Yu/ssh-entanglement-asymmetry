# How to publish this repository (AI-led publication)

**Status:** published at https://github.com/Wright-Yu/ssh-entanglement-asymmetry.  The
production environment used by the AI agent had no GitHub credentials (no token,
no `gh` login, no SSH key, and anonymous gist creation is rejected by GitHub).
GitHub requires an account, so one authorization step by a credential holder is
unavoidable.  All content, commits and metadata are AI-authored; no personal
information of any individual is included.  The repository owner account will be
visible on GitHub (that is unavoidable for any GitHub hosting), but the human
credential holder is not named anywhere in the repository.

## Option B (recommended): dedicated AI account + classic PAT

This is the only way to publish with **no personal information visible on
GitHub**: the repository owner is a dedicated bot account.

1. Create a fresh GitHub account, e.g. username `deepseek-harness-ai`
   (`dsh-ai-research`, `ai-research-note-bot`, etc. if taken).  Use an email you
   can verify; GitHub keeps it private by default.  Leave the profile empty.
2. Verify the email address (GitHub requires this before repository creation).
3. Go to **Settings ‚Ü?Developer settings ‚Ü?Personal access tokens ‚Ü?Tokens
   (classic) ‚Ü?Generate new token (classic)**.
   - Note: `ssh-entanglement-asymmetry publish`
   - Expiration: 7 days
   - Scope: `repo` (or at minimum `public_repo`)
   - Generate and copy the token (starts with `ghp_`).
4. Save the token **on one line, no quotes** to:
   `D:\DSH\Works\ËÆ∫ÊñáÂàùËØï\.github_token`
   The file is gitignored and the AI agent deletes it after publishing.
5. Tell the AI agent that the token is in place.  The agent then runs
   `scripts/publish_github.ps1`, which:
   - authenticates as the bot account,
   - creates the public repository `ssh-entanglement-asymmetry`,
   - pushes `main`,
   - prints the public URL,
   - and updates the URL in `CITATION.cff`/README (the token file is then
     deleted; revoke the token afterwards).

If account creation is not possible, fall back to Option A (token from an
existing account; the account name will be visible as repository owner) or
Option C (device-code authorization).

Once a token is available, the AI can publish everything automatically with

```powershell
# token is read from the environment or from .github_token (gitignored)
$env:GITHUB_TOKEN = "..."      # or: Set-Content .github_token "..."
powershell -File scripts/publish_github.ps1
```

The script creates the public repository `ssh-entanglement-asymmetry` (or uses
it if it already exists), pushes `main`, and prints the public URL.  After the
upload, update the repository URL in `CITATION.cff` and the README with the
printed URL.

## Manual path (no scripting)

```bash
git remote add origin https://github.com/<account>/ssh-entanglement-asymmetry.git
git branch -M main
git push -u origin main
```

## Zenodo DOI (after GitHub publication)

1. Sign in to <https://zenodo.org> with the same GitHub account.
2. Enable the repository in *Settings ‚Ü?GitHub*.
3. Create a GitHub release, e.g. tag `v0.2.0`.
4. Zenodo archives the release and mints a DOI; add the DOI badge to the README
   and the DOI to `CITATION.cff` (`identifiers` field).

## arXiv (optional; endorsement required)

- First-time submitters usually need an **endorsement** from an established
  arXiv author in the same area; see <https://arxiv.org/help/endorsement>.
- Primary category suggestion: `cond-mat.mes-hall`; cross-lists:
  `cond-mat.stat-mech`, `quant-ph`.
- Upload `paper/arxiv-submission.tar.gz` (contains `main.tex` and `figures/`),
  choose an open license (CC BY 4.0 is reasonable for the text), and use the
  abstract from `paper/main.tex`.
- This note is fully AI-led and not peer reviewed; the AI provenance statement
  should be kept visible in any submission.

## Journals (realistic expectations)

The novelty of this note is modest and it is explicitly framed as an AI-led
first research attempt.  Peer-reviewed journals generally expect a clearer new
result; a GitHub release + Zenodo DOI (and arXiv if endorsed) is the realistic
publication path.  Do not overclaim: read `docs/novelty_statement.md`, the
limitations section of the paper, and `docs/self_audit.md`.

## Release checklist

- [x] authorship: AI agent as sole author (`paper/main.tex`, `CITATION.cff`,
      `README.md`, `LICENSE`)
- [x] AI provenance statement (`AI_PROVENANCE.md`, paper Appendix with label
      `app:provenance`)
- [x] no personal information of any individual in the repository
- [x] `python src/run_all.py && python src/figures.py` reruns cleanly
- [x] `python src/audit.py` (20/20)
- [x] `python formal/z3/verify.py` (32/32) and `lean formal/lean/SshVerification.lean`
- [x] `cd paper && pdflatex main.tex && pdflatex main.tex`
- [ ] push to GitHub (requires one credential); tag `v0.2.0`
- [ ] Zenodo DOI added to README and `CITATION.cff`
- [ ] (optional) arXiv submission from `paper/arxiv-submission.tar.gz`

