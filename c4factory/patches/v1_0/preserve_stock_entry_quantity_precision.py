import frappe
from frappe.custom.doctype.property_setter.property_setter import make_property_setter
from frappe.utils import cint


def execute():
    """Keep fractional material balances through allocation and ERPNext validation."""
    for fieldname in ("qty", "transfer_qty"):
        if cint(frappe.get_precision("Stock Entry Detail", fieldname)) < 9:
            make_property_setter(
                "Stock Entry Detail", fieldname, "precision", "9", "Int"
            )
    frappe.clear_cache(doctype="Stock Entry Detail")
