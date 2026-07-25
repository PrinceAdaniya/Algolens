# AlgoLens Frontend

React + Vite frontend for AlgoLens. Fetches from the FastAPI backend and
renders topic weakness scores, recommendations, and an attempt-logging form.

## Run it

1. Start the backend first (in the `backend/` folder, venv active):
       uvicorn app.main:app --reload

2. In this `frontend/` folder, install and run:
       npm install
       npm run dev

3. Open the URL Vite prints (usually http://localhost:5173).

Vite proxies any `/api/...` request to the backend on port 8000
(see vite.config.js), so the frontend calls `/api/topics/weakness` and it
reaches the backend's `/topics/weakness`.

## File map

    index.html                     page shell; React mounts into <div id="root">
    vite.config.js                 dev server + /api proxy to the backend
    src/main.jsx                   entry point; renders <App/>
    src/App.jsx                    top-level: fetches data, lays out the page
    src/api.js                     all backend calls in one place
    src/styles.css                 visual identity (dark instrument panel)
    src/components/
      TopicCard.jsx                one topic's weakness score + coloured bar
      RecommendationList.jsx       "practise next" list
      AttemptForm.jsx              form to log a new attempt (POSTs to backend)

## Data flow (the one thing to understand)

    App loads -> api.js fetches /api/topics/weakness and /api/recommendations/today
             -> App passes the JSON down to TopicCard / RecommendationList as props
             -> AttemptForm POSTs a new attempt, then asks App to re-fetch