"""Contrôle du rendu de la démonstration après make build."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
handler = partial(SimpleHTTPRequestHandler, directory=root)
with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/preview/"
    for engine in os.getenv("BROWSERS", "chromium firefox webkit").split():
        browser = getattr(pw, engine).launch(executable_path=os.getenv(engine.upper()))
        page = browser.new_page()
        page.set_default_timeout(3000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        for width, scheme in [(1366, "light"), (390, "dark"), (320, "light"), (820, "dark")]:
            page.set_viewport_size({"width": width, "height": 800})
            page.emulate_media(color_scheme=scheme, reduced_motion="reduce")
            page.goto(url)
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.fonts.check('600 18px Poppins')")
            assert page.evaluate("document.querySelector('img').naturalWidth > 0")
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
            bg = page.locator("#next").evaluate("el=>getComputedStyle(el).backgroundColor")
            assert bg == ("rgb(30, 58, 138)" if scheme == "light" else "rgb(183, 206, 255)")
            if os.getenv("CAPTURE"):
                page.screenshot(path=f"dist/{engine}-{width}.png")
            for start, end in [("#next", "Connexion réussie"), ("#create", "Vérifiez vos emails")]:
                page.locator(start).press("Enter")
                page.locator("#next").press("Enter")
                assert page.locator("h1").inner_text() == end
                with page.expect_navigation():
                    page.locator("#back").click()
        assert not errors, errors
        browser.close()
        print(engine, "OK")
    server.shutdown()
