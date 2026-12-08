"""Provisioning for the "Theme User" role and Desk integration.

Theme Definition and the per-user preference DocTypes are personalized by
every Desk user, so they each grant create/read/write to a role — but that
role must NOT be "All", which also covers Website (portal) users who have no
business touching Desk personalization.

The app therefore ships a dedicated "Theme User" role and grants it to every
System (Desk) user: on install (`provision_theme_user_role`),
and whenever a User is created as, or promoted to, a System User (`assign_theme_role`,
wired to both `after_insert` and `on_update`). Website users are never granted
it.
"""

import frappe

THEME_USER_ROLE = "Theme User"


def ensure_theme_user_role() -> None:
	"""Create the "Theme User" role if it does not already exist."""
	if frappe.db.exists("Role", THEME_USER_ROLE):
		role = frappe.get_doc("Role", THEME_USER_ROLE)
		if role.desk_access:
			role.desk_access = 0
			role.save(ignore_permissions=True)
		return
	frappe.get_doc(
		{
			"doctype": "Role",
			"role_name": THEME_USER_ROLE,
			"desk_access": 0,
		}
	).insert(ignore_permissions=True)


def _grant_theme_user(user_doc) -> None:
	"""Add the role to a loaded User without a nested save.

	`User.add_roles` appends and calls save(), which re-enters validate and
	on_update — the very hook this is called from. Inserting the child row
	directly sidesteps that; the user's role cache is then dropped so the
	grant is visible on their next request.
	"""
	if any(row.role == THEME_USER_ROLE for row in user_doc.get("roles", [])):
		return
	row = user_doc.append("roles", {"role": THEME_USER_ROLE})
	row.db_insert()
	frappe.clear_cache(user=user_doc.name)


def provision_theme_user_role() -> None:
	"""Ensure the role exists and every System user holds it.

	Idempotent initial provisioning: two queries to
	find who is missing it, then one insert per missing user. Only invoked on install; migration must preserve administrative revocations.
	"""
	ensure_theme_user_role()
	system_users = set(frappe.get_all("User", filters={"user_type": "System User"}, pluck="name"))
	holders = set(
		frappe.get_all(
			"Has Role",
			filters={"parenttype": "User", "role": THEME_USER_ROLE},
			pluck="parent",
		)
	)
	for name in sorted(system_users - holders):
		_grant_theme_user(frappe.get_doc("User", name))


def navbar_items() -> list[dict]:
	"""The sidebar settings-dropdown entries hooks.py declares.

	`standard_navbar_items` is the hook Frappe's own migrate reads, so the
	rows survive sync_standard_items(); reading the same list here keeps
	install and uninstall working from one definition.
	"""
	return [dict(item) for item in frappe.get_hooks("standard_navbar_items", app_name="nexus_theme")]


def ensure_navbar_items() -> None:
	"""Add our entries to the sidebar settings dropdown. Idempotent.

	Only needed on install: `bench install-app` runs no navbar sync of its
	own. Every migrate after that keeps the rows in place through Frappe's
	sync_standard_items(), which reads the same hook.
	"""
	if not frappe.db.exists("DocType", "Navbar Settings"):
		return
	try:
		settings = frappe.get_single("Navbar Settings")
		existing = {row.item_label for row in (settings.settings_dropdown or [])}
		added = False
		for item in navbar_items():
			if item["item_label"] in existing:
				continue
			settings.append("settings_dropdown", item)
			added = True
		if added:
			settings.flags.ignore_permissions = True
			settings.save()
	except Exception:
		# A missing entry costs the user a menu link; a raised exception here
		# would abort the whole install or migrate.
		frappe.log_error(title="nexus_theme: could not add navbar items")


def ensure_desktop_icon() -> None:
	"""Put the app's tile on the Desk home grid. Idempotent.

	Frappe builds these icons from `add_to_apps_screen`, but only inside
	`frappe.utils.install`, which runs when a *site* is created. An app
	installed later onto an existing site therefore never gets a tile —
	so we create ours here instead of waiting for the next new site.

	`label` is the Desktop Icon autoname, so an icon of any type already
	holding "Nexus Theme" (a workspace tile, say) means there is nothing
	to add.
	"""
	if not frappe.db.exists("DocType", "Desktop Icon"):
		return
	try:
		screen = frappe.get_hooks("add_to_apps_screen", app_name="nexus_theme")
		if not screen:
			return
		entry = screen[0]
		label = entry.get("title") or "ALAZAB Identity"
		filters = {"app": "nexus_theme", "icon_type": "App", "link_type": "External"}
		if frappe.db.exists("Desktop Icon", label):
			icon = frappe.get_doc("Desktop Icon", label)
			if icon.app != "nexus_theme" or icon.icon_type != "App" or icon.link_type != "External":
				frappe.throw(f"Desktop Icon label collision: {label}")
			if icon.link != entry.get("route") or icon.logo_url != entry.get("logo"):
				icon.link = entry.get("route")
				icon.logo_url = entry.get("logo")
				icon.save(ignore_permissions=True)
		else:
			icon = frappe.new_doc("Desktop Icon")
			icon.label = label
			icon.link_type = "External"
			icon.icon_type = "App"
			icon.app = "nexus_theme"
			icon.link = entry.get("route")
			icon.logo_url = entry.get("logo")
			icon.insert(ignore_permissions=True)

		# Remove only the known legacy tile, after the replacement exists.
		for old in frappe.get_all(
			"Desktop Icon", filters={**filters, "label": "Nexus Theme"}, pluck="name"
		):
			if old != icon.name:
				frappe.delete_doc("Desktop Icon", old, ignore_permissions=True)

		from frappe.desk.doctype.desktop_icon.desktop_icon import clear_desktop_icons_cache

		clear_desktop_icons_cache()
	except Exception:
		# A missing tile costs the user an icon; raising here would abort
		# the whole install or migrate.
		frappe.log_error(title="nexus_theme: could not add desktop icon")
		raise


def after_install() -> None:
	"""Run once on `bench install-app`."""
	provision_theme_user_role()
	ensure_navbar_items()
	ensure_desktop_icon()


def after_migrate() -> None:
	"""Run after migrate so every provisioned thing stays in place after upgrades.

	The navbar items are not re-added here: migrate has already synced them
	from the `standard_navbar_items` hook by the time this runs.
	"""
	ensure_theme_user_role()
	ensure_desktop_icon()


def assign_theme_role(doc, method=None) -> None:
	"""doc_event on User (after_insert and on_update): grant the role to Desk users.

	after_insert alone was not enough. Frappe's User.validate() derives
	user_type from the roles present, so a user created without a Desk role
	is a Website User at insert time and gets nothing — and when a Desk role
	is added later, the promotion to System User happens on a save this hook
	never saw. Watching on_update as well catches it. Both checks are
	in-memory, so the common case costs no query.
	"""
	if doc.user_type != "System User":
		# A demoted user must not retain app-specific permissions.
		if any(row.role == THEME_USER_ROLE for row in doc.get("roles", [])):
			frappe.db.delete("Has Role", {"parent": doc.name, "parenttype": "User", "role": THEME_USER_ROLE})
			doc.set("roles", [row for row in doc.roles if row.role != THEME_USER_ROLE])
			frappe.clear_cache(user=doc.name)
		return
	before = doc.get_doc_before_save()
	if before and before.user_type == "System User":
		return
	if any(row.role == THEME_USER_ROLE for row in doc.get("roles", [])):
		return
	ensure_theme_user_role()
	_grant_theme_user(doc)
