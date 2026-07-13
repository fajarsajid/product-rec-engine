"""
Two recommendation strategies, used both by the live /recommendations
endpoint and by the offline simulation in simulate.py:

  - popularity_recommend: non-personalized, "what's popular platform-wide"
  - llm_recommend: personalized, uses an LLM to pick + explain picks based
    on the user's own browsing/purchase history

Keeping both behind the same interface (user -> list[dict]) is what makes
the A/B comparison in simulate.py a fair one: same candidate pool, same
output shape, different selection logic.
"""
import os
import json
from collections import Counter

from .data import PRODUCTS, PRODUCTS_BY_ID, USERS_BY_ID

try:
    import anthropic
    _client = anthropic.Anthropic() if os.environ.get("ANTHROPIC_API_KEY") else None
except ImportError:
    anthropic = None
    _client = None

MODEL = "claude-sonnet-4-6"


def _global_popularity_ranking():
    """Rank products by how often they appear across all users' purchases+views."""
    counts = Counter()
    for user in USERS_BY_ID.values():
        for pid in user.get("purchased_ids", []):
            counts[pid] += 3  # purchases weigh more than views
        for pid in user.get("viewed_ids", []):
            counts[pid] += 1
    ranked = sorted(PRODUCTS, key=lambda p: counts.get(p["id"], 0), reverse=True)
    return ranked


_POPULARITY_RANKING = _global_popularity_ranking()


def popularity_recommend(user: dict, n: int = 4) -> list[dict]:
    """Baseline strategy: same top-N products for everyone, minus what they already have."""
    exclude = set(user.get("viewed_ids", [])) | set(user.get("purchased_ids", []))
    picks = [p for p in _POPULARITY_RANKING if p["id"] not in exclude][:n]
    return [{**p, "reason": "Popular with other shoppers right now"} for p in picks]


def _candidate_pool(user: dict, n: int) -> list[dict]:
    """Products in the user's affinity categories that they haven't already interacted with."""
    exclude = set(user.get("viewed_ids", [])) | set(user.get("purchased_ids", []))
    cats = {user.get("primary_category"), user.get("secondary_category")}
    pool = [p for p in PRODUCTS if p["id"] not in exclude and p["category"] in cats]
    if len(pool) < n:
        pool += [p for p in PRODUCTS if p["id"] not in exclude and p not in pool]
    return pool


def _fallback_personalized(user: dict, n: int) -> list[dict]:
    """Used when no ANTHROPIC_API_KEY is configured, so the endpoint still works end-to-end."""
    pool = _candidate_pool(user, n)[:n]
    out = []
    for p in pool:
        viewed_names = [PRODUCTS_BY_ID[i]["name"] for i in user.get("viewed_ids", [])[:2] if i in PRODUCTS_BY_ID]
        basis = f"viewed {', '.join(viewed_names)}" if viewed_names else f"your interest in {user.get('primary_category')}"
        out.append({**p, "reason": f"Recommended because of {basis} (offline fallback, no LLM key set)"})
    return out


def personalized_candidate_recommend(user: dict, n: int = 4) -> list[dict]:
    """
    Deterministic stand-in for the LLM strategy's *selection* behavior,
    used by simulate.py so the 250-user A/B simulation doesn't have to
    fire hundreds of real API calls. The LLM picks from this same
    category-filtered candidate pool in llm_recommend() below -- its value
    add there is the explanation text, not which items are eligible.
    """
    pool = _candidate_pool(user, n)[:n]
    return [{**p, "reason": "Personalized pick"} for p in pool]


def llm_recommend(user: dict, n: int = 4) -> list[dict]:
    """
    Personalized strategy: ask Claude to pick n items from a pre-filtered
    candidate pool and write a short, specific reason for each, grounded in
    the user's actual browsing/purchase history. The LLM never sees the
    full catalog -- only a shortlist -- so it can't hallucinate products
    that don't exist and stays cheap/fast.
    """
    if _client is None:
        return _fallback_personalized(user, n)

    candidates = _candidate_pool(user, n=8)[:8]
    if not candidates:
        return []

    viewed = [PRODUCTS_BY_ID[i]["name"] for i in user.get("viewed_ids", []) if i in PRODUCTS_BY_ID]
    purchased = [PRODUCTS_BY_ID[i]["name"] for i in user.get("purchased_ids", []) if i in PRODUCTS_BY_ID]

    candidate_desc = "\n".join(
        f"- id={p['id']}, name=\"{p['name']}\", category={p['category']}, tags={p['tags']}"
        for p in candidates
    )

    prompt = f"""You are a product recommendation engine for an ecommerce store.

Shopper history:
- Viewed: {', '.join(viewed) if viewed else 'nothing yet'}
- Purchased: {', '.join(purchased) if purchased else 'nothing yet'}

Candidate products (choose only from this list):
{candidate_desc}

Pick the {n} best products for this shopper and explain each pick in one
short sentence (under 15 words) that references their specific viewed or
purchased items by name. Respond with ONLY valid JSON, no markdown fences,
in this exact shape:
{{"picks": [{{"id": <int>, "reason": "<short reason>"}}, ...]}}"""

    try:
        response = _client.messages.create(
            model=MODEL,
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in response.content if block.type == "text")
        text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        parsed = json.loads(text)
        picks = parsed.get("picks", [])[:n]
        out = []
        for pick in picks:
            product = PRODUCTS_BY_ID.get(pick.get("id"))
            if product:
                out.append({**product, "reason": pick.get("reason", "Personalized pick for you")})
        if out:
            return out
    except Exception:
        pass  # fall through to non-LLM fallback below

    return _fallback_personalized(user, n)
