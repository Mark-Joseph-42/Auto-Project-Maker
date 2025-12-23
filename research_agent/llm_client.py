import os
import logging
import google.generativeai as genai
import time
import json
from google.api_core import retry

logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
             logger.warning("GOOGLE_API_KEY not found. LLM calls will fail.")
        
        genai.configure(api_key=self.api_key)
        
        # Directive v18.0 Configuration (Atomic Construction Engine)
        # Unified Model Strategy: Gemma-3-27b-it for ALL phases to exploit 14,400 RPD.
        self.pro_model = genai.GenerativeModel('gemma-3-27b-it') 
        self.flash_model = genai.GenerativeModel('gemma-3-27b-it')

    def generate_content(self, prompt: str, model_type: str = "flash", status_reporter=None) -> str:
        """
        Generates content using the specified model type ('pro' or 'flash').
        Handles rate limits according to tier constraints.
        """
        if model_type == "pro":
            model = self.pro_model
            retry_delay = 2 # Directive v18.0: Gemma has high RPD, no massive delay needed
            label = "Architect (Gemma-3-27b)"
        else:
            model = self.flash_model
            retry_delay = 2 
            label = "Builder (Gemma-3-27b)"
            
        max_retries = 10
        
        for attempt in range(max_retries):
            try:
                if status_reporter:
                    status_reporter.update("Think", f"[{label}] Querying Gemini (Attempt {attempt+1})...")
                    
                response = model.generate_content(prompt)
                return response.text
                
            except Exception as e:
                error_str = str(e)
                # Check for 429 or ResourceExhausted (common in Free Tier)
                if "429" in error_str or "ResourceExhausted" in error_str or "quota" in error_str.lower():
                    logger.warning(f"[{label}] Quota exceeded. Waiting {retry_delay}s...")
                    if status_reporter:
                        status_reporter.update("Wait", f"[{label}] Cooling down {retry_delay}s...")
                    
                    time.sleep(retry_delay)
                    # For v14.0, fixed delays are preferred over exponential for the Architect
                    # retry_delay *= 1.5 
                else:
                    # Non-retryable error or unknown
                    logger.error(f"Gemini API Error: {e}")
                    raise e
        
        raise Exception("Max retries exceeded for Gemini API.")

    def analyze_paper_and_generate_idea(self, paper_text: str, status_reporter=None) -> dict:
        """
        Phase 1: Analysis
        """
        prompt = f"""
        You are The Architect (Senior Staff Product Engineer).
        Analyze the following research paper text and generate a "CLUSTER OF 10 PROPOSALS".
        
        PAPER TEXT:
        {paper_text[:50000]} 
        
        REQUIRED OUTPUT:
        Generate a JSON Array containing 10 distinct software project proposals.
        
        CRITICAL INSTRUCTION: EQUAL DEPTH
        - Do NOT make the first idea detailed and the rest brief.
        - Every single proposal must have a comprehensive, multi-sentence explanation for 'high_level_logic' and 'roadmap'.
        - Treat proposal #10 with the same importance as proposal #1.
        
        Each proposal object must have:
        - "project_name": snake_case_name
        - "user_story": One sentence goal.
        - "use_case": Technical domain (Financial, Health, etc).
        - "high_level_logic": Core algorithm description (Active voice, technical detail).
        - "swot_analysis": Brief SWOT.
        - "roadmap": Implementation steps.
        - "spec_markdown": A full markdown spec ready for the Builder.
        
        OUTPUT FORMAT:
        Return ONLY valid JSON.
        [
            {{
                "project_name": "...",
                ...
            }},
            ...
        ]
        """
        response_text = self.generate_content(prompt, model_type="pro", status_reporter=status_reporter)
        
        # Clean markdown code blocks if present
        clean_text = response_text.replace("```json", "").replace("```", "").strip()
        
        try:
            proposals = json.loads(clean_text)
            if isinstance(proposals, list):
                return {"proposals": proposals}
            else:
                return {"proposals": [proposals]} # Handle single object case
        except json.JSONDecodeError:
            logger.error("Failed to parse JSON Cluster. Returning raw text wrapper.")
            return {"proposals": [], "raw_text": response_text}

    def generate_code(self, spec: str, file_list: list, status_reporter=None) -> dict:
        """
        Phase 2: Coding
        Generates code for specified files based on the spec.
        Returns a dict: {filename: code_content}
        """

        prompt = f"""
        You are The Builder (Gemma-3-27b-it, Expert Research Engineer).
        Based on the following Project Specification, write the full code for the files.
        
        REFERENCE-FIRST DIRECTIVE:
        1. Every major function MUST include a comment string citing the specific section/formula from the paper it implements.
           Example: # Implements Equation 3 from Section 4.2
        2. Strictly follow the logic specs provided.
        
        SPECIFICATION:
        {spec}
        
        REQUIRED FILES:
        {', '.join(file_list)}
        
        CRITICAL DEPENDENCY RULES:
        1. In `requirements.txt`, you MUST pin:
           - protobuf==4.25.3
           - mediapipe==0.10.14
        2. Ensure python 3.12 compatibility.
        
        OUTPUT FORMAT: (XML)
        <file name="filename.ext">
        ... content ...
        </file>
        """
        
        response_text = self.generate_content(prompt, model_type="flash", status_reporter=status_reporter)
        
        # Parse XML-like structure using Regex
        import re
        files = {}
        # Match <file name="..."> content </file>
        # flags=re.DOTALL matches newlines in content
        pattern = re.compile(r'<file name="([^"]+)">\s*(.*?)\s*</file>', re.DOTALL)
        
        matches = pattern.findall(response_text)
        
        if not matches:
             logger.error("Failed to parse file blocks from LLM. Raw output follows:")
             logger.error(response_text)
             # Fallback: try to find markdown blocks if XML failed?
             # For now, return empty dict or try to help debug
             return files
             
        for filename, content in matches:
            files[filename] = content.strip()
            
        return files
