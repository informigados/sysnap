# 📸 SYSNAP

A Python CLI for capturing and comparing system snapshots. The System Snapshot Tool exports detailed JSON and readable text reports for technical support, diagnostics, and auditing.

![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux%20%7C%20macos-lightgrey)
[![DeepWiki](docs/assets/deepwiki.svg)](https://deepwiki.com/informigados/sysnap)

## 🚀 Features

- **Comprehensive Snapshots**: Captures OS details, CPU, Memory, Disk, and Network configurations.
- **Dual Output**: Generates both machine-readable **JSON** and human-readable **TXT** reports.
- **Snapshot Comparison**: Built-in diff engine to compare two snapshots and highlight changes (e.g., RAM upgrades, disk usage shifts).
- **Cross-Platform**: Runs on Windows, Linux, and macOS.
- **Zero-Bloat**: Minimal dependencies, focused on core functionality.

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- `pip` package manager

Install the wheel from the [GitHub release](https://github.com/informigados/sysnap/releases/tag/v0.2.0).

```bash
python -m pip install sysnap-0.2.0-py3-none-any.whl
```

To install from source, clone the repository and run `python -m pip install .` from its root. Run `sysnap --version` to confirm the installed version. The CLI also supports `python -m sysnap` and `python -m sysnap.cli`.

## 🛠️ Usage

SYSNAP provides a clear CLI interface for managing system snapshots.

### 1. Take a Snapshot

**Print to Screen (JSON):**
By default, the `snapshot` command prints the JSON output to the terminal (stdout).
```bash
sysnap snapshot
```

Use `--verbose` to send collection logs to standard error while keeping standard output valid JSON.

**Save to File (Default Naming):**
Use `--save` (or `-s`) to write JSON and TXT reports under `snapshots/` in the current directory. Both files share a timestamped name with a unique suffix.
```bash
sysnap snapshot --save
```

**Save to Custom File:**
Specify a filename with `-o` or `--output`. An optional final `.json` or `.txt` suffix is replaced with the two report extensions. Existing reports at the specified path are replaced.
```bash
sysnap snapshot --output reports/my_server_backup.json
```

This writes `reports/my_server_backup.json` and `reports/my_server_backup.txt`. Snapshots contain local details such as hostnames, interface addresses, and mount paths. Review them before sharing.

### 2. Compare Snapshots
Compare an old snapshot with a new one to see what changed:
```bash
sysnap compare old.json new.json
```

Compare accepts JSON snapshots from 0.1.0. It reports hardware and configuration changes, plus free-space changes greater than 10 MiB for RAM and 100 MiB for a disk. It exits with status 0 after a successful comparison and status 1 if it cannot read the inputs.

**Example Output:**
```
Comparing old.json -> new.json...

RAM Free: -512.00 MiB (4.50 GiB -> 4.00 GiB)
Disk Free (C:\): -1.20 GiB (50.00 GiB -> 48.80 GiB)
```

### 3. Help
View available commands and options:
```bash
sysnap --help
```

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
