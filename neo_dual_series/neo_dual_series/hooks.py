app_name = "neo_dual_series"
app_title = "Neo Dual Series"
app_publisher = "Neotec Integrated Solutions"
app_description = "Separate draft and submitted numbering per DocType, scoped by company and dimensions."
app_email = "support@neotec.sa"
app_version = "0.2.0"
app_license = "MIT"

doc_events = {
    "*": {
        "before_insert": "neo_dual_series.core.dual_series.apply_draft_number",
        "validate": "neo_dual_series.core.dual_series.ensure_draft_field",
        "on_submit": "neo_dual_series.core.dual_series.apply_final_number",
    }
}
