## Filter admission experiment

A configured driver such as Git LFS can be present without applying to any
tracked file. Before registration Sap checks both working and cached attributes
with NUL-delimited Git input. Any reported attribute (including text, -filter
and literal filter=unspecified), diagnostic, special index entry, conditional
include, custom attributes file or worktree-specific config keeps Git in charge.
This deliberately excludes some safe projects. Use a stable, trusted checkout.
Do not disable LFS or remove attributes to qualify.

### Reproduce from the repository root

Use an x64 MSVC developer PowerShell with Windows SDK, Clang 16+ and LLD.
Extract the official Blood 0.0.26 Windows x86_64 ZIP into a private directory.
The GitHub release SHA-256 is
`99ce754484151e748bb0a02d67c5e2889c25ba56f1b1a805a28bc4d96d3f3cbb`.
The example uses the temporary directory from this experiment.

```powershell
$b = "$env:LOCALAPPDATA\Temp\sap-blood-026-acc9f52\bin\blood.exe"
python windows/tests/filter_checkout.py
Push-Location windows
& $b check
& $b test --engine vm
& $b build --release --target x86_64-pc-windows-msvc -o ..\probe.exe
Pop-Location
# Only after a successful build, with a fresh output file
python windows/tests/filter_checkout.py .\probe.exe .
python windows/tests/integration.py .\probe.exe
```

Without arguments filter_checkout.py runs only Git reference cases. With a
fresh binary, replace the final dot with an existing approved ReFS scratch
directory to exercise admission. NTFS exercises only the fallback. The test
checks trace selection, file bytes, staged entries and status against Git.
It does not establish physical sharing. Use refs_probe.py for separate measurements.

Local validation used Git 2.45.1.windows.1 and Blood 0.0.26. The ten Git
references, static check and three VM tests passed. Native build stopped at
missing clang.exe. Native comparison and ReFS validation remain pending.
