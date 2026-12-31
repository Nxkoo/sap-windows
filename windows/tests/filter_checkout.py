"""Git reference fixtures. Supply a rebuilt exe and scratch directory for Sap A/B."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

exe = Path(sys.argv[1]).resolve(strict=True) if len(sys.argv) > 1 else None
base = sys.argv[2] if len(sys.argv) > 2 else None
env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("GIT_", "SAP_"))}
env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, SAP_TRACE="1")


def run(repo, *args, data=None):
    return subprocess.run(args, cwd=repo, env=env, input=data,
                          capture_output=True, check=True)


def git(repo, *args, data=None):
    return run(repo, "git", *args, data=data).stdout


def snapshot(repo):
    return ((repo / "a b.bin").read_bytes(), git(repo, "ls-files", "--stage", "-z"),
            git(repo, "status", "--porcelain"))


with tempfile.TemporaryDirectory(prefix="sap-filter-", dir=base) as td:
    root = Path(td)
    for case in ("plain", "filtered", "literal", "override", "cached", "external",
                 "conditional", "skip", "assume", "gitlink"):
        repo = root / case
        git(root, "init", "-b", "main", repo)
        git(repo, "config", "filter.demo.clean", "sed s/WORK/BASE/g")
        git(repo, "config", "filter.demo.smudge", "sed s/BASE/WORK/g")
        git(repo, "config", "filter.demo.required", "true")
        git(repo, "config", "filter.lfs.required", "true")
        pattern = "*.bin filter=demo\n"
        attrs = repo / ".gitattributes"
        if case in ("filtered", "cached", "override"):
            attrs.write_bytes(pattern.encode())
        if case == "literal":
            attrs.write_bytes(b"*.bin filter=unspecified\n")
        if case == "override":
            (repo / ".git/info/attributes").write_bytes(b"*.bin -filter\n")
        if case == "external":
            external = root / "attrs"
            external.write_bytes(pattern.encode())
            git(repo, "config", "core.attributesFile", external.as_posix())
        if case == "conditional":
            git(repo, "config", "includeIf.onbranch:other.path", "./other.cfg")
        path = repo / "a b.bin"
        path.write_bytes(b"BASE\n")
        git(repo, "add", ".")
        git(repo, "-c", "user.name=Probe", "-c", "user.email=test@example.invalid",
            "commit", "-m", "base")
        if case == "cached":
            attrs.write_bytes(b"*.bin !filter\n")
        if case in ("skip", "assume"):
            git(repo, "update-index", "--skip-worktree" if case == "skip"
                else "--assume-unchanged", path.name)
        if case == "gitlink":
            oid = git(repo, "rev-parse", "HEAD").decode().strip()
            git(repo, "update-index", "--add", "--cacheinfo", f"160000,{oid},sub")
        paths = git(repo, "ls-files", "-z")
        observed = [git(repo, "check-attr", "--all", "-z", "--stdin", *opts, data=paths)
                    for opts in ([], ["--cached"])]
        expected = case in ("filtered", "literal", "override", "external")
        assert list(map(bool, observed)) == [expected, expected or case == "cached"], observed
        before = snapshot(repo)
        ref = root / (case + "-git")
        git(repo, "worktree", "add", "-b", "reference", ref)
        baseline = snapshot(ref)
        assert baseline[0] == (b"WORK\n" if case in ("filtered", "external", "cached")
                               else b"BASE\n")
        assert not baseline[2]
        if exe:
            dest = root / (case + "-sap")
            doctor = run(repo, exe, "doctor").stdout
            result = run(repo, exe, "new", "-b", "trial", dest)
            fast = case == "plain" and b"capability: true" in doctor
            marker = b"copied tracked files" if fast else b"Git checkout (Windows safe fallback)"
            assert marker in result.stderr, result.stderr
            assert snapshot(dest) == baseline
            assert snapshot(repo) == before
        print(case, "Git + Sap" if exe else "Git reference only")
