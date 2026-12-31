# Sap Windows x64 0.3.0 preview 1

Independent Windows edition maintained by [Nxkoo](https://github.com/Nxkoo), based on Christian Rotzoll's MIT-licensed Sap 0.3.0 (upstream `3e2caaa`). Built with Blood 0.0.26.

- Native x86-64 Windows console executable. Git for Windows required; Microsoft Visual C++ x64 runtime may be required.
- `new`, `fork`, `--include`, `list`, `remove`, `doctor` and verified same-HEAD copy path on eligible filesystems.
- No hardlinks. ReFS block sharing is conditional; no Windows disk savings or throughput benchmark is claimed. NTFS uses Git checkout.
- Prewarming (`warm`/`cool`) is not implemented. Test with a disposable repository first.

Extract the ZIP, open PowerShell in the extracted directory and run `.\git-sap.exe --version`.

[Build from source and limitations](https://github.com/Nxkoo/sap-windows/blob/main/windows/README.md). The original macOS implementation remains unchanged.
