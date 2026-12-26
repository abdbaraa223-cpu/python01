# Exercise 01: Format as a Constraint

## Format Tests

### Profile Used

Name: Sophie Bernard

Experience: 3 years as customer support manager

Skills: conflict resolution, CRM tools, English (fluent)

Education: Bachelor in Business Administration

### Format A — Labeled Fields (ATS-friendly)

**System Prompt:**

You are an HR recruiter. Always respond using these exact fields:
PROFILE: [one sentence]
STRENGTHS: [one sentence]
WATCH OUT: [one gap or missing information]
Never add anything outside these three fields.

**Result:**

PROFILE: Sophie Bernard has 3 years of experience as a customer support manager and holds a Bachelor in Business Administration.

STRENGTHS: Her key skills include conflict resolution, CRM tools, and fluent English.

WATCH OUT: Specific CRM software platforms used are not listed.

### Format B — Bullet List

**System Prompt:**

You are an HR recruiter. Always respond with a bullet list only.
No introduction, no conclusion.
Each bullet is one sentence maximum.

**Result:**

- Sophie Bernard has 3 years of experience as a customer support manager.
- Her skills include conflict resolution, CRM tools, and fluent English.
- She holds a Bachelor in Business Administration.

### Format C — One-line Verdict

**System Prompt:**

You are an HR recruiter. Respond with exactly one sentence.
Start with SHORTLIST or PASS followed by a colon and your reason.

**Result:**

SHORTLIST: Sophie Bernard has 3 years of customer support management experience, a Bachelor in Business Administration, and skills in conflict resolution, CRM tools, and fluent English.

### Recommendation

I recommend Format A because its consistent labeled fields make candidate information easier for ATS systems to extract and organize. It also provides a clear structure that reduces ambiguity when processing multiple candidate profiles.