"""
profile.py
----------
Base script for Agentic 1x0 - Follow the Rules

This script:
  1. Loads your API key from the .env file
  2. Reads candidate profiles from candidates.txt
  3. Sends each profile to the AI with your prompts
  4. Injects the results into index.html as candidate cards

Your only task: write your prompts in the sections marked below.
Do not modify anything else unless you know what you are doing.

Usage:
    python3 profile.py
"""

import os
import re
import sys

import json
import urllib.request
import urllib.error


# ============================================================
# Configuration
# ============================================================

GROQ_URL   = "https://api.groq.com/openai/v1/chat/completions" 
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE    = 0.3   # Lower than Day 0: we want consistent, predictable output
MAX_TOKENS     = 400   # Candidate cards should be short and structured

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE       = os.path.join(SCRIPT_DIR, "index.html")
HTML_CARDS_PLACEHOLDER = "<!-- CANDIDATE_CARDS -->"
CANDIDATES_FILE        = os.path.join(SCRIPT_DIR, "candidates.txt")
CANDIDATE_SEPARATOR    = "---"  # Profiles in candidates.txt are separated by this

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HR Dashboard</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Candidate Review</p>
            <h1 class="publication-name">HR Dashboard</h1>
            <p class="publication-tagline">Structured. Consistent. Reliable.</p>
        </div>
    </header>

    <main class="container">
        <div class="cards-grid">
            <!-- CANDIDATE_CARDS -->
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 1x0 &mdash; Follow the Rules &mdash; Discovery Piscine AI</p>
    </footer>

    <script>
        // If no cards were injected yet, show an empty state message
        const grid = document.querySelector(".cards-grid");
        if (grid && grid.children.length === 0) {
            grid.innerHTML = '<p class="empty-state">Run profile.py to see candidate cards here.</p>';
        }
    </script>

</body>
</html>
"""


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    """Load key=value pairs from .env into os.environ."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    candidates = [
        os.path.join(script_dir, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    filepath = None
    for candidate in candidates:
        if os.path.exists(candidate):
            filepath = candidate
            break

    if filepath is None:
        print()
        print("  [ERROR] .env file not found.")
        print()
        print("  Create a file named '.env' in one of these folders:")
        print(f"    - {script_dir}/")
        print(f"    - {parent_dir}/")
        print()
        print("  Add this line inside it:")
        print()
        print("         GROQ_API_KEY=your_key_here")
        print()
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                print(f"  [WARNING] .env line {line_number} is not valid. Skipping.")
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    """Read and validate the Groq API key."""
    key = os.environ.get("GROQ_API_KEY", "").strip()

    if not key or key == "your_key_here":
        print()
        print("  [ERROR] GROQ_API_KEY is missing or still set to the placeholder.")
        print()
        print("  Open the .env file and set your real key:")
        print("    GROQ_API_KEY=your_actual_key")
        print()
        print("  Get a free key at: https://console.groq.com")
        print("  Need help? Ask a member of the organisation.")
        print()
        sys.exit(1)

    return key


# ============================================================
# Groq API call
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """
    Send a system prompt and a user prompt to the AI via Groq.
    Returns the response as a plain string.

    Note: temperature is set lower than in article.py on purpose.
    For candidate cards, consistency matters more than creativity.
    """
    api_key = get_api_key()

    payload = json.dumps({
        "model":    GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user",   "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens":  MAX_TOKENS,
    }).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type":  "application/json",
            "User-Agent":    "python-urllib/3",
        },
    )

    print()
    print("  Sending your prompt to the AI...")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data    = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        status = e.code
        body   = e.read().decode("utf-8")

        if status == 401:
            print()
            print("  [ERROR] Authentication failed (HTTP 401).")
            print("  Your API key is invalid or has been revoked.")
            print("  Go to https://console.groq.com and check your key.")
            print()
        elif status == 429:
            print()
            print("  [ERROR] Too many requests too quickly (HTTP 429).")
            print("  Wait 60 seconds and try again.")
            print()
        else:
            print()
            print(f"  [ERROR] Unexpected API response (HTTP {status}).")
            print(f"  Details: {body}")
            print()
            print("  If this keeps happening, ask a member of the organisation for help.")
            print()
        sys.exit(1)
    except OSError:
        print()
        print("  [ERROR] Could not connect to api.groq.com.")
        print("  Check your internet connection and try again.")
        print()
        sys.exit(1)

    print("  Response received.")
    print()

    return content


