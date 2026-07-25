# AlgoLens

A tool I built to figure out which DSA topics I'm actually bad at, instead of guessing.

The idea: every time I practise a problem, I log how it went — time taken, hints used, whether I solved it on my own, how confident I felt. AlgoLens turns that history into a per-topic "weakness score" and tells me what to work on next. The score is just a weighted formula, nothing fancy, and that's on purpose: I wanted to be able to look at any number and know exactly why it came out that way.

Backend is FastAPI + SQLAlchemy + SQLite. Frontend is React (Vite).

## The weakness score

This is the whole point of the project, so it's worth explaining properly.

Each topic gets a score `W` between 0 and 1. Higher means weaker — more in need of practice. It's four signals blended together:

```
W = 0.40·F + 0.25·T + 0.20·H + 0.15·R
```

- **F — failure rate.** Fraction of attempts I didn't solve independently. This gets the most weight (0.40) because not being able to do it alone is the clearest sign you don't know it.
- **T — time penalty.** `min(avg_time / 30, 1.0)`. Thirty minutes is the "fine" benchmark. Capped at 1.0 so one problem that took two hours doesn't wreck the whole score.
- **H — hint dependency.** `min(avg_hints / 3, 1.0)`. Same idea, ceiling of 3 hints, same cap.
- **R — revision urgency.** `1 − (avg_confidence / 5)`. Confidence is 1–5, and it runs the opposite direction to everything else (high confidence = strong), so it gets flipped.

Everything is normalised to 0–1 first, then weighted. The caps on T and H matter: without them a single outlier attempt could blow past the scale and drown out the other three signals.

Concrete example — three attempts on Binary Search, all failed, ~30 min each, 1 hint, confidence 3:

```
F = 1.0        (all failures)
T = 1.0        (30/30)
H = 0.33       (1/3)
R = 0.4        (1 − 3/5)
W = 0.4·1.0 + 0.25·1.0 + 0.20·0.33 + 0.15·0.4 ≈ 0.78
```

I picked the weights by hand rather than training anything. A learning tool that can't tell you *why* you're weak at something is useless, and a model can't explain itself the way `0.4·F` can.

## How it's put together

Four layers, kept separate on purpose:

```
React dashboard
      │  JSON over HTTP (Vite proxies /api → backend)
FastAPI routers
      │
Pure-Python services  (analytics + recommendation engines, plus the DB→dict bridge)
      │
SQLAlchemy ORM → SQLite
```

The part I care about most: the analytics and recommendation engines are plain Python. No FastAPI imports, no database code. They take lists of dicts and return numbers. That means I can test them in a shell with made-up data, and if I ever want to change how scoring works I don't have to touch the API or the DB. Everything else is fairly standard.

## The files

```
backend/
  create_db.py                 run once, builds the SQLite tables
  algolens.db                  the database (gitignored)
  app/
    main.py                    FastAPI app, hooks up the routers
    database.py                engine, session factory, Base
    models.py                  the ORM tables
    schemas.py                 Pydantic request shapes
    routers/
      attempts.py              POST /attempts
      topics.py                GET /topics/weakness, GET /recommendations/today
    services/
      analytics_engine.py      the weakness formula (pure functions)
      attempts_repository.py   pulls attempts from the DB, converts to dicts, ranks topics
      recommendation_engine.py picks what to practise (pure functions)

frontend/
  index.html
  package.json
  vite.config.js               dev server + the /api proxy that dodges CORS
  src/
    main.jsx                   mounts React
    App.jsx                    fetches data, holds state, passes it down
    api.js                     the three fetch calls
    styles.css                 the dark instrument-panel look
    components/
      TopicCard.jsx            one topic + its coloured weakness bar
      RecommendationList.jsx   the "practise next" list
      AttemptForm.jsx          form for logging an attempt
```

A few of these are worth a sentence each.

`analytics_engine.py` is the core. Five functions — `failure_rate`, `time_penalty`, `hint_dependency`, `revision_urgency`, and `weakness_score` which combines them. Each one bails out with `0.0` if there are no attempts, so nothing crashes on an empty topic and each function tests cleanly on its own.

`attempts_repository.py` is the glue. The engine wants dicts but the database hands back SQLAlchemy objects, so this walks `topic → problems → attempts`, converts the rows, and feeds them in. Its `get_weakness_for_all_topics` scores every topic and hands back a list sorted weakest-first.

`recommendation_engine.py` filters and slices the ranked list. The one non-obvious bit: a topic with zero attempts scores 0.0, which *looks* strong but really means "no data." So it filters on a minimum attempt count before recommending — otherwise the tool would tell you you're great at things you've never touched.

`vite.config.js` proxies `/api` to `http://127.0.0.1:8000`. That's just to avoid CORS headaches in development — the frontend can pretend the backend is same-origin.

## Data model

Five tables:

- `users` — who's practising
- `topics` — e.g. "Binary Search"
- `problems` — individual problems, with a difficulty
- `attempts` — one logged attempt: time, hint count, solved-independently flag, confidence, timestamp, and FKs to user and problem
- `problem_topics` — a many-to-many junction between problems and topics

The many-to-many is deliberate: a problem can be tagged with several topics (something can be both "Arrays" and "Two Pointers") and a topic obviously has many problems. A junction table is the clean way to do that. To score a topic you go `topic → its problems → all their attempts`, which is exactly the direction the repository walks.

## Endpoints

- `POST /attempts` — log an attempt
- `GET /topics/weakness` — every topic with its score and attempt count, weakest first
- `GET /recommendations/today` — the top few to practise

The reads are GET, the write is POST. `/topics/weakness` returns something like:

```json
[
  { "topic_id": 1, "topic_name": "Binary Search", "weakness_score": 0.777, "attempt_count": 3 },
  { "topic_id": 2, "topic_name": "Arrays",        "weakness_score": 0.083, "attempt_count": 3 }
]
```

## Running it

Need Python 3 and Node.

Backend, from `backend/`:

```bash
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn sqlalchemy pydantic python-dotenv
python create_db.py          # first time only
uvicorn app.main:app --reload
```

That's on `http://127.0.0.1:8000` — `/docs` gives you the auto-generated API docs, which are handy for poking at endpoints.

Frontend, from `frontend/`, separate terminal:

```bash
npm install
npm run dev
```

Opens at `http://localhost:5173`. Both have to be running — the frontend proxies to the backend, so if the backend's down you get a "can't reach backend" banner. That's expected, not broken.

## Notes on the design

A few choices I'd stand behind:

The scoring is a transparent formula on purpose, not a model. The whole value is being able to explain why a topic is flagged.

The engines are pure functions with no framework code, so they're testable in isolation and I could rip out the scoring logic without touching anything else.

`min_attempts` in the recommender exists so the tool doesn't mistake "no data" for "you're good at this."

If it ever needed to scale: SQLite → Postgres is basically a one-line `DATABASE_URL` change since SQLAlchemy handles the rest, the API is stateless so you can run several instances, and the scoring could move to a background job. The layered structure is what makes all of that cheap — nothing ripples.

This is a personal project, built to learn, so it's scoped accordingly — no auth, no multi-user concerns, SQLite is fine. Those would be the obvious next things if it ever became more than a tool for one person.
