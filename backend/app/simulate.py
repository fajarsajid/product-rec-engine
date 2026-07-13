"""
Offline simulation: run both recommendation strategies across the full
synthetic user panel and estimate a conversion-rate lift.

Honesty note (also called out in the README): this does NOT call the LLM
250+ times. The LLM's job in the live system is to pick from a
category-filtered shortlist and *write the explanation* -- it doesn't change
which candidate products are structurally eligible for a given user, and
that eligibility (does the recommended product match the shopper's
affinity categories?) is what the conversion model below is keyed on. So
the simulation reuses the same deterministic candidate-selection logic as
recommender.py (`_candidate_pool` vs `_global_popularity_ranking`) without
paying for an LLM call per synthetic user. This keeps the simulation fast,
free, and reproducible, while still honestly reflecting the mechanism by
which personalization should move conversion.
"""
import random
from statistics import mean

from .data import SYNTHETIC_USERS, PRODUCTS_BY_ID
from .recommender import popularity_recommend, personalized_candidate_recommend

BASE_RATE = 0.03          # baseline conversion probability for an irrelevant recommendation
PRIMARY_MATCH_BONUS = 0.09
SECONDARY_MATCH_BONUS = 0.05
NOISE = 0.01


def _conversion_prob(user: dict, product: dict, rng: random.Random) -> float:
    if product["category"] == user.get("primary_category"):
        p = BASE_RATE + PRIMARY_MATCH_BONUS
    elif product["category"] == user.get("secondary_category"):
        p = BASE_RATE + SECONDARY_MATCH_BONUS
    else:
        p = BASE_RATE
    p += rng.uniform(-NOISE, NOISE)
    return max(0.0, min(1.0, p))


def _simulate_user(user: dict, strategy_fn, rng: random.Random, n_recs: int = 4) -> float:
    """Return P(at least one of the n_recs shown converts), independence-assumed."""
    recs = strategy_fn(user, n_recs)
    if not recs:
        return 0.0
    no_convert = 1.0
    for r in recs:
        p = _conversion_prob(user, r, rng)
        no_convert *= (1 - p)
    return 1 - no_convert


def run_simulation(n_recs: int = 4, seed: int = 7) -> dict:
    rng = random.Random(seed)
    pop_rates, llm_rates = [], []
    per_category = {}

    for user in SYNTHETIC_USERS:
        pop_p = _simulate_user(user, popularity_recommend, rng, n_recs)
        llm_p = _simulate_user(user, personalized_candidate_recommend, rng, n_recs)
        pop_rates.append(pop_p)
        llm_rates.append(llm_p)

        cat = user["primary_category"]
        per_category.setdefault(cat, {"popularity": [], "llm_personalized": []})
        per_category[cat]["popularity"].append(pop_p)
        per_category[cat]["llm_personalized"].append(llm_p)

    pop_conv = mean(pop_rates)
    llm_conv = mean(llm_rates)
    lift_pct = ((llm_conv - pop_conv) / pop_conv) * 100 if pop_conv else 0.0

    category_breakdown = [
        {
            "category": cat,
            "popularity": round(mean(v["popularity"]), 4),
            "llm_personalized": round(mean(v["llm_personalized"]), 4),
        }
        for cat, v in sorted(per_category.items())
    ]

    return {
        "n_users": len(SYNTHETIC_USERS),
        "n_recs_per_user": n_recs,
        "popularity_conversion_rate": round(pop_conv, 4),
        "llm_personalized_conversion_rate": round(llm_conv, 4),
        "simulated_lift_pct": round(lift_pct, 2),
        "category_breakdown": category_breakdown,
        "methodology": (
            "Conversion probability per recommended item = base rate "
            f"({BASE_RATE}) + bonus if the item matches the shopper's primary "
            f"({PRIMARY_MATCH_BONUS}) or secondary ({SECONDARY_MATCH_BONUS}) "
            "affinity category, plus small noise. Per-user conversion = P(at "
            "least one of the shown items converts), independence assumed."
        ),
    }