# ============================================================
# Read candidates from file
# ============================================================

def load_candidates(filepath: str = CANDIDATES_FILE) -> list:
    """
    Read candidate profiles from a text file.
    Profiles are separated by '---' on its own line.
    Returns a list of profile strings.
    """
    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print(f"  Make sure '{filepath}' is in the same folder as profile.py.")
        print(f"  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Split only on '---' that stands alone on its own line; ignore comment lines
    raw_chunks = re.split(r'^---$', content, flags=re.MULTILINE)
    profiles = []
    for chunk in raw_chunks:
        clean_lines = [l for l in chunk.split('\n') if not l.strip().startswith('#')]
        clean = '\n'.join(clean_lines).strip()
        if clean:
            profiles.append(clean)

    if not profiles:
        print()
        print(f"  [ERROR] No candidate profiles found in '{filepath}'.")
        print(f"  Make sure profiles are separated by '{CANDIDATE_SEPARATOR}' on its own line.")
        print()
        sys.exit(1)

    return profiles


# ============================================================
# Inject cards into index.html
# ============================================================

def inject_cards_into_html(cards: list, html_file: str = HTML_OUTPUT_FILE) -> None:
    """
    Generate index.html from the embedded HTML_TEMPLATE, injecting the candidate cards.
    Regenerates from scratch on every run — no pre-existing file needed.
    Each card is wrapped in a <div class='card'> element.
    """
    html = HTML_TEMPLATE

    # Format each card as an HTML block
    html_cards = []
    for i, card_content in enumerate(cards, start=1):
        lines = card_content.split("\n")
        formatted_lines = "\n".join(
            f"            <p>{line.strip()}</p>" if line.strip() else "            <br>"
            for line in lines
        )
        html_cards.append(
            f'        <div class="card">\n'
            f'            <div class="card-number">Candidate {i}</div>\n'
            f'{formatted_lines}\n'
            f'        </div>'
        )

    all_cards = "\n\n".join(html_cards)
    updated_html = html.replace(HTML_CARDS_PLACEHOLDER, all_cards)

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(updated_html)

    print(f"  {len(cards)} card(s) injected into '{html_file}'.")
    print(f"  Open '{html_file}' in your browser to see the results.")
    print()


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================
#
# SYSTEM_PROMPT  Defines the AI's role and the output format rules.
#                This is what makes the AI produce the same structure
#                for every candidate, regardless of the input.
#
# USER_PROMPT_TEMPLATE  A template for each candidate's request.
#                       {candidate_profile} will be replaced automatically
#                       with the actual profile text from candidates.txt.
#
# Reminder: temperature is set to 0.3 here (lower than Day 0).
#           This is intentional — you want consistency, not creativity.
#           A good system prompt + low temperature = reliable output.
# ============================================================

SYSTEM_PROMPT = """
You are an experienced HR recruiter.

Analyze the candidate profile and produce a structured candidate card.

Always follow these exact fields and rules:

NAME: The candidate's full name.
ROLE: The candidate's current or last job title.

SKILLS:
- List up to 3 relevant skills.
- Each skill must be a separate bullet point.

VERDICT: Write exactly one sentence explaining whether the candidate should be shortlisted and why.

Use only information provided in the candidate profile.
Never invent missing information.
If information is unavailable, write "Not provided".
Never add an introduction, conclusion, or extra sections.

"""

USER_PROMPT_TEMPLATE = """
Review the following candidate profile:

{candidate_profile}

Create a candidate card using the exact structure and rules defined in your system instructions.

"""


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    candidates = load_candidates()
    print(f"\n  Found {len(candidates)} candidate profile(s) in '{CANDIDATES_FILE}'.")

    # Exercise 02: process the first candidate only.
    # Exercise 03: update this to process all candidates.
    print(f"  Processing candidate 1/{len(candidates)}...")
    user_prompt = USER_PROMPT_TEMPLATE.format(candidate_profile=candidates[0])
    result = call_ai(SYSTEM_PROMPT, user_prompt)

    print()
    inject_cards_into_html([result])
