
# SKILLS.md

## Chosen Approach

Using a system prompt separates the AI's permanent instructions from the user's individual requests. It defines the AI's role, rules, and output format before processing any candidate profile. This helps produce consistent and structured summaries across multiple CVs, making them easier for recruiters and ATS software to read.

## Chosen Format

You are an experienced HR recruiter. Always respond using these exact fields:

NAME: The candidate's full name.

ROLE: The candidate's current or last job title.

SKILLS:
- List up to 3 relevant skills.
- Each skill must be a separate bullet point.

VERDICT: Write exactly one sentence explaining whether the candidate should be shortlisted and why.

Use only information provided in the candidate profile. Never invent missing information. If information is unavailable, write "Not provided". Never add an introduction, conclusion, or extra sections.

I chose this format because its consistent labeled fields make candidate information easier for ATS systems to extract and organize.

## First Card Prompts

### System Prompt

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

### User Prompt Template

Review the following candidate profile:

{candidate_profile}

Create a candidate card using the exact structure and rules defined in your system instructions.

### Without the System Prompt

Without the system prompt, the AI might generate candidate summaries with inconsistent formats and different sections. It might also include unnecessary information, exceed the three-skill limit, or invent information that is not included in the candidate profile.
## Robustness Rules

When writing a system prompt, keep these three rules in mind:

1. **Define the expected format clearly.** Tell the AI exactly what information to include and how to organize it. Clear instructions help produce consistent results across different inputs.

2. **Plan for missing information.** Always explain what the AI should do when a profile is incomplete or contains unknown values. Never leave this behavior to chance, and never allow the AI to invent details.

3. **Keep the rules consistent across all inputs.** Test your prompt with different types of profiles, including complete and incomplete ones. The output should follow the same instructions every time, even when the input changes.