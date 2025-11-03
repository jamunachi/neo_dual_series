import frappe
from .dual_series import _company_abbr, _fiscal_year_code, _render_series_template

@frappe.whitelist()
def preview_for_doc(policy_name, docname):
    policy = frappe.get_doc("Dual Series Policy", policy_name)
    doc = frappe.get_doc(policy.target_doctype, docname)
    ctx = {
        "company_abbr": _company_abbr(doc.get("company"), policy.company_abbr_field or "abbr"),
        "FY": _fiscal_year_code(doc.get("posting_date") or doc.get("transaction_date"), policy.fiscal_year_code or "FY"),
    }
    return {
        "draft_example": _render_series_template(policy.draft_series, doc, ctx) if policy.draft_series else "",
        "final_example": _render_series_template(policy.final_series, doc, ctx) if policy.final_series else "",
    }
