"""System Manager-only registry. No document values or external requests."""
import frappe

from nexus_theme.variables.catalog import DAFTRA_SOURCE, FRAPPE_REFERENCE, load_daftra, load_mappings


def _guard():
    frappe.only_for("System Manager")


@frappe.whitelist(methods=["GET", "POST"])
def get_catalog():
    _guard()
    return {"source": DAFTRA_SOURCE, "frappe_reference": FRAPPE_REFERENCE,
            "rows": load_daftra(), "mappings": load_mappings()}


@frappe.whitelist(methods=["GET", "POST"])
def list_doctypes():
    _guard()
    # Only installed metadata; no records or credentials are returned.
    return [
        row for row in frappe.get_all("DocType", filters={"istable": 0},
                                      fields=["name", "module"], order_by="name asc")
        if frappe.has_permission(row.name, "read")
    ]


@frappe.whitelist(methods=["GET", "POST"])
def get_fields(doctype: str):
    _guard()
    if not isinstance(doctype, str) or not frappe.db.exists("DocType", doctype):
        frappe.throw("Unknown DocType")
    if not frappe.has_permission(doctype, "read"):
        frappe.throw("DocType access denied", frappe.PermissionError)
    meta = frappe.get_meta(doctype)
    excluded = {"Password", "Section Break", "Column Break", "Tab Break", "HTML",
                "Button", "Heading", "Fold", "Image"}
    rows = []
    for field in meta.fields:
        if not field.fieldname or field.hidden or field.fieldtype in excluded:
            continue
        # Restricted permission levels are intentionally not exported.
        if field.permlevel:
            continue
        rows.append({"source": "Frappe", "section": doctype,
                     "label": field.label or field.fieldname,
                     "code": "{{ doc." + field.fieldname + " }}",
                     "fieldname": field.fieldname, "fieldtype": field.fieldtype})
    return rows
