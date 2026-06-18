"""Rule-based extraction of key bond due diligence fields."""

from __future__ import annotations

import re
from collections import OrderedDict
from typing import Mapping


NOT_FOUND = "Not found"

FIELD_NAMES = [
    "issuer_name",
    "bond_name",
    "issue_amount",
    "bond_term",
    "coupon_rate",
    "use_of_proceeds",
    "credit_rating",
    "bond_rating",
    "guarantor_or_guarantee",
    "lead_underwriter",
    "risk_factors",
    "operating_revenue",
    "net_profit",
    "debt_ratio",
]


PATTERNS: Mapping[str, list[str]] = {
    "issuer_name": [
        r"(?:Issuer|Company|Obligor|Registrant)\s*[:\-]\s*([^\n;]{3,120})",
        r"issued by\s+([^\n;]{3,120})",
    ],
    "bond_name": [
        r"(?:Bond Name|Notes|Bonds|Securities)\s*[:\-]\s*([^\n;]{3,160})",
        r"(?:(?:\d+(?:\.\d+)?%)\s+)?([^\n]{5,160}?(?:Notes|Bonds|Debentures)\s+due\s+\d{4})",
    ],
    "issue_amount": [
        r"(?:Issue Amount|Principal Amount|Aggregate Principal Amount|Offering Amount)\s*[:\-]?\s*([^\n;]{3,80})",
        r"\$\s?\d[\d,]*(?:\.\d+)?\s*(?:million|billion)?\s+(?:aggregate principal amount|principal amount)",
    ],
    "bond_term": [
        r"(?:Term|Maturity|Tenor)\s*[:\-]?\s*([^\n;]{2,80})",
        r"due\s+(\d{4}|[A-Z][a-z]+\s+\d{1,2},\s+\d{4})",
    ],
    "coupon_rate": [
        r"(?:Coupon Rate|Interest Rate|Rate of Interest)\s*[:\-]?\s*([^\n;]{2,80})",
        r"(\d+(?:\.\d+)?%\s+(?:per annum|notes|bonds|senior notes))",
    ],
    "credit_rating": [
        r"(?:Issuer Credit Rating|Corporate Credit Rating|Credit Rating)\s*[:\-]?\s*([^\n;]{2,80})",
    ],
    "bond_rating": [
        r"(?:Bond Rating|Issue Rating|Notes Rating|Securities Rating)\s*[:\-]?\s*([^\n;]{2,80})",
    ],
    "guarantor_or_guarantee": [
        r"(?:Guarantor|Guarantee|Guaranteed By)\s*[:\-]?\s*([^\n;]{2,160})",
        r"(?:fully and unconditionally guaranteed by)\s+([^\n;]{3,160})",
    ],
    "lead_underwriter": [
        r"(?:Lead Underwriter|Lead Manager|Joint Lead Manager|Bookrunner|Initial Purchaser)\s*[:\-]?\s*([^\n;]{3,160})",
    ],
    "operating_revenue": [
        r"(?:Operating Revenue|Revenue|Total Revenue)\s*[:\-]?\s*([^\n;]{2,100})",
    ],
    "net_profit": [
        r"(?:Net Profit|Net Income|Profit for the Year)\s*[:\-]?\s*([^\n;]{2,100})",
    ],
    "debt_ratio": [
        r"(?:Debt Ratio|Asset-liability Ratio|Debt-to-Asset Ratio|Gearing Ratio)\s*[:\-]?\s*([^\n;]{2,100})",
    ],
}


SECTION_KEYWORDS: Mapping[str, list[str]] = {
    "use_of_proceeds": ["use of proceeds", "proceeds will be used", "net proceeds"],
    "risk_factors": ["risk factors", "risks relating", "key risks", "investment risks"],
}

SECTION_BOUNDARY_KEYWORDS = [
    "risk factors",
    "credit rating",
    "bond rating",
    "guarantee",
    "financial overview",
    "use of proceeds",
    "management discussion",
    "capitalization",
    "description of the notes",
]


def _normalize_text(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def _clean_value(value: str) -> str:
    value = re.sub(r"\s+", " ", value).strip(" :;")
    return value[:600] if value else NOT_FOUND


def _first_regex_match(text: str, patterns: list[str]) -> str:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        value = match.group(1) if match.lastindex else match.group(0)
        cleaned = _clean_value(value)
        if cleaned:
            return cleaned
    return NOT_FOUND


def _extract_section_snippet(text: str, keywords: list[str], max_chars: int = 900) -> str:
    lower_text = text.lower()
    starts = [lower_text.find(keyword) for keyword in keywords if lower_text.find(keyword) >= 0]
    if not starts:
        return NOT_FOUND

    start = min(starts)
    end = min(start + max_chars, len(text))
    for boundary in SECTION_BOUNDARY_KEYWORDS:
        boundary_position = lower_text.find(boundary, start + 40)
        if boundary_position > start:
            end = min(end, boundary_position)

    snippet = text[start:end]
    next_heading = re.search(r"\n[A-Z][A-Z0-9 ,/&()\-]{4,}\n", snippet[80:])
    if next_heading:
        snippet = snippet[: 80 + next_heading.start()]
    return _clean_value(snippet)


def extract_bond_info(full_text: str) -> OrderedDict[str, str]:
    """Extract key bond information, returning 'Not found' for missing fields."""
    text = _normalize_text(full_text)
    results: OrderedDict[str, str] = OrderedDict()

    for field in FIELD_NAMES:
        if field in SECTION_KEYWORDS:
            value = _extract_section_snippet(text, SECTION_KEYWORDS[field])
        else:
            value = _first_regex_match(text, PATTERNS.get(field, []))
        results[field] = value or NOT_FOUND

    return results


def humanize_field_name(field_name: str) -> str:
    """Convert snake_case field names into display labels."""
    return field_name.replace("_", " ").title()
