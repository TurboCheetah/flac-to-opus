from __future__ import annotations

import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from flac_to_opus.engine import EncodeResult


def build_opusenc_cmd(src: Path, dest: Path, bitrate: str) -> list[str]:
    return ["opusenc", "--bitrate", bitrate, "--quiet", str(src), str(dest)]


class OpusencEncoder:
    def encode(self, src: Path, dest: Path, bitrate: str) -> EncodeResult:
        started = time.perf_counter()
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=dest.parent) as tmp:
                staged = Path(tmp) / dest.name
                completed = subprocess.run(
                    build_opusenc_cmd(src, staged, bitrate),
                    check=False,
                    text=True,
                    capture_output=True,
                )
                if completed.returncode == 0:
                    staged.replace(dest)
        except OSError as exc:
            return EncodeResult(
                ok=False,
                returncode=1,
                stderr=str(exc),
                duration_s=time.perf_counter() - started,
            )
        return EncodeResult(
            ok=completed.returncode == 0,
            returncode=completed.returncode,
            stderr=completed.stderr or "",
            duration_s=time.perf_counter() - started,
        )
