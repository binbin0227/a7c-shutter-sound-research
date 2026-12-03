"""Compile the archived button observer with the generated tone. Runs on the desktop."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from a7c_test_tone import TONE_SHA, custom_tone


def check(zig):
    version = subprocess.check_output([zig, "version"], text=True).strip()
    if version != "0.13.0":
        raise ValueError(f"expected Zig 0.13.0, found {version}")
    sample = custom_tone()
    if hashlib.sha256(sample).hexdigest() != TONE_SHA:
        raise ValueError("generated tone hash mismatch")
    with TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "a7c_sound_bytes.inc").write_text(",".join(map(str, sample)), encoding="ascii")
        obj = work / "resident.o"
        command = [zig, "cc", "-target", "thumb-linux-gnueabi", "-mcpu=cortex_a5",
                   "-mfloat-abi=soft", "-std=c11", "-ffreestanding", "-Os", "-g0",
                   "-Werror", "-fPIC", "-DA7C_INTEGRATION", "-I", folder,
                   "-c", str(HERE / "resident.c"), "-o", str(obj)]
        env = dict(os.environ, ZIG_GLOBAL_CACHE_DIR=str(work / "cache"),
                   ZIG_LOCAL_CACHE_DIR=str(work / "cache"))
        subprocess.run(command, env=env, check=True)
        data = obj.read_bytes()
        if data[:6] != b"\x7fELF\x01\x01" or struct.unpack_from("<HH", data, 16) != (1, 40):
            raise ValueError("expected a little-endian ELF32 relocatable ARM object")
        if data.count(sample) != 1:
            raise ValueError("object does not contain one complete generated tone")
    print(f"ARM ELF32 relocatable object OK; synthetic tone {len(sample)} bytes, SHA-256 {TONE_SHA}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zig", nargs="?", default="zig", help="path to Zig 0.13.0")
    check(parser.parse_args().zig)
