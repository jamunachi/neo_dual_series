import frappe
from frappe.model.naming import make_autoname
from frappe.utils import nowdate
from frappe import _
try:
    from frappe.utils.safe_exec import safe_eval
except Exception:
    # Fallback: very restricted eval (not recommended; should not be reached on supported Frappe)
    def safe_eval(expr, _globals=None):
        raise Exception("safe_eval not available on this Frappe build")

CACHE = "neo_dual_series:policies"

def _load_policies():
    cache = frappe.cache()
    res = cache.get_value(CACHE)
    if res:
        return res
    rows = frappe.get_all(
        "Dual Series Policy",
        filters={"enabled": 1},
        fields=[
            "name","title","priority","target_doctype",
            "company","cost_center","branch","project","warehouse",
            "match_expression","draft_series","final_series","rename_on_submit",
            "draft_no_field","final_no_field","company_abbr_field","fiscal_year_code"
        ],
        order_by="priority desc, modified desc"
    )
    cache.set_value(CACHE, rows)
    return rows

def _company_abbr(company, abbr_field="abbr"):
    if not company:
        return ""
    try:
        return frappe.db.get_value("Company", company, abbr_field) or ""
    except Exception:
        return ""

def _fiscal_year_code(txn_date=None, default="FY"):
    # Simple FY token mapper; customize here if you need FY25, etc.
    return default

def _render_series_template(tpl, doc, ctx):
    # Replace {var} first, then let make_autoname handle .YYYY., .MM., .#####
    out = tpl.format(**ctx)
    return make_autoname(out, doc=doc)

def _policy_hard_scope_match(p, doc):
    for k in ("company","cost_center","branch","project","warehouse"):
        pv = p.get(k)
        if pv and (doc.get(k) != pv):
            return False
    return True

def _match(doc):
    policies = _load_policies()
    for p in policies:
        if p.target_doctype != doc.doctype:
            continue
        if not _policy_hard_scope_match(p, doc):
            continue
        expr = (p.get("match_expression") or "").strip()
        if expr:
            try:
                ok = safe_eval(expr, {"doc": doc.as_dict(copy=True)})
                if not ok:
                    continue
            except Exception:
                frappe.log_error(f"DualSeries invalid expression in {p.name}", "Neo Dual Series")
                continue
        return p
    return None

def _set_field_if_exists(doc, fieldname, value):
    if not fieldname:
        return
    if fieldname in (f.fieldname for f in doc.meta.fields):
        doc.set(fieldname, value)

def apply_draft_number(doc, method=None):
    policy = _match(doc)
    if not policy:
        return
    ctx = {
        "company_abbr": _company_abbr(doc.get("company"), policy.get("company_abbr_field") or "abbr"),
        "FY": _fiscal_year_code(doc.get("posting_date") or doc.get("transaction_date") or nowdate(),
                                policy.get("fiscal_year_code") or "FY"),
    }
    draft_tpl = policy.get("draft_series")
    if draft_tpl:
        draft_no = _render_series_template(draft_tpl, doc, ctx)
        # set as document name upon insert (safe)
        doc.name = draft_no
        _set_field_if_exists(doc, policy.get("draft_no_field"), draft_no)

def ensure_draft_field(doc, method=None):
    policy = _match(doc)
    if not policy:
        return
    if doc.docstatus == 0 and policy.get("draft_no_field"):
        _set_field_if_exists(doc, policy.get("draft_no_field"), doc.name)

def apply_final_number(doc, method=None):
    policy = _match(doc)
    if not policy:
        return
    ctx = {
        "company_abbr": _company_abbr(doc.get("company"), policy.get("company_abbr_field") or "abbr"),
        "FY": _fiscal_year_code(doc.get("posting_date") or doc.get("transaction_date") or nowdate(),
                                policy.get("fiscal_year_code") or "FY"),
    }
    final_tpl = policy.get("final_series")
    if not final_tpl:
        frappe.throw(_("Dual Series: Final Series not set in matching policy"))
    final_no = _render_series_template(final_tpl, doc, ctx)

    if policy.get("final_no_field"):
        _set_field_if_exists(doc, policy.get("final_no_field"), final_no)
        doc.db_set(policy.get("final_no_field"), final_no, update_modified=False)

    if policy.get("rename_on_submit"):
        if final_no != doc.name:
            frappe.rename_doc(doc.doctype, doc.name, final_no, force=True, merge=False)
