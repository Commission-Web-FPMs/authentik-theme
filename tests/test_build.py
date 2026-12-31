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
                "theme.css", "favicon.svg", "logo-light.svg", "logo-dark.svg", "OFL.txt",
                "email/fpms_account_confirmation.html", "email/fpms_password_reset.html"
            })
            for name in z.namelist():
                if name.endswith(".html"):
                    message = z.read(name).decode()
                    self.assertEqual(message.count('href="{{ url }}"'), 1)
                    self.assertNotRegex(message, r"__|<script|https?://")
            css = z.read("theme.css").decode()
            self.assertIn("ak-flow-executor::part(main)", css)
            self.assertNotIn("@import", css)
            self.assertNotRegex(css, r"url\((?!data:font/woff2;base64,)")
            self.assertEqual(css.count("@font-face"), 3)
            for name in ("logo-light.svg", "logo-dark.svg"):
                logo = ElementTree.fromstring(z.read(name))
                self.assertIn(build.NAME, "".join(logo.itertext()))
                self.assertNotIn(b"<script", z.read(name))

    def test_contrasts(self):
        def luminance(value):
            parts = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in parts]
            return sum(c * ratio for c, ratio in zip(linear, (.2126, .7152, .0722)))

        tokens = (build.ROOT / "styles/tokens.css").read_text()
        for block in tokens.split("@media")[0].split(":root")[1:]:
            colors = {}
            for name, value in re.findall(r"--fede-([a-z-]+): #([0-9a-f]+);", block):
                if len(value) == 3:
                    value = "".join(c * 2 for c in value)
                colors[name] = luminance(value)
            for foreground, background, minimum in [
                ("blue", "panel", 4.5), ("text", "panel", 4.5), ("muted", "page", 4.5),
                ("on-blue", "blue", 4.5), ("on-blue", "hover", 4.5),
                ("border", "panel", 3), ("focus", "panel", 3)
            ]:
                low, high = sorted((colors[foreground], colors[background]))
                self.assertGreaterEqual((high + .05) / (low + .05), minimum)
