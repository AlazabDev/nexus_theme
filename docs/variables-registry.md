# ALAZAB Variables Registry

Desk route: /app/alazab-variables (System Manager only).

Daftra source: https://alazab.com/az/df/vars.json — offline snapshot, 331 entries, 9 sections, 288 unique codes. Repeated codes are kept per section.
Frappe source: live installed DocType metadata; historical reference https://alazab.com/az/fb/frappe-variable-catalog.json is not installed or imported. No external call during operation. Hidden fields, Password fields and nonzero permission levels are excluded. Only metadata, never record values, is exported.

Mapping schema v1: mappings.json is an explicitly empty registry until reviewed pairs exist. Each approved mapping should identify Daftra section/code and Frappe doctype/fieldname, with a canonical key and review evidence. No automatic equivalence is asserted. The UI currently browses and exports each source, not mapping edits.

Install/migrate through Bench as normal. No new dependencies, DocTypes, secrets or external service requirements.
