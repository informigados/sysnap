import datetime
import json
import logging
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from sysnap import snapshot
from sysnap.compare import validate_snapshot
from sysnap.utils import generate_text_report, setup_logging


class SysnapEngine:
    """Collect, save and load system snapshots."""

    def __init__(self, verbose: bool = False):
        if verbose:
            setup_logging(verbose)
        self.logger = logging.getLogger(__name__)

    def take_snapshot(self, output_path: str | Path | None = None, save: bool = False) -> dict:
        self.logger.info("Starting system snapshot collection...")
        data = snapshot.create_snapshot()
        if output_path is not None or save:
            self.save_snapshot(data, output_path)
        self.logger.info("Snapshot collection completed.")
        return data

    def save_snapshot(self, data: dict, path: str | Path | None = None) -> tuple[Path, Path]:
        """Save a JSON snapshot and its text report, returning both paths."""
        if path is None:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
            base = Path("snapshots", f"snapshot-{timestamp}-{uuid4().hex}")
        else:
            base = Path(path)
            if not base.name:
                raise ValueError("Provide a filename for the snapshot.")
            if base.suffix.lower() in {".json", ".txt"}:
                base = base.with_suffix("")

        json_path = base.parent / f"{base.name}.json"
        text_path = base.parent / f"{base.name}.txt"
        base.parent.mkdir(parents=True, exist_ok=True)

        # An exclusive lock prevents concurrent saves to this base from mixing reports.
        lock_path = base.parent / f".{base.name}.sysnap.lock"
        try:
            lock = lock_path.open("x", encoding="utf-8")
        except FileExistsError as error:
            raise OSError(f"Snapshot output is locked: {lock_path}") from error
        try:
            lock.close()
            self._write_reports(data, json_path, text_path)
        finally:
            lock_path.unlink(missing_ok=True)
        self.logger.info("Saved snapshot to %s and %s", json_path, text_path)
        return json_path, text_path

    @staticmethod
    def _write_reports(data: dict, json_path: Path, text_path: Path) -> None:
        for target in (json_path, text_path):
            if target.is_symlink() or (target.exists() and not target.is_file()):
                raise OSError(f"Snapshot output must be a regular file: {target}")

        # Stage both reports on the destination filesystem before replacing either file.
        with TemporaryDirectory(prefix=".sysnap-", dir=json_path.parent) as directory:
            staging = Path(directory)
            staged_json = staging / "snapshot.json"
            staged_text = staging / "snapshot.txt"
            backup = staging / "previous.txt"
            staged_json.write_text(
                json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            staged_text.write_text(generate_text_report(data) + "\n", encoding="utf-8")
            staged_json.chmod(0o600)
            staged_text.chmod(0o600)
            if text_path.exists():
                shutil.copy2(text_path, backup)
            staged_text.replace(text_path)
            try:
                staged_json.replace(json_path)
            except (OSError, KeyboardInterrupt):
                if backup.exists():
                    backup.replace(text_path)
                else:
                    text_path.unlink()
                raise

    def load_snapshot(self, path: str | Path) -> dict:
        """Load a UTF-8 JSON snapshot with or without a byte order mark."""
        self.logger.info("Loading snapshot from %s", path)
        try:
            with Path(path).open(encoding="utf-8-sig") as source:
                data = json.load(source)
            validate_snapshot(data)
        except FileNotFoundError as error:
            raise FileNotFoundError(f"Snapshot file not found: {path}") from error
        except (ValueError, RecursionError) as error:
            raise ValueError(f"Invalid snapshot {path}: {error}") from error
        return data
