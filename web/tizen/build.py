"""Package the Samsung TV app (Ralenti.wgt) from web/tizen/.

    python3 web/tizen/build.py --version 0.11.0 --profile ralenti-samsung [--out DIR]
        [--url http://10.0.2.2:8080/tv/] [--youtube RalentiYTx.youtube]

--url and --youtube are for tests (the emulator has no YouTube app). Needs Tizen Studio's CLI
(~/.local/opt/tizen-studio) and a signing profile made with the Samsung certificate extension.
"""
import argparse
import pathlib
import shutil
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TIZEN = pathlib.Path.home() / ".local/opt/tizen-studio/tools/ide/bin/tizen"
YOUTUBE_APP = "111299001912"  # YouTube on Samsung TVs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--profile", default="ralenti-samsung")
    ap.add_argument("--url", default="https://ralenti.app/tv/")
    ap.add_argument("--youtube", default=YOUTUBE_APP)
    ap.add_argument("--out", default=str(HERE / "dist"))
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "Ralenti"
        src.mkdir()
        (src / "config.xml").write_text((HERE / "config.xml").read_text().replace("@VERSION@", a.version))
        (src / "index.html").write_text((HERE / "index.html").read_text())
        (src / "shell.css").write_text((HERE / "shell.css").read_text())
        (src / "shell.js").write_text((HERE / "shell.js").read_text()
                                      .replace("@APP_URL@", a.url).replace("@YOUTUBE_APP@", a.youtube))
        shutil.copyfile(HERE.parent / "icon.png", src / "icon.png")
        subprocess.run([str(TIZEN), "package", "-t", "wgt", "-s", a.profile, "--", str(src)], check=True)
        wgt = next(src.glob("*.wgt"))
        target = out / "Ralenti.wgt"
        shutil.move(str(wgt), target)
    print(target)


if __name__ == "__main__":
    main()
