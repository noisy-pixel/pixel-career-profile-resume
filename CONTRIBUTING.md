# Contributing

## How changes reach `main`

`main` only accepts pull requests; direct pushes and force pushes are blocked.

1. Branch from `main` (for example `fix/codex-project-folder`).
2. Commit using [Conventional Commits](https://www.conventionalcommits.org/). The prefix decides the next version:
   - `fix: …` → patch (0.2.0 → 0.2.1)
   - `feat: …` → minor (0.2.x → 0.3.0)
   - `feat!: …` or a `BREAKING CHANGE:` footer → minor while we're below 1.0
   - `docs: …` is listed under Documentation; `chore:`, `ci:`, `test:` and `refactor:` are left out of the changelog.
3. Before opening the PR, run:
   ```
   python evals/run_checks.py
   claude plugin validate .
   ```
   After a theme change, also run `python tools/make_screenshots.py` (see [docs/THEMES.md](docs/THEMES.md#updating-these-screenshots)).
4. Open a PR into `main` and merge it with **Create a merge commit**. Every commit from the branch stays in `main`'s history and appears in the changelog. The merge commit itself ("Merge pull request #…") isn't a Conventional Commit, so release-please skips it. The branch is deleted automatically after the merge; its commits stay reachable through `main`.

## Releases

[release-please](https://github.com/googleapis/release-please) runs on every push to `main` (`.github/workflows/release-please.yml`). It keeps one open **release PR** up to date. That PR:

- bumps the version in `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, every skill's `SKILL.md` (lines marked `# x-release-please-version`), `version.txt` and `.release-please-manifest.json`;
- adds the new section to `CHANGELOG.md`.

Merging the release PR tags `vX.Y.Z` and publishes the GitHub release. Never edit version numbers by hand.

The version bump is what makes installed copies update: Claude Code compares the `version` in `.claude-plugin/plugin.json`. Without a bump, users never receive the change.

Release notes are generated from commit messages, so write them for the people who use the plugin. You can also edit the published release afterwards to add context or screenshots.

## Personal data

Never commit a real person's profile, resumes or applications. The samples in `docs/samples/` are invented, and the `.gitignore` blocks the usual profile files.
