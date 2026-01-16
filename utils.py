import json
import re
from typing import Any, Dict, Optional, Union

def parse_json_response(response_text: str) -> Optional[Union[Dict[str, Any], list]]:
    """
    Parse JSON from LLM response, handling potential formatting issues.
    Robustly handles:
    - Pure JSON
    - Markdown code blocks (```json ... ```)
    - Plain code blocks (``` ... ```)
    - JSON embedded in text
    - Trailing commas (classic LLM error)
    """
    if not response_text:
        return None
        
    cleaned_text = response_text.strip()
    
    # helper to clean trailing commas which often break json.loads
    def clean_json_text(text: str) -> str:
        # Remove comments if any (simple implementation)
        text = re.sub(r'//.*', '', text)
        # Remove trailing commas before closing braces/brackets
        text = re.sub(r',(\s*[}\]])', r'\1', text)
        return text

    # Strategy 1: Direct Parse
    try:
        return json.loads(cleaned_text)
    except json.JSONDecodeError:
        pass

    # Strategy 2: Extract from Code Blocks
    # Regex to find code blocks with or without language identifier
    code_block_pattern = r"```(?:json)?\s*(.*?)\s*```"
    match = re.search(code_block_pattern, cleaned_text, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
        try:
            return json.loads(clean_json_text(json_str))
        except json.JSONDecodeError:
            pass

    # Strategy 3: Heuristic Extraction (Find outer braces)
    # Find the first '{' and the last '}'
    start_idx = cleaned_text.find("{")
    end_idx = cleaned_text.rfind("}")
    
    if start_idx != -1 and end_idx > start_idx:
        potential_json = cleaned_text[start_idx:end_idx+1]
        try:
            return json.loads(clean_json_text(potential_json))
        except json.JSONDecodeError:
            pass

    # Strategy 4: Heuristic Extraction for Arrays (Find outer brackets)
    start_idx = cleaned_text.find("[")
    end_idx = cleaned_text.rfind("]")
    
    if start_idx != -1 and end_idx > start_idx:
        potential_json = cleaned_text[start_idx:end_idx+1]
        try:
            return json.loads(clean_json_text(potential_json))
        except json.JSONDecodeError:
            pass

    print(f"[WARN] Failed to parse JSON from response. Content preview: {cleaned_text[:100]}...")
    return None

def retry_with_backoff(
    func: callable,
    max_retries: int = 3,
    initial_delay: int = 10,
    backoff_factor: int = 2
) -> Any:
    """
    Retry a function with exponential backoff.
    Handles:
    - Google API ResourceExhausted (429) keys
    - None return values (indicating parsing failure)
    """
    import time
    
    delay = initial_delay
    
    for attempt in range(max_retries + 1):
        try:
            result = func()
            
            # If the result is None, it means parsing failed - trigger retry
            if result is None:
                if attempt < max_retries:
                    print(f"[RETRY] Parsing failed (Attempt {attempt + 1}/{max_retries}). Retrying in {delay}s...")
                    time.sleep(delay)
                    delay *= backoff_factor
                    continue
                else:
                    print(f"[ERROR] Max retries reached for parsing.")
                    return None
            
            return result
            
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "ResourceExhausted" in error_str or "Quota exceeded" in error_str:
                if attempt < max_retries:
                    print(f"[WAIT] Rate limit hit (Attempt {attempt + 1}/{max_retries}). Waiting {delay}s...")
                    time.sleep(delay)
                    delay *= backoff_factor
                else:
                    print(f"[ERROR] Max retries reached for rate limit.")
                    raise e
            else:
                # Don't retry other errors immediately unless we want to
                print(f"[ERROR] Unexpected error in retry loop: {e}")
                raise e
            
    return None
