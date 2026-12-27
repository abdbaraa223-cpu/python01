# Exercise 02 – Job Posting Generator

## Objective

The goal of this exercise is to create an AI-powered job posting generator using Groq API. The system takes job briefs and generates professional, clear, and well-structured job advertisements.

## Implementation

The solution uses three main prompt components:

### 1. SYSTEM_PROMPT

Defines the rules and required structure of the job posting.

It instructs the AI to:
- Create a professional job title.
- Write an introduction of no more than two sentences.
- Organize requirements clearly.
- Separate required qualifications from nice-to-have qualifications.
- Include available job details.
- End with a sentence encouraging candidates to apply.

It also defines the instruction hierarchy, giving accuracy and required information higher priority than writing style.

### 2. STYLE_REFERENCE

Uses the journalist persona Adam Carter from the previous project.

His writing style is:
- Analytical
- Clear
- Informative
- Objective

The style reference helps maintain a consistent professional tone without changing essential job information.

### 3. USER_PROMPT_TEMPLATE

Provides the actual request to the AI.

The `{job_brief}` placeholder is automatically replaced with the job description loaded from `jobs.txt`.

## AI Configuration

- **API:** Groq
- **Model:** `openai/gpt-oss-120b`
- **Temperature:** 0.5
- **Max Tokens:** 1200

## Generated Output

The AI successfully generated a job posting for:

**Backend Developer – Infrastructure Team**

The generated posting includes:
- Job introduction
- Requirements
- Nice-to-have qualifications
- Job details
- Closing statement

## HTML Output

The generated job posting is displayed in `index.html` using the provided `style.css` stylesheet.

## Result

The exercise demonstrates how prompt engineering and instruction hierarchy can be used to generate structured and professional job postings while maintaining a consistent writing style.