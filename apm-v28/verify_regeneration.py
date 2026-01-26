import os
import sys
import logging
from core.document_parser import DocumentParser
from agents.agent_coordinator import AgentCoordinator
from pipeline.file_manager import FileManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def verify_regeneration():
    pdf_path = r"c:\Users\Benny\collaborative-architect\sample-easy.pdf"
    workspace_path = r"c:\Users\Benny\collaborative-architect\apm-v28\cloud_workspace"
    checkpoint_dir = r"c:\Users\Benny\collaborative-architect\apm-v28\.checkpoints"
    
    if not os.path.exists(pdf_path):
        print(f"Error: PDF not found at {pdf_path}")
        return

    print("--- Phase 1: Parsing PDF ---")
    paper_text = DocumentParser.parse(pdf_path)
    print(f"Extracted {len(paper_text)} characters.")

    print("\n--- Phase 2: Initializing Coordinator ---")
    coordinator = AgentCoordinator(checkpoint_dir)
    
    print("\n--- Phase 3: Running Strategist ---")
    proposals = coordinator.start_research(paper_text, "A robust house price predictor app")
    if not proposals:
        print("Error: No proposals generated.")
        return
    
    selected_proposal = proposals[0]
    print(f"Selected Proposal: {selected_proposal['project_name']}")

    print("\n--- Phase 4: Running Assembly Line (New Prompts!) ---")
    # Using the coordinator directly to trigger the agents with new prompts
    files = coordinator.run_assembly(selected_proposal)
    
    print(f"\n--- Phase 5: Writing files to {workspace_path} ---")
    file_manager = FileManager(workspace_path)
    # file_manager.clear_workspace() # commenting out to be safe, but write_file overwrites
    for filename, content in files.items():
        file_manager.write_file(filename, content)
        print(f"Written: {filename}")

    print("\n--- Verification Complete! ---")
    print("Please check the generated flies in cloud_workspace for 'demo mode' fallbacks.")

if __name__ == "__main__":
    verify_regeneration()
