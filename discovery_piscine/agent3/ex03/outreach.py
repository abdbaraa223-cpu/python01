"""
outreach.py
--------
Base script for Agentic 3x0 - Feed the Machine

This script:
  1. Loads your API key from the .env file
  2. Reads client profiles from clients.txt
  3. Sends each profile to the AI with your prompts
  4. Generates index.html with the generated emails

Unlike the previous scripts, this one passes real external data
to the AI automatically. You do not type context by hand.

Your only task: fill in the two sections marked below.
Do not modify anything else unless you know what you are doing.

Usage:
    python3 outreach.py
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
TEMPERATURE    = 0.4   # Low enough for consistent tone, enough for natural writing
MAX_TOKENS     = 350   # Emails must be short: 5 to 8 lines

SCRIPT_DIR              = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE        = os.path.join(SCRIPT_DIR, "index.html")
HTML_ORIGINAL_PLACEHOLDER = "<!-- ORIGINAL_EMAILS -->"
HTML_UPDATED_PLACEHOLDER = "<!-- UPDATED_EMAILS -->"
CLIENTS_FILE            = os.path.join(SCRIPT_DIR, "clients.txt")


# ============================================================
# HTML template
# ============================================================

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Outreach Emails</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Sales Outreach</p>
            <h1 class="publication-name">Prospect Emails</h1>
            <p class="publication-tagline">Data-driven. Personal. Actually sent.</p>
        </div>
    </header>

    <main class="container">
        <div class="versions-grid">
            <section class="version-column">
                <h2 class="section-title">Original Version</h2>
                <div class="emails-list">
                    <!-- ORIGINAL_EMAILS -->
                </div>
            </section>

            <section class="version-column">
                <h2 class="section-title">Updated Version - Data Uncertainty</h2>
                <div class="emails-list">
                    <!-- UPDATED_EMAILS -->
                </div>
            </section>
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 3x0 &mdash; Feed the Machine &mdash; Discovery Piscine AI</p>
    </footer>

    <script>
        const list = document.querySelector(".emails-list");
        if (list && list.children.length === 0) {
            list.innerHTML = '<p class="empty-state">Run outreach.py to see outreach emails here.</p>';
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
        print("  Open .env and set your real key.")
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

    Temperature is intentionally low here (0.4).
    Sales emails need a consistent, professional tone.
    Creativity is less important than reliability.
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
# Read client profiles from file
# ============================================================

def load_clients(filepath: str = CLIENTS_FILE) -> list:
    """
    Read client profiles from a text file.
    Profiles are separated by '---' on its own line.
    Returns a list of profile strings.
    """
    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print(f"  Make sure '{filepath}' is in the same folder as outreach.py.")
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    raw_chunks = re.split(r'^---$', content, flags=re.MULTILINE)
    clients = []
    for chunk in raw_chunks:
        clean_lines = [l for l in chunk.split('\n') if not l.strip().startswith('#')]
        clean = '\n'.join(clean_lines).strip()
        if clean:
            clients.append(clean)

    if not clients:
        print(f"  [ERROR] No client profiles found in '{filepath}'.")
        sys.exit(1)

    return clients


# ============================================================
# Generate index.html
# ============================================================

def generate_html(original_emails: list, updated_emails: list,
                  html_file: str = HTML_OUTPUT_FILE) -> None:
    """
    Generate index.html with original and updated emails.
    """

    def render_emails(emails):
        cards = []

        for i, email_content in enumerate(emails, start=1):
            lines = email_content.split("\\n")

            formatted_lines = "\\n".join(
                f"            <p>{line.strip()}</p>"
                if line.strip() else "            <br>"
                for line in lines
            )

            cards.append(
                f'        <div class="email-card">\\n'
                f'            <div class="email-number">Client {i}</div>\\n'
                f'{formatted_lines}\\n'
                f'        </div>'
            )

        return "\\n\\n".join(cards)

    html = HTML_TEMPLATE.replace(
        HTML_ORIGINAL_PLACEHOLDER,
        render_emails(original_emails)
    )

    html = html.replace(
        HTML_UPDATED_PLACEHOLDER,
        render_emails(updated_emails)
    )

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"  {len(original_emails)} original email(s) generated.")
    print(f"  {len(updated_emails)} updated email(s) generated.")
    print(f"  HTML written to '{html_file}'.")
    print()


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================
#
# SYSTEM_PROMPT         Your sales persona and the rules the AI must follow.
#                       Include the "never invent data" constraint here.
#
# USER_PROMPT_TEMPLATE  The request template for each client.
#                       {client_profile} is replaced automatically
#                       with the actual profile text from clients.txt.
#
# Reminder: temperature is 0.4 — consistent and professional.
#           You have 50 free API calls per day.
#           3 clients = 3 API calls. Write your prompts carefully.
# ============================================================

SYSTEM_PROMPT = """
You are a professional sales representative at a software company.

Your task is to write short, personalized outreach emails
based on the client profiles provided.

Rules:
- Use only information explicitly provided in the profile.
- Never invent facts, company details, problems, or achievements.
- Reference at least 2 specific details when available.
- Adapt each email to the client's industry and actual pain points.
- Make every email genuinely different and relevant to its recipient.
- If information is incomplete, do not guess or fabricate details.
- Write 5 to 8 lines.
- Use a professional, natural, conversational tone.
- End with a clear and relevant call to action.
"""

UPDATED_SYSTEM_PROMPT = """
You are a professional sales representative at a software company.

Your task is to write short, personalized outreach emails
based on the client profiles provided.

Rules:
- Use only information explicitly provided in the profile.
- Never invent facts, company details, problems, or achievements.
- Reference at least 2 specific details when available.
- Adapt each email to the client's industry and actual pain points.
- Make every email genuinely different and relevant to its recipient.
- If information is incomplete, do not guess or fabricate details.

Data uncertainty rules:
- Client information may be outdated or may no longer reflect
  the prospect's current role, responsibilities, or situation.
- Do not present potentially outdated information as confirmed fact.
- Refer to uncertain details naturally using tentative language.
- Invite the prospect to confirm whether the situation is still relevant.
- Do not apologize or include explicit disclaimers.
- Never invent updated information.
- If the profile contains unknown fields, write an exploratory email
  without pretending to know the client's needs.

Email rules:
- Write 5 to 8 lines.
- Use a professional, natural, conversational tone.
- End with a clear and relevant call to action.
"""

USER_PROMPT_TEMPLATE = """
Here is the client profile:

{client_profile}

Write a personalized outreach email for this client.
Reference at least 2 specific details when available.
Use only the information provided.
Do not invent missing information.
"""


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    clients = load_clients()
    print(f"\\n  Found {len(clients)} client profile(s) in '{CLIENTS_FILE}'.")

    if len(clients) != 3:
        print("  [ERROR] Exercise 03 requires exactly 3 client profiles.")
        sys.exit(1)

    original_emails = []
    updated_emails = []

    for i, client in enumerate(clients, start=1):
        print(f"\\n  Processing Client {i} - Original Version...")
        user_prompt = USER_PROMPT_TEMPLATE.format(client_profile=client)
        original_email = call_ai(SYSTEM_PROMPT, user_prompt)
        original_emails.append(original_email)

    for i, client in enumerate(clients, start=1):
        print(f"\\n  Processing Client {i} - Updated Version...")
        user_prompt = USER_PROMPT_TEMPLATE.format(client_profile=client)
        updated_email = call_ai(UPDATED_SYSTEM_PROMPT, user_prompt)
        updated_emails.append(updated_email)

    generate_html(original_emails, updated_emails)
