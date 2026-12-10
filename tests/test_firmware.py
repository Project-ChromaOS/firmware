import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

FW_ROOT = Path(__file__).resolve().parent.parent


def _load_stage():
    spec = importlib.util.spec_from_file_location("stage_firmware", FW_ROOT / "tools/stage-firmware.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


stage_fw = _load_stage()


class TestFirmwareSets(unittest.TestCase):
    def test_sets_yaml_directories_exist(self):
        import yaml  # type: ignore

        data = yaml.safe_load((FW_ROOT / "sets.yaml").read_text(encoding="utf-8"))
        sets = data["sets"]
        self.assertIn("common/regulatory", sets)
        for key in sets:
            self.assertTrue((FW_ROOT / key).is_dir(), f"Missing set dir: {key}")

    def test_stage_all_piano_sets_and_symlinks(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "lib_firmware"
            count = stage_fw.stage_sets(
                ["common/regulatory", "wlan/qcom-wcn7860", "soc/qcom-sm8750", "board/xiaomi-piano"],
                out,
                FW_ROOT,
            )
            self.assertGreaterEqual(count, 100)
            self.assertTrue((out / "regulatory.db").is_file())
            self.assertTrue((out / "ath12k/WCN7860/hw2.0/board.bin").is_file())
            self.assertTrue(os.path.islink(out / "gen80000_aqe.fw"))
            self.assertTrue((out / "qcom/sm8750/Xiaomi-Pad-8-Pro-tplg.bin").is_file())

    def test_unknown_set_raises(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(FileNotFoundError):
                stage_fw.stage_sets(["soc/does-not-exist"], Path(td), FW_ROOT)


if __name__ == "__main__":
    unittest.main()
