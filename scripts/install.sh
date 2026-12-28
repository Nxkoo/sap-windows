#!/bin/sh
set -eu
prefix=${1:?expected an installation prefix}
share=$prefix/share
install -d "$prefix/bin" "$share/man/man1" "$share/bash-completion/completions" "$share/zsh/site-functions"
install -m 755 git-sap "$prefix/bin/git-sap"
install -m 644 docs/git-sap.1 "$share/man/man1/"
install -m 644 completions/git-sap.bash "$share/bash-completion/completions/git-sap"
install -m 644 completions/_git-sap completions/_git_sap "$share/zsh/site-functions/"
