import unittest
from unittest.mock import MagicMock, patch
import os
import shutil
from research_agent.pipeline import ResearchPipeline

class TestResearchPipeline(unittest.TestCase):
    
    @patch('research_agent.pipeline.LLMClient')
    @patch('research_agent.pipeline.GitOps')
    def test_pipeline_flow(self, mock_git_ops, mock_llm_client):
        # Setup Mocks
        mock_llm_instance = mock_llm_client.return_value
        mock_llm_instance.analyze_paper_and_generate_idea.return_value = "# Project Spec"
        # Mocking valid JSON return for code generation
        mock_llm_instance.generate_code.return_value = '{"main.py": "print(\'Hello World\')", "requirements.txt": "requests"}'
        
        mock_git_instance = mock_git_ops.return_value
        mock_git_instance.init_and_push.return_value = True

        # Run Pipeline
        pipeline = ResearchPipeline(workspace_root="c:/agent/test_workspace")
        
        # Ensure we start clean
        if os.path.exists("c:/agent/test_workspace"):
             shutil.rmtree("c:/agent/test_workspace")
        
        pipeline.run("Paper Content Dummy", "test-repo", "token", "user")
        
        # Assertions
        # 1. Check if LLM was called
        mock_llm_instance.analyze_paper_and_generate_idea.assert_called_once()
        mock_llm_instance.generate_code.assert_called_once()
        
        # 2. Check if Git Push was attempted
        mock_git_instance.init_and_push.assert_called_once()
        
        # 3. Check if workspace was cleaned up (Janitor)
        # Since logic deletes it at the end, it should NOT exist now
        self.assertFalse(os.path.exists("c:/agent/test_workspace"), "Janitor should have cleaned up the workspace")

if __name__ == '__main__':
    unittest.main()
