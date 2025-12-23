import streamlit as st
import os
import json
import logging
from dotenv import load_dotenv

# Import Agent Components
from research_agent.pipeline import ResearchPipeline

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load Env
load_dotenv()

# Utility Functions
def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except Exception:
        return default

def save_json(path, data):
    try:
        with open(path, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        logger.error(f"Failed to save JSON: {e}")

# Page Config
st.set_page_config(
    page_title="Collaborative Architect (v8.0)",
    page_icon="🏗️",
    layout="wide"
)

# Initialize Session State
if "pipeline" not in st.session_state:
    token = os.getenv("GITHUB_TOKEN")
    st.session_state.pipeline = ResearchPipeline(token)

if "proposal" not in st.session_state:
    st.session_state.proposal = None

if "paper_content" not in st.session_state:
    st.session_state.paper_content = None

# Styles
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
    }
    .status-box {
        padding: 10px;
        border-radius: 5px;
        background-color: #f0f2f6;
        border: 1px solid #d0d2d6;
    }
</style>
""", unsafe_allow_html=True)

# Application Header
st.title("🏗️ Collaborative Architect")
st.caption("Directive v8.0 | Free Tier Optimized | Dual Model Engine")

# Sidebar for User Config
with st.sidebar:
    st.header("Configuration")
    username = st.text_input("GitHub Username", value="Mark-Joseph-42")
    st.session_state.pipeline.set_user(username)
    
    st.divider()
    
    st.subheader("System Status")
    col1, col2 = st.columns(2)
    col1.metric("Architect (Gemma)", "Ready", "High RPD")
    col2.metric("Builder (Gemma)", "Ready", "High RPD")
    
    if st.button("Deep Reset (Clear All)"):
        # Clear Session State
        st.session_state.proposal = None
        st.session_state.paper_content = None
        
        # Delete Workspace
        import shutil
        workspace = st.session_state.pipeline.janitor.workspace_path
        if os.path.exists(workspace):
            try:
                # Initial attempt with shutil
                shutil.rmtree(workspace)
            except Exception:
                # Windows fallback
                import subprocess
                subprocess.run(["rmdir", "/s", "/q", workspace], shell=True)
        
        # Clear __pycache__ everywhere
        try:
            for root, dirs, files in os.walk("."):
                for d in dirs:
                    if d == "__pycache__":
                        shutil.rmtree(os.path.join(root, d))
        except Exception as e:
            logger.warning(f"Failed to clean pycache: {e}")

        # Clear state file if it exists (for persistence feature)
        if os.path.exists("agent_state.json"):
            os.remove("agent_state.json")
            
        st.rerun()

# Main Interface Tabs
tab_proposal, tab_build = st.tabs(["1. Strategic Consultation", "2. Construction"])

# --- TAB 1: PROPOSAL ---
with tab_proposal:
    st.header("Research Analysis")
    
    # Input Method
    input_method = st.radio("Input Source", ["ArXiv Search", "Upload PDF/Text"], horizontal=True)
    
    if input_method == "ArXiv Search":
        topic = st.text_input("ArXiv Topic (e.g. cs.AI, cs.RO)", value="cs.AI")
        if st.button("Search & Analyze"):
            with st.spinner("🤖 Consultant (Pro) is finding and analyzing papers... (This takes ~30s)"):
                # 1. Find Paper
                paper = st.session_state.pipeline.paper_finder.find_latest_paper(topic=topic)
                st.session_state.paper_content = paper
                
                # 2. Generate Proposal
                if paper:
                    proposal = st.session_state.pipeline.generate_proposal(paper)
                    st.session_state.proposal = proposal
                else:
                    st.error("No papers found!")
    
    else:
        uploaded_file = st.file_uploader("Upload Research Paper", type=["txt", "md", "pdf", "tex"])
        if uploaded_file and st.button("Analyze Upload"):
            with st.spinner("🤖 Consultant (Pro) is reading..."):
                content = ""
                
                if uploaded_file.name.endswith(".pdf"):
                    try:
                        import pypdf
                        reader = pypdf.PdfReader(uploaded_file)
                        for page in reader.pages:
                            content += page.extract_text() + "\n"
                    except ImportError:
                         st.error("pypdf not installed. Please install it to read PDFs.")
                    except Exception as e:
                         st.error(f"Failed to read PDF: {e}")
                else:
                    # Text based files (md, txt, tex)
                    content = uploaded_file.read().decode("utf-8")
                
                if content:
                    st.session_state.paper_content = content
                    result = st.session_state.pipeline.generate_proposal(content)
                    if "proposals" in result and result["proposals"]:
                        st.session_state.proposals = result["proposals"]
                    else:
                        st.error("Failed to generate proposals.")

    # Display Proposals Carousel
    if "proposals" in st.session_state and st.session_state.proposals:
        st.divider()
        st.subheader("Cluster of Proposals (Select One)")
        
        proposals = st.session_state.proposals
        proj_names = [p.get("project_name", "Unknown") for p in proposals]
        
        selected_idx = st.selectbox("Select Project to Build", range(len(proposals)), format_func=lambda i: proj_names[i])
        
        selected_proposal = proposals[selected_idx]
        st.session_state.selected_proposal = selected_proposal
        
        st.write(f"**User Story:** {selected_proposal.get('user_story')}")
        st.write(f"**Use Case:** {selected_proposal.get('use_case')}")
        
        with st.expander("View Full Spec", expanded=True):
            st.markdown(selected_proposal.get("spec_markdown", "No Spec"))

        st.info("👇 Proceed to Construction Tab to build this selected project.")
        
    # --- TAB 2: BUILD ---
with tab_build:
    st.header("Autonomous Construction")
    
    if "selected_proposal" not in st.session_state:
        st.warning("⚠️ Please select a proposal in Tab 1 first.")
    else:
        proposal = st.session_state.selected_proposal
        proj_name = proposal.get("project_name", "new_project")
        
        # Allow edit name
        final_proj_name = st.text_input("Project Name", value=proj_name)
        
        st.write(f"Ready to build **{final_proj_name}** using **Gemma-3-27b**.")
        
        if st.button("🚀 Approve & Build Project", type="primary"):
            status_container = st.empty()
            
            # Simple Status Reporter Adapter for Streamlit
            class StreamlitReporter:
                def update(self, phase, message, progress=0):
                    status_container.info(f"**[{phase}]** {message}")
            
            reporter = StreamlitReporter()
            
            with st.spinner("👷 Builder (Gemma-3-27b) is working..."):
                try:
                    repo_url = st.session_state.pipeline.build_project(
                        proposal["spec_markdown"],
                        final_proj_name,
                        status_reporter=reporter
                    )
                    
                    if repo_url:
                        st.balloons()
                        st.success(f"Deployed successfully!")
                        st.markdown(f"### [View on GitHub]({repo_url})")
                    else:
                        st.error("Build failed. Check logs.")
                        
                except Exception as e:
                    st.error(f"Critical Failure: {e}")
