
import os
import re
import sys
import json
import html
import webbrowser
import urllib.request
import urllib.error

# ============================================================
# Configuration
# ============================================================

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "qwen/qwen3.8-27b"
TEMPERATURE = 0.5
MAX_TOKENS = 2500

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE = os.path.join(SCRIPT_DIR, "dashboard", "index.html")
TOOL_SECTION = "TOOL_01_OUTPUT"


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)

    candidates = [
        os.path.join(script_dir, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    filepath = next((p for p in candidates if os.path.exists(p)), None)

    if filepath is None:
        print("\n[ERROR] .env file not found.\n")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    key = os.environ.get("GROQ_API_KEY", "").strip()

    if not key or key == "your_key_here":
        print("\n[ERROR] Invalid or missing GROQ_API_KEY.\n")
        sys.exit(1)

    return key


# ============================================================
# Call the AI
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    api_key = get_api_key()

    payload = json.dumps({
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }).encode("utf-8")

    request = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "CV-LinkedIn-Assistant/1.0",
        },
    )

    print("\nSending your information to AI...")

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
            result = data["choices"][0]["message"]["content"].strip()

    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"\n[ERROR] HTTP {e.code}: {body}\n")
        sys.exit(1)

    except OSError as e:
        print(f"\n[ERROR] Connection failed: {e}\n")
        sys.exit(1)

    print("Response received.\n")
    return result


# ============================================================
# Inject output into dashboard
# ============================================================


def inject_into_dashboard(content: str) -> None:
    import markdown

    os.makedirs(os.path.dirname(HTML_OUTPUT_FILE), exist_ok=True)

    start_tag = f"<!-- {TOOL_SECTION}_START -->"
    end_tag = f"<!-- {TOOL_SECTION}_END -->"

    if os.path.exists(HTML_OUTPUT_FILE):
        with open(HTML_OUTPUT_FILE, "r", encoding="utf-8") as f:
            page = f.read()

        if start_tag not in page or end_tag not in page:
            print("[ERROR] Dashboard markers are missing.")
            sys.exit(1)
    else:
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CV and LinkedIn Assistant</title>
</head>
<body>
<h1>CV and LinkedIn Assistant</h1>
{start_tag}
{end_tag}
</body>
</html>"""

    safe_content = html.escape(content, quote=False)
    formatted = markdown.markdown(
        safe_content,
        extensions=["extra", "sane_lists"]
    )

    replacement = (
        start_tag + '\n'
        + '<main class="result-card"><article class="result">'
        + formatted
        + '</article></main>\n'
        + end_tag
    )

    page = re.sub(
        rf"{re.escape(start_tag)}.*?{re.escape(end_tag)}",
        lambda match: replacement,
        page,
        flags=re.DOTALL,
    )

    style = """
<style>
* { box-sizing: border-box; }

body {
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #263445;
    max-width: 1050px;
    margin: 0 auto;
    padding: 35px 22px;
    line-height: 1.8;
}

h1 {
    color: #17324d;
    text-align: center;
    font-size: 32px;
    margin-bottom: 30px;
}

.result-card {
    background: white;
    padding: 40px;
    border-radius: 14px;
    box-shadow: 0 5px 25px rgba(0,0,0,0.07);
}

.result h2 {
    color: #173d60;
    font-size: 25px;
    border-bottom: 2px solid #dce6ef;
    padding-bottom: 10px;
    margin-top: 35px;
}

.result h3 {
    color: #25618b;
    font-size: 19px;
    margin-top: 25px;
}

.result p { margin: 12px 0; }
.result li { margin-bottom: 7px; }
.result ul, .result ol { padding-left: 28px; }

.result strong { color: #173d60; }

.result hr {
    border: none;
    border-top: 1px solid #e2e8f0;
    margin: 25px 0;
}

@media (max-width: 600px) {
    body { padding: 15px 10px; }
    .result-card { padding: 20px; }
    h1 { font-size: 25px; }
}
</style>
"""

    if re.search(r"<style.*?</style>", page, flags=re.DOTALL):
        page = re.sub(
            r"<style.*?</style>",
            lambda match: style,
            page,
            count=1,
            flags=re.DOTALL
        )
    else:
        page = page.replace("</head>", style + "\n</head>")

    with open(HTML_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(page)

    print(f"Output saved to {HTML_OUTPUT_FILE}")

    webbrowser.open(
        "file:///" + HTML_OUTPUT_FILE.replace("\\", "/")
    )


# ============================================================
# System Prompt
# ============================================================

SYSTEM_PROMPT = """
You are a professional CV and LinkedIn assistant.

Your task is to help users create professional CVs and
improve their LinkedIn profiles for job applications.

Follow these rules strictly:

1. Use only information explicitly provided by the user.
2. Never invent education, work experience, skills,
   certifications, achievements, or qualifications.
3. Never exaggerate the user's abilities or experience.
4. Identify missing information instead of guessing.
5. Adapt the CV to the target job when a job description
   is provided.
6. Keep the language professional, clear, and easy to understand.
7. Remove irrelevant information.
8. Support both Arabic and English.

Generate these sections:

1. Professional CV:
   - Contact Information
   - Professional Summary
   - Education
   - Work Experience
   - Technical and Soft Skills
   - Projects and Achievements
   - Certifications

2. LinkedIn Profile:
   - Professional Headline
   - About Section
   - Relevant Skills

3. CV Improvement Suggestions:
   - Suggestions related to the target job.
   - Missing information.
   - Skills the user may need to develop.

If information for a section is missing, state that clearly.
Never present suggestions as existing qualifications.
Return a complete and organized result.
"""


# ============================================================
# Collect User Information
# ============================================================

def collect_information() -> dict:
    print("\n==========================================")
    print("       CV & LINKEDIN ASSISTANT")
    print("==========================================")
    print("Leave any unavailable field empty.\n")

    fields = [
        "Full Name",
        "Contact Information",
        "Education",
        "Work Experience",
        "Technical Skills",
        "Soft Skills",
        "Projects",
        "Achievements",
        "Certifications",
        "Target Job",
        "Job Description",
    ]

    information = {}

    for field in fields:
        information[field] = input(f"{field}: ").strip()

    print("\nPreferred output language:")
    print("1. English")
    print("2. Arabic")

    language = input("Choose 1 or 2: ").strip()

    information["Preferred Language"] = (
        "Arabic" if language == "2" else "English"
    )

    return information


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    information = collect_information()

    user_prompt = f"""
Create a professional CV and LinkedIn profile using
the following information:

{json.dumps(information, ensure_ascii=False, indent=2)}

Output language: {information["Preferred Language"]}

Important:
- Use only the provided information.
- Do not invent missing details.
- Adapt the CV to the target job.
- Identify missing information.
- Follow all system instructions.
"""

    result = call_ai(SYSTEM_PROMPT, user_prompt)

    print("\n==========================================")
    print("GENERATED CV AND LINKEDIN PROFILE")
    print("==========================================\n")
    print(result)

    inject_into_dashboard(result)

    print("\nTool 01 completed successfully.")
