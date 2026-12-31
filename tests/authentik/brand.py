"""Exécuté uniquement par ak shell dans le projet de test local."""
from pathlib import Path
from authentik.brands.models import Brand
from django.template.loader import get_template

brand = Brand.objects.get(default=True)
brand.branding_title = "Fédération des étudiants FPMs"
brand.branding_custom_css = Path("/theme/theme.css").read_text()
brand.branding_logo = "fpms/logo-%(theme)s.svg"
brand.branding_favicon = "fpms/favicon.svg"
brand.attributes = {"settings": {"locale": "fr"}}
brand.save()
# Le flow installé reste géré par les blueprints par défaut.
# Ne pas réécrire sa configuration lors des tests CSS.
for template in ("account_confirmation", "password_reset"):
    html = get_template(f"email/fpms/fpms_{template}.html").render({"url": "https://example.invalid/test"})
    assert 'href="https://example.invalid/test"' in html
print("FPMs OK")
