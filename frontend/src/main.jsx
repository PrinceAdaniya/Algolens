/*
 * main.jsx
 * --------
 * The JavaScript entry point. It finds the <div id="root"> in index.html
 * and tells React to render our <App /> component inside it.
 * You rarely edit this file; all the real UI lives in App.jsx and components/.
 */

import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App.jsx";
import "./styles.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);