from unittest import TestCase
from unittest.mock import Mock, patch

import frappe

from c4factory.c4_manufacturing.production_bom import (
	validate_work_order_bom,
	validate_work_order_with_assigned_bom,
)


class TestProductionBOM(TestCase):
	def test_inactive_submitted_bom_is_allowed(self):
		bom = frappe._dict(item="FG", docstatus=1, is_active=0)
		with patch.object(frappe, "get_doc", return_value=bom):
			validate_work_order_bom("FG", "BOM-FG")

	def test_unsubmitted_and_cancelled_boms_are_rejected(self):
		for status in (0, 2):
			with self.subTest(status=status), patch.object(
				frappe, "get_doc", return_value=frappe._dict(item="FG", docstatus=status)
			):
				with self.assertRaises(frappe.ValidationError):
					validate_work_order_bom("FG", "BOM-FG")

	def test_wrong_item_is_rejected_but_template_bom_is_allowed(self):
		with patch.object(frappe, "get_doc", return_value=frappe._dict(item="Template", docstatus=1)):
			with patch.object(frappe.db, "get_value", return_value=None):
				with self.assertRaises(frappe.ValidationError):
					validate_work_order_bom("Other", "BOM-FG")
			with patch.object(frappe.db, "get_value", return_value="Template"):
				validate_work_order_bom("Variant", "BOM-FG")

	def test_core_validation_continues_without_changing_global_validator(self):
		original = Mock(side_effect=AssertionError("Active check must be replaced locally"))
		namespace = {"validate_bom_no": original}
		exec(
			"def validate(self):\n"
			"    validate_bom_no(self.production_item, self.bom_no)\n"
			"    self.other_validation()\n",
			namespace,
		)
		parent = type("Parent", (), {"validate": namespace["validate"]})()
		parent.production_item, parent.bom_no = "FG", "BOM-FG"
		parent.other_validation = Mock()
		with patch.object(frappe, "get_doc", return_value=frappe._dict(item="FG", docstatus=1)):
			validate_work_order_with_assigned_bom(parent, parent.validate)
		parent.other_validation.assert_called_once()
		self.assertIs(namespace["validate_bom_no"], original)
		original.assert_not_called()
