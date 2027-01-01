"""Contrôle statique des points de personnalisation de la version cible."""
from pathlib import Path
import re
from urllib.request import urlopen

version = "2026.8.2"
base = f"https://raw.githubusercontent.com/goauthentik/authentik/version/{version}/"
css = (Path(__file__).resolve().parents[1] / "styles/theme.css").read_text()


def read(path):
    with urlopen(base + path, timeout=30) as response:
        return response.read().decode()


def check(source, values):
    missing = sorted(set(value for value in values if value not in source))
    if missing:
        raise ValueError(f"Authentik {version} : références à revoir {missing}")


flow = read("web/src/flow/FlowExecutor.ts")
footer = read("web/src/flow/components/ak-brand-footer.ts")
check(footer, ['@customElement("ak-brand-links")', 'part="list"', 'part="list-item"',
               'part="list-item-link"', 'data-count=', 'return this;'])
library = read("web/src/user/LibraryPage/ak-library.ts")
tokens = read("web/src/styles/authentik/components/Login/login-tokens.css")
for element, source in [("ak-flow-executor", flow), ("ak-library", library)]:
    check(source, [f'@customElement("{element}")'])
    check(source, re.findall(element + r"::part\(([\w-]+)\)", css))
check(tokens, re.findall(r"(--ak-c-login[\w-]+):", css))
for name in ("account_confirmation", "password_reset"):
    check(read(f"authentik/stages/email/templates/email/{name}.html"), ["{{ url }}"])
print(f"Authentik {version} : références CSS et URL des emails vérifiées")
