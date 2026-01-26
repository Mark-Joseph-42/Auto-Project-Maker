import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class FrontendDesignerAgent(BaseAgent):
    """
    Phase 2.3 Agent: Implements UI code (Streamlit as target for generated projects).
    """
    def run(self, context: dict) -> dict:
        project_name = context.get("project_name", "")
        spec = context.get("spec_markdown", "")
        backend_exports = context.get("backend_exports", "")
        on_checkpoint = context.get("on_checkpoint")
        
        prompt = f"""
        ROLE: Frontend Designer.
        PROJECT: {project_name}
        SPEC: {spec}
        BACKEND EXPORTS:
        {backend_exports}
        
        TASK: Build the Streamlit interface in app.py.
        Include 'How to get started' expander and column mapping UI.
        
        GRACEFUL DEGRADATION RULES (MANDATORY):
        1. NEVER crash (st.stop()) if backend modules, models, or data are unavailable.
        2. Include demo mode: when model/data is missing, show UI with sample/mock predictions.
        3. Display clear status indicators (st.warning/st.info) for demo vs. production mode.
        4. All imports and file loads should be wrapped in try/except with informative fallback UI.
        5. The app MUST be fully runnable and demonstrate functionality even without external files.
        
        TYPE SAFETY RULES (MANDATORY):
        1. NEVER assume prediction results are arrays. Always normalize first:
           `prediction = result if isinstance(result, (list, np.ndarray)) else [result]`
        2. When displaying predictions, always handle both scalar and array cases.
        3. Use `.item()` or `float()` to safely extract scalar values from numpy arrays.
        
        OUTPUT FORMAT (MANDATORY - XML blocks):
        <file name="app.py">
        # Streamlit code
        </file>
        """
        
        response_text = self.generate_content(prompt, est_tokens=6000, on_checkpoint=on_checkpoint)
        return self._parse_xml_files(response_text)

    def _parse_xml_files(self, text):
        import re
        matches = re.findall(r'<file name="([^"]+)">\s*(.*?)\s*</file>', text, re.DOTALL)
        return {name: content.strip() for name, content in matches}
