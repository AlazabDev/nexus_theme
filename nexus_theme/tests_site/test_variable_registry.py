import frappe
from frappe.tests.utils import FrappeTestCase

from nexus_theme.variables import api


class TestVariableRegistry(FrappeTestCase):
    def test_catalog_and_live_fields(self):
        previous = frappe.session.user
        try:
            frappe.set_user("Administrator")
            self.assertEqual(len(api.get_catalog()["rows"]), 331)
            rows = api.get_fields("User")
            self.assertTrue(rows)
            self.assertNotIn("Password", {r["fieldtype"] for r in rows})
        finally:
            frappe.set_user(previous)

    def test_guest_denied(self):
        previous = frappe.session.user
        try:
            frappe.set_user("Guest")
            for method, args in [(api.get_catalog, ()), (api.list_doctypes, ()), (api.get_fields, ("User",))]:
                self.assertRaises(frappe.PermissionError, method, *args)
        finally:
            frappe.set_user(previous)
