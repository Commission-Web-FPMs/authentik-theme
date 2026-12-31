import re
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

import build


class ThemeTest(unittest.TestCase):
    def test_build(self):
        archive = build.build()
        data = archive.read_bytes()
        self.assertEqual(data, build.build().read_bytes())
        with ZipFile(archive) as z:
            self.assertEqual(set(z.namelist()), {
                "theme.css", "favicon.svg", "logo.svg", "logo-dark.svg", "OFL.txt"
            })
            css = z.read("theme.css").decode()
            self.assertIn("ak-flow-executor::part(main)", css)
            self.assertNotIn("@import", css)
            self.assertNotRegex(css, r"url\((?!data:font/woff2;base64,)")
            self.assertEqual(css.count("@font-face"), 3)
            for name in ("logo.svg", "logo-dark.svg"):
                logo = ElementTree.fromstring(z.read(name))
                self.assertIn(build.NAME, "".join(logo.itertext()))
                self.assertNotIn(b"<script", z.read(name))

    def test_demo(self):
        html = (build.ROOT / "preview/index.html").read_text()
        self.assertIn("Maquette fictive", html)
        self.assertIsNone(re.search(r"<(form|input|textarea)\b|contenteditable", html, re.I))
