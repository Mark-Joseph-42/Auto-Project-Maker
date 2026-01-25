import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class ArchitectAgent(BaseAgent):
    """
    Phase 2.1 Agent: Defines project structure and basic files.
    """
    def run(self, context: dict) -> dict:
        project_name = context.get("project_name", "")
        spec = context.get("spec_markdown", "")
        on_checkpoint = context.get("on_checkpoint")
        
        prompt = f"""
        ROLE: Architect & Integrator.
        PROJECT: {project_name}
        SPEC: {spec}
        TASK: Generate project structure, main entry point, and settings.
        
        ROBUSTNESS RULES (MANDATORY for main.py):
        1. NEVER assume external files (models, data, configs) exist at runtime.
        2. Always include a "demo mode" fallback with synthetic/inline data when files are missing.
        3. For web apps using Streamlit: the sandbox handles port conflicts, no special handling needed.
        4. Include clear user messages distinguishing demo mode vs. production mode.
        5. All file loading MUST use try/except with graceful fallback, never st.stop() on missing files.
        
        OUTPUT FORMAT (MANDATORY - XML blocks):
        <file name="requirements.txt">
        # pip dependencies
        </file>
        <file name="README.md">
        # Project Documentation with Data Requirements
        </file>
        <file name="main.py">
        # Application entry point
        </file>
        <file name="project_structure.json">
        {{ "files": ["main.py", "engine.py", ...] }}
        </file>
        """
        
        response_text = self.generate_content(prompt, est_tokens=4000, on_checkpoint=on_checkpoint)
        return self._parse_xml_files(response_text)

    def _parse_xml_files(self, text):
        import re
        matches = re.findall(r'<file name="([^"]+)">\s*(.*?)\s*</file>', text, re.DOTALL)
        return {name: content.strip() for name, content in matches}
