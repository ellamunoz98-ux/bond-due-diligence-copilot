"""Professional neutral CC memo draft generation."""

from __future__ import annotations

from collections.abc import Mapping


def _value(info: Mapping[str, str], key: str) -> str:
    return info.get(key) or "Not found"


def generate_cc_memo(info: Mapping[str, str]) -> str:
    """Generate a concise CC memo draft without investment advice."""
    issuer = _value(info, "issuer_name")
    bond_name = _value(info, "bond_name")
    issue_amount = _value(info, "issue_amount")
    bond_term = _value(info, "bond_term")
    coupon_rate = _value(info, "coupon_rate")
    use_of_proceeds = _value(info, "use_of_proceeds")
    credit_rating = _value(info, "credit_rating")
    bond_rating = _value(info, "bond_rating")
    guarantee = _value(info, "guarantor_or_guarantee")
    risk_factors = _value(info, "risk_factors")
    operating_revenue = _value(info, "operating_revenue")
    net_profit = _value(info, "net_profit")
    debt_ratio = _value(info, "debt_ratio")

    return f"""Issuer Overview
{issuer} is the issuer identified from the uploaded prospectus. Based on the extracted financial information, operating revenue is {operating_revenue}, net profit is {net_profit}, and the debt ratio is {debt_ratio}. These figures should be checked against the source document before final use.

Bond Overview
The relevant bond or notes name is {bond_name}. The extracted issue amount is {issue_amount}, the stated term or maturity is {bond_term}, and the coupon or interest rate is {coupon_rate}. The lead underwriter or manager identified in the document is {_value(info, "lead_underwriter")}.

Use of Proceeds
The prospectus language indicates the following use of proceeds: {use_of_proceeds}

Credit Highlights
The extracted issuer credit rating is {credit_rating}. The extracted bond or issue rating is {bond_rating}. Guarantee or credit enhancement information identified from the document is: {guarantee}

Key Risk Factors
The prospectus includes the following risk factor language for review: {risk_factors}

Notes for Further Review
This memo is a first-pass automation draft. The deal team should verify all extracted fields, confirm the latest ratings, review guarantee language, reconcile financial figures to audited statements, and ensure that any final committee memo reflects internal policy and legal review. This draft is not investment advice.
"""
