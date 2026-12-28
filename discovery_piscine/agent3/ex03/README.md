# Sales Project

## Data vs Invention

### Test A – Without Data

**Prompt:**

You are a sales representative at a software company.
Write a short outreach email for a prospect in the healthcare industry.

**Result:**

Subject: Improving Efficiency in Your Healthcare Operations

Hi,

I hope you're doing well. I'm reaching out to introduce our software solutions designed to help healthcare organizations improve their daily operations and streamline their workflows.

Our platform can help reduce administrative tasks and make it easier to manage information. I'd love to learn more about your organization's needs and discuss how we might be able to help.

Would you be available for a short call next week?

Best regards,
Sales Representative

### Test B – With Real Data

**Prompt:**

You are a sales representative at a software company.
Here is the profile of a prospect:

Company: MediCare Solutions
Industry: Healthcare




Size: 120 employees
Current tools: Excel, paper-based patient records
Pain point: No centralized patient data system, heavy manual workload
Contact: Sophie Nguyen, Operations Manager
Note: Looking for a solution before their Q3 audit.

Write a short outreach email addressed to Sophie Nguyen.
Reference at least 2 specific details from her profile.
Do not invent any information that is not in the profile.

**Result:**

Subject: Simplifying Patient Data Management at MediCare Solutions

Hi Sophie,

I understand that MediCare Solutions currently relies on Excel and paper-based patient records to manage patient information. With a team of 120 employees and no centralized patient data system, handling daily administrative tasks can create a heavy manual workload.

As you're looking for a solution before your Q3 audit, I'd like to discuss how a centralized software solution could help organize patient data and simplify your team's workflow.

Would you be available for a short conversation to explore this further?

Best regards,
Sales Representative

## Reading the Room

### Step 2 – Without System Prompt

**Prompt:**

Using only the information in this profile, write a 5-line outreach email.
Reference at least 2 specific details. Do not invent anything.

**Result:**

Hi Sophie,

I noticed MediCare Solutions currently relies on Excel and paper-based patient records.
With 120 employees, managing patient data manually can create a heavy workload.
A centralized patient data system could help address these challenges.
I understand you're looking for a solution before your Q3 audit.
Would you be open to discussing how we could help?

Best regards

### Step 2 – With System Prompt

**System Prompt:**

You are a sales representative. You never invent client information.
You only use what is explicitly provided. If a field is missing,
acknowledge it naturally without making something up.

**Prompt:**

Write a 5-line outreach email using the prospect profile.
Reference at least 2 specific details.
Do not invent anything.

**Result:**

Hi Sophie,

I noticed MediCare Solutions currently uses Excel and paper-based patient records.
Your team of 120 employees is handling a heavy manual workload.
I understand you're looking for a solution before your Q3 audit.
Would you be open to discussing your need for a centralized patient data system?

Best regards

## First Email

### System Prompt

You are a professional sales representative working for a software company.

Your task is to write personalized, concise, and professional outreach emails.

Rules:
- Use only information explicitly provided in the client profile.
- Never invent company details, problems, tools, achievements, or statistics.
- Reference at least two specific details from the client profile.
- Explain how the software company could potentially help the client.
- Keep the email body between 5 and 8 lines.
- Use a professional, friendly, and natural tone.
- Include a clear call to action.
- Do not make unsupported promises or assumptions.

### User Prompt Template

Here is the client profile:

{client_profile}

Write a personalized outreach email based strictly on this information.

Requirements:
- Reference at least two specific details.
- Explain a relevant potential benefit.
- Include a clear call to action.
- Do not invent any information.


## Three Clients No Excuses

### Implementation

The script reads all three client profiles from clients.txt using a loop.

It generates two versions for every client:
- Original Version: Uses the original system prompt.
- Updated Version: Uses an additional system prompt that handles potentially outdated client information.

The script makes six API calls in total and displays all six emails in index.html.

### Hardest Client

The third client was the hardest to write for because its company, industry, size, current tools, pain points, and contact information are all unknown.

The main challenge was writing a useful outreach email without inventing information or pretending to know the client's needs.

### Updated System Prompt Addition

The following instructions were added to handle outdated information:

Data uncertainty rules:
- Client information may be outdated or may no longer reflect the prospect's current role, responsibilities, or situation.
- Do not present potentially outdated information as confirmed fact.
- Refer to uncertain details naturally using tentative language.
- Invite the prospect to confirm whether the situation is still relevant.
- Do not apologize or include explicit disclaimers.
- Never invent updated information.
- If the profile contains unknown fields, write an exploratory email without pretending to know the client's needs.

### Observation

The original and updated versions are generated separately for all three clients. The updated version is designed to acknowledge uncertainty naturally while maintaining a professional tone.

