#!/usr/bin/env bash
# Only the Release workflow's publish job has write access to Sap.
set -euo pipefail
tag=$GITHUB_REF_NAME
archive="git-sap-${tag#v}-macos-arm64.tar.gz"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

python3 -B scripts/release.py notes "$tag" > "$tmp/notes"
# Check the peeled commit for annotated tags as well as lightweight tags.
commit=$(git ls-remote --tags origin "refs/tags/$tag" "refs/tags/$tag^{}" | tail -1 | cut -f1)
test "$commit" = "$(git rev-parse HEAD)"
cd dist
sha256sum "$archive" | cmp - SHA256SUMS
digest=$(cut -d' ' -f1 SHA256SUMS)

# Reject stale releases before publishing, then repeat against the current tap
# when committing. A simultaneous tap update must never be force-pushed away.
curl -fsSL --retry 3 https://raw.githubusercontent.com/rtzll/homebrew-tap/main/git-sap.rb -o "$tmp/git-sap.rb"
(cd .. && python3 -B scripts/release.py formula "$tag" "$digest" "$tmp/git-sap.rb")
if ! gh release view "$tag" --repo rtzll/sap >/dev/null 2>&1; then
    gh release create "$tag" --repo rtzll/sap --verify-tag --title "Sap ${tag#v}" \
        --notes-file "$tmp/notes" "$archive" SHA256SUMS
fi

# Retries can resume after publication only if the bytes still match.
for file in "$archive" SHA256SUMS; do
    curl -fsSL --retry 4 --retry-all-errors \
        "https://github.com/rtzll/sap/releases/download/$tag/$file" -o "$tmp/$file"
    cmp "$file" "$tmp/$file"
done
echo "digest=$digest" >> "$GITHUB_OUTPUT"
