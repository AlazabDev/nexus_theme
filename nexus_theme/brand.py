"""Single source for Alazab brand assets, shared with other apps and print formats.

Jinja:   {{ az_asset("logo") }}   <style>{{ az_font_css() }}</style>
Python:  from nexus_theme.brand import az_asset
"""

BASE = "/assets/nexus_theme"
KIT = "AzKit/master"
FONT = "AzFonts/IBM_Plex_Sans_Arabic/IBMPlexSansArabic"

ASSETS = {
	"logo": f"{KIT}/navy/logo-400w.png",
	"logo_alt": f"{KIT}/white/logo-400w.png",
	"icon": f"{KIT}/navy/icon-192.png",
	"favicon": "AzKit/web/navy/favicon.ico",
	"email_signature": "AzKit/email/navy/signature-600x150.png",
	"font_regular": f"{FONT}-Regular.ttf",
	"font_bold": f"{FONT}-Bold.ttf",
}


def az_asset(name: str) -> str:
	"""Public URL of a brand asset. Unknown names raise KeyError."""
	return f"{BASE}/{ASSETS[name]}"


def az_font_css() -> str:
	"""@font-face rules for print formats, which do not load Desk CSS."""
	return "".join(
		f'@font-face{{font-family:"IBM Plex Sans Arabic";font-weight:{weight};'
		f'src:url("{az_asset(key)}") format("truetype");}}'
		for key, weight in (("font_regular", 400), ("font_bold", 700))
	)
