from __future__ import annotations

from typing import Any


def build_analysis_output(form: dict[str, Any], score_result: dict[str, Any]) -> dict[str, Any]:
    raw_scores: dict[str, int] = score_result["raw_scores"]
    dimension_scores: list[dict[str, Any]] = score_result["dimension_scores"]
    overall_failure_score: int = score_result["overall_failure_score"]
    risk_level: str = score_result["risk_level"]
    reasons: list[str] = score_result["reasons"]

    harsh_reality = generate_harsh_reality(form, raw_scores, reasons, risk_level)
    top_reasons = generate_top_reasons(raw_scores, reasons)
    fix_priorities = generate_fix_priorities(raw_scores)
    action_plan_7d = generate_7_day_plan(raw_scores)
    roadmap_30d = generate_30_day_roadmap(raw_scores)

    return {
        "dimension_scores": dimension_scores,
        "overall_failure_score": overall_failure_score,
        "risk_level": risk_level,
        "harsh_reality": harsh_reality,
        "top_reasons": top_reasons,
        "fix_priorities": fix_priorities,
        "action_plan_7d": action_plan_7d,
        "roadmap_30d": roadmap_30d,
    }


def compare_reports(previous: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    previous_by_name = {item["name"]: item["score"] for item in previous["dimension_scores"]}
    current_by_name = {item["name"]: item["score"] for item in current["dimension_scores"]}

    deltas: list[dict[str, Any]] = []
    for name, current_score in current_by_name.items():
        previous_score = previous_by_name.get(name, current_score)
        delta = current_score - previous_score
        deltas.append(
            {
                "name": name,
                "previous_score": previous_score,
                "current_score": current_score,
                "delta": delta,
                "direction": "up" if delta > 0 else "down" if delta < 0 else "flat",
            }
        )

    overall_delta = previous["overall_failure_score"] - current["overall_failure_score"]
    return {
        "previous_id": previous["id"],
        "previous_created_at": previous["created_at"],
        "overall_previous": previous["overall_failure_score"],
        "overall_current": current["overall_failure_score"],
        "overall_delta": overall_delta,
        "dimensions": deltas,
    }


def generate_harsh_reality(
    form: dict[str, Any], raw_scores: dict[str, int], reasons: list[str], risk_level: str
) -> list[str]:
    truths: list[str] = []

    if raw_scores["Website clarity"] <= 4:
        truths.append("Your website message is fuzzy. Prospects leave because they still do not know what you actually solve.")
    if raw_scores["Trust & credibility"] <= 4:
        truths.append("You are asking strangers to trust you without enough proof. That is not confidence, that is wishful thinking.")
    if raw_scores["Offer clarity"] <= 4:
        truths.append("Your offer reads like a menu, not a result. Buyers pay for outcomes, not task lists.")
    if raw_scores["Pricing psychology"] <= 4:
        truths.append("You are underpricing or pricing vaguely, which makes serious clients assume low quality.")
    if raw_scores["Social proof"] <= 4:
        truths.append("No visible wins means no social proof. Premium clients do not gamble on invisible operators.")
    if raw_scores["Call-to-action strength"] <= 4:
        truths.append("You are making people think instead of making them act. Weak CTA equals zero momentum.")
    if raw_scores["Target audience clarity"] <= 4:
        truths.append("If everyone is your client, no one feels spoken to. Generic targeting keeps you ignored.")
    if raw_scores["Brand professionalism"] <= 4:
        truths.append("Your brand signals 'starter mode'. High-value clients filter that out instantly.")
    if raw_scores["Follow-up system"] <= 4:
        truths.append("Leads are leaking because your follow-up process is inconsistent or missing.")
    if raw_scores["Market positioning"] <= 4:
        truths.append("Your positioning is interchangeable. You look like another option, not the obvious option.")

    if risk_level == "HIGH":
        truths.append("Right now, the market is not rejecting you randomly. It is reacting to avoidable business signals.")
    if "premium" in form.get("services_offered", "").lower() and raw_scores["Pricing psychology"] <= 4:
        truths.append("You say premium, but your price signals budget. That mismatch destroys trust fast.")

    if not truths:
        truths.extend(
            [
                "Your fundamentals are decent, but friction still exists in messaging and consistency.",
                "Clients are not confused about your effort. They are confused about your edge.",
            ]
        )

    for reason in reasons[:2]:
        if len(truths) >= 8:
            break
        truths.append(reason)

    return truths[:8]


def generate_top_reasons(raw_scores: dict[str, int], reasons: list[str]) -> list[str]:
    lowest = sorted(raw_scores.items(), key=lambda item: item[1])[:5]
    mapped = [
        f"{name} is weak ({score}/10). This is directly reducing client trust and response rate."
        for name, score in lowest
    ]

    for reason in reasons:
        if len(mapped) >= 5:
            break
        if reason not in mapped:
            mapped.append(reason)
    return mapped[:5]


def generate_fix_priorities(raw_scores: dict[str, int]) -> list[str]:
    ordered = sorted(raw_scores.items(), key=lambda item: item[1])
    priorities: list[str] = []
    action_map = {
        "Website clarity": "Rewrite homepage into: niche + pain + clear result + one CTA.",
        "Trust & credibility": "Add proof stack: client logos, short case studies, before/after outcomes.",
        "Offer clarity": "Turn services into one flagship offer with scope, timeline, and measurable outcome.",
        "Pricing psychology": "Package pricing into 2-3 tiers and stop signaling bargain positioning.",
        "Social proof": "Collect and publish at least 5 specific testimonials with numbers.",
        "Call-to-action strength": "Use one primary CTA everywhere: book a call / request audit.",
        "Target audience clarity": "Define one buyer segment and tailor every message to that segment only.",
        "Brand professionalism": "Upgrade brand assets: domain, visuals, and consistent tone.",
        "Follow-up system": "Implement follow-up sequence: day 0, day 2, day 5, day 10.",
        "Market positioning": "Craft a sharp positioning line with explicit differentiation.",
    }
    for name, _score in ordered[:5]:
        priorities.append(action_map[name])
    return priorities


def generate_7_day_plan(raw_scores: dict[str, int]) -> list[str]:
    weak = sorted(raw_scores.items(), key=lambda item: item[1])[:3]
    weak_names = {name for name, _score in weak}

    plan = [
        "Day 1: Audit your current messaging and remove vague claims from website/social bios.",
        "Day 2: Define one ideal client profile and write a pain-result statement for that niche.",
        "Day 3: Build one flagship offer page with clear deliverables, timeline, and price anchor.",
        "Day 4: Collect or request 3 testimonials and convert them into proof snippets.",
        "Day 5: Add one CTA path everywhere (site, social bio, proposal footer).",
        "Day 6: Set up follow-up cadence in CRM or spreadsheet (4 touches minimum).",
        "Day 7: Review lead-to-close performance and rewrite weakest section again.",
    ]

    if "Pricing psychology" in weak_names:
        plan[2] = "Day 3: Rebuild pricing into tiered packages and remove low-trust bargain signals."
    if "Social proof" in weak_names:
        plan[3] = "Day 4: Publish real client outcomes with numbers, screenshots, and context."
    if "Target audience clarity" in weak_names:
        plan[1] = "Day 2: Narrow your audience to one profitable niche and rewrite all copy around it."

    return plan


def generate_30_day_roadmap(raw_scores: dict[str, int]) -> list[str]:
    roadmap = [
        "Week 1: Reposition your offer and remove generic messaging across all channels.",
        "Week 2: Launch proof engine (testimonials, case studies, and short outcome posts).",
        "Week 3: Standardize sales process: qualification script, proposal template, follow-up sequence.",
        "Week 4: Track key metrics weekly (leads, meetings, close rate, average deal size) and optimize weak points.",
    ]

    if raw_scores["Market positioning"] <= 4:
        roadmap[0] = "Week 1: Build a differentiated category statement so prospects understand why you are not a commodity."
    if raw_scores["Follow-up system"] <= 4:
        roadmap[2] = "Week 3: Implement CRM automation for reminders and follow-up stages."
    if raw_scores["Brand professionalism"] <= 4:
        roadmap.append("Week 4+: Refresh brand identity and site polish to match the clients you want to attract.")

    return roadmap
