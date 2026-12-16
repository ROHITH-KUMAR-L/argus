"""Report safe publication/evaluation capabilities without exposing secrets."""

from __future__ import annotations

import json
import os
import shutil


def main() -> None:
    tools = {
        name: bool(shutil.which(name))
        for name in ("pandoc", "libreoffice", "pdflatex", "typst", "dot")
    }
    print(
        json.dumps(
            {
                "tools": tools,
                "model_endpoint_configured": bool(os.environ.get("LLM_BASE_URL")),
                "planner_configured": bool(os.environ.get("PLANNER")),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
