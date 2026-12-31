"""End-to-end test in a disposable repository. Pass full path to git-sap[.exe]."""
import os, subprocess, tempfile, sys
from pathlib import Path

exe = str(Path(sys.argv[1]).resolve())
def run(cwd,*args,ok=True):
    result=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if ok and result.returncode:
        raise AssertionError((args,result.returncode,result.stdout,result.stderr))
    if not ok and result.returncode==0:
        raise AssertionError(("unexpected success",args,result.stdout,result.stderr))
    return result.stdout
def git(cwd,*args,ok=True): return run(cwd,"git",*args,ok=ok)
def sap(cwd,*args,ok=True): return run(cwd,exe,*args,ok=ok)
with tempfile.TemporaryDirectory(prefix="sap-test-") as td:
    parent=Path(td); repo=parent/"origin with space"; repo.mkdir()
    git(repo,"init","-b","main")
    git(repo,"config","user.email","sap-test@example.invalid")
    git(repo,"config","user.name","SAP test")
    git(repo,"config","core.autocrlf","false")
    (repo/"file.txt").write_bytes(b"first\nsecond\n")
    (repo/"binary.bin").write_bytes(bytes(range(256)))
    (repo/".gitignore").write_bytes(b"cache/\n")
    (repo/"cache").mkdir(); (repo/"cache"/"reused.bin").write_bytes(b"cache bytes")
    git(repo,"add","."); git(repo,"commit","-m","base")
    print("version:",sap(repo,"--version").decode().strip())
    print("doctor:",sap(repo,"doctor").decode().strip())
    output=sap(repo,"new","-b","feature/one","--print-path").decode().strip()
    created=Path(output)
    assert created.exists() and created.name=="origin with space-feature-one", output
    assert (created/"file.txt").read_bytes()==(repo/"file.txt").read_bytes()
    (created/"file.txt").write_bytes(b"independent\n")
    assert (repo/"file.txt").read_bytes()==b"first\nsecond\n"
    print("PASS new, path and edit isolation")
    git(repo,"worktree","remove","--force",str(created))
    sap(repo,"new","-b","cached","--include","cache","--print-path")
    cache=Path(str(repo)+"-cached")
    assert (cache/"cache"/"reused.bin").read_bytes()==b"cache bytes"
    (cache/"cache"/"reused.bin").write_bytes(b"changed")
    assert (repo/"cache"/"reused.bin").read_bytes()==b"cache bytes"
    print("PASS ignored build copy and independent edits")
    (repo/"file.txt").write_bytes(b"staged\nsecond\n")
    git(repo,"add","file.txt")
    (repo/"file.txt").write_bytes(b"staged\nunstaged\n")
    (repo/"binary.bin").write_bytes(bytes(reversed(range(256))))
    (repo/"untracked ç.txt").write_bytes(b"local")
    ds=git(repo,"diff","--cached","--binary","--full-index","--no-renames")
    dw=git(repo,"diff","--binary","--full-index","--no-renames")
    dest=parent/"fork with space"
    sap(repo,"fork","-b","try/one",str(dest),"--untracked","--include","cache")
    assert git(dest,"diff","--cached","--binary","--full-index","--no-renames")==ds
    assert git(dest,"diff","--binary","--full-index","--no-renames")==dw
    assert git(repo,"diff","--cached","--binary","--full-index","--no-renames")==ds
    assert git(repo,"diff","--binary","--full-index","--no-renames")==dw
    assert (dest/"untracked ç.txt").read_bytes()==b"local"
    assert (dest/"cache"/"reused.bin").read_bytes()==b"cache bytes"
    print("PASS staged/unstaged and binary fork, unicode untracked, source unchanged")
    occupied=parent/"occupied"; occupied.mkdir(); (occupied/"sentinel").write_bytes(b"keep")
    sap(repo,"new","-b","occupied",str(occupied),ok=False)
    assert (occupied/"sentinel").read_bytes()==b"keep"
    git(repo,"show-ref","--verify","refs/heads/occupied",ok=False)
    sap(repo,"new","-b","unsafe","--include","../",ok=False)
    git(repo,"show-ref","--verify","refs/heads/unsafe",ok=False)
    print("PASS occupied and escaping include refused")
    result=sap(repo,"list","--porcelain").decode()
    assert "refs/heads/try/one" in result
    sap(repo,"remove",str(dest),ok=False)
    print("PASS dirty removal refused by Git")
    sap(repo,"warm","main",ok=False)
    print("PASS unsupported prewarming fails explicitly")
print("ALL TESTS PASSED")
