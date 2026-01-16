"""
State definitions for the Resume Screening System.
Uses TypedDict for type safety and clear state management.
"""
from typing import TypedDict, List, Optional, Any
from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    """Structured representation of candidate information from resume."""
    name: Optional[str] = Field(default=None, description="Candidate's full name")
    email: Optional[str] = Field(default=None, description="Contact email")
    phone: Optional[str] = Field(default=None, description="Contact phone")
    summary: Optional[str] = Field(default=None, description="Professional summary")
    skills: List[str] = Field(default_factory=list, description="List of technical and soft skills")
    experience_years: Optional[float] = Field(default=None, description="Total years of experience")
    experiences: List[dict] = Field(default_factory=list, description="Work experience entries")
    education: List[dict] = Field(default_factory=list, description="Educational qualifications")
    projects: List[dict] = Field(default_factory=list, description="Notable projects")
    certifications: List[str] = Field(default_factory=list, description="Professional certifications")


class JobRequirements(BaseModel):
    """Structured representation of job requirements."""
    title: Optional[str] = Field(default=None, description="Job title")
    required_skills: List[str] = Field(default_factory=list, description="Must-have skills")
    preferred_skills: List[str] = Field(default_factory=list, description="Nice-to-have skills")
    min_experience_years: Optional[float] = Field(default=None, description="Minimum years of experience")
    max_experience_years: Optional[float] = Field(default=None, description="Maximum years of experience")
    education_requirements: List[str] = Field(default_factory=list, description="Required education")
    responsibilities: List[str] = Field(default_factory=list, description="Key responsibilities")


class MatchAnalysis(BaseModel):
    """Detailed analysis of how well candidate matches job requirements."""
    required_skills_match: float = Field(default=0.0, description="Score for required skills (0-1)")
    preferred_skills_match: float = Field(default=0.0, description="Score for preferred skills (0-1)")
    experience_match: float = Field(default=0.0, description="Score for experience (0-1)")
    education_match: float = Field(default=0.0, description="Score for education (0-1)")
    matched_skills: List[str] = Field(default_factory=list, description="Skills that matched")
    missing_skills: List[str] = Field(default_factory=list, description="Required skills not found")
    strengths: List[str] = Field(default_factory=list, description="Candidate's strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Areas of concern")
    overall_score: float = Field(default=0.0, description="Weighted overall score (0-1)")


class FinalOutput(BaseModel):
    """Final output format as specified in the assignment."""
    match_score: float = Field(description="How well the candidate fits (0-1)")
    recommendation: str = Field(description="Suggested next step")
    requires_human: bool = Field(description="Should a human review this decision?")
    confidence: float = Field(description="System's confidence in the decision (0-1)")
    reasoning_summary: str = Field(description="Human-readable explanation")


class ScreeningState(TypedDict):
    """
    Shared state object passed between agents.
    Each agent reads what it needs and adds its output.
    """
    # Inputs
    resume_path: str
    job_description: str
    
    # Document Parser Agent output
    resume_text: Optional[str]
    file_type: Optional[str]
    
    # Skills Extractor Agent output
    candidate_profile: Optional[dict]
    
    # Job Requirements Agent output
    job_requirements: Optional[dict]
    
    # Matching Agent output
    match_analysis: Optional[dict]
    
    # Recommendation Agent output
    final_output: Optional[dict]
    
    # Error tracking
    errors: List[str]
    current_agent: str
