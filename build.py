"""Construit uniquement les ressources de la Brand. Python 3.10+."""
from base64 import b64encode
import json
from html import escape
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
VERSION = "0.2.0"
NAME = "Fédération des étudiants FPMs"


def face(weight):
    font = (ROOT / f"assets/fonts/{weight}.woff2").read_bytes()
    assert font.startswith(b"wOF2")
    data = b64encode(font).decode()
    return (f"@font-face {{ font-family: Poppins; font-weight: {weight}; "
            f"font-display: swap; src: url(data:font/woff2;base64,{data}) format('woff2'); }}")


def logo(dark):
    shield = (ROOT / "assets/favicon.svg").read_text().split(">", 1)[1].split("</svg>")[0]
    shield = shield.replace("<title>favicon</title>", "")
    if dark:
        shield = shield.replace("#fff;", "#1e3a8a;").replace("#2e3192;", "#fff;")
    color = "#b7ceff" if dark else "#1e3a8a"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="364" height="48" viewBox="0 0 364 48">
<title>{NAME}</title>
<style>{face(600)}</style>
<g transform="translate(0 2) scale(.0235)">{shield}</g>
<text fill="{color}" x="52" y="31" font-family="Poppins, sans-serif" font-weight="600"
 font-size="19" letter-spacing="-.4">{NAME}</text></svg>'''


def messages():
    template = (ROOT / "emails/message.html").read_text()
    for name, fields in json.loads((ROOT / "emails/fr.json").read_text()).items():
        html = template
        for key, text in fields.items():
            html = html.replace(f"__{key.upper()}__", escape(text))
        yield f"email/fpms_{name}.html", html.encode()


def build():
    OUT.mkdir(exist_ok=True)
    tokens = (ROOT / "styles/tokens.css").read_text()
    dark = tokens.split(':root[data-theme="dark"]', 1)[1].split("}", 1)[0]
    system = '@media (prefers-color-scheme: dark) { :root:not([data-theme="light"])' + dark + '} }'
    css = "\n".join([*(face(w) for w in (400, 500, 600)), tokens, system,
                     (ROOT / "styles/theme.css").read_text()])
    files = {
        "theme.css": css.encode(),
        "favicon.svg": (ROOT / "assets/favicon.svg").read_bytes(),
        "logo-light.svg": logo(False).encode(),
        "logo-dark.svg": logo(True).encode(),
        "OFL.txt": (ROOT / "assets/fonts/OFL.txt").read_bytes(),
    }
    files.update(messages())
    archive = OUT / f"authentik-theme-{VERSION}.zip"
    with ZipFile(archive, "w") as bundle:
        for name, data in files.items():
            (OUT / name).parent.mkdir(exist_ok=True)
            (OUT / name).write_bytes(data)
            bundle.writestr(ZipInfo(name), data)
    digest = sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n")
    return archive


if __name__ == "__main__":
    print(build())
