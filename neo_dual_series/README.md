# 🧩 Neo Dual Series
### Separate Document Numbers for Draft and Submitted Documents
**Version:** 0.2.0  
**Author:** Neotec Integrated Solutions

## 📖 Overview
**Neo Dual Series** is a Frappe/ERPNext extension that allows you to maintain **separate numbering sequences** for draft and submitted documents, scoped by **company**, **dimensions**, and **custom conditions**.

You can define flexible policies per DocType to:
- Assign **Draft** and **Final** numbering series
- Automatically **rename** the document on submit or just update a custom field
- Scope numbering rules by **Company, Cost Center, Branch, Project, Warehouse**
- Use conditional logic (`customer_group`, `purpose`, etc.)
- Inject contextual variables like `{company_abbr}`, `{FY}` into your naming
- Preview and test series patterns directly from the configuration screen

## ⚙️ Features
- Separate naming for **drafts** and **submitted** documents
- Per-DocType and per-company configuration
- Multi-dimensional filtering (Cost Center, Branch, Project, Warehouse)
- Dynamic naming variables `{company_abbr}` and `{FY}`
- Priority-based policy resolution
- Safe document renaming (maintains all links)
- Support for **custom fields** (e.g. `draft_no`, `final_no`)
- Admin “Preview” button for testing numbering

## 🏗️ Installation
```bash
cd frappe-bench
bench get-app https://github.com/jamunachi/neo_dual_series.git   # Or use this ZIP
bench --site your.site.name install-app neo_dual_series
bench build && bench clear-cache && bench restart
```

## 🧭 Configuration Steps

### 1) Create Custom Fields (optional)
Create two Data fields in target DocTypes (if you want to display both numbers):
- `draft_no`
- `final_no`

### 2) Create Dual Series Policy
**Neo Dual Series → Dual Series Policy → New**

| Field | Description | Example |
|-------|--------------|---------|
| Target DocType | DocType to control | Sales Invoice |
| Company | Optional scope | IRSAA KSA |
| Branch / Cost Center / Project / Warehouse | Optional dimensions | Riyadh |
| Draft Series Template | Draft rule | `DRF-.{company_abbr}.-.YYYY.-.####` |
| Final Series Template | Final rule | `SINV-.{company_abbr}.-.FY.-.#####` |
| Rename on Submit | Rename to final | ✓ |
| Draft No → Fieldname | Custom field | `draft_no` |
| Final No → Fieldname | Custom field | `final_no` |
| Priority | Higher wins | 10 |
| Match Expression | Python-safe condition | `doc.get('customer_group') == 'VIP'` |

### 3) Preview
Use **Preview With (Doc Name)** then click **Preview Next Numbers**.

## 🧠 Implementation Logic
Hooks:
```python
doc_events = {
    "*": {
        "before_insert": "neo_dual_series.core.dual_series.apply_draft_number",
        "validate": "neo_dual_series.core.dual_series.ensure_draft_field",
        "on_submit": "neo_dual_series.core.dual_series.apply_final_number",
    }
}
```

Flow:
1. Draft → apply draft series as `name` and/or `draft_no`
2. Submit → generate final number; rename or write to `final_no`
3. Amend → standard ERPNext suffixing (`-1`, `-2`)
4. Scoped by company/dimensions + optional condition

## 🧩 Naming Variables and Tokens
| Token | Example | Notes |
|-------|---------|-------|
| `{company_abbr}` | IRSAA | From Company.abbr (override with *Company Abbreviation Source*) |
| `{FY}` | FY25 | Fiscal year code token |
| `.YYYY.` | 2025 | ERPNext standard |
| `.MM.` | 11 | ERPNext standard |
| `.#####` | 00001 | Counter |

## 📜 Print Format Snippet
```jinja
{% if doc.docstatus == 0 %}
  {{ doc.get("draft_no") or doc.name }}
{% else %}
  {{ doc.get("final_no") or doc.name }}
{% endif %}
```

## 🧰 Maintenance
- Refresh rules after changes: `bench clear-cache`
- Export fixtures: `bench export-fixtures --app neo_dual_series`
- Remove app: `bench --site your.site.name remove-app neo_dual_series`

## 🛡️ Safety
- Uses `frappe.rename_doc()` (link-safe)
- Works with standard ERPNext submittable doctypes

## 📁 Structure
```
neo_dual_series/
  neo_dual_series/
    __init__.py
    hooks.py
    config/desktop.py
    core/
      dual_series.py
      utils.py
    neo_dual_series/doctype/dual_series_policy/
      dual_series_policy.json
      dual_series_policy.py
  setup.py
  MANIFEST.in
  LICENSE
  README.md
```

## 📬 Support
Publisher: Neotec Integrated Solutions  
Email: support@neotec.sa  
License: MIT
