# Packaging Sap

The macOS package contains `git-sap`, its manual, Bash and Zsh completions and license notices. The binary targets macOS 15+ on Apple Silicon. It links only system libraries and carries the linker's ad hoc signature. It has no Developer ID signature or Apple notarization.

## Check a candidate

1. Update `version` in `package.blood` and `VERSION` in `src/cli/main.blood` together in a dedicated commit. The integration suite and packager check that they match. Record user-facing changes in the [changelog](../CHANGELOG.md).
2. In a clean checkout, run `just check`, `just stress 731` and `just package`. The packager needs Python 3.9+, Xcode Command Line Tools and network access to fetch two checksum-pinned license notices for the Blood toolchain. Review those files and digests when updating Blood.
3. Check `dist/SHA256SUMS` and the matching `dist/git-sap-<version>-macos-arm64.tar.gz`. The compressed budget is 1 MiB. The [archive test](../scripts/test-package.sh) checks the exact binary, manual, completions, diagnostics and an independent `--include` checkout.

The [Test workflow](../.github/workflows/test.yml) packages the binary that passed integration tests. Successful builds on `main` retain the archive and checksum as `git-sap-macos-arm64-<commit>` for 14 days. The workflow has read-only repository access. It never creates a tag, a release or a tap commit.

## Publish an approved version

Use the artifact from the successful `main` run for the approved commit. Download into an empty directory and run `shasum -a 256 -c SHA256SUMS` there. Check the archive's version and contents. Builds from different SDKs or compression libraries can differ; always use the digest of the bytes being published.

Create a GitHub Release at `v<version>` targeting that exact commit. Attach the archive and `SHA256SUMS` and use the matching changelog entry as the release notes. Download the public assets into another empty directory and verify the checksum again.

Then update the URL and SHA-256 in [rtzll/homebrew-tap](https://github.com/rtzll/homebrew-tap)'s `git-sap.rb`. Keep the release assets immutable. With the new formula installed in a test tap, run:

```sh
brew install rtzll/tap/git-sap
brew style rtzll/tap/git-sap
brew audit --strict --formula rtzll/tap/git-sap
brew test rtzll/tap/git-sap
git sap --version
git sap --help
```

For upgrades, start with the previous formula and run `git sap warm main` in a disposable repository with at least one tracked file. Upgrade, clean up the old keg, commit a change to `main` and verify `git sap doctor` reports a ready spare at the new tip. Run `git sap cool` before uninstalling. Confirm the worktree remains usable with Git. After publishing the tap, repeat the fresh install from the public formula.
