"""Contrôle du véritable exécuteur de flow sur l’instance locale uniquement."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

DIST = Path(__file__).resolve().parents[1] / "dist"
URL = "http://127.0.0.1:19000/if/flow/default-authentication-flow/"


def verify(browser, engine):
    page = browser.new_page(locale="fr", reduced_motion="reduce")
    page.set_default_timeout(45000)
    for width, scheme in [(1366, "light"), (390, "dark"), (320, "light"), (820, "dark")]:
        page.set_viewport_size({"width": width, "height": 850})
        page.emulate_media(color_scheme=scheme)
        page.goto(URL)
        submit = page.locator(".pf-c-button.pf-m-primary:visible").first
        submit.wait_for()
        page.locator("img.branding-logo").first.wait_for()
        page.wait_for_function("() => document.readyState === 'complete'")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(DIST / f"{engine}-{width}.png"), full_page=True)
        assert page.evaluate("document.body.scrollWidth <= innerWidth"), (engine, width)
        assert submit.evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(30, 58, 138)"
        assert "Poppins" in submit.evaluate("e => getComputedStyle(e).fontFamily")
        assert page.evaluate("document.fonts.check('600 18px Poppins')")
        assert "Fédération des étudiants FPMs" in page.title()
        assert page.locator("img.branding-logo").first.evaluate("e => e.naturalWidth > 0")
        assert page.locator("input:visible").count() > 0
        help_link = page.get_by_role("link", name="Besoin d’aide ? Contacter la Commission Web")
        help_link.wait_for()
        assert help_link.get_attribute("href") == "https://example.invalid/aide/"
        box = help_link.bounding_box()
        assert box and 43 <= box["height"] <= 68, (engine, width, box)
        assert abs(box["x"] + box["width"] / 2 - width / 2) <= 12, (engine, width, box)
        # Le texte du titre appartient au flow, la police appartient à la Brand.
        heading = page.locator("h1:visible").first
        assert heading.inner_text().strip()
        assert "Poppins" in heading.evaluate("e => getComputedStyle(e).fontFamily")
        if os.getenv("AXE") and width in (1366, 390):
            page.evaluate(Path(os.environ["AXE"]).read_text())
            violations = page.evaluate("""async () => (await axe.run(document, {
                runOnly: {type: 'rule', values: ['color-contrast', 'button-name', 'label']}
            })).violations.map(v => [v.id,v.nodes.map(n => n.target)])""")
            for rule, targets in violations:
                print(engine, width, rule, targets)
                assert rule == "label" and all(
                    t in (['input[name="username"]'], ['input[type="password"]'], ['input[name="code"]'])
                    for t in targets
                ), violations
    print(engine, "OK")


with sync_playwright() as pw:
    for engine in os.getenv("BROWSERS", "chromium firefox webkit").split():
        browser = getattr(pw, engine).launch(executable_path=os.getenv(engine.upper()))
        verify(browser, engine)
        browser.close()
