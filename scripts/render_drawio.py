"""Render a .drawio file to a PNG with headless Chrome and the draw.io viewer.

    python scripts/render_drawio.py docs/architecture.drawio docs/architecture.png

The diagram travels in the URL fragment, which the browser does not send to the server.
"""
import base64
import pathlib
import subprocess
import sys
import tempfile
import urllib.parse
import zlib

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def viewer_url(xml: str) -> str:
    deflate = zlib.compressobj(9, zlib.DEFLATED, -15)
    packed = deflate.compress(urllib.parse.quote(xml, safe="~()*!.'").encode()) + deflate.flush()
    return ("https://viewer.diagrams.net/?lightbox=1&nav=0&toolbar=0&border=20#R"
            + urllib.parse.quote(base64.b64encode(packed).decode(), safe=""))


def main() -> None:
    source, target = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([
            CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
            "--window-size=1510,860", "--virtual-time-budget=10000", f"--user-data-dir={profile}",
            f"--screenshot={target}", viewer_url(source.read_text()),
        ], check=True, capture_output=True)
    print(f"wrote {target}")


if __name__ == "__main__":
    main()
