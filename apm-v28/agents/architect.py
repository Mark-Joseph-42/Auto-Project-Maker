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
