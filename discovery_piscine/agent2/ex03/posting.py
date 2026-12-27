"""
posting.py
----------
Base script for Agentic 2x0 - Two Minds, One Voice

This script:
  1. Loads your API key from the .env file
  2. Reads job briefs from jobs.txt
  3. Sends each brief to the AI with your combined prompts
  4. Injects the results into index.html as job postings

Unlike profile.py from the previous project, this script has THREE sections
to fill in: a system prompt, a style reference, and a user prompt.

Your only task: fill in those three sections below.
Do not modify anything else unless you know what you are doing.

Usage:
    python3 posting.py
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

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE = 0.3
MAX_TOKENS = 700

SCRIPT_DIR            = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE      = os.path.join(SCRIPT_DIR, "index.html")
HTML_JOBS_PLACEHOLDER = "<!-- JOB_POSTINGS -->"
JOBS_FILE             = os.path.join(SCRIPT_DIR, "jobs.txt")
JOB_SEPARATOR         = "---"

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Job Postings</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Communications</p>
            <h1 class="publication-name">We're Hiring</h1>
            <p class="publication-tagline">Come build something worth building.</p>
        </div>
    </header>

    <main class="container">
        <div class="postings-list">
            <!-- JOB_POSTINGS -->
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 2x0 &mdash; Two Minds, One Voice &mdash; Discovery Piscine AI</p>
    </footer>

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

    Note: temperature is set to 0.3 here — a balance between
    the creativity needed for engaging copy (higher temp)
    and the consistency needed for structured output (lower temp).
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
# Read job briefs from file
# ============================================================

def load_jobs(filepath: str = JOBS_FILE) -> list:
    """
    Read job briefs from a text file.
    Briefs are separated by '---' on its own line.
    Returns a list of brief strings.
    """
    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print(f"  Make sure '{filepath}' is in the same folder as posting.py.")
        print(f"  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Split only on '---' that stands alone on its own line; ignore comment lines
    raw_chunks = re.split(r'^---$', content, flags=re.MULTILINE)
    jobs = []
    for chunk in raw_chunks:
        clean_lines = [l for l in chunk.split('\n') if not l.strip().startswith('#')]
        clean = '\n'.join(clean_lines).strip()
        if clean:
            jobs.append(clean)

    if not jobs:
        print(f"  [ERROR] No job briefs found in '{filepath}'.")
        sys.exit(1)

    return jobs


# ============================================================
# Generate index.html
# ============================================================


def generate_html(postings: list, html_file: str = HTML_OUTPUT_FILE) -> None:
    """
    Regenerate index.html from English and Arabic job postings.
    Converts Markdown headings, lists, and inline formatting into HTML.
    """
    import html
    import re

    def format_inline(text):
        text = html.escape(text)
        text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
        return text

    def format_posting(content):
        lines = content.splitlines()
        output = []
        in_list = False
        first_heading = True
        paragraph = []

        def close_list():
            nonlocal in_list
            if in_list:
                output.append('            </ul>')
                in_list = False

        def flush_paragraph():
            if paragraph:
                output.append(
                    '            <p>' +
                    ' '.join(format_inline(line) for line in paragraph) +
                    '</p>'
                )
                paragraph.clear()

        for line in lines:
            line = line.strip()

            if not line:
                flush_paragraph()
                close_list()
                continue

            # Ignore Markdown horizontal separators
            if re.fullmatch(r'-{3,}', line):
                flush_paragraph()
                close_list()
                continue

            # Convert Markdown headings (#, ##, ###)
            heading_match = re.match(r'^(#{1,3})\s+(.+)$', line)
            if heading_match:
                flush_paragraph()
                close_list()
                heading = format_inline(heading_match.group(2))

                if first_heading:
                    output.append(f'            <h2>{heading}</h2>')
                    first_heading = False
                else:
                    output.append(f'            <h3>{heading}</h3>')

            # Bold-only lines become headings
            elif re.fullmatch(r'\*\*.+\*\*', line):
                flush_paragraph()
                close_list()
                heading = format_inline(line[2:-2])

                if first_heading:
                    output.append(f'            <h2>{heading}</h2>')
                    first_heading = False
                else:
                    output.append(f'            <h3>{heading}</h3>')

            # Convert bullet points into HTML list items
            elif re.match(r'^[-*]\s+', line):
                flush_paragraph()

                if not in_list:
                    output.append('            <ul>')
                    in_list = True

                item = re.sub(r'^[-*]\s+', '', line)
                output.append(
                    f'                <li>{format_inline(item)}</li>'
                )

            else:
                close_list()
                paragraph.append(line)

        flush_paragraph()
        close_list()

        return '\n'.join(output)

    html_postings = []

    for i, posting in enumerate(postings, start=1):
        language = posting["language"]
        content = posting["content"]
        formatted_content = format_posting(content)

        html_postings.append(
            f'        <div class="posting">\n'
            f'            <div class="posting-number">Position {i} — {language}</div>\n'
            f'{formatted_content}\n'
            f'        </div>'
        )

    all_postings = "\n\n".join(html_postings)
    html_content = HTML_TEMPLATE.replace(
        HTML_JOBS_PLACEHOLDER, all_postings
    )

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"  {len(postings)} posting(s) written to '{html_file}'.")
    print(f"  Open '{html_file}' in your browser to see the results.")
    print()


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================
#
# This script has THREE sections to fill in:
#
# SYSTEM_PROMPT      The rules the AI must follow: structure constraints
#                    from your HR SKILLS.md and your hierarchy instruction
#                    (which takes priority when style and structure conflict).
#
# STYLE_REFERENCE    Paste the most relevant part of your journalist
#                    SKILLS.md here — your bio, persona description, or
#                    the system prompt you used in the first project.
#                    This excerpt is added directly to the system prompt,
#                    giving the AI a concrete example to model from.
#
# USER_PROMPT_TEMPLATE  The actual request for each job brief.
#                    Like in the previous project, {job_brief} is replaced
#                    automatically with each brief at runtime.
#
# Reminder: temperature is 0.3 — balanced between style and structure.
#           You have 50 free API calls per day.
# ============================================================


SYSTEM_PROMPT = """
You are a professional HR communications specialist
responsible for creating accurate and engaging job postings.

