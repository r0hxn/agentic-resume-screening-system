"""
Matching Agent
Responsibility: Compare candidate profile against job requirements and calculate match scores.
"""
import json
from typing import Any, Dict, List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from utils import parse_json_response, retry_with_backoff

from config import config
from prompts import MATCHING_ANALYSIS_PROMPT


class MatchingAgent:
    """
    Agent responsible for comparing candidate profile to job requirements.
    Uses both algorithmic scoring and LLM analysis for comprehensive matching.
    """
    
    def __init__(self):
        self.name = "MatchingAgent"
        self.llm = ChatGoogleGenerativeAI(
            model=config.MODEL_NAME,
            temperature=config.TEMPERATURE,
            max_output_tokens=config.MAX_OUTPUT_TOKENS,
            google_api_key=config.GOOGLE_API_KEY,
            max_retries=config.MAX_RETRIES
        )
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare candidate against job requirements and calculate match.
        
        Args:
            state: Current screening state with candidate_profile and job_requirements
            
        Returns:
            Updated state with match_analysis
        """
        print(f"\n{'='*50}")
        print(f"[MATCH] {self.name}: Analyzing candidate-job match...")
        print(f"{'='*50}")
        
        candidate_profile = state.get("candidate_profile")
        job_requirements = state.get("job_requirements")
        errors = state.get("errors", []).copy()
        
        # Check if we have required data
        if not candidate_profile:
            error_msg = "No candidate profile available for matching"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "match_analysis": self._create_default_analysis(),
                "errors": errors,
                "current_agent": self.name
            }
        
        if not job_requirements:
            error_msg = "No job requirements available for matching"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "match_analysis": self._create_default_analysis(),
                "errors": errors,
                "current_agent": self.name
            }
        
        try:
            print("[AI] Calling Gemini LLM for detailed match analysis...")
            
            # Use LLM for intelligent matching
            prompt = MATCHING_ANALYSIS_PROMPT.format(
                candidate_profile=json.dumps(candidate_profile, indent=2),
                job_requirements=json.dumps(job_requirements, indent=2)
            )
            
            def generate_and_parse():
                # Force JSON mode by requesting application/json
                response = self.llm.invoke(
                    [HumanMessage(content=prompt)],
                    config={"configurable": {"model_kwargs": {"response_mime_type": "application/json"}}}
                )
                
                # Handle response content
                content = response.content
                if isinstance(content, list):
                    text_parts = []
                    for part in content:
                        if isinstance(part, dict) and 'text' in part:
                            text_parts.append(part['text'])
                        elif isinstance(part, str):
                            text_parts.append(part)
                        else:
                            text_parts.append(str(part))
                    response_text = "".join(text_parts)
                elif isinstance(content, dict) and 'text' in content:
                    response_text = content['text']
                else:
                    response_text = str(content)
                response_text = response_text.strip()
                
                return parse_json_response(response_text)

            llm_analysis = retry_with_backoff(
                generate_and_parse,
                max_retries=config.MAX_RETRIES,
                initial_delay=config.RETRY_DELAY,
                backoff_factor=2
            )
            
            if llm_analysis:
                # Calculate weighted overall score
                overall_score = self._calculate_weighted_score(llm_analysis)
                llm_analysis["overall_score"] = overall_score
                
                print(f"[OK] Match analysis complete")
                print(f"   Required skills match: {llm_analysis.get('required_skills_match', 0):.2f}")
                print(f"   Experience match: {llm_analysis.get('experience_match', 0):.2f}")
                print(f"   Education match: {llm_analysis.get('education_match', 0):.2f}")
                print(f"   Overall score: {overall_score:.2f}")
                print(f"   Matched skills: {llm_analysis.get('matched_skills', [])}")
                print(f"   Missing skills: {llm_analysis.get('missing_skills', [])}")
                
                return {
                    **state,
                    "match_analysis": llm_analysis,
                    "errors": errors,
                    "current_agent": self.name
                }
            else:
                # Fallback to algorithmic matching
                print("[WARN] LLM analysis failed after retries, using algorithmic fallback...")
                match_analysis = self._algorithmic_matching(candidate_profile, job_requirements)
                return {
                    **state,
                    "match_analysis": match_analysis,
                    "errors": errors,
                    "current_agent": self.name
                }
                
        except Exception as e:
            error_msg = f"Error in matching: {str(e)}"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            
            # Try algorithmic fallback
            try:
                match_analysis = self._algorithmic_matching(candidate_profile, job_requirements)
            except:
                match_analysis = self._create_default_analysis()
            
            return {
                **state,
                "match_analysis": match_analysis,
                "errors": errors,
                "current_agent": self.name
            }
    
    def _calculate_weighted_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate weighted overall score from individual scores."""
        weights = config.WEIGHTS
        
        score = (
            analysis.get("required_skills_match", 0) * weights["required_skills"] +
            analysis.get("experience_match", 0) * weights["experience"] +
            analysis.get("education_match", 0) * weights["education"] +
            analysis.get("preferred_skills_match", 0) * weights["preferred_skills"]
        )
        
        return round(min(max(score, 0.0), 1.0), 2)
    
    def _algorithmic_matching(self, candidate: Dict, job: Dict) -> Dict[str, Any]:
        """Fallback algorithmic matching when LLM fails."""
        print("[STATS] Running algorithmic matching...")
        
        candidate_skills = set(s.lower() for s in candidate.get("skills", []))
        required_skills = set(s.lower() for s in job.get("required_skills", []))
        preferred_skills = set(s.lower() for s in job.get("preferred_skills", []))
        
        # Skills matching
        matched_required = candidate_skills & required_skills
        matched_preferred = candidate_skills & preferred_skills
        
        required_match = len(matched_required) / len(required_skills) if required_skills else 0.5
        preferred_match = len(matched_preferred) / len(preferred_skills) if preferred_skills else 0.5
        
        # Experience matching
        candidate_exp = candidate.get("experience_years") or 0
        min_exp = job.get("min_experience_years") or 0
        max_exp = job.get("max_experience_years")
        
        if min_exp == 0:
            exp_match = 1.0
        elif candidate_exp >= min_exp:
            exp_match = 1.0
        elif candidate_exp >= min_exp * 0.7:
            exp_match = 0.7
        else:
            exp_match = max(0.3, candidate_exp / min_exp) if min_exp > 0 else 0.5
        
        # Education matching (simplified)
        edu_match = 0.7 if candidate.get("education") else 0.5
        
        # Calculate overall
        overall = self._calculate_weighted_score({
            "required_skills_match": required_match,
            "preferred_skills_match": preferred_match,
            "experience_match": exp_match,
            "education_match": edu_match
        })
        
        return {
            "required_skills_match": round(required_match, 2),
            "preferred_skills_match": round(preferred_match, 2),
            "experience_match": round(exp_match, 2),
            "education_match": round(edu_match, 2),
            "matched_skills": list(matched_required | matched_preferred),
            "missing_skills": list(required_skills - candidate_skills),
            "strengths": [f"Has {len(matched_required)} of {len(required_skills)} required skills"],
            "weaknesses": [f"Missing {len(required_skills - candidate_skills)} required skills"] if required_skills - candidate_skills else [],
            "overall_score": overall
        }
    
    def _create_default_analysis(self) -> Dict[str, Any]:
        """Create default analysis when no data available."""
        return {
            "required_skills_match": 0.0,
            "preferred_skills_match": 0.0,
            "experience_match": 0.0,
            "education_match": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "strengths": [],
            "weaknesses": ["Unable to analyze - missing data"],
            "overall_score": 0.0
        }
