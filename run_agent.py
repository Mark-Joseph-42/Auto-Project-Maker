import os
import argparse
import sys
from dotenv import load_dotenv

# Load env variables from .env file if it exists
load_dotenv()

# Make sure we can import from the package
sys.path.append(os.getcwd())

from research_agent.pipeline import ResearchPipeline

def main():
    parser = argparse.ArgumentParser(description="Autonomous Research-to-Code Agent")
    parser.add_argument("paper_file", nargs='?', help="Optional: Path to research paper text. If omitted, agent searches ArXiv.")
    parser.add_argument("--repo", help="Optional: Name of the GitHub repository. If omitted, one will be generated.")
    parser.add_argument("--user", required=True, help="GitHub username")
    parser.add_argument("--token", help="GitHub Personal Access Token (or set GITHUB_TOKEN env var)")
    
    args = parser.parse_args()
    
    github_token = args.token or os.getenv("GITHUB_TOKEN")
    if not github_token:
        print("Error: GitHub Token is required via --token or GITHUB_TOKEN env var.")
        return

    # Read paper content if file provided
    paper_content = None
    if args.paper_file:
        if not os.path.exists(args.paper_file):
            print(f"Error: Paper file not found at {args.paper_file}")
            return
            
        with open(args.paper_file, 'r', encoding='utf-8') as f:
            paper_content = f.read()

    pipeline = ResearchPipeline(github_token)
    pipeline.run(args.user, paper_content=paper_content, repo_name=args.repo)

if __name__ == "__main__":
    main()
