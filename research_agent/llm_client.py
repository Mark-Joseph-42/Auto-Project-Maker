import os
import logging
import warnings
# Suppress the end-of-support warning from google.generativeai
warnings.filterwarnings("ignore", category=FutureWarning, module="google.generativeai")
import google.generativeai as genai
import time
import json
from google.api_core import retry

logger = logging.getLogger(__name__)

# Universal Dependency Mapping (v27.0)
IMPORT_TO_PYPI_MAP = {
    "ta": "ta",
    "cv2": "opencv-python",
    "PIL": "Pillow",
    "sklearn": "scikit-learn",
    "gym": "gymnasium",
    "stable_baselines3": "stable-baselines3",
    "bs4": "beautifulsoup4",
    "yaml": "pyyaml",
    "vlc": "python-vlc",
    "skimage": "scikit-image",
    "fitz": "pymupdf",
    "tensorflow": "tensorflow",
    "keras": "keras",
    "pytube": "pytube",
    "pydantic": "pydantic",
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "sqlalchemy": "sqlalchemy",
    "pymongo": "pymongo",
    "redis": "redis",
    "requests": "requests",
    "numpy": "numpy",
    "pandas": "pandas",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "plotly": "plotly",
    "streamlit": "streamlit",
    "yfinance": "yfinance",
    "drain3": "drain3"
}

def extract_all_imports(files: dict) -> set:
    """Extracts all third-party imports from generated Python files using AST."""
    import ast
    import sys
    
    # Standard library modules (rough list)
    stdlib = set(sys.builtin_module_names)
    # Add common stdlib names that might not be in builtin_module_names
    stdlib.update({"os", "sys", "time", "re", "json", "logging", "datetime", "math", 
                  "random", "collections", "itertools", "functools", "pathlib", 
                  "subprocess", "threading", "queue", "csv", "tempfile", "shutil",
                  "io", "base64", "uuid", "abc", "typing", "warnings", "ast"})

    imports = set()
    for filename, code in files.items():
        if not filename.endswith(".py"): continue
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top_module = alias.name.split('.')[0]
                        if top_module not in stdlib:
                            imports.add(top_module)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top_module = node.module.split('.')[0]
                    # Local relative imports usually start with . or are in the file list
                    if not node.level and top_module not in stdlib:
                        imports.add(top_module)
        except Exception: pass
    
    # Remove local module names (the files themselves)
    local_modules = {f.replace(".py", "") for f in files.keys()}
    return imports - local_modules

# Utility functions injected per Directive v18.0
def load_json(path):
    if not os.path.exists(path): return {}
    with open(path, 'r') as f: return json.load(f)

def save_json(path, data):
    with open(path, 'w') as f: json.dump(data, f, indent=4)

def extract_exports(code: str) -> str:
    """Extracts actual function and class definitions from code using AST."""
    import ast
    try:
        tree = ast.parse(code)
        exports = []
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.FunctionDef):
                exports.append(f"- function: {node.name}")
            elif isinstance(node, ast.ClassDef):
                exports.append(f"- class: {node.name}")
        return "\n".join(exports) if exports else "No definitions found."
    except Exception:
        return "Error parsing exports."

