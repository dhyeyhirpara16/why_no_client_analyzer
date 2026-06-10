from __future__ import annotations

import re
from typing import Any


DIMENSIONS = [
    "Website clarity",
    "Trust & credibility",
    "Offer clarity",
    "Pricing psychology",
    "Social proof",
    "Call-to-action strength",
    "Target audience clarity",
    "Brand professionalism",
    "Follow-up system",
    "Market positioning",
]

VAGUE_SERVICE_TERMS = {
    "consulting",
    "marketing",
    "services",
    "solutions",
    "support",
    "help",
    "freelance",
    "development",
    "design",
}

STRONG_SERVICE_TERMS = {
    "seo",
    "meta ads",
    "google ads",
    "funnel",
    "conversion",
    "landing page",
    "crm",
    "bookkeeping",
    "retainer",
    "workflow",
    "automation",
    "ecommerce",
    "email sequence",
}

NICHE_AUDIENCE_HINTS = {
    "for",
    "dentists",
    "saas",
    "coaches",
    "lawyers",
    "real estate",
    "local",
    "b2b",
    "b2c",
    "founders",
    "creators",
}

SOCIAL_PROOF_HINTS = {
    "testimonial",
    "testimonials",
    "case study",
    "case studies",
    "review",
    "reviews",
    "before",
    "after",
    "results",
    "portfolio",
}

CTA_HINTS = {
    "book",
    "call",
    "schedule",
    "dm",
    "contact",
    "apply",
    "audit",
}

FOLLOWUP_HINTS = {
    "crm",
    "follow-up",
    "follow up",
    "sequence",
    "pipeline",
    "email",
    "whatsapp",
    "nurture",
}

PREMIUM_PROMISE_HINTS = {
    "guarantee",
    "10x",
    "rocket",
    "explode",
    "viral",
    "instant",
    "dominate",
}

GENERIC_POSITIONING_HINTS = {
    "we help businesses grow",
    "best quality",
    "one stop",
    "all-in-one",
    "everything",
    "for everyone",
}


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def _contains_any(text: str, terms: set[str]) -> bool:
    return any(term in text for term in terms)


def _price_floor(pricing_text: str) -> int:
    matches = re.findall(r"\d+", pricing_text.replace(",", ""))
    if not matches:
        return 0
    return min(int(v) for v in matches)


def _calc_conversion_rate(leads: int, closed: int) -> float:
    if leads <= 0:
        return 0.0
    return max(0.0, min(1.0, closed / leads))


def clamp_score(value: int) -> int:
    return max(0, min(10, value))


def calculate_all_scores(form: dict[str, Any]) -> dict[str, Any]:
    services = _clean(form.get("services_offered", ""))
    pricing = _clean(form.get("pricing_range", ""))
    audience = _clean(form.get("target_audience", ""))
    frustration = _clean(form.get("biggest_frustration", ""))
    website = _clean(form.get("website_url", ""))
    social = _clean(form.get("social_link", ""))
    business_type = _clean(form.get("business_type", ""))

    leads = int(form.get("monthly_leads", 0))
    closed = int(form.get("monthly_closed_clients", 0))
    conversion = _calc_conversion_rate(leads, closed)
    price_floor = _price_floor(pricing)

    reasons: list[str] = []

    scores: dict[str, int] = {
        "Website clarity": score_website_clarity(website, services, audience, reasons),
        "Trust & credibility": score_trust_credibility(social, services, conversion, leads, reasons),
        "Offer clarity": score_offer_clarity(services, pricing, reasons),
        "Pricing psychology": score_pricing_psychology(pricing, services, price_floor, reasons),
        "Social proof": score_social_proof(social, services, reasons),
        "Call-to-action strength": score_cta_strength(services, frustration, reasons),
        "Target audience clarity": score_target_clarity(audience, reasons),
        "Brand professionalism": score_brand_professionalism(website, social, business_type, reasons),
        "Follow-up system": score_followup_system(frustration, leads, conversion, reasons),
        "Market positioning": score_market_positioning(services, audience, reasons),
    }

    # Deduplicate while preserving order.
    unique_reasons = list(dict.fromkeys(reasons))
    health_score = round((sum(scores.values()) / (len(scores) * 10)) * 100)
    overall_failure_score = 100 - health_score

    if overall_failure_score >= 67:
        risk_level = "HIGH"
    elif overall_failure_score >= 34:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    dimension_breakdown = [
        {"name": name, "score": score, "percent": score * 10}
        for name, score in scores.items()
    ]

    return {
        "dimension_scores": dimension_breakdown,
        "overall_failure_score": overall_failure_score,
        "risk_level": risk_level,
        "raw_scores": scores,
        "reasons": unique_reasons,
    }


