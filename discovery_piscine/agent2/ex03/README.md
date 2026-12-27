# Exercise 03 – Publish It

## Objective

The goal of this exercise is to generate job postings in two languages, English and Arabic, while maintaining a consistent professional company voice and the same job posting structure.

## Implementation

The solution builds on Exercise 02 and uses the same HR and journalist personas.

### 1. SYSTEM_PROMPT

The system prompt maintains the required job posting structure and instruction hierarchy.

It ensures that:
- HR structure and essential job information have the highest priority.
- Accuracy and completeness are maintained.
- Required and optional qualifications remain separate.
- The AI uses only facts provided in the job brief.
- The journalist's writing style improves clarity without changing essential information.

### 2. STYLE_REFERENCE

The journalist persona Adam Carter is retained from the previous exercise.

His analytical, clear, informative, and objective writing style helps maintain a consistent professional tone in both languages.

### 3. USER_PROMPT_TEMPLATE

The user prompt was updated to support language selection through the `{language}` placeholder.

It instructs the AI to:
- Generate the complete posting in the selected language.
- Follow the same required structure.
- Preserve all job details and qualifications.
- Maintain the same professional company voice in both languages.
- Use clear and natural Modern Standard Arabic for Arabic postings.

### 4. Language Generation

The script uses:

`languages = ["English", "Arabic"]`

For each job brief, the AI generates one English version and one Arabic version.

With three job briefs, the system generates six job postings.

## AI Configuration

- **API:** Groq
- **Model:** `openai/gpt-oss-120b`
- **Temperature:** 0.3
- **Max Tokens:** 1200

## HTML Output

The generated postings are displayed in `index.html`.

The HTML generation function converts Markdown headings, lists, and inline formatting into HTML.

Each posting is labeled with its position and language.

## Result

The exercise successfully generates six job postings from three job briefs, with English and Arabic versions for each position.

The results demonstrate how language instructions can be added while preserving the same professional tone, structure, and essential job information.
