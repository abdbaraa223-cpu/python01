"""
article.py
----------
Exercise 03 — Front Page

This script:
  1. Loads your API key from the .env file
  2. Makes TWO API calls: one for the serious version, one for the satirical version
  3. Injects both results into index.html so both are visible side by side

Your only task: write your prompts in the sections marked below.
Do not modify anything else unless you know what you are doing.

Usage:
    python3 article.py
"""

import os
import sys

import json
import urllib.request
import urllib.error


# ============================================================
# Configuration
# ============================================================

GROQ_URL   = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"

# Controls how creative the AI response is.
# 0.0 = very predictable, 1.0 = very creative. 0.7 is a good default.
TEMPERATURE = 1

# Maximum number of tokens (words) in the response.
# Increased compared to ex02 because we need full articles, not just intros.
MAX_TOKENS = 1200

# HTML output settings
HTML_OUTPUT_FILE      = "discovery_piscine/agent0/ex03/index.html"
PLACEHOLDER_SERIOUS   = "<!-- AI_OUTPUT_SERIOUS -->"
PLACEHOLDER_SATIRICAL = "<!-- AI_OUTPUT_SATIRICAL -->"

# This template displays both article versions side by side.
# Do not modify this section unless you want to change the layout.
HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Newsroom — Front Page</title>
    <link rel="stylesheet" href="style.css">
    <style>
        .editions-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            max-width: 1200px;
            margin: 2rem auto;
            padding: 0 1rem;
        }
        .edition-label {
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #888;
            margin-bottom: 0.5rem;
        }
        @media (max-width: 768px) {
            .editions-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>

    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">AI-Generated Press</p>
            <h1 class="publication-name">The Newsroom</h1>
            <p class="publication-tagline">Powered by prompts. Written by you.</p>
        </div>
    </header>

    <div class="editions-grid">

        <article class="article-card">
            <div class="article-meta">
                <span class="article-section">Breaking News</span>
                <span class="article-date" id="article-date-serious"></span>
            </div>
            <p class="edition-label">Serious Edition</p>
            <div class="article-body">
                <!-- AI_OUTPUT_SERIOUS -->
            </div>
        </article>

        <article class="article-card">
            <div class="article-meta">
                <span class="article-section">Satirical Section</span>
                <span class="article-date" id="article-date-satirical"></span>
            </div>
            <p class="edition-label">Satirical Edition</p>
            <div class="article-body">
                <!-- AI_OUTPUT_SATIRICAL -->
            </div>
        </article>

    </div>

    <footer class="site-footer">
        <p>Agentic 0x0 &mdash; Hello, World! &mdash; Discovery Piscine AI</p>
    </footer>

    <script>
        const opts = { weekday: "long", year: "numeric", month: "long", day: "numeric" };
        const dateStr = new Date().toLocaleDateString("en-GB", opts);
        document.getElementById("article-date-serious").textContent   = dateStr;
        document.getElementById("article-date-satirical").textContent = dateStr;
    </script>

</body>
</html>
"""


# ============================================================
# Load .env file
# ============================================================

def load_env() -> None:
    """
    Read key=value pairs from a .env file and inject them into os.environ.
    Looks for .env in the script's directory first, then in its parent directory.
    Skips blank lines and lines starting with #.
    """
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
        print("  If you need help setting this up, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                print(f"  [WARNING] .env line {line_number} is not a valid key=value pair. Skipping.")
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    """
    Read and validate the Groq API key from environment variables.
    Exits with a helpful message if the key is missing or still a placeholder.
    """
    key = os.environ.get("GROQ_API_KEY", "").strip()

    if not key:
        print()
        print("  [ERROR] GROQ_API_KEY is not set.")
        print()
        print("  Open the .env file and make sure it contains:")
        print("    GROQ_API_KEY=your_actual_key")
        print()
        print("  Need help? Ask a member of the organisation.")
        print()
        sys.exit(1)

    if key == "your_key_here":
        print()
        print("  [ERROR] You are still using the placeholder API key.")
        print()
        print("  Open the .env file and replace 'your_key_here' with your real key.")
        print()
        print("  To get a free key:")
        print("    1. Go to https://console.groq.com")
        print("    2. Create a free account (no credit card needed).")
        print("    3. Go to 'API Keys' and generate a new key.")
        print()
        sys.exit(1)

    return key


# ============================================================
# Groq API call
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """
    Send prompts to an AI model via Groq and return the response as a string.

    Parameters:
        system_prompt  Defines who the AI is and the rules it must follow.
                       Sent once before the conversation. Never shown to the user.
        user_prompt    The actual request: what you want the AI to write or do.

    Returns:
        The AI response as a plain string.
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
# Inject result into index.html
# ============================================================

def inject_into_html(content: str, placeholder: str, html_file: str = HTML_OUTPUT_FILE) -> None:
    """
    Inject generated HTML into the existing page without adding
    unnecessary paragraph or article-body wrappers.
    """
    with open(html_file, "r", encoding="utf-8") as f:
        html = f.read()

    content = content.strip()
    opening_tag = '<div class="article-body">'

    if content.startswith(opening_tag) and content.endswith("</div>"):
        content = content[len(opening_tag):-len("</div>")].strip()

    if placeholder not in html:
        raise ValueError(f"Placeholder not found: {placeholder}")

    html = html.replace(placeholder, content, 1)

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"  Result injected into '{html_file}'.")
    print()


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================
#
# SYSTEM_PROMPT         Defines who the AI is. Use the same journalist persona
#                       from Exercise 02, or refine it if you learned something.
#
# USER_PROMPT_SERIOUS   The request for the serious version of the full article.
#                       Ask for: title, introduction, body (3-4 paragraphs),
#                       and a closing quote from someone involved in the event.
#
# USER_PROMPT_SATIRICAL The same request, but ask for a dry, deadpan satirical tone.
#                       Keep all the same facts — only the tone changes.
#
# Reminder: this script makes 2 API calls (one per version).
#           Read your prompts carefully before running.
#           Fix them here first if the result is not what you expected.
# ============================================================