def score_website_clarity(website: str, services: str, audience: str, reasons: list[str]) -> int:
    score = 6
    if not website:
        score -= 4
        reasons.append("No website means prospects cannot vet you before buying.")
    if len(services.split()) < 8:
        score -= 2
        reasons.append("Service description is too short to build confidence.")
    if len(audience.split()) < 3:
        score -= 1
    if _contains_any(services, VAGUE_SERVICE_TERMS):
        score -= 1
        reasons.append("Website messaging sounds generic and unclear.")
    return clamp_score(score)


def score_trust_credibility(
    social: str, services: str, conversion: float, leads: int, reasons: list[str]
) -> int:
    score = 6
    if not social:
        score -= 3
        reasons.append("Missing social presence weakens trust.")
    if not _contains_any(services, SOCIAL_PROOF_HINTS):
        score -= 2
        reasons.append("No obvious proof of outcomes or client wins.")
    if leads >= 20 and conversion < 0.08:
        score -= 2
        reasons.append("Lead-to-client conversion is weak, signaling trust friction.")
    return clamp_score(score)


def score_offer_clarity(services: str, pricing: str, reasons: list[str]) -> int:
    score = 7
    if _contains_any(services, VAGUE_SERVICE_TERMS) and len(services.split()) < 20:
        score -= 4
        reasons.append("Offer sounds broad instead of outcome-focused.")
    if not pricing:
        score -= 2
        reasons.append("No pricing context makes your offer feel uncertain.")
    if not _contains_any(services, STRONG_SERVICE_TERMS):
        score -= 1
    return clamp_score(score)


def score_pricing_psychology(
    pricing: str, services: str, price_floor: int, reasons: list[str]
) -> int:
    score = 6
    if not pricing:
        score -= 3
    if price_floor and price_floor < 300:
        score -= 3
        reasons.append("Low pricing makes you look risky, not affordable.")
    if _contains_any(services, PREMIUM_PROMISE_HINTS) and price_floor and price_floor < 500:
        score -= 2
        reasons.append("Big promises with bargain pricing kills credibility.")
    if "custom" in pricing or "quote" in pricing:
        score += 1
    return clamp_score(score)


def score_social_proof(social: str, services: str, reasons: list[str]) -> int:
    score = 5
    if not social:
        score -= 3
        reasons.append("No social link means no visible proof of real work.")
    if not _contains_any(services, SOCIAL_PROOF_HINTS):
        score -= 3
        reasons.append("You are asking for trust without evidence.")
    return clamp_score(score)


def score_cta_strength(services: str, frustration: str, reasons: list[str]) -> int:
    score = 6
    if not _contains_any(services, CTA_HINTS):
        score -= 2
        reasons.append("Your messaging lacks a clear action step.")
    if "no response" in frustration or "ghost" in frustration:
        score -= 1
    return clamp_score(score)


def score_target_clarity(audience: str, reasons: list[str]) -> int:
    score = 6
    if len(audience.split()) < 4:
        score -= 3
        reasons.append("Target audience is too broad to attract quality clients.")
    if not _contains_any(audience, NICHE_AUDIENCE_HINTS):
        score -= 2
        reasons.append("Positioning is generic because audience definition is generic.")
    return clamp_score(score)


def score_brand_professionalism(
    website: str, social: str, business_type: str, reasons: list[str]
) -> int:
    score = 7
    if not website and business_type in {"agency", "startup"}:
        score -= 4
    if website and ("wixsite" in website or "blogspot" in website):
        score -= 2
        reasons.append("Free-host style domain looks temporary and low-trust.")
    if social and "instagram.com" in social and not website:
        score -= 1
        reasons.append("Relying only on social makes your brand feel lightweight.")
    return clamp_score(score)


def score_followup_system(
    frustration: str, leads: int, conversion: float, reasons: list[str]
) -> int:
    score = 5
    if leads > 0 and conversion < 0.15:
        score -= 2
        reasons.append("You get interest, but follow-up likely leaks deals.")
    if not _contains_any(frustration, FOLLOWUP_HINTS):
        score -= 1
    if "forget" in frustration or "late" in frustration:
        score -= 2
        reasons.append("Your own wording suggests weak follow-up discipline.")
    return clamp_score(score)


def score_market_positioning(services: str, audience: str, reasons: list[str]) -> int:
    score = 6
    combined = f"{services} {audience}"
    if _contains_any(combined, GENERIC_POSITIONING_HINTS):
        score -= 3
        reasons.append("Market positioning sounds interchangeable.")
    if "everyone" in audience or "all businesses" in audience:
        score -= 2
        reasons.append("Trying to serve everyone makes you easy to ignore.")
    if _contains_any(services, STRONG_SERVICE_TERMS):
        score += 1
    return clamp_score(score)
