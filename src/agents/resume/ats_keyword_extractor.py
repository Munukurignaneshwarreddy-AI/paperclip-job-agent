import re
from typing import List, Dict, Any, Set

CORE_KEYWORDS_MAP = {
    "figma": ["figma", "figma ai", "figma make", "auto layout", "component library", "variants"],
    "design_systems": ["design system", "design systems", "style guide", "component libraries", "design tokens", "reusable components"],
    "user_research": ["user research", "usability testing", "user testing", "user interviews", "user personas", "empathy mapping", "a/b testing"],
    "prototyping": ["prototyping", "interactive prototype", "wireframing", "high-fidelity", "low-fidelity", "mockups"],
    "platforms": ["mobile", "ios", "android", "responsive", "web", "tablet", "cross-platform"],
    "methodologies": ["agile", "lean ux", "scrum", "sprint", "developer handoff", "design-to-development"],
    "accessibility": ["accessibility", "wcag", "inclusive design", "screen reader"],
    "fintech_saas": ["fintech", "banking", "payment", "saas", "enterprise", "b2b", "dashboard"],
    "ai_tools": ["ai", "generative ai", "prompt engineering", "chatgpt", "claude", "midjourney", "galileo ai", "ai-assisted"]
}

class ATSKeywordExtractor:
    def __init__(self):
        pass

    def extract_keywords(self, job_description: str) -> Dict[str, Any]:
        text = job_description.lower()
        matched_categories = {}
        top_keywords = []

        for category, terms in CORE_KEYWORDS_MAP.items():
            matched_terms = [t for t in terms if re.search(r'\b' + re.escape(t) + r'\b', text)]
            if matched_terms:
                matched_categories[category] = matched_terms
                top_keywords.extend(matched_terms)

        # Detect primary domain focus
        primary_domain = "UI/UX & Product Design"
        if any(w in text for w in ["fintech", "banking", "payment"]):
            primary_domain = "FinTech & Banking Platforms"
        elif any(w in text for w in ["saas", "enterprise", "b2b"]):
            primary_domain = "Enterprise SaaS & B2B Solutions"
        elif any(w in text for w in ["ai", "machine learning", "generative"]):
            primary_domain = "AI-Powered Product Design"
        elif any(w in text for w in ["mobile", "ios", "android"]):
            primary_domain = "Mobile & Cross-Platform UX"

        return {
            "top_keywords": list(set(top_keywords)),
            "matched_categories": matched_categories,
            "primary_domain": primary_domain,
            "focus_areas": list(matched_categories.keys())
        }
