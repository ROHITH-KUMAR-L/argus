"""Run or safely record a model-driven Argus evaluation configuration."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path

_SECRET_KEYS = ("KEY", "TOKEN", "SECRET", "PASSWORD")


def redact_metadata(metadata: dict) -> dict:
    return {
        k: v for k, v in metadata.items() if not any(word in k.upper() for word in _SECRET_KEYS)
    }


def evaluation_status() -> dict:
    if not os.environ.get("LLM_BASE_URL") or not os.environ.get("LLM_MODEL"):
        return {"status": "not-configured", "reason": "LLM_BASE_URL and LLM_MODEL are required"}
    return {"status": "configured", "model": os.environ["LLM_MODEL"], "base_url_configured": True}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="publication/data/model-evaluation")
    ap.add_argument("--command", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    status = evaluation_status()
    started = time.time()
    if args.command and status["status"] == "configured":
        proc = subprocess.run(
            args.command, text=True, capture_output=True, env=os.environ.copy(), check=False
        )
        status.update(
            {
                "status": "completed" if proc.returncode == 0 else "failed",
                "returncode": proc.returncode,
                "stdout_tail": proc.stdout[-2000:],
                "stderr_tail": proc.stderr[-2000:],
            }
        )
    status["elapsed_seconds"] = round(time.time() - started, 3)
    (out / "status.json").write_text(
        json.dumps(redact_metadata(status), indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(redact_metadata(status), indent=2))


if __name__ == "__main__":
    main()
