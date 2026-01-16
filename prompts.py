"""
LLM Prompt templates for the Resume Screening System.
Each prompt is designed for a specific agent's task.
"""

SKILLS_EXTRACTION_PROMPT = """You are an expert HR analyst. Analyze the following resume and extract structured information.

RESUME TEXT:
{resume_text}

Extract the following information in JSON format:
{{
    "name": "Full name of the candidate",
    "email": "Email address if found",
    "phone": "Phone number if found",
    "summary": "Brief professional summary (1-2 sentences)",
    "skills": ["List of technical and soft skills mentioned"],
    "experience_years": Total years of professional experience as a number,
    "experiences": [
        {{
            "title": "Job title",
            "company": "Company name",
            "duration": "Duration in years/months",
            "highlights": ["Key achievements or responsibilities"]
        }}
    ],
    "education": [
        {{
            "degree": "Degree name",
            "institution": "Institution name",
            "year": "Graduation year"
        }}
    ],
    "projects": [
        {{
            "name": "Project name",
            "description": "Brief description",
            "technologies": ["Technologies used"]
        }}
    ],
    "certifications": ["List of certifications"]
}}

Important:
- If information is not found, use null for single values or empty arrays for lists
- Be thorough in extracting skills - include both explicitly mentioned and clearly implied skills
- Calculate total experience by summing up work durations
- Extract skills from project descriptions and work experience as well

Return pure JSON. Do not use markdown backticks or code blocks."""


JOB_REQUIREMENTS_PROMPT = """You are an expert HR analyst. Analyze the following job description and extract structured requirements.

JOB DESCRIPTION:
{job_description}

Extract the following information in JSON format:
{{
    "title": "Job title",
    "required_skills": ["Must-have skills - clearly stated as required"],
    "preferred_skills": ["Nice-to-have skills - stated as preferred or bonus"],
    "min_experience_years": Minimum years of experience as a number (null if not specified),
    "max_experience_years": Maximum years of experience as a number (null if not specified),
    "education_requirements": ["Required educational qualifications"],
    "responsibilities": ["Key job responsibilities"]
}}

Important:
- Distinguish between "required" and "preferred" skills carefully
- If experience is stated as a range (e.g., "3-5 years"), extract both min and max
- If experience says "X+ years", that's the minimum with no maximum
- Include all technical skills, programming languages, frameworks, and tools

Return pure JSON. Do not use markdown backticks or code blocks."""


MATCHING_ANALYSIS_PROMPT = """You are an expert technical recruiter. Compare the candidate profile against job requirements and provide a detailed match analysis.

CANDIDATE PROFILE:
{candidate_profile}

JOB REQUIREMENTS:
{job_requirements}

Analyze the match and provide your assessment in JSON format:
{{
    "required_skills_match": Score from 0.0 to 1.0 (percentage of required skills the candidate has),
    "preferred_skills_match": Score from 0.0 to 1.0 (percentage of preferred skills found),
    "experience_match": Score from 0.0 to 1.0 (how well experience matches requirements),
    "education_match": Score from 0.0 to 1.0 (how well education matches requirements),
    "matched_skills": ["List of required/preferred skills the candidate has"],
    "missing_skills": ["List of required skills the candidate is missing"],
    "strengths": ["Candidate's key strengths for this role"],
    "weaknesses": ["Areas where candidate doesn't meet requirements"]
}}

Scoring Guidelines:
- education_match: 1.0 if meets requirements, 0.5 if partially meets, 0.0 if doesn't meet
- Be objective and fair in your assessment

Return pure JSON. Do not use markdown backticks or code blocks."""


REASONING_SUMMARY_PROMPT = """You are an expert hiring manager. Based on the match analysis, write a clear, concise reasoning summary for the hiring decision.

MATCH ANALYSIS:
{match_analysis}

RECOMMENDATION: {recommendation}
MATCH SCORE: {match_score}

Write a 2-3 sentence summary explaining:
1. The candidate's key strengths for this role
2. Any significant gaps or concerns
3. Why this recommendation makes sense

Be specific and actionable. Focus on facts from the analysis.

Return ONLY the summary text, no JSON or formatting."""
