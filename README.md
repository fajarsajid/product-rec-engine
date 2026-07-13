# Coast & Field — AI-Powered Product Recommendation Engine

A small ecommerce storefront where the "recommended for you" section is
generated in real time by an LLM reading each shopper's own browsing and
purchase history, plus a simulated A/B test quantifying the revenue impact
of personalization vs. a plain popularity baseline.

Live pieces:
- **Storefront** (React): product catalog, cart, and a "recommended for you"
  strip with the model's stated reason for each pick.
- **API** (FastAPI): serves the catalog and a `/recommendations/{user_id}`
  endpoint backed by Claude.
- **Insights dashboard**: a chart comparing simulated conversion rates for
  popularity-based vs. LLM-personalized recommendations across 250 synthetic
  shoppers, plus a live view into the recommendation cache (hit rate,
  recent hits/misses, latency).

## Architecture

```
frontend/  React + Vite storefront and insights dashboard
backend/
  app/data.py         mock product catalog + synthetic user panel
  app/recommender.py  popularity baseline + LLM-personalized strategy
  app/cache.py        TTL cache with hit/miss logging, wraps the LLM call
  app/simulate.py      A/B simulation across the synthetic user panel
  app/main.py         FastAPI routes
```

### How personalization works

`GET /recommendations/{user_id}?strategy=llm` looks up the shopper's viewed
and purchased product IDs, narrows the catalog down to a small candidate
shortlist in their affinity categories (so the model can't recommend
something structurally irrelevant or hallucinate a product that doesn't
exist), and asks Claude to pick `n` items from that shortlist and explain
each pick in one sentence, grounded in the shopper's actual history. The
response is cached per `(user_id, n)` for 5 minutes.

If `strategy=popularity` is passed instead, the same endpoint returns a
non-personalized, platform-wide "most purchased/viewed" ranking — this is
the control arm used for comparison.

### Why the A/B simulation doesn't call the LLM 250 times

The simulation (`/simulation`) estimates conversion lift across the full
250-user synthetic panel. Running the actual LLM call for every user on
every request would be slow and would cost real API credits for a number
that's mostly noise-driven anyway. Instead, `simulate.py` reuses the same
deterministic *candidate-selection* logic the LLM strategy uses (category
affinity filtering) without paying for the network call — because that
selection logic, not the wording of the explanation, is what should move
conversion. The conversion model itself is a documented, disclosed formula
(base rate + bonus for a category-affinity match + noise), not a claim
about real-world lift. This tradeoff — and the resulting ~40% simulated
relative lift — is spelled out in the `methodology` field the endpoint
returns and displayed directly in the dashboard, rather than presented as
a real measured result.

### The cache (the "scale-aware" piece)

`app/cache.py` is a small in-process TTL cache sitting in front of the LLM
call in the `llm` strategy path (the `popularity` path is cheap enough not
to need it). Every request logs hit/miss and latency; `/cache-stats`
exposes hit rate and a rolling log of recent accesses, which is what the
Insights dashboard's "Recommendation cache" panel shows live. The intent is
to make a real scaling concern — "don't hit a paid LLM API on every
pageview for the same user" — visible rather than just theoretically
addressed. Swapping this in-process dict for Redis/Memcached later is a
one-file change since every access goes through `TTLCache.get_or_set`.

## Running locally

### Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # optional — see fallback note below
uvicorn app.main:app --reload --port 8000
```

Without `ANTHROPIC_API_KEY` set, `/recommendations` still works end-to-end:
it falls back to a deterministic, template-based explanation so the whole
app is demoable with zero API cost. Set the key to see real Claude-written
explanations.

### Frontend

```bash
cd frontend
npm install
echo "VITE_API_BASE_URL=http://localhost:8000" > .env
npm run dev
```

Visit the printed localhost URL. Switch shoppers in the hero to see the
live recommendation change; open the **Insights** tab for the simulation
chart and cache stats.

## Deploying

**Backend → Render or Railway** (either works; Render used below):
1. Push this repo to GitHub.
2. New Web Service → point at `backend/`.
3. Build command: `pip install -r requirements.txt`
   Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add an environment variable `ANTHROPIC_API_KEY` with your key.
5. Note the deployed URL, e.g. `https://coast-field-api.onrender.com`.

**Frontend → Vercel**:
1. Import the repo, set the project root to `frontend/`.
2. Add an environment variable `VITE_API_BASE_URL` pointing at the backend
   URL from the step above.
3. Deploy. Vercel auto-detects the Vite build (`npm run build`, output `dist/`).

Once both are live, update the backend's CORS `allow_origins` in
`app/main.py` from `"*"` to the deployed frontend origin.

## What's simulated vs. real

To be upfront about this, since it matters for how the project should be
read: the product catalog, the 250-user panel, and their browsing/purchase
histories are synthetic data generated for this demo — there's no real
storefront or real customers behind it. The LLM call in `/recommendations`
is real (when `ANTHROPIC_API_KEY` is set) and genuinely reads per-user
history to generate picks and explanations. The conversion-rate lift in
`/simulation` is a disclosed, formula-driven estimate over that synthetic
panel, not a measured business result — it demonstrates the *mechanism* by
which personalization should outperform a non-personalized baseline
(matching recommendations to a shopper's actual interests raises the odds
they convert), rather than claiming a specific real-world percentage.
