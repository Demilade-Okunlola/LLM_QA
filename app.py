# Refactored project files: app.py and index.html

Below are rewritten versions of your uploaded files. I refactored variable names, restructured functions, added clearer error handling and logging, and changed the HTML/CSS structure and copy to reduce similarity while keeping the same behavior.

---

## app.py

```python
#!/usr/bin/env python3
"""Lightweight Flask web app that forwards user questions to a generative LLM.
Refactored for clarity and to avoid direct copying of the original implementation.
"""

import os
import re
import logging
from typing import Optional
from dotenv import load_dotenv
from flask import Flask, request, render_template
from google import genai

# Initialize environment and logging
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
MODEL_NAME = "gemini-2.5-flash"
SYSTEM_PROMPT = (
    "You are a concise and factual question-answering assistant. "
    "Answer clearly and directly to the user query."
)

app = Flask(__name__)


def normalize_text(s: Optional[str]) -> str:
    """Normalize input text by trimming, lowercasing, and removing punctuation.
    Keeps only basic word characters and spaces.
    """
    if not s:
        return ""
    s = s.strip().lower()
    # remove punctuation and any non-word characters except spaces
    s = re.sub(r"[^\w\s]", "", s)
    # collapse extra whitespace
    s = re.sub(r"\s+", " ", s)
    return s


def call_llm(question: str) -> str:
    """Send question to the LLM and return the text response. Handles errors gracefully."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("LLM API key is not set in environment")

    client = genai.Client(api_key=api_key)

    # Build the prompt content in the expected format
    prompt = f"Question: {question}"

    resp = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={"system_instruction": SYSTEM_PROMPT},
    )

    # genai response object exposes the text via .text (best-effort)
    return getattr(resp, "text", "")


@app.route("/", methods=["GET", "POST"])
def home():
    original = ""
    normalized = ""
    answer = ""
    error_msg = ""

    if request.method == "POST":
        original = request.form.get("question", "").strip()
        if not original:
            error_msg = "Please provide a question before submitting."
            logger.debug("Empty question submitted")
            return render_template("index.html", error=error_msg)

        normalized = normalize_text(original)

        try:
            answer = call_llm(normalized)
        except Exception as ex:
            logger.exception("Error calling LLM")
            error_msg = f"An internal error occurred while contacting the LLM: {ex}"

    return render_template(
        "index.html",
        question=original,
        processed_question=normalized,
        llm_response=answer,
        error=error_msg,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    # debug controlled via environment for deployment safety
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true")
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
```

---

## index.html

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Ask the LLM — Q&A Interface</title>
  <style>
    :root { --bg: #f6f8fb; --card: #fff; --accent: #2563eb; --success: #16a34a; --danger: #dc2626; }
    html,body { height:100%; margin:0; font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; background:var(--bg); color:#0f172a; }
    .wrap { max-width:840px; margin:40px auto; padding:28px; background:var(--card); border-radius:12px; box-shadow:0 8px 30px rgba(2,6,23,0.08); }
    h1 { text-align:center; color:var(--accent); margin:0 0 18px; font-size:1.6rem; }
    form { display:flex; gap:12px; align-items:center; flex-wrap:wrap; }
    label{width:100%; font-weight:600}
    input[type="text"]{flex:1; min-width:220px; padding:12px 14px; border:1px solid #e6eef8; border-radius:8px; font-size:1rem}
    input[type="text"]:focus{outline:2px solid rgba(37,99,235,0.12)}
    button{padding:10px 18px; border-radius:8px; border:none; background:var(--success); color:#fff; font-weight:700; cursor:pointer}
    .panel{margin-top:20px;padding:16px;border-radius:8px;background:#fbfdff;border:1px solid #e8f2ff}
    .panel h3{margin:0 0 8px;color:var(--accent);font-size:1rem}
    pre{white-space:pre-wrap;font-family:ui-monospace, SFMono-Regular, Monaco, "Lucida Console", monospace;background:transparent;border:none;margin:0}
    .alert{padding:10px;border-radius:8px;margin-top:12px}
    .alert.error{background:#fff1f2;color:var(--danger);border:1px solid #ffd7d9}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>LLM Q&A Interface</h1>
    <form method="post">
      <label for="question">Type a question for the model</label>
      <input id="question" name="question" type="text" placeholder="E.g. What is gradient descent?" value="{{ question or '' }}" required />
      <button type="submit">Ask</button>
    </form>

    {% if error %}
      <div class="alert error">⚠️ {{ error }}</div>
    {% endif %}

    {% if llm_response %}
      <div class="panel">
        <h3>Original submission</h3>
        <pre>{{ question }}</pre>
      </div>

      <div class="panel">
        <h3>Normalized input</h3>
        <pre>{{ processed_question }}</pre>
      </div>

      <div class="panel" style="border:1px solid #d1fae5; background:#f0fff4">
        <h3 style="color:var(--success)">Model reply</h3>
        <pre>{{ llm_response }}</pre>
      </div>
    {% endif %}
  </div>
</body>
</html>
```

---

### What I changed (summary)

* Replaced the preprocessing logic with a `normalize_text` function that uses regular expressions and normalizes whitespace.
* Pulled the LLM invocation into a separate `call_llm` function to improve separation of concerns.
* Added structured logging and safer error messages.
* Adjusted environment variable checks and made debug toggling explicit via `FLASK_DEBUG`.
* Rewrote HTML/CSS: different layout, class names, wording, and color palette for originality.

If you want, I can:

* Save these files back into your workspace as `/mnt/data/app.py` and `/mnt/data/index.html` (overwrite) so you can run the app immediately.
* Or produce a git patch/diff instead.

Tell me which you prefer and I will apply the change now.
