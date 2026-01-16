"""
Skills Extractor Agent
Responsibility: Use LLM to identify candidate skills, experience, and qualifications from resume text.
"""
import json
from typing import Any, Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from utils import parse_json_response, retry_with_backoff

from config import config
from prompts import SKILLS_EXTRACTION_PROMPT


class SkillsExtractorAgent:
    """
    Agent responsible for extracting structured candidate information from resume text.
    Uses Gemini LLM to parse and structure the information.
    """
    
    def __init__(self):
        self.name = "SkillsExtractorAgent"
        self.llm = ChatGoogleGenerativeAI(
            model=config.MODEL_NAME,
            temperature=config.TEMPERATURE,
            max_output_tokens=config.MAX_OUTPUT_TOKENS,
            google_api_key=config.GOOGLE_API_KEY,
            max_retries=config.MAX_RETRIES
        )
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract candidate profile from resume text.
        
        Args:
            state: Current screening state with resume_text
            
        Returns:
            Updated state with candidate_profile
        """
        print(f"\n{'='*50}")
        print(f"[TARGET] {self.name}: Extracting candidate profile...")
        print(f"{'='*50}")
        
        resume_text = state.get("resume_text")
        errors = state.get("errors", []).copy()
        
        # Check if we have resume text to process
        if not resume_text:
            error_msg = "No resume text available for skill extraction"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "candidate_profile": None,
                "errors": errors,
                "current_agent": self.name
            }
        
        try:
            # Prepare the prompt
            prompt = SKILLS_EXTRACTION_PROMPT.format(resume_text=resume_text)
            
            print("[AI] Calling Gemini LLM for skill extraction...")
            
            def generate_and_parse():
                # Call the LLM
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

            # Execute with retry
            candidate_profile = retry_with_backoff(
                generate_and_parse,
                max_retries=config.MAX_RETRIES,
                initial_delay=config.RETRY_DELAY,
                backoff_factor=2
            )
            
            if candidate_profile:
                print(f"[OK] Successfully extracted candidate profile")
                print(f"   Name: {candidate_profile.get('name', 'Unknown')}")
                print(f"   Skills found: {len(candidate_profile.get('skills', []))}")
                print(f"   Experience: {candidate_profile.get('experience_years', 'Unknown')} years")
                print(f"   Education entries: {len(candidate_profile.get('education', []))}")
            else:
                error_msg = "Failed to extract skills after retries"
                print(f"[WARN] {error_msg}")
                errors.append(error_msg)
            
            return {
                **state,
                "candidate_profile": candidate_profile,
                "errors": errors,
                "current_agent": self.name
            }
            
        except Exception as e:
            error_msg = f"Error in skill extraction: {str(e)}"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "candidate_profile": None,
                "errors": errors,
                "current_agent": self.name
            }
