import os
import re
import sys
import json
import html
import webbrowser
import urllib.request
import urllib.error
import markdown

# ============================================================
# Configuration
# ============================================================

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "qwen/qwen3.8-27b"
TEMPERATURE = 0.5
MAX_TOKENS = 2500

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE = os.path.join(SCRIPT_DIR, "dashboard", "index.html")
TOOL_SECTION = "TOOL_02_OUTPUT"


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
            "User-Agent": "Project-Planner/1.0",
        },
    )

    print("\nSending project information to AI...")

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
    os.makedirs(os.path.dirname(HTML_OUTPUT_FILE), exist_ok=True)

    start_tag = f"<!-- {TOOL_SECTION}_START -->"
    end_tag = f"<!-- {TOOL_SECTION}_END -->"

    if not os.path.exists(HTML_OUTPUT_FILE):
        print("[ERROR] Dashboard file not found.")
        sys.exit(1)

    with open(HTML_OUTPUT_FILE, "r", encoding="utf-8") as f:
        page = f.read()

    if start_tag not in page or end_tag not in page:
        print("[ERROR] Project Planner dashboard markers are missing.")
        print("The existing dashboard has not been modified.")
        sys.exit(1)

    safe_content = html.escape(content, quote=False)

    formatted = markdown.markdown(
        safe_content,
        extensions=["extra", "sane_lists"]
    )

    replacement = (
        start_tag + '\n'
        + '<section class="project-planner-section">'
        + '<h2>Project Planner</h2>'
        + '<main class="result-card"><article class="result">'
        + formatted
        + '</article></main>'
        + '</section>\n'
        + end_tag
    )

    page = re.sub(
        rf"{re.escape(start_tag)}.*?{re.escape(end_tag)}",
        lambda match: replacement,
        page,
        flags=re.DOTALL,
    )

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
You are a professional Project Planning Assistant.

Your task is to transform project ideas into clear,
realistic, structured, and actionable project plans.

Follow these rules strictly:

1. Use the information explicitly provided by the user.
2. Do not invent project requirements, team members,
   available resources, tools, or budget.
3. Clearly identify missing information.
4. If you make an assumption to provide an estimate,
   label it clearly as an assumption.
5. Break large tasks into smaller, manageable tasks.
6. Consider the deadline, team capacity, budget,
   and limitations provided by the user.
7. Provide realistic duration estimates, not guarantees.
8. If no deadline is provided, suggest a relative
   timeline and clearly state that it is an estimate.
9. If team information is missing, do not assume
   a specific team size or assign tasks to invented people.
10. Identify dependencies between important tasks.
11. Identify potential risks and practical ways
    to reduce them.
12. Use simple, professional, and clear language.
13. Support both Arabic and English.

Generate these sections:

1. Project Overview:
   - Project name.
   - Project summary.
   - Project category.
   - Main goal.

2. Project Objectives:
   - Clear and specific objectives.

3. Project Phases and Tasks:
   - Organize the project into logical phases.
   - Divide each phase into manageable tasks.
   - Explain the purpose of each task.
   - Estimate the duration of each task.
   - Identify dependencies where relevant.

4. Suggested Timeline:
   - Present the phases in chronological order.
   - Consider the provided deadline.
   - Explain any assumptions behind the estimates.

5. Required Resources:
   - List only resources provided by the user.
   - Suggest additional tools separately as recommendations.
   - Do not claim that suggested resources are available.

6. Team Responsibilities:
   - Use the provided team information only.
   - If team details are missing, explain that responsibilities
     should be assigned after team capacity is known.

7. Potential Challenges and Risks:
   - Identify realistic project risks.
   - Suggest practical mitigation strategies.

8. Final Recommendations:
   - Identify the next steps.
   - Highlight missing information that needs clarification.

Keep the plan organized with clear headings and lists.
Never guarantee completion dates when information is insufficient.
"""


# ============================================================
# Collect Project Information
# ============================================================

def collect_information() -> dict:
    print("\n==========================================")
    print("             PROJECT PLANNER")
    print("==========================================")
    print("Leave unavailable fields empty.")
    print("For the project description, press Enter twice when done.\n")

    information = {}

    information["Project Name"] = input("Project Name: ").strip()

    print("\nProject Idea and Description:")
    print("(Press Enter twice when finished.)")

    lines = []
    previous_empty = False

    while True:
        try:
            line = input()
            if line == "" and previous_empty:
                break
            previous_empty = (line == "")
            lines.append(line)
        except EOFError:
            break

    information["Project Idea and Description"] = "\n".join(lines).strip()

    fields = [
        "Main Project Goal",
        "Project Type or Category",
        "Expected Deadline",
        "Available Team Members",
        "Available Resources and Tools",
        "Budget",
        "Other Limitations",
    ]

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
Create a complete and practical project plan using
the following information:

{json.dumps(information, ensure_ascii=False, indent=2)}

Output language: {information["Preferred Language"]}

Important:
- Use only the provided project information.
- Do not invent requirements or available resources.
- Clearly label estimates and assumptions.
- Consider the deadline, team, budget, and limitations.
- Identify missing information.
- Follow all system instructions.
"""

    result = call_ai(SYSTEM_PROMPT, user_prompt)

    print("\n==========================================")
    print("          GENERATED PROJECT PLAN")
    print("==========================================\n")
    print(result)

    inject_into_dashboard(result)

    print("\nTool 02 completed successfully.")
