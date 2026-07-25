# AlgoLens

**A lens on where your DSA practice is weakest.**

AlgoLens is a personal learning-analytics tool for Data Structures & Algorithms
practice. You log each attempt at a problem — how long it took, how many hints
you needed, whether you solved it independently, how confident you felt — and
AlgoLens computes an **explainable weakness score** for every topic and tells
you what to practise next.

It is deliberately **not** a black-box model. Every number it produces can be
traced back to a simple, weighted formula you can read and defend. That is the
whole point of the project.

Tech stack: **FastAPI + SQLAlchemy + SQLite** on the backend, **React (Vite)**
on the frontend.

---

## Table of contents

1. [What it does](#what-it-does)
2. [The core idea: the weakness score](#the-core-idea-the-weakness-score)
3. [Architecture at a glance](#architecture-at-a-glance)
4. [Project structure — what every file does](#project-structure--what-every-file-does)
5. [The data model](#the-data-model)
6. [How a request flows through the system](#how-a-request-flows-through-the-system)
7. [API endpoints](#api-endpoints)
8. [Running it locally](#running-it-locally)
9. [Design decisions worth defending](#design-decisions-worth-defending)

---

## What it does

- **Log an attempt.** Record a single practice attempt at a problem: time taken,
  number of attempts, hints used, whether you solved it independently, and a
  1–5 confidence rating.
- **Score each topic's weakness.** For every topic, AlgoLens blends four signals
  from your attempt history into one score between 0 (strong) and 1 (weak).
- **Recommend what to practise.** It ranks topics weakest-first and surfaces the
  top few as your "practise next" list.
- **Show it on a dashboard.** A React frontend displays each topic with a colour
  coded weakness bar (cool teal = strong, hot red = weak), the recommendation
  list, and a form to log new attempts.

---

## The core idea: the weakness score

Every topic gets a single **weakness score `W`** between `0.0` and `1.0`, where
**higher means weaker** (needs more practice). It is a weighted blend of four
components:

```
W = 0.40·F + 0.25·T + 0.20·H + 0.15·R
```

Each component is normalised to the `0–1` range, again with **higher = weaker**:

| Symbol | Name | Definition | Intuition |
|--------|------|------------|-----------|
| **F** | Failure rate | `(attempts not solved independently) / (total attempts)` | How often you couldn't do it alone. Weighted highest (0.40) because it's the strongest signal of weakness. |
| **T** | Time penalty | `min(avg_time / 30, 1.0)` | How slow you are vs a 30-minute target. Capped at 1.0 so one 90-minute grind can't dominate. |
| **H** | Hint dependency | `min(avg_hints / 3, 1.0)` | How much you lean on hints, against a ceiling of 3. Also capped at 1.0. |
| **R** | Revision urgency | `1 − (avg_confidence / 5)` | Low confidence → high urgency. Inverted because confidence points the *opposite* way (high confidence = strong). |

**Why cap T and H at 1.0?** So no single runaway attempt (a 3-hour problem, say)
can blow past the scale and drown out the other components. Capping keeps the
weights meaningful and preserves the priority ordering between topics.

**Why these weights?** They're heuristic and chosen for interpretability: not
solving a problem independently is the clearest sign of weakness, so `F` carries
the most weight. The formula is intentionally simple so the tool can *explain*
why it flagged a topic — something a neural net couldn't do.

A worked example (all three seeded attempts: not solved, 30 min, 1 hint,
confidence 3):

```
F = 1.0            (all failures)
T = 30/30 = 1.0
H = 1/3   ≈ 0.333
R = 1 − 3/5 = 0.4
W = 0.40(1.0) + 0.25(1.0) + 0.20(0.333) + 0.15(0.4) ≈ 0.777
```

---

## Architecture at a glance

AlgoLens is built in clean, independent layers. Each can be tested and reasoned
about on its own — this "separation of concerns" is the architectural backbone
of the project.

```
┌─────────────────────────────────────────────────────────┐
│  FRONTEND  (React / Vite)                                │
│  Dashboard: topic cards, recommendations, attempt form   │
└───────────────────────────┬─────────────────────────────┘
                            │  HTTP (JSON) via /api proxy
┌───────────────────────────▼─────────────────────────────┐
│  API LAYER  (FastAPI routers)                            │
│  POST /attempts · GET /topics/weakness · GET /recs/today │
└───────────────────────────┬─────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────┐
│  BUSINESS LOGIC  (pure Python services)                  │
│  analytics_engine · recommendation_engine                │
│  attempts_repository (the DB→dict bridge)                │
└───────────────────────────┬─────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────┐
│  DATA LAYER  (SQLAlchemy ORM → SQLite)                   │
│  users · topics · problems · attempts · problem_topics   │
└─────────────────────────────────────────────────────────┘
```

The key discipline: **the analytics and recommendation engines are pure Python
with no framework or database code.** They take plain lists of dictionaries and
return numbers. That's why they can be tested in isolation and swapped or
extended without touching the API or the database.

---

## Project structure — what every file does

```
algolens/
├── backend/
│   ├── create_db.py          # Run once to build the SQLite tables from the models
│   ├── algolens.db           # The SQLite database file (gitignored)
│   └── app/
│       ├── __init__.py
│       ├── main.py           # FastAPI app entry point; wires up the routers
│       ├── database.py       # DB engine, session factory, and Base class
│       ├── models.py         # SQLAlchemy ORM models (the tables)
│       ├── schemas.py        # Pydantic models (request/response shapes)
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── attempts.py   # POST /attempts endpoint
│       │   └── topics.py     # GET /topics/weakness and GET /recommendations/today
│       └── services/
│           ├── __init__.py
│           ├── analytics_engine.py        # Pure functions: the weakness formula
│           ├── attempts_repository.py     # The DB→dict bridge; ranks all topics
│           └── recommendation_engine.py   # Pure functions: pick what to practise
│
└── frontend/
    ├── index.html            # HTML entry point Vite serves
    ├── package.json          # Frontend dependencies and npm scripts
    ├── vite.config.js        # Dev server config + /api → backend proxy (avoids CORS)
    └── src/
        ├── main.jsx          # React entry point; mounts <App> into the page
        ├── App.jsx           # Top-level component; fetches data, holds state
        ├── api.js            # Fetch helpers: fetchWeakness, fetchRecommendations, createAttempt
        ├── styles.css        # The dark "instrument panel" styling
        └── components/
            ├── TopicCard.jsx          # One topic with its coloured weakness bar
            ├── RecommendationList.jsx # The "practise next" list
            └── AttemptForm.jsx        # Form to log a new attempt
```

### Backend files in detail

**`create_db.py`** — A one-off setup script. It imports the models and calls
`Base.metadata.create_all()`, which turns the model classes into actual tables
in `algolens.db`. You run it once when setting up.

**`app/main.py`** — Creates the FastAPI application and includes the routers
(`attempts` and `topics`) so their endpoints become live URLs.

**`app/database.py`** — The database plumbing. Defines the `engine` (the
connection to SQLite), `SessionLocal` (a factory that hands out short-lived DB
sessions per request), and `Base` (the class all models inherit from).

**`app/models.py`** — The ORM models, one Python class per table: `User`,
`Topic`, `Problem`, `Attempt`, plus the `problem_topics` junction table for the
many-to-many link between problems and topics. This file defines both the
columns and the relationships between tables.

**`app/schemas.py`** — Pydantic models that define the *shape* of data coming in
over HTTP. `AttemptCreate` validates that an incoming attempt has all the right
fields with the right types before it ever touches the database.

**`app/routers/attempts.py`** — Holds `POST /attempts`. Takes a validated
`AttemptCreate`, maps it to an `Attempt` ORM object, saves it, and returns the
saved row (now with an auto-generated `id` and `created_at`).

**`app/routers/topics.py`** — Holds the two read endpoints,
`GET /topics/weakness` (all topics ranked by weakness) and
`GET /recommendations/today` (the top few to practise). These are `GET` because
they only read data; `POST /attempts` is `POST` because it creates data.

**`app/services/analytics_engine.py`** — The heart of the project. Pure Python,
no database or framework. Five functions: `failure_rate`, `time_penalty`,
`hint_dependency`, `revision_urgency`, and `weakness_score` (which combines the
other four). Each takes a list of attempt dicts and returns a number. Each has a
guard clause (`if not attempts: return 0.0`) so it's safe and testable on its
own.

**`app/services/attempts_repository.py`** — The **bridge** between the database
and the pure engine. The engine wants lists of plain dicts, but the database
returns SQLAlchemy objects. This module walks the relationships
(`topic → problems → attempts`), converts rows into dicts, and feeds them to the
engine. Its `get_weakness_for_all_topics` function scores every topic and
returns them ranked weakest-first.

**`app/services/recommendation_engine.py`** — Pure functions again.
`recommend_topics` takes the ranked list, filters out topics with too few
attempts (a topic with zero attempts scores 0.0 and *looks* strong, but that
really means "no data" — so we filter by `min_attempts`), and returns the top
`limit` topics.

### Frontend files in detail

**`index.html`** — The single HTML page. Contains a `<div id="root">` where
React mounts, and loads `main.jsx`.

**`src/main.jsx`** — Boots React and renders `<App>` into the `root` div.

**`src/App.jsx`** — The top-level component. On load it calls the API helpers to
fetch weakness scores and recommendations, stores them in React state, and
passes them down as props to the display components. When the form saves an
attempt, `App` re-fetches so the numbers update.

**`src/api.js`** — Three small functions that talk to the backend:
`fetchWeakness()`, `fetchRecommendations()`, and `createAttempt()`. They hit the
`/api/...` paths, which Vite proxies to the backend.

**`src/styles.css`** — All the styling: the dark slate background, monospace
data readouts, cyan accents, and the weakness bars that shade from cool teal
(strong) to hot red (weak).

**`src/components/TopicCard.jsx`** — Renders one topic: its name, score, attempt
count, and a weakness bar coloured by the score.

**`src/components/RecommendationList.jsx`** — Renders the ordered "practise next"
list.

**`src/components/AttemptForm.jsx`** — The form for logging a new attempt. On
submit it calls `createAttempt` and triggers a refresh.

---

## The data model

Four tables plus one junction table:

- **`users`** — who is practising. (`id`, `username`)
- **`topics`** — a DSA topic like "Binary Search" or "Arrays". (`id`, `name`)
- **`problems`** — an individual problem. (`id`, `name`, `difficulty`)
- **`attempts`** — one practice attempt at a problem, with all the raw signals:
  `time_taken_minutes`, `attempts_count`, `hints_used`, `solved_independently`,
  `confidence`, `created_at`, plus foreign keys to `user` and `problem`.
- **`problem_topics`** — a **many-to-many junction table** linking problems and
  topics.

**Why many-to-many?** One problem can belong to several topics (a problem might
be both "Arrays" and "Two Pointers"), and one topic has many problems. A junction
table is the clean, normalised way to model that — rather than cramming a list
of topics into a single column.

The relationships form a path the code walks in both directions:

```
attempt → problem → (problem_topics junction) → topic     (following an attempt up to its topic)
topic → problems → attempts                                (gathering all attempts for a topic)
```

The second direction is what the analytics pipeline uses: to score a topic, it
gathers every attempt across all of that topic's problems.

---

## How a request flows through the system

**Logging an attempt (write path):**

1. User fills the form in `AttemptForm.jsx` and submits.
2. `api.js` sends a `POST /api/attempts` with the attempt as JSON.
3. Vite proxies it to the backend's `POST /attempts`.
4. FastAPI validates the body against the `AttemptCreate` Pydantic schema.
5. `routers/attempts.py` maps it to an `Attempt` ORM object and commits it.
6. The saved row (with new `id` and `created_at`) is returned as JSON.
7. `App.jsx` re-fetches the weakness data so the dashboard updates.

**Viewing weakness scores (read path):**

1. `App.jsx` calls `fetchWeakness()` → `GET /api/topics/weakness`.
2. `routers/topics.py` calls `attempts_repository.get_weakness_for_all_topics`.
3. The repository walks `topic → problems → attempts`, converts rows to dicts.
4. It passes each topic's dicts to `analytics_engine.weakness_score`.
5. Topics are ranked weakest-first and returned as JSON.
6. FastAPI auto-serialises the Python list into JSON.
7. `App.jsx` stores it in state and passes it to the `TopicCard`s as props.

---

## API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/attempts` | Log a new practice attempt. |
| `GET`  | `/topics/weakness` | All topics with their weakness score and attempt count, ranked weakest-first. |
| `GET`  | `/recommendations/today` | The top few topics to practise next. |

Example response from `GET /topics/weakness`:

```json
[
  { "topic_id": 1, "topic_name": "Binary Search", "weakness_score": 0.777, "attempt_count": 3 },
  { "topic_id": 2, "topic_name": "Arrays",        "weakness_score": 0.083, "attempt_count": 3 }
]
```

---

## Running it locally

You need **Python 3** and **Node.js** installed.

**1. Backend** (from the `backend/` folder):

```bash
# create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# install dependencies
pip install fastapi uvicorn sqlalchemy pydantic python-dotenv

# create the database (first time only)
python create_db.py

# run the server
uvicorn app.main:app --reload
```

The backend runs at `http://127.0.0.1:8000`. You can browse the auto-generated
API docs at `http://127.0.0.1:8000/docs`.

**2. Frontend** (from the `frontend/` folder, in a separate terminal):

```bash
npm install
npm run dev
```

The dashboard opens at `http://localhost:5173`. The Vite dev server proxies
`/api` calls to the backend, so **both must be running at the same time**. If
the backend is down, the frontend shows a "could not reach backend" banner —
that's expected, not a bug.

---

## Design decisions worth defending

These are the choices that make AlgoLens more thoughtful than a typical CRUD app:

- **Explainability by design.** The weakness score is a transparent weighted
  formula, not a black-box model. A learner should be able to see *why* the tool
  says they're weak at something — a neural net couldn't offer that.

- **Clean layer separation.** Schema, API, and business logic are three
  independent layers. The analytics and recommendation engines are pure
  functions with no framework code, so they can be tested in isolation and
  scaled or swapped without touching the rest.

- **Normalised many-to-many schema.** Modelling problems and topics with a
  junction table (rather than duplicating data) keeps the schema flexible: a
  problem can carry multiple topic tags cleanly.

- **`min_attempts` in recommendations.** A topic with zero attempts scores 0.0
  and *looks* strong, but that's really "no data." Filtering by a minimum attempt
  count stops the recommender from mistaking silence for strength.

- **Capping component scores at 1.0.** Keeps every signal on the same scale so no
  single outlier attempt can dominate, preserving meaningful priority ordering
  between topics.

**How would you scale it?** Swap SQLite for Postgres (a one-line `DATABASE_URL`
change, since SQLAlchemy abstracts the rest), run stateless API instances behind
a load balancer, and move the analytics engine to a background worker if scoring
ever gets heavy. The layered design means none of those changes ripple across
the codebase.

---

*AlgoLens · a personal DSA learning-analytics project.*
