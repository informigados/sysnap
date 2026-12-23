# 🤝 Contributing to SYSNAP

## 🛠️ Set up a development environment

Fork the repository, clone your fork, and open a terminal in the repository root.

```bash
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Install the project in editable mode and run the tests.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

SYSNAP supports Python 3.10 and newer. Use the public example to check the CLI without collecting any data from your computer.

```bash
sysnap --version
sysnap compare examples/sample_snapshot.json examples/sample_snapshot.json
```

## 🐛 Report a bug

Search the [existing issues](https://github.com/informigados/sysnap/issues) before filing a report. Include your SYSNAP and Python versions, your operating system, the command you ran, and the expected and actual behavior. Share the smallest synthetic example that reproduces the problem. Use the [security policy](SECURITY.md) for suspected vulnerabilities.

## 🔀 Submit a pull request

- Describe what changed, why it matters, and how you verified it.
- Add a regression test when fixing behavior that the existing suite misses. Preserve compatibility with older snapshots when changing how files are read or compared.
- Update the README or synthetic examples when a change affects CLI usage or output.
- Review your staged files and diff before pushing. Keep live snapshots, internal notes, environment files, and credentials outside the commit. Remove real hostnames, IP and MAC addresses, and private paths from issue text, screenshots, and logs.
