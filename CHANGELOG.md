# Changelog

## 0.3.0

- Run `git sap fork -b try/one` to start a new branch at `HEAD` with your unfinished work. Staged and unstaged changes stay separate, even in a partially staged file. Pause edits, staging and builds until the fork finishes.
- Add `--untracked` to copy non-ignored untracked files or `--include target` to reuse an ignored build directory. Check for secrets first.
- Speed up `fork` and `--include` by reading metadata in batches and cloning eligible directories in one APFS call. Sap checks each copied directory and asks Git to verify the new index and worktree registration.

## 0.2.2

- Add `git sap --version`, `git sap doctor` and `--print-path` for scripting worktree creation.
- Install a manual for `git sap --help` and `git help sap`, plus Bash and Zsh completions.
- Keep prewarming active across Homebrew upgrades and cleanup. If you previously ran `warm` with a manually installed binary, run `git sap cool` and enable it again after switching.
- Package a prebuilt executable for Apple Silicon Macs running macOS 15 or later.

## 0.2.1

- Speed up `--include` for directories of build artifacts.
- Coordinate simultaneous worktree registrations and recheck competing paths, symlinks, branch names and starting revisions before registration.

## 0.2.0

- Support multiple prewarmed spares for simultaneous checkouts.
- Reuse matching files from a worktree at the requested revision.
