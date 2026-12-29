# Changelog

## Unreleased

- Add `git sap fork` to create an independent worktree at `HEAD` with staged and unstaged changes preserved separately. Use `--untracked` for non-ignored untracked files and `--include` for ignored directories.
- Speed up `fork` and `--include` by reading metadata in batches and cloning eligible subtrees in one APFS call. Sap checks every copied directory and asks Git to verify the new index and worktree registration.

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
