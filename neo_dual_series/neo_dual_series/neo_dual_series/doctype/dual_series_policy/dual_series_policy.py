import frappe
from frappe.model.document import Document
from frappe import _
from ...core.utils import preview_for_doc

class DualSeriesPolicy(Document):
    @frappe.whitelist()
    def preview(self):
        if not self.preview_for_name:
            frappe.throw(_("Enter a Doc Name to preview"))
        return preview_for_doc(self.name, self.preview_for_name)
