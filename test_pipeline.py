import unittest
from unittest.mock import MagicMock, patch
import os
import shutil
import json
from research_agent.pipeline import ResearchPipeline

class TestResearchPipeline(unittest.TestCase):
    
    def setUp(self):
        self.github_token = "fake-token"
        self.pipeline = ResearchPipeline(self.github_token)
        self.test_workspace = os.path.abspath("test_workspace")
        # Override workspace root for testing if needed, 
        # but ResearchPipeline uses "cloud_workspace" hardcoded.
        # We'll just mock the janitor's workspace_path
        self.pipeline.janitor.workspace_path = self.test_workspace
        if os.path.exists(self.test_workspace):
            shutil.rmtree(self.test_workspace)
        os.makedirs(self.test_workspace, exist_ok=True)

    def tearDown(self):
        if os.path.exists(self.test_workspace):
            shutil.rmtree(self.test_workspace)

    @patch('research_agent.pipeline.LLMClient')
    @patch('research_agent.pipeline.GitOps')
    @patch('research_agent.pipeline.Conductor')
    def test_pipeline_flow_v22(self, mock_conductor_class, mock_git_ops_class, mock_llm_client_class):
        # Setup Mocks
        mock_llm = mock_llm_client_class.return_value
        mock_git = mock_git_ops_class.return_value
        mock_conductor = mock_conductor_class.return_value
        
        # Instantiate inside the patch to ensure self.pipeline.conductor is the mock
        self.pipeline = ResearchPipeline(self.github_token)
        self.pipeline.janitor.workspace_path = self.test_workspace
        
        mock_llm.run_strategist_persona.return_value = {
            "strategic_plan": {
                "project_name": "TestProject",
                "spec_markdown": "# Spec"
            }
        }
        mock_llm.run_sequential_assembly.return_value = {
            "main.py": "print('hello')",
            "requirements.txt": "requests"
        }
        mock_git.init_and_push.return_value = True
        mock_conductor.get_active_track.return_value = "track_123"

        # 1. Set User
        self.pipeline.set_user("test-user", "test-repo")
        mock_conductor.setup.assert_called_with("test-user", "test-repo")

        # 2. Run Strategist
        result = self.pipeline.run_strategist("Paper text")
        self.assertEqual(result["strategic_plan"]["project_name"], "TestProject")
        mock_llm.run_strategist_persona.assert_called()

        # 3. Run Assembly
        proposal = result["strategic_plan"]
        proposal["track_id"] = "track_123"
        build_result = self.pipeline.run_assembly_line(proposal)
        
        self.assertEqual(build_result["project_name"], "TestProject")
        self.assertIn("main.py", build_result["files"])
        
        # Verify files written to disk
        main_path = os.path.join(self.test_workspace, "main.py")
        self.assertTrue(os.path.exists(main_path))

        # 4. Deploy
        url = self.pipeline.deploy_project(build_result, "test-repo")
        mock_git.init_and_push.assert_called()

if __name__ == '__main__':
    unittest.main()
