# Exercise 03: Three Profiles, One Format

## Format Robustness

### 1. Which candidate broke your format and what happened?

Candidate 3 challenged the format because the profile contained no actual candidate information. Without clear instructions, the AI could have invented details or returned an inconsistent summary.

### 2. How did you handle the incomplete profile?

I updated the system prompts to handle missing information explicitly. In the labeled version, missing fields are marked as "Not provided", and the verdict explains that the candidate cannot be assessed. In the prose version, the summary clearly states that the information is unavailable and that the candidate cannot be assessed.

### 3. How did you adapt your system prompt for the prose version?

I kept the same information and evaluation rules but changed the output format. I removed field labels, headings, and bullet points, and instructed the AI to write complete, natural sentences in paragraph form.

This keeps the summaries consistent while following the new requirement for plain prose.