"""
Recommendation Agent
Responsibility: Make final hiring recommendation with confidence and reasoning.
"""
import json
from typing import Any, Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from utils import retry_with_backoff

from config import config
from prompts import REASONING_SUMMARY_PROMPT


class RecommendationAgent:
    """
    Agent responsible for making final hiring recommendation.
    Generates structured output with reasoning and confidence.
    """
    
    def __init__(self):
        self.name = "RecommendationAgent"
        self.llm = ChatGoogleGenerativeAI(
            model=config.MODEL_NAME,
            temperature=config.TEMPERATURE,
            max_output_tokens=config.MAX_OUTPUT_TOKENS,
            google_api_key=config.GOOGLE_API_KEY,
            max_retries=config.MAX_RETRIES
        )
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate final recommendation based on match analysis.
        
        Args:
            state: Current screening state with match_analysis
            
        Returns:
            Updated state with final_output
        """
        print(f"\n{'='*50}")
        print(f"[TARGET] {self.name}: Generating final recommendation...")
        print(f"{'='*50}")
        
        match_analysis = state.get("match_analysis")
        candidate_profile = state.get("candidate_profile")
        errors = state.get("errors", []).copy()
        
        # Check if we have match analysis
        if not match_analysis:
            print("[WARN] No match analysis available, generating error recommendation")
            final_output = self._create_error_output(errors)
            return {
                **state,
                "final_output": final_output,
                "current_agent": self.name
            }
        
        try:
            # Get the overall match score
            match_score = match_analysis.get("overall_score", 0.0)
            
            # Determine recommendation based on thresholds
            recommendation = self._determine_recommendation(match_score)
            
            # Calculate confidence
            confidence = self._calculate_confidence(match_analysis, errors)
            
            # Determine if human review is needed
            requires_human = self._should_require_human(confidence, match_score, match_analysis)
            
            # Generate reasoning summary using LLM
            reasoning_summary = self._generate_reasoning(match_analysis, recommendation, match_score)
            
            # Construct final output
            final_output = {
                "match_score": round(match_score, 2),
                "recommendation": recommendation,
                "requires_human": requires_human,
                "confidence": round(confidence, 2),
                "reasoning_summary": reasoning_summary
            }
            
            # Print final output
            print(f"\n{'='*50}")
            print(f"[STATS] FINAL RECOMMENDATION")
            print(f"{'='*50}")
            print(f"   Match Score: {final_output['match_score']}")
            print(f"   Recommendation: {final_output['recommendation']}")
            print(f"   Confidence: {final_output['confidence']}")
            print(f"   Requires Human Review: {final_output['requires_human']}")
            print(f"   Reasoning: {final_output['reasoning_summary']}")
            print(f"{'='*50}\n")
            
            return {
                **state,
                "final_output": final_output,
                "current_agent": self.name
            }
            
        except Exception as e:
            error_msg = f"Error generating recommendation: {str(e)}"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            
            final_output = self._create_error_output(errors)
            return {
                **state,
                "final_output": final_output,
                "errors": errors,
                "current_agent": self.name
            }
    
    def _determine_recommendation(self, match_score: float) -> str:
        """Determine recommendation based on match score thresholds."""
        if match_score >= config.INTERVIEW_THRESHOLD:
            return "Proceed to technical interview"
        elif match_score >= config.REVIEW_THRESHOLD:
            return "Needs manual review"
        else:
            return "Reject - Does not meet minimum requirements"
    
    def _calculate_confidence(self, match_analysis: Dict, errors: list) -> float:
        """Calculate confidence in the recommendation."""
        # Start with base confidence
        base_confidence = 0.85
        
        # Reduce confidence if there were errors
        error_penalty = len(errors) * 0.05
        
        # Reduce confidence if scores are in the middle range (ambiguous)
        overall_score = match_analysis.get("overall_score", 0.5)
        if 0.45 <= overall_score <= 0.55:
            # Score is very close to threshold - less confident
            ambiguity_penalty = 0.15
        elif 0.35 <= overall_score <= 0.65:
            ambiguity_penalty = 0.08
        else:
            ambiguity_penalty = 0.0
        
        # Check for missing skills - more missing = less confident
        missing_skills = match_analysis.get("missing_skills", [])
        if len(missing_skills) > 5:
            missing_penalty = 0.1
        elif len(missing_skills) > 2:
            missing_penalty = 0.05
        else:
            missing_penalty = 0.0
        
        confidence = base_confidence - error_penalty - ambiguity_penalty - missing_penalty
        return max(0.3, min(1.0, confidence))
    
    def _should_require_human(self, confidence: float, match_score: float, match_analysis: Dict) -> bool:
        """Determine if human review is required."""
        # Always require human if confidence is low
        if confidence < config.LOW_CONFIDENCE:
            return True
        
        # Require human for borderline cases
        if abs(match_score - config.INTERVIEW_THRESHOLD) < 0.1:
            return True
        
        if abs(match_score - config.REVIEW_THRESHOLD) < 0.1:
            return True
        
        # Require human if there are significant strengths despite rejection
        if match_score < config.REVIEW_THRESHOLD:
            strengths = match_analysis.get("strengths", [])
            if len(strengths) >= 2:
                return True
        
        # Require human if there are concerns despite recommendation to interview
        if match_score >= config.INTERVIEW_THRESHOLD:
            weaknesses = match_analysis.get("weaknesses", [])
            if len(weaknesses) >= 2:
                return True
        
        return False
    
    def _generate_reasoning(self, match_analysis: Dict, recommendation: str, match_score: float) -> str:
        """Generate human-readable reasoning summary using LLM."""
        try:
            prompt = REASONING_SUMMARY_PROMPT.format(
                match_analysis=json.dumps(match_analysis, indent=2),
                recommendation=recommendation,
                match_score=match_score
            )
            
            def generate_reasoning():
                response = self.llm.invoke([HumanMessage(content=prompt)])
                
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
                    reasoning_text = "".join(text_parts)
                elif isinstance(content, dict) and 'text' in content:
                    reasoning_text = content['text']
                else:
                    reasoning_text = str(content)
                return reasoning_text.strip()

            response_text = retry_with_backoff(
                generate_reasoning,
                max_retries=config.MAX_RETRIES,
                initial_delay=config.RETRY_DELAY,
                backoff_factor=2
            )
            
            if not response_text:
                raise Exception("Failed to generate reasoning after retries")

            # Clean up the reasoning if needed
            reasoning = response_text
            if reasoning.startswith('"') and reasoning.endswith('"'):
                reasoning = reasoning[1:-1]
            
            return reasoning
            
        except Exception as e:
            print(f"[WARN] Could not generate LLM reasoning: {e}")
            # Fallback to template-based reasoning
            return self._generate_fallback_reasoning(match_analysis, recommendation)
    
    def _generate_fallback_reasoning(self, match_analysis: Dict, recommendation: str) -> str:
        """Generate fallback reasoning without LLM."""
        matched = match_analysis.get("matched_skills", [])
        missing = match_analysis.get("missing_skills", [])
        strengths = match_analysis.get("strengths", [])
        weaknesses = match_analysis.get("weaknesses", [])
        
        parts = []
        
        if matched:
            parts.append(f"Candidate has relevant skills: {', '.join(matched[:3])}")
        
        if missing:
            parts.append(f"Missing required skills: {', '.join(missing[:3])}")
        
        if strengths and not matched:
            parts.append(f"Strengths: {strengths[0]}")
        
        if weaknesses and not missing:
            parts.append(f"Concerns: {weaknesses[0]}")
        
        if not parts:
            parts.append("Limited information available for detailed assessment")
        
        return ". ".join(parts) + "."
    
    def _create_error_output(self, errors: list) -> Dict[str, Any]:
        """Create output for error cases."""
        return {
            "match_score": 0.0,
            "recommendation": "Unable to process - Manual review required",
            "requires_human": True,
            "confidence": 0.0,
            "reasoning_summary": f"System could not complete analysis due to errors: {'; '.join(errors[:2]) if errors else 'Unknown error'}"
        }
