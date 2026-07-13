import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .data import PRODUCTS, USERS_BY_ID
from .recommender import popularity_recommend, llm_recommend
from .cache import recommendation_cache
from .simulate import run_simulation

app = FastAPI(title="AI Product Recommendation Engine", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # demo project; lock this down to the deployed frontend origin in prod
    allow_methods=["*"],
    allow_headers=["*"],
)

_simulation_cache = {"result": None, "computed_at": 0}
_SIMULATION_TTL = 3600


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/products")
def get_products():
    return {"products": PRODUCTS}


@app.get("/recommendations/{user_id}")
def get_recommendations(user_id: int, strategy: str = "llm", n: int = 4):
    user = USERS_BY_ID.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"No user with id {user_id}")

    if strategy == "popularity":
        recs = popularity_recommend(user, n)
        return {"user_id": user_id, "strategy": strategy, "recommendations": recs}

    if strategy != "llm":
        raise HTTPException(status_code=400, detail="strategy must be 'popularity' or 'llm'")

    cache_key = f"llm:{user_id}:{n}"
    start = time.perf_counter()
    recs, was_hit, cache_latency_ms = recommendation_cache.get_or_set(
        cache_key, lambda: llm_recommend(user, n)
    )
    total_latency_ms = (time.perf_counter() - start) * 1000

    return {
        "user_id": user_id,
        "strategy": strategy,
        "recommendations": recs,
        "cache": {
            "hit": was_hit,
            "latency_ms": round(total_latency_ms, 2),
        },
    }


@app.get("/cache-stats")
def cache_stats():
    return recommendation_cache.stats()


@app.get("/simulation")
def get_simulation(refresh: bool = False):
    """
    Runs (or returns a cached copy of) the popularity-vs-LLM-personalized
    A/B simulation across the synthetic user panel. Cached for an hour
    since the result is deterministic given the fixed seed -- no reason to
    recompute it on every dashboard page load.
    """
    now = time.time()
    if not refresh and _simulation_cache["result"] and (now - _simulation_cache["computed_at"] < _SIMULATION_TTL):
        return _simulation_cache["result"]

    result = run_simulation()
    _simulation_cache["result"] = result
    _simulation_cache["computed_at"] = now
    return result


@app.get("/users")
def get_users():
    """Lightweight list of demo users the frontend can switch between."""
    demo_ids = [101, 102, 103]
    return {"users": [USERS_BY_ID[i] for i in demo_ids if i in USERS_BY_ID]}
