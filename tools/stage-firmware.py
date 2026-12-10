#!/usr/bin/env python3
"""
Assemble declared firmware sets from Project-ChromaOS/firmware into a target
/lib/firmware staging directory (or .tar.zst archive) and verify SHA256 manifests.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

FW_ROOT = Path(__file__).resolve().parent.parent


def copy_tree_preserve(src: Path, dst: Path) -> int:
    count = 0
    for root, dirs, files in os.walk(src, followlinks=False):
        rel = Path(root).relative_to(src)
        target_dir = dst / rel
        target_dir.mkdir(parents=True, exist_ok=True)
        for d in dirs:
            s_dir = Path(root) / d
            t_dir = target_dir / d
            if s_dir.is_symlink():
                if t_dir.exists() or t_dir.is_symlink():
                    t_dir.unlink()
                os.symlink(os.readlink(s_dir), t_dir)
        for f in files:
            s_file = Path(root) / f
            t_file = target_dir / f
            if t_file.exists() or t_file.is_symlink():
                t_file.unlink()
            if s_file.is_symlink():
                os.symlink(os.readlink(s_file), t_file)
            else:
                shutil.copy2(s_file, t_file)
            count += 1
    return count


def stage_sets(sets: list[str], out_dir: Path, fw_root: Path = FW_ROOT) -> int:
    total = 0
    out_dir.mkdir(parents=True, exist_ok=True)
    for rel in sets:
        src = (fw_root / rel).resolve()
        if not src.is_dir() or fw_root.resolve() not in src.parents:
            raise FileNotFoundError(f"Unknown firmware set: {rel!r}")
        total += copy_tree_preserve(src, out_dir)
    return total


def verify_manifest(staged_dir: Path, manifest_path: Path) -> None:
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        exp_hash, rel_path = line.split(None, 1)
        rel = rel_path.lstrip("./")
        target = staged_dir / rel
        if not target.exists():
            raise FileNotFoundError(f"Manifest entry missing from staged firmware: {rel}")
        got_hash = hashlib.sha256(target.read_bytes()).hexdigest()
        if got_hash != exp_hash:
            raise ValueError(f"SHA256 mismatch for {rel}: expected {exp_hash}, got {got_hash}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Stage Project ChromaOS shared firmware sets")
    ap.add_argument("--sets", nargs="+", required=True, help="Firmware set paths (e.g. common/regulatory soc/qcom-sm8750)")
    ap.add_argument("--out", required=True, type=Path, help="Output /lib/firmware staging directory or .tar.zst path")
    ap.add_argument("--manifest", type=Path, help="Optional SHA256 firmware.manifest to verify against")
    args = ap.parse_args()

    out = args.out.resolve()
    if str(out).endswith((".tar.zst", ".tzst")):
        import tempfile

        with tempfile.TemporaryDirectory(prefix="chroma-fw-") as td:
            stage_dir = Path(td) / "fw"
            files = stage_sets(args.sets, stage_dir)
            if args.manifest:
                verify_manifest(stage_dir, args.manifest.resolve())
            out.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["tar", "--zstd", "-cf", str(out), "-C", str(stage_dir), "."], check=True)
            print(f"[PASS] Packaged {files} firmware entries into {out}")
    else:
        files = stage_sets(args.sets, out)
        if args.manifest:
            verify_manifest(out, args.manifest.resolve())
        print(f"[PASS] Staged {files} firmware entries into {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