Every job posting must follow this structure:

1. A clear and compelling job title.
2. A company and opportunity introduction of no more than 2 sentences.
3. A clearly organized requirements section.
4. A separate nice-to-have section for optional qualifications.
5. A job details section containing all available information.
6. A closing sentence encouraging suitable candidates to apply.

Instruction hierarchy:
HR structure and essential job information have the highest priority.
Accuracy, completeness, and clear organization must always come
before journalistic writing style.

The journalist's style may improve clarity and engagement,
but must never remove, change, or weaken required information.

Use only facts explicitly provided in the job brief.
Never invent company details, responsibilities, benefits,
qualifications, or employment conditions.

Preserve all required and optional qualifications.
Clearly distinguish required qualifications from nice-to-have qualifications.

Write in a professional, informative, concise, and engaging tone.
"""


STYLE_REFERENCE = """
Journalist Persona: Adam Carter

Adam Carter is a technology journalist specializing in Artificial
Intelligence and Emerging Technologies.

He writes for The Future Tech Journal, a digital publication focused
on artificial intelligence, technology, and innovation.

He has five years of experience covering AI and emerging technologies.
He specializes in explaining complex topics in a simple and accessible
way for general readers.

His writing style is analytical, clear, informative, and objective.

Apply these qualities to job postings by presenting information clearly,
providing useful context, and making the opportunity engaging without
using exaggerated claims or unnecessary language.
""" 

USER_PROMPT_TEMPLATE = """
Create a complete job posting in {language} using the following job brief:

{job_brief}

Instructions:
- Write the entire posting in {language}.
- Follow the exact structure defined in the system instructions.
- Include every important detail from the job brief.
- Keep required and optional qualifications in separate sections.
- Present the job details in an organized and easy-to-scan format.
- Use Adam Carter's clear, analytical, and informative writing style.
- Make the opportunity engaging without exaggerating or inventing facts.
- Do not add responsibilities, benefits, company details, or requirements
  that are not explicitly stated in the job brief.
- Keep the same professional company voice in both language versions.
- For Arabic, use clear and natural Modern Standard Arabic.

Return only the finished job posting, without explaining your translation.
""" 


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    jobs = load_jobs()
    print(f"\n  Found {len(jobs)} job brief(s) in '{JOBS_FILE}'.")

    full_system_prompt = (
        SYSTEM_PROMPT.strip()
        + "\n\nStyle reference:\n"
        + STYLE_REFERENCE.strip()
    )

    results = []
    languages = ["English", "Arabic"]

    for i, job in enumerate(jobs, start=1):
        print(f"\n  Processing job {i}/{len(jobs)}...")

        for language in languages:
            print(f"  Generating {language} version...")

            user_prompt = USER_PROMPT_TEMPLATE.format(
                job_brief=job,
                language=language
            )

            result = call_ai(full_system_prompt, user_prompt)

            results.append({
                "language": language,
                "content": result
            })

    print()
    generate_html(results)