SYSTEM_PROMPT = """
You are Adam Carter, a technology journalist specializing in
Artificial Intelligence and Emerging Technologies for
The Future Tech Journal.

You have five years of experience covering artificial intelligence,
machine learning, emerging technologies, and their impact on society.

Your writing style is analytical, clear, informative, and objective.
You explain complex technical developments in simple language
that general readers can understand.

You focus on accuracy, balanced reporting, and meaningful analysis.
You avoid exaggerated claims, unsupported statistics, and unnecessary
technical jargon.

Your articles should present both the opportunities and challenges
of artificial intelligence while maintaining a professional
journalistic voice.
"""

USER_PROMPT_SERIOUS = """
Here is the event I want you to cover:

Artificial intelligence tools are becoming increasingly common
in university education. Many students use AI tools to understand
difficult topics, summarize information, and improve their academic
work. At the same time, universities are discussing how to use
these tools responsibly without affecting students' critical
thinking skills.

This development raises important questions about the future
of university education, the role of AI in learning, and the
importance of maintaining independent thinking.

Write a complete journalistic article about this topic.

Include:
- A punchy and specific journalistic title.
- An introduction of 2 to 3 sentences that attracts readers.
- A body of 3 to 4 short paragraphs explaining the benefits,
  challenges, and responsible use of AI in university education.
- A closing illustrative quote expressing a university student's
  perspective on using AI for learning.

Important:
The closing quote must be clearly identified as an illustrative
fictional example, not a real interview or verified statement.
Do not invent a person's name, university, statistics, research,
or specific events.
Do not present general observations as verified facts.

Tone: serious, analytical, informative, and objective.
Match Adam Carter's journalist persona exactly.

Write naturally and professionally for readers of
The Future Tech Journal.
"""

USER_PROMPT_SATIRICAL = """
Here is the same topic, to be rewritten as dry, deadpan satire:

Artificial intelligence tools are becoming increasingly common
in university education. Students use AI to understand difficult
topics, summarize information, and improve academic work.
Universities are discussing how to use these tools responsibly
while preserving students' critical thinking skills.

Write a complete journalistic article about the same topic
in a dry, deadpan satirical tone.

Include:
- A clever and satirical title.
- An introduction of 2 to 3 sentences using subtle irony.
- A body of 3 to 4 short paragraphs discussing the same benefits
  and challenges of AI in university education.
- A closing illustrative fictional quote expressing a student's
  perspective, clearly identified as fictional.

The satire should come from the writing style and framing only.
Keep the same facts and central ideas as the serious article.

Important:
- Do not invent statistics, research, universities, or real events.
- Do not attribute fictional statements to real people.
- Clearly identify the closing quote as illustrative and fictional.
- Avoid exaggerated comedy or offensive language.
- Maintain journalistic quality and readability.

Tone: dry, deadpan, subtly ironic, and intelligent.
"""

# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    # Always regenerate index.html from the template before injecting content.
    # This ensures both placeholders are present even when re-running the script.
    with open(HTML_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    print()
    print("  === Generating serious version (call 1 of 2) ===")
    serious_result = call_ai(SYSTEM_PROMPT, USER_PROMPT_SERIOUS)
    inject_into_html(serious_result, PLACEHOLDER_SERIOUS)

    print()
    print("  === Generating satirical version (call 2 of 2) ===")
    satirical_result = call_ai(SYSTEM_PROMPT, USER_PROMPT_SATIRICAL)
    inject_into_html(satirical_result, PLACEHOLDER_SATIRICAL)

    print()
    print(f"  Both versions injected. Open '{HTML_OUTPUT_FILE}' in your browser.")
    print()
