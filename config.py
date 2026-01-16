"""
Configuration settings for the Resume Screening System.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for the resume screening system."""
    
    # API Configuration
    GOOGLE_API_KEY: Optional[str] = os.environ.get("GOOGLE_API_KEY")
    MODEL_NAME: str = "gemini-2.5-flash"  # Gemini 2.5 Flash
    
    # Model Parameters
    TEMPERATURE: float = 0.3  # Lower for more consistent outputs
    MAX_OUTPUT_TOKENS: int = 2048
    
    # Scoring Thresholds
    INTERVIEW_THRESHOLD: float = 0.70  # Score >= this -> Proceed to interview
    REVIEW_THRESHOLD: float = 0.50     # Score >= this but < interview -> Manual review
    REJECTION_THRESHOLD: float = 0.50  # Score < this -> Reject
    
    # Confidence Thresholds
    HIGH_CONFIDENCE: float = 0.80      # No human review needed
    LOW_CONFIDENCE: float = 0.60       # Flag for human review
    
    # API Limits
    MAX_RETRIES: int = 3
    RETRY_DELAY: int = 30  # Seconds to wait on 429 error
    
    # Scoring Weights
    WEIGHTS = {
        "required_skills": 0.50,
        "experience": 0.25,
        "education": 0.15,
        "preferred_skills": 0.10
    }
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration."""
        if not cls.GOOGLE_API_KEY:
            print("ERROR: GOOGLE_API_KEY environment variable is not set.")
            print("Please set it using: set GOOGLE_API_KEY=your_api_key")
            return False
        return True


# Singleton config instance
config = Config()