def validate_imports(files: dict) -> list:
    """Checks for import mismatches across ALL generated Python files."""
    import ast
    errors = []
    
    # Build export map and class-method map for all files
    exports_map = {}  # module_name -> set of exports
    class_methods = {} # module_name -> {class_name: set(methods)}
    
    for filename, code in files.items():
        if not filename.endswith(".py"): continue
        mod_name = filename.replace(".py", "")
        exports = set()
        methods = {}
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    exports.add(node.name)
                
                if isinstance(node, ast.ClassDef):
                    class_methods_set = set()
                    for child in node.body:
                        if isinstance(child, ast.FunctionDef):
                            class_methods_set.add(child.name)
                    methods[node.name] = class_methods_set
        except Exception: pass
        exports_map[mod_name] = exports
        class_methods[mod_name] = methods
    
    # Check imports in all files
    for filename, code in files.items():
        if not filename.endswith(".py"): continue
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module in exports_map:
                    for alias in node.names:
                        if alias.name not in exports_map[node.module]:
                            # Check if it's a method in a class
                            possible_class = ""
                            for cls, meths in class_methods[node.module].items():
                                if alias.name in meths:
                                    possible_class = cls
                                    break
                            
                            if possible_class:
                                errors.append(f"{filename} imports '{alias.name}' from '{node.module}', but it's a method of the class '{possible_class}'. You must use an instance of '{possible_class}' to call it.")
                            else:
                                errors.append(f"{filename} imports '{alias.name}' from '{node.module}', but it's not defined there.")
        except Exception: pass
        
    return errors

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
                
                # Use actual usage metadata for precision (v27.0 architecture)
                try:
                    usage = response.usage_metadata.prompt_token_count + response.usage_metadata.candidates_token_count
                    logger.info(f"[{label}] Actual Token Usage: {usage}")
                except Exception:
                    # Fallback if metadata is missing
                    usage = len(prompt) // 4 + len(response.text) // 4
                    logger.warning(f"[{label}] Metadata missing, using estimation.")
                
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
            You are The Strategist (Agent 1).
            
            MISSION:
            Formulate a detailed Strategic Plan based on the provided SOURCE MATERIAL and the USER VISION.
            The plan must bridge the gap between academic research and a practical, interactive application.
            
            SOURCE MATERIAL:
            {paper_text[:40000]}
            
            USER VISION:
            "{user_idea}"
            
            CONSTRAINTS:
            - The project must be built using Python.
            - The UI must use Streamlit (app.py).
            - Core logic should be in engine.py and data_loader.py.
            - Ensure the tech stack is precisely matching the research requirements (e.g. specific ML libraries).
            
            OUTPUT (Strict JSON):
            {{
                "project_name": "snake_case_name",
                "user_story": "As a [role], I want to [action] so that [benefit].",
                "use_case": "A detailed description of the real-world application of this research.",
                "tech_stack": "List of core libraries and reasons for choosing them.",
                "spec_markdown": "# [Project Name]\\n\\n## Overview\\n[Description]\\n\\n## Functional Requirements\\n- Feature 1\\n- Feature 2\\n\\n## Technical Architecture\\n- Backend: logic in engine.py\\n- Frontend: UI in app.py\\n\\n## Data Pipeline\\n[How data is loaded and processed]"
            }}
            """
            key = "strategic_plan"
        else:
            prompt = f"""
            You are The Strategist (Agent 1).
            
            MISSION:
            Analyze the provided research paper and generate 10 distinct, high-fidelity project proposals.
            Each proposal should explore a different practical application of the research findings.
            
            PAPER:
            {paper_text[:40000]}
            
            OUTPUT (Strict JSON Array):
            [
                {{
                    "project_name": "Unique Name",
                    "user_story": "...",
                    "use_case": "...",
                    "high_level_logic": "Detailed logic description explaining the core algorithm and libraries.",
                    "spec_markdown": "A comprehensive markdown specification (300-500 words) including technical requirements, data pipeline steps, and expected UI layout." 
                }},
                ... (total 10)
            ]
            
            CRITICAL: Each 'spec_markdown' must be a DEEPLY DETAILED blueprint for the project. Avoid vagueness.
            """
            key = "proposals"

        response = self.generate_content(prompt, model_type="pro", status_reporter=status_reporter, est_tokens=8000)
        try:
            # Surgical JSON extraction
            content = response.strip()
            
            # Find the start and end of the JSON structure
            first_brace = content.find('{')
            first_bracket = content.find('[')
            
            start_idx = -1
            if first_brace != -1 and (first_bracket == -1 or first_brace < first_bracket):
                start_idx = first_brace
                end_idx = content.rfind('}') + 1
            elif first_bracket != -1:
                start_idx = first_bracket
                end_idx = content.rfind(']') + 1
            
            if start_idx != -1 and end_idx != 0:
                clean = content[start_idx:end_idx]
            else:
                clean = content # Fallback
                
            try:
                data = json.loads(clean)
            except json.JSONDecodeError as e:
                # If it looks like it was truncated at the end, try to close it
                if "Expecting value" in str(e) or "Unterminated" in str(e):
                    logger.warning("Strategist: JSON truncated. Attempting recovery...")
                    if key == "proposals":
                        # Try to find the last complete object in the array
                        last_obj_end = clean.rfind('}')
                        if last_obj_end != -1:
                            clean = clean[:last_obj_end+1] + ']'
                            data = json.loads(clean)
                        else: raise e
                    else:
                        # Try to close the object
                        clean += '"": ""}' # Dummy pair to close
                        data = json.loads(clean)
                else: raise e
                
            return {key: data}
        except Exception as e:
            logger.error(f"Strategist JSON Fail: {e}. Response was: {response[:1000]}")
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
        files: requirements.txt (include seaborn, scikit-learn, yfinance), README.md, main.py (entry point), project_structure.json.
        
        CRITICAL: README.md MUST include a 'Data Requirements' section. 
        Explain exactly where the user can get the dataset (e.g., Kaggle, Yahoo Finance API, specific URLs).
        List the expected CSV columns and their data types.
        
        OUTPUT FORMAT (MANDATORY - DO NOT deviate):
        <file name="requirements.txt">
        # Your content here
        </file>
        <file name="README.md">
        # Your content here
        </file>
        <file name="main.py">
        # Your content here
        </file>
        <file name="project_structure.json">
        # Your content here
        </file>
        
        Do NOT include any explanation or prose. Only output the XML file tags.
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
        
        ROBUST PREPROCESSING: Implement a `preprocess_data(df)` function in engine.py or data_loader.py. 
        It MUST:
        1. Handle missing values (fillna or drop).
        2. Normalize column names (lowercase, strip whitespace).
        3. Drop duplicates.
        4. Validate that required columns exist; if not, suggest which columns might be the intended ones.
        
        CRITICAL: At the TOP of engine.py, include an 'EXPORTS' docstring section listing ONLY module-level functions and classes.
        IMPORTANT: Do NOT list methods that are inside a class. 
        Example:
        '''
        EXPORTS:
        - function: standalone_analyze_data(df: pd.DataFrame)
        - class: DataProcessor
        '''
        
        DATA ROBUSTNESS: When loading CSV/Data, use case-insensitive matching for columns (e.g. searching for 'close' or 'price' if 'Close' is needed).
        Reference specific formulas from text if applicable.
        
        OUTPUT FORMAT (MANDATORY - DO NOT deviate):
        <file name="engine.py">
        # Your Python code here
        </file>
        <file name="data_loader.py">
        # Your Python code here
        </file>
        
        Do NOT include any explanation or prose. Only output the XML file tags.
        
        LIBRARY DISCIPLINE (drain3):
        - Correct import: `from drain3.template_miner import TemplateMiner`
        - Correct usage: `miner = TemplateMiner()`
        - Never use `from drain3 import Drain`.
        """
        resp_2 = self.generate_content(prompt_2, "flash", status_reporter, est_tokens=8000) # High estimate
        backend_files = parse_files(resp_2)
        logger.info(f"BACKEND: Parsed files from response: {list(backend_files.keys())}")
        if not backend_files:
            logger.warning(f"BACKEND: No files parsed! Response snippet: {resp_2[:500]}")
        files.update(backend_files)
        
        # Step 3: Frontend Designer (App.py / Main.py) -> Medium Cost
        if status_reporter: status_reporter.update("Frontend", "Building Streamlit UI...", self.limiter.tokens_used, self.limiter.limit)
        
        # Build export hints from backend
        exports_hint = "\n".join([f"Module '{f.replace('.py','')}':\n{files[f][:1000]}" for f in backend_files if f.endswith(".py")])

        prompt_3 = f"""
        ROLE: Frontend Designer.
        PROJECT: {project_name}
        SPEC: {spec}
        
        === BACKEND EXPORTS (READ CAREFULLY) ===
        {exports_hint}
        === END BACKEND EXPORTS ===
        
        TASK: Build the Streamlit interface. 
        USER FRIENDLINESS: 
        1. Add a `st.expander("ℹ️ How to get started")` at the top of the app.
        2. Inside the expander, explain what data is needed, where to download it, and provide a small sample snippet of the expected CSV.
        3. If a required column is missing after upload, provide a `st.selectbox` for the user to manually map columns.
        
        IMPORTANT: You MUST ONLY import functions or classes that are actually defined in the backend code above.
        
        OUTPUT FORMAT (MANDATORY):
        <file name="app.py">
        # Your Streamlit UI code here
        </file>
        """
        resp_3 = self.generate_content(prompt_3, "flash", status_reporter, est_tokens=6000)
        frontend_files = parse_files(resp_3)
        files.update(frontend_files)
        
        # Step 4: Deterministic Validation & Repair (v26.1)
        import_errors = validate_imports(files)
        if import_errors:
            logger.warning(f"ASSEMBLY: Import mismatches detected: {import_errors}")
            if status_reporter: status_reporter.update("Validation", f"Repairing {len(import_errors)} import issues...", self.limiter.tokens_used, self.limiter.limit)
            
            # Group errors by file
            file_errors = {}
            for err in import_errors:
                try:
                    fname = err.split(" imports ")[0]
                    file_errors.setdefault(fname, []).append(err)
                except: continue
            
            # Re-build export map for repair context
            exports_map = {}
            for filename, code in files.items():
                if not filename.endswith(".py"): continue
                mod_name = filename.replace(".py", "")
                exports = set()
                try:
                    import ast
                    tree = ast.parse(code)
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                            exports.add(node.name)
                except: pass
                exports_map[mod_name] = exports

            for fname, errs in file_errors.items():
                if fname in files:
                    logger.info(f"ASSEMBLY: Repairing imports in {fname}")
                    # Provide all current exports as context for repair
                    exports_context = "\n".join([f"Module '{m}': {list(e)}" for m, e in exports_map.items()])
                    prompt_repair = f"""
                    ROLE: Repair Specialist.
                    FILE: {fname}
                    ERRORS: {errs}
                    AVAILABLE EXPORTS:
                    {exports_context}
                    
                    TASK: Rewrite the import section of {fname} to correctly use the available exports.
                    Return ONLY the full corrected code for {fname}. No explanations.
                    """
                    files[fname] = self.repair_code(files[fname], prompt_repair, status_reporter)
            
        # Step 5: Universal Dependency Sync (Phase 4)
        if status_reporter: status_reporter.update("Cleanup", "Synchronizing requirements.txt...", self.limiter.tokens_used, self.limiter.limit)
        
        all_imports = extract_all_imports(files)
        pypi_packages = sorted(set([IMPORT_TO_PYPI_MAP.get(i, i) for i in all_imports]))
        
        # Preserve original requirements if they seem valid, or overwrite
        # We'll overwrite to be deterministic
        files["requirements.txt"] = "\n".join(pypi_packages)
        logger.info(f"ASSEMBLY: Regenerated requirements.txt: {pypi_packages}")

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
