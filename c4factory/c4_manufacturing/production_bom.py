"""Validation for product BOMs retained by Work Orders."""

from types import FunctionType

import frappe
from frappe import _


def validate_work_order_bom(item, bom_no):
	"""Deactivation must not invalidate production using an assigned BOM."""
	bom = frappe.get_doc("BOM", bom_no)
	if bom.docstatus != 1:
		frappe.throw(_("BOM {0} must be submitted.").format(bom_no))
	if item and bom.item != item and bom.item != frappe.db.get_value("Item", item, "variant_of"):
		frappe.throw(_("BOM {0} does not belong to Item {1}.").format(bom_no, item))


def validate_work_order_with_assigned_bom(work_order, parent_validate):
	"""Keep core validation, replacing only its module-level BOM validator.

	Use a private globals dictionary so concurrent requests and other doctypes
	continue to use ERPNext's normal active-BOM checks.
	"""
	method = parent_validate.__func__
	namespace = dict(method.__globals__)
	# ERPNext v15 versions use either name for this check.
	for name in ("validate_bom_no", "validate_production_bom"):
		if name in namespace:
			namespace[name] = validate_work_order_bom
	validate = FunctionType(method.__code__, namespace, method.__name__, method.__defaults__, method.__closure__)
	validate.__kwdefaults__ = method.__kwdefaults__
	return validate(work_order)
