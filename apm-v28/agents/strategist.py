import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class StrategistAgent(BaseAgent):
    """
    Phase 1 Agent: Analyzes research and generates project ideas.
    """
    def run(self, context: dict) -> dict:
        paper_text = context.get("paper_text", "")
        user_vision = context.get("user_vision", "")
        on_checkpoint = context.get("on_checkpoint")
        
        if user_vision:
            prompt = self._get_vision_prompt(paper_text, user_vision)
            key = "proposal"
        else:
            prompt = self._get_brainstorm_prompt(paper_text)
            key = "proposals"
            
        response_text = self.generate_content(prompt, est_tokens=8000, on_checkpoint=on_checkpoint)
        result = self.extract_json(response_text)
        
        return {key: result} if result else {}

    def _get_brainstorm_prompt(self, paper_text):
        return f"""
        ROLE: The Strategist (Agent 1).
        MISSION: Analyze the provided research paper and generate 10 distinct project proposals.
        
        PAPER CONTENT:
        {paper_text[:40000]}
        
        OUTPUT (Strict JSON Array):
        [
            {{
                "project_name": "Name",
                "user_story": "As a..., I want to..., so that...",
                "use_case": "Practical application of this research.",
                "spec_markdown": "# Detailed Blueprint\\n\\n## Technical Requirements\\n..."
            }},
            ... (total 10)
        ]
        """

    def _get_vision_prompt(self, paper_text, user_vision):
        return f"""
        ROLE: The Strategist (Agent 1).
        MISSION: Formulate a strategic plan based on research and user vision.
        
        PAPER CONTENT:
        {paper_text[:40000]}
        
        USER VISION:
        {user_vision}
        
        OUTPUT (Strict JSON Object):
        {{
            "project_name": "Name",
            "user_story": "...",
            "use_case": "...",
            "spec_markdown": "# Project Specification\\n\\n## Architecture\\n..."
        }}
        """
