"""Front-page publisher: copy the rendered day.png to the output directory."""
import os
import shutil
from pathlib import Path


def main():
    src = Path(__file__).resolve().parent / "day.png"
    if not src.is_file():
        raise SystemExit("stopped: cannot find artwork at %s" % src)
    out_env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_env:
        raise SystemExit("stopped: MAKEFUN_OUTPUT_DIR is unset")
    out = Path(out_env)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / "entry.png"
    shutil.copyfile(src, dest)
    print(f"summary: copied {src} ({src.stat().st_size} bytes) -> {dest}")


if __name__ == "__main__":
    main()
