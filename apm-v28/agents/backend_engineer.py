import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class BackendEngineerAgent(BaseAgent):
    """
    Phase 2.2 Agent: Implements core logic and data loading.
    """
    def run(self, context: dict) -> dict:
        project_name = context.get("project_name", "")
        spec = context.get("spec_markdown", "")
        on_checkpoint = context.get("on_checkpoint")
        
        prompt = f"""
        ROLE: Backend Engineer.
        PROJECT: {project_name}
        SPEC: {spec}
        TASK: Implement core logic engine and data loading.
        
        MANDATORY:
        1. engine.py: Core algorithm logic. Include 'EXPORTS' docstring.
        2. data_loader.py: ETL logic with robust preprocessing (NaN handling, normalization).
        
        SELF-CONTAINED CODE RULES (MANDATORY):
        1. NEVER depend on external pre-trained model files (.pkl, .joblib, .h5, .pt).
        2. engine.py MUST include a `create_demo_model()` function that creates a working dummy model inline.
        3. If ML is required, include simple training code using synthetic/generated data.
        4. data_loader.py MUST have a `load_or_generate_sample_data()` fallback when no dataset exists.
        5. All external file dependencies must be gracefully handled with try/except and fallback logic.
        6. The generated code must be fully runnable without ANY external files.
        
        RETURN TYPE CONTRACTS (MANDATORY):
        1. All predict/inference functions MUST return a list/array, never a scalar.
           - WRONG: return 0.85
           - CORRECT: return [0.85]  # or np.array([0.85])
        2. If returning probabilities for multiple classes, return shape (n_samples, n_classes).
        3. Document the exact return type in a docstring for every exported function.
        
        OUTPUT FORMAT (MANDATORY - XML blocks):
        <file name="engine.py">
        # Python code
        </file>
        <file name="data_loader.py">
        # Python code
        </file>
        """
        
        response_text = self.generate_content(prompt, est_tokens=8000, on_checkpoint=on_checkpoint)
        return self._parse_xml_files(response_text)

    def _parse_xml_files(self, text):
        import re
        matches = re.findall(r'<file name="([^"]+)">\s*(.*?)\s*</file>', text, re.DOTALL)
        return {name: content.strip() for name, content in matches}
