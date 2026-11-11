import re
from typing import Dict, Any, List
from playwright.sync_api import Page

class FormDetector:
    """
    Detects inputs, selects, textareas, file upload inputs,
    and classifies field risks (EEO, work auth, salary, custom essay).
    """
    def __init__(self):
        pass

    def scan_page_form(self, page: Page) -> Dict[str, Any]:
        fields_found = []

        # Find text/email/tel inputs
        inputs = page.query_selector_all("input:not([type='hidden']):not([type='submit'])")
        for inp in inputs:
            name = inp.get_attribute("name") or ""
            inp_id = inp.get_attribute("id") or ""
            inp_type = inp.get_attribute("type") or "text"
            placeholder = inp.get_attribute("placeholder") or ""
            label_text = self._find_label_for_input(page, inp, inp_id)

            fields_found.append({
                "tag": "input",
                "type": inp_type,
                "name": name,
                "id": inp_id,
                "label": label_text or placeholder or name
            })

        # Find textareas
        textareas = page.query_selector_all("textarea")
        for ta in textareas:
            name = ta.get_attribute("name") or ""
            ta_id = ta.get_attribute("id") or ""
            label_text = self._find_label_for_input(page, ta, ta_id)
            fields_found.append({
                "tag": "textarea",
                "name": name,
                "id": ta_id,
                "label": label_text or name
            })

        # Find select dropdowns
        selects = page.query_selector_all("select")
        for sel in selects:
            name = sel.get_attribute("name") or ""
            sel_id = sel.get_attribute("id") or ""
            label_text = self._find_label_for_input(page, sel, sel_id)
            fields_found.append({
                "tag": "select",
                "name": name,
                "id": sel_id,
                "label": label_text or name
            })

        has_file_input = bool(page.query_selector("input[type='file']"))

        return {
            "fields_count": len(fields_found),
            "fields": fields_found,
            "has_file_input": has_file_input
        }

    def _find_label_for_input(self, page: Page, element, elem_id: str) -> str:
        if elem_id:
            label = page.query_selector(f"label[for='{elem_id}']")
            if label:
                return label.inner_text().strip()
        # Look for parent label
        try:
            parent = element.evaluate_handle("el => el.closest('label')")
            if parent:
                return parent.inner_text().strip()
        except Exception:
            pass
        return ""
