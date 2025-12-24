import os
import logging
import google.generativeai as genai
import time
import json
from google.api_core import retry

logger = logging.getLogger(__name__)

# Utility functions injected per Directive v18.0
def load_json(path):
    if not os.path.exists(path): return {}
    with open(path, 'r') as f: return json.load(f)

def save_json(path, data):
    with open(path, 'w') as f: json.dump(data, f, indent=4)

class TokenRateLimiter:
    """
    Manages the 15,000 TPM limit for Gemma-2.5/3 on Free Tier.
    Uses a rolling window or simple leaky bucket approximation.
    """
    def __init__(self, limit=14000): # Safety buffer below 15k
        self.limit = limit
        self.tokens_used = 0
        self.window_start = time.time()

    def check_and_wait(self, estimated_tokens: int, status_reporter=None):
        current_time = time.time()
        elapsed = current_time - self.window_start
        
        # Reset window if minute passed
        if elapsed > 60:
            self.tokens_used = 0
            self.window_start = current_time
            elapsed = 0
            
        # Check if addition would exceed limit
        if self.tokens_used + estimated_tokens > self.limit:
            wait_time = 61 - elapsed
            msg = f"TPM Limit Reached ({self.tokens_used}/{self.limit}). Cooling down for {wait_time:.1f}s..."
            logger.warning(msg)
            if status_reporter:
                status_reporter.update("Throttled", msg, self.tokens_used, self.limit)
            
            time.sleep(wait_time)
            
            # Reset after wait
            self.tokens_used = 0
            self.window_start = time.time()
            
    def add_usage(self, token_count: int):
        self.tokens_used += token_count

class LLMClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
             logger.warning("GOOGLE_API_KEY not found. LLM calls will fail.")
        
        genai.configure(api_key=self.api_key)
        
        # Directive v18.0 Configuration (Atomic Construction Engine)
        self.pro_model = genai.GenerativeModel('gemma-3-27b-it') 
        self.flash_model = genai.GenerativeModel('gemma-3-27b-it')
        self.limiter = TokenRateLimiter()

    def generate_content(self, prompt: str, model_type: str = "flash", status_reporter=None, est_tokens: int = 1000) -> str:
        """
        Generates content using the specified model type.
        Tracks TPM and waits if necessary.
        """
        # 1. Rate Limit Check
        self.limiter.check_and_wait(est_tokens, status_reporter)
        
        if model_type == "pro":
            model = self.pro_model
            retry_delay = 2 
            label = "Architect (Gemma-3-27b)"
        else:
            model = self.flash_model
            retry_delay = 2 
            label = "Builder (Gemma-3-27b)"
            
        max_retries = 10
        
        for attempt in range(max_retries):
            try:
                if status_reporter:
                    status_reporter.update("Think", f"[{label}] Querying Gemini...", self.limiter.tokens_used, self.limiter.limit)
                    
                response = model.generate_content(prompt)
                
                # Update usage (approximate characters / 4)
                # Better: usage_metadata if available, but response.text access is easier
                usage = len(prompt) // 4 + len(response.text) // 4
                self.limiter.add_usage(usage)
                
                return response.text
                
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "ResourceExhausted" in error_str or "quota" in error_str.lower():
                    logger.warning(f"[{label}] Quota exceeded. Waiting {retry_delay}s...")
                    if status_reporter:
                        status_reporter.update("Wait", f"[{label}] Cooling down {retry_delay}s...", self.limiter.tokens_used, self.limiter.limit)
                    time.sleep(retry_delay)
                else:
                    logger.error(f"Gemini API Error: {e}")
                    raise e
        
        raise Exception("Max retries exceeded for Gemini API.")

    # v22.0 Logic
    def run_strategist_persona(self, paper_text: str, user_idea: str, status_reporter=None) -> dict:
        """
        Phase 1: The Strategist
        """
        # Ensure we don't blow the limit on the first call
        self.limiter.check_and_wait(8000, status_reporter)
        
        if user_idea and user_idea.strip():
            prompt = f"""
            You are The Strategist. Target: Gemma-3-27b.
            SOURCE MATERIAL: {paper_text[:40000]}
            USER VISION: "{user_idea}"
            TASK: Formulate a detailed "Strategic Plan".
            OUTPUT (JSON):
            {{
                "project_name": "snake_case_name",
                "user_story": "As a... I want to... so that...",
                "use_case": "Domain...",
                "spec_markdown": "# Title\\n## User Story\\n...\\n## Tech Stack\\n..."
            }}
            """
            key = "strategic_plan"
        else:
            prompt = f"""
            You are The Strategist. Analyze usage and generate 10 Proposals.
            PAPER: {paper_text[:40000]}
            OUTPUT (JSON Array): [
                {{
                    "project_name": "...",
                    "user_story": "...",
                    "use_case": "...",
                    "high_level_logic": "...",
                    "spec_markdown": "Full spec..."
                }}
            ]
            """
            key = "proposals"

        response = self.generate_content(prompt, model_type="pro", status_reporter=status_reporter, est_tokens=8000)
        try:
            clean = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean)
            return {key: data}
        except:
            logger.error(f"Strategist JSON Fail: {response}")
            return {}

    def run_sequential_assembly(self, project_name: str, spec: str, status_reporter=None) -> dict:
        """
        Phase 2: Sequential Assembly Line (Checkpoint-Enabled)
        Breaks the build into smaller chunks to respect TPM limits.
        """
        files = {}
        
        import re
        def parse_files(text):
            # Regex to find <file name="...">content</file>
            matches = re.findall(r'<file name="([^"]+)">\s*(.*?)\s*</file>', text, re.DOTALL)
            cleaned_files = {}
            for name, content in matches:
                # v23.1 Fix: Strip CDATA artifacts if present
                content = content.replace("<![CDATA[", "").replace("]]>", "")
                cleaned_files[name] = content.strip()
            return cleaned_files

        # Step 1: Architect & Integrator (Structure, Reqs, Readme, Main)
        # Low token cost ~2k in, ~2k out
        if status_reporter: status_reporter.update("Architect", "Defining structure & dependencies...", self.limiter.tokens_used, self.limiter.limit)
        
        prompt_1 = f"""
        ROLE: Architect & Integrator.
        PROJECT: {project_name}
        SPEC: {spec}
        TASK: Generate project structure, main entry point, and settings.
        files: requirements.txt (pin protobuf==4.25.3, mediapipe==0.10.14), README.md, main.py (entry point), project_structure.json.
        OUTPUT: XML <file name="..."> tags.
        """
        resp_1 = self.generate_content(prompt_1, "flash", status_reporter, est_tokens=4000)
        files.update(parse_files(resp_1))
        
        # Step 2: Backend Engineer (Engine, Data Loader) -> HIGH TOKEN COST
        if status_reporter: status_reporter.update("Backend", "Engineering core logic (Strict Adherence)...", self.limiter.tokens_used, self.limiter.limit)
        
        prompt_2 = f"""
        ROLE: Backend Engineer.
        PROJECT: {project_name}
        SPEC: {spec}
        TASK: Implement core logic engine and data loading.
        files: engine.py (Core Logic, >80% accuracy to spec), data_loader.py (ETL).
        Reference specific formulas from text if applicable.
        OUTPUT: XML <file name="..."> tags.
        """
        resp_2 = self.generate_content(prompt_2, "flash", status_reporter, est_tokens=8000) # High estimate
        files.update(parse_files(resp_2))
        
        # Step 3: Frontend Designer (App.py) -> Medium Cost
        if status_reporter: status_reporter.update("Frontend", "Building Streamlit UI...", self.limiter.tokens_used, self.limiter.limit)
        
        prompt_3 = f"""
        ROLE: Frontend Designer.
        PROJECT: {project_name}
        SPEC: {spec}
        TASK: Build the Streamlit interface.
        files: app.py (Streamlit UI, Visualization).
        Ensure it imports from engine.py correctly.
        OUTPUT: XML <file name="..."> tags.
        """
        resp_3 = self.generate_content(prompt_3, "flash", status_reporter, est_tokens=5000)
        files.update(parse_files(resp_3))
        
        return files

    def repair_code(self, code: str, error_msg: str, status_reporter=None) -> str:
        """
        Phase 3: Iterative Repair (v23.1)
        Uses Flash to fix syntax errors or runtime bugs.
        """
        self.limiter.check_and_wait(2000, status_reporter)
        
        prompt = f"""
        ROLE: QA Lead (Repair Specialist).
        TASK: Fix the code based on the error.
        
        BROKEN CODE:
        ```python
        {code[:15000]} 
        ```
        
        ERROR MESSAGE:
        {error_msg}
        
        INSTRUCTION:
        Return ONLY the full corrected code. No explanations.
        """
        
        if status_reporter: status_reporter.update("Repair", "Fixing code error...", self.limiter.tokens_used, self.limiter.limit)
        
        response = self.generate_content(prompt, "flash", status_reporter, est_tokens=2000)
        # Strip code fences if present
        return response.replace("```python", "").replace("```", "").strip()
