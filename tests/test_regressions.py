import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sysnap.collectors import disk, network
from sysnap.compare import compare_snapshots
from sysnap.engine import SysnapEngine
from sysnap.utils import format_bytes

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample_snapshot.json"


class TestCLI(unittest.TestCase):
    def test_stdout_is_valid_json_in_verbose_mode(self):
        result = subprocess.run(
            [sys.executable, "-m", "sysnap", "snapshot", "--verbose"],
            env={**os.environ, "PYTHONIOENCODING": "ascii"},
            capture_output=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("hostname", json.loads(result.stdout)["system"])
        self.assertIn(b"Starting system snapshot collection", result.stderr)

    def test_invalid_input_returns_one_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as directory:
            invalid = Path(directory) / "invalid.json"
            invalid.write_text('{"disk":{"partitions":[{}]}}', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "sysnap.cli", "compare", str(EXAMPLE), str(invalid)],
                capture_output=True,
                timeout=30,
            )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"disk.partitions[0]", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.engine = SysnapEngine()
        self.data = self.engine.load_snapshot(EXAMPLE)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

    def test_output_names_and_utf8_roundtrip(self):
        self.data["system"]["hostname"] = "Máquina de teste"
        json_path, text_path = self.engine.save_snapshot(self.data, self.folder / "nested" / "pc.v2.JSON")
        self.assertEqual(json_path.name, "pc.v2.json")
        self.assertEqual(text_path.name, "pc.v2.txt")
        self.assertEqual(self.engine.load_snapshot(json_path), self.data)
        self.assertIn(self.data["system"]["hostname"], text_path.read_text(encoding="utf-8"))

    def test_timestamped_saves_get_distinct_names(self):
        current = Path.cwd()
        os.chdir(self.folder)
        try:
            first_json, _ = self.engine.save_snapshot(self.data)
            second_json, _ = self.engine.save_snapshot(self.data)
            self.assertNotEqual(first_json, second_json)
            self.assertTrue(first_json.is_file() and second_json.is_file())
        finally:
            os.chdir(current)

    def test_failed_replacement_restores_previous_report(self):
        target = self.folder / "capture"
        json_path, text_path = self.engine.save_snapshot(self.data, target)
        old_text = text_path.read_bytes()
        updated = {**self.data, "system": {"hostname": "new host"}}
        replace = Path.replace

        def replace_with_failure(source, destination):
            if destination == json_path:
                raise PermissionError("file in use")
            return replace(source, destination)

        with patch.object(Path, "replace", replace_with_failure):
            with self.assertRaises(PermissionError):
                self.engine.save_snapshot(updated, target)
        self.assertEqual(self.engine.load_snapshot(json_path), self.data)
        self.assertEqual(text_path.read_bytes(), old_text)
        self.assertEqual(set(self.folder.iterdir()), {json_path, text_path})

    def test_load_accepts_bom_and_rejects_unrelated_json(self):
        path = self.folder / "input.json"
        path.write_text(json.dumps(self.data), encoding="utf-8-sig")
        self.assertEqual(self.engine.load_snapshot(path), self.data)
        path.write_text('{"other": 1}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "expected a snapshot object"):
            self.engine.load_snapshot(path)


class TestComparison(unittest.TestCase):
    def test_configuration_changes_and_sorted_addresses(self):
        old = {
            "system": {"release": "10"},
            "cpu": {"logical_cores": 4},
            "disk": {"partitions": [{"mountpoint": "/", "total": 1024}]},
            "network": {
                "interfaces": {
                    "gone": {"addresses": []},
                    "eth": {"is_up": False, "addresses": [{"address": "192.0.2.1"}]},
                },
            },
        }
        new = copy.deepcopy(old)
        new["system"]["release"] = "11"
        new["cpu"]["logical_cores"] = 8
        new["disk"]["partitions"][0]["total"] = 2048
        del new["network"]["interfaces"]["gone"]
        new["network"]["interfaces"]["eth"] = {
            "is_up": True, "addresses": [{"address": "192.0.2.3"}, {"address": "192.0.2.2"}],
        }
        self.assertEqual(compare_snapshots(old, new), [
            "OS Release: 10 -> 11",
            "CPU Logical Cores: 4 -> 8",
            "Disk Total (/): 1.00 KiB -> 2.00 KiB",
            "Network Removed Interface: gone",
            "Network eth Link Up: False -> True",
            "Network eth Added IPs: 192.0.2.2, 192.0.2.3",
            "Network eth Removed IPs: 192.0.2.1",
        ])

    def test_unavailable_probes_do_not_report_removals(self):
        data = SysnapEngine().load_snapshot(EXAMPLE)
        unavailable = {**data, "disk": {}, "network": {}}
        self.assertEqual(compare_snapshots(data, unavailable), [])

    def test_binary_units_at_exact_boundaries(self):
        self.assertEqual(format_bytes(1024), "1.00 KiB")
        self.assertEqual(format_bytes(-1024**5), "-1.00 PiB")


class TestCollectors(unittest.TestCase):
    def test_disk_usage_failure_preserves_mount(self):
        partition = SimpleNamespace(device="device", mountpoint="/", fstype="example", opts="rw")
        with (
            patch.object(disk.psutil, "disk_partitions", return_value=[partition]),
            patch.object(disk.psutil, "disk_usage", side_effect=PermissionError),
        ):
            data = disk.collect_disk_info()
        self.assertEqual(data["partitions"][0]["mountpoint"], "/")
        self.assertNotIn("free", data["partitions"][0])

    def test_network_stats_failure_preserves_addresses(self):
        address = SimpleNamespace(
            family=network.socket.AF_INET, address="192.0.2.2", netmask=None, broadcast=None,
        )
        with (
            patch.object(network.psutil, "net_if_addrs", return_value={"eth": [address]}),
            patch.object(network.psutil, "net_if_stats", side_effect=OSError),
            self.assertLogs(network.__name__, level="WARNING"),
        ):
            interface = network.collect_network_info()["interfaces"]["eth"]
        self.assertIsNone(interface["is_up"])
        self.assertEqual(interface["addresses"][0]["address"], "192.0.2.2")
