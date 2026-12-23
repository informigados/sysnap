# 📸 SYSNAP

A Python CLI for capturing and comparing a computer's system configuration. SYSNAP records OS, CPU, memory, disk, and network details for troubleshooting and diagnostics.

![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux%20%7C%20macos-lightgrey)
[![DeepWiki](docs/assets/deepwiki.svg)](https://deepwiki.com/informigados/sysnap)

[Releases](https://github.com/informigados/sysnap/releases) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## 📦 Installation

Use Python 3.10 or newer. Download the wheel from the [0.2.0 release](https://github.com/informigados/sysnap/releases/tag/v0.2.0) and run the following command from the download directory.

```bash
python -m pip install sysnap-0.2.0-py3-none-any.whl
```

To install from source, clone the repository and run `python -m pip install .` from its root. Run `sysnap --version` to confirm the installed version. If the `sysnap` command is unavailable on your PATH, use `python -m sysnap`.

## 🛠️ Usage

### Capture a snapshot

Print the snapshot as JSON.

```bash
sysnap snapshot
```

Use `--verbose` to send collection logs to standard error while keeping standard output valid JSON.

Use `--save` to write a JSON snapshot and a readable text report under `snapshots/` in the current directory. Both files share a timestamped name with a unique suffix.

```bash
sysnap snapshot --save
```

Use `--output` to choose a filename. SYSNAP writes both formats and replaces any existing reports with the same names.

```bash
sysnap snapshot --output reports/my_server_backup.json
```

This writes `reports/my_server_backup.json` and `reports/my_server_backup.txt`.

### Compare snapshots

Pass the older JSON snapshot first.

```bash
sysnap compare old.json new.json
```

Compare accepts JSON snapshots from 0.1.0. It reports hardware and configuration changes, plus free-space changes greater than 10 MiB for RAM and 100 MiB for a disk. It exits with status 0 after a successful comparison and status 1 if it cannot read the inputs.

Example output

```text
Comparing old.json -> new.json...

RAM Free: -512.00 MiB (4.50 GiB -> 4.00 GiB)
Disk Free (C:\): -1.20 GiB (50.00 GiB -> 48.80 GiB)
```

Use `sysnap --help` for available commands and `sysnap snapshot --help` or `sysnap compare --help` for their options.

### Sharing reports

Reports can contain hostnames, IP and MAC addresses, storage paths, and hardware details. Keep live reports out of commits and review them before sharing. The repository includes a [synthetic JSON snapshot](examples/sample_snapshot.json) and its [text report](examples/sample_snapshot.txt) for examples and testing.

## 📂 Project Structure

```
sysnap/
├── sysnap/
│   ├── cli.py              # CLI Entry point
│   ├── engine.py           # Core orchestrator
│   ├── snapshot.py         # Data aggregation logic
│   ├── compare.py          # Diff logic
│   ├── utils.py            # Helpers & Report Generators
│   └── collectors/         # Hardware probes
│       ├── system.py       # OS & Uptime
│       ├── cpu.py          # Processor stats
│       ├── memory.py       # RAM usage
│       ├── disk.py         # Storage stats
│       └── network.py      # Interfaces & IPs
├── snapshots/              # Default storage for generated snapshots
├── tests/                  # Unit tests
├── examples/               # Sample outputs
├── pyproject.toml          # Project metadata
└── requirements.txt        # Dependencies
```

## Tests

See the [contribution guide](CONTRIBUTING.md) to set up your environment and submit a change.

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the suite on Windows, Linux, and macOS with Python 3.10 and 3.14, and checks the wheel and source distribution.

## 📜 Changelog

### v0.2.0

- Kept JSON standard output separate from diagnostic logs and added `python -m sysnap`.
- Added unique default filenames, exact output confirmations, and staged JSON and TXT writes.
- Expanded snapshot comparisons to cover OS versions, CPU cores, swap, disk capacity and filesystems, and disconnected or removed network interfaces.
- Preserved partial collector results when the operating system cannot provide some metrics. Added timezone offsets and consistent binary units.
- Added regression tests and multi-platform CI.

### v0.1.0 - Initial Release
- **Core**: Implementation of data collectors (CPU, Memory, Disk, Network, System).
- **CLI**: Command-line interface with `snapshot` and `compare` commands.
- **Reports**: Support for JSON (machine) and TXT (human) output formats.
- **Diff Engine**: Logic to compare two system snapshots and report differences.

## 👥 Authors

- [Alex Brito](https://github.com/alexbritodev)
- [INformigados](https://github.com/informigados)

## 📄 License

This project is licensed under the [MIT License](LICENSE).
