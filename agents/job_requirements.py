"""
Job Requirements Agent
Responsibility: Parse job description to identify required and preferred qualifications.
"""
import json
from typing import Any, Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from utils import parse_json_response, retry_with_backoff

from config import config
from prompts import JOB_REQUIREMENTS_PROMPT


class JobRequirementsAgent:
    """
    Agent responsible for extracting structured requirements from job descriptions.
    Uses Gemini LLM to parse and categorize requirements.
    """
    
    def __init__(self):
        self.name = "JobRequirementsAgent"
        self.llm = ChatGoogleGenerativeAI(
            model=config.MODEL_NAME,
            temperature=config.TEMPERATURE,
            max_output_tokens=config.MAX_OUTPUT_TOKENS,
            google_api_key=config.GOOGLE_API_KEY,
            max_retries=config.MAX_RETRIES
        )
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract job requirements from job description.
        
        Args:
            state: Current screening state with job_description
            
        Returns:
            Updated state with job_requirements
        """
        print(f"\n{'='*50}")
        print(f"[LIST] {self.name}: Parsing job requirements...")
        print(f"{'='*50}")
        
        job_description = state.get("job_description")
        errors = state.get("errors", []).copy()
        
        # Check if we have job description to process
        if not job_description:
            error_msg = "No job description provided"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "job_requirements": None,
                "errors": errors,
                "current_agent": self.name
            }
        
        try:
            # Prepare the prompt
            prompt = JOB_REQUIREMENTS_PROMPT.format(job_description=job_description)
            
            print("[AI] Calling Gemini LLM for job requirements parsing...")
            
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
            job_requirements = retry_with_backoff(
                generate_and_parse,
                max_retries=config.MAX_RETRIES,
                initial_delay=config.RETRY_DELAY,
                backoff_factor=2
            )
            
            if job_requirements:
                print(f"[OK] Successfully parsed job requirements")
                print(f"   Title: {job_requirements.get('title', 'Unknown')}")
                print(f"   Required skills: {len(job_requirements.get('required_skills', []))}")
                print(f"   Preferred skills: {len(job_requirements.get('preferred_skills', []))}")
                print(f"   Min experience: {job_requirements.get('min_experience_years', 'Not specified')} years")
            else:
                error_msg = "Failed to parse job requirements after retries"
                print(f"[WARN] {error_msg}")
                errors.append(error_msg)
            
            return {
                **state,
                "job_requirements": job_requirements,
                "errors": errors,
                "current_agent": self.name
            }
            
        except Exception as e:
            error_msg = f"Error parsing job requirements: {str(e)}"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "job_requirements": None,
                "errors": errors,
                "current_agent": self.name
            }
