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
st.title("🏗️ Collaborative Architect (v22.0)")
st.caption("The 6-Specialist Assembly Line | Gemma-3-27b Engine")

# Sidebar: Initialization & Resources
with st.sidebar:
    st.header("1. Identity & Config")
    
    # helper for "State-less" privacy - default to empty or session state
    if "gh_user" not in st.session_state: st.session_state.gh_user = ""
    if "gh_repo" not in st.session_state: st.session_state.gh_repo = ""
    
    username = st.text_input("GitHub Username (Required)", value=st.session_state.gh_user, placeholder="e.g. User-name")
    st.session_state.gh_user = username
    
    repo_name = st.text_input("Target Repository (Optional)", value=st.session_state.gh_repo, placeholder="Auto-Generated if blank")
    st.session_state.gh_repo = repo_name
    
    st.session_state.pipeline.set_user(username)
    
    janitor_active = st.checkbox("Auto-clean local files after push?", value=False, help="Release disk space by deleting workspace after deploy.")
    st.session_state.janitor_active = janitor_active
    
    st.divider()
    
    st.header("AI Resource Usage (v23.0)")
    # Poll status.json for TPM
    status_data = load_json("status.json", default={"tpm_usage": 0, "tpm_limit": 15000})
    tpm_usage = status_data.get("tpm_usage", 0)
    tpm_limit = status_data.get("tpm_limit", 15000)
    
    # Calculate progress (clamp to 1.0)
    progress_val = min(tpm_usage / tpm_limit, 1.0)
    st.progress(progress_val, text=f"TPM: {tpm_usage} / {tpm_limit}")
    
    if tpm_usage > 12000:
        st.caption("⚠️ Throttling Active: Cooling down...")
    
    st.divider()
    
    st.header("Researcher's Toolkit")
    st.markdown("""
    *   [arXiv.org (CS/Physics)](https://arxiv.org/)
    *   [Semantic Scholar](https://www.semanticscholar.org/)
    *   [DOAJ (Open Access)](https://doaj.org/)
    *   [CORE (Aggregator)](https://core.ac.uk/)
    *   [BASE Logic](https://www.base-search.net/)
    """)
    
    st.divider()
    
    if st.button("Deep Reset (Clear Session)"):
        # Clear Session State
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        
        # Delete Workspace
        import shutil
        workspace = st.session_state.get("pipeline").janitor.workspace_path if "pipeline" in st.session_state else "cloud_workspace"
        if os.path.exists(workspace):
            try:
                shutil.rmtree(workspace)
            except Exception:
                # Windows fallback
                import subprocess
                subprocess.run(["rmdir", "/s", "/q", workspace], shell=True)
        st.rerun()

# Main Interface Tabs
tab_proposal, tab_build = st.tabs(["1. Strategic Consultation", "2. Construction"])

# --- TAB 1: PROPOSAL ---
with tab_proposal:
    st.header("Phase 1: Strategic Research (The Strategist)")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("A. Research Source")
        uploaded_file = st.file_uploader("Upload Paper (PDF/TeX/TXT)", type=["txt", "md", "pdf", "tex"])
        
    with col_b:
        st.subheader("B. User Vision (Branching)")
        user_idea = st.text_area("Your Idea (Optional)", height=150, placeholder="If empty, I will generate 10 proposals from the paper.\nIf filled, I will build YOUR idea based on the paper.")
    
    if st.button("Analyze & Formulate Strategy"):
        if not uploaded_file:
            st.warning("Please upload a paper to proceed.")
        else:
            with st.spinner("🤖 Agent 1 (Strategist) is formulating the plan..."):
                # Extract Text
                content = ""
                if uploaded_file.name.endswith(".pdf"):
                    try:
                        import pypdf
                        reader = pypdf.PdfReader(uploaded_file)
                        for page in reader.pages:
                            content += page.extract_text() + "\n"
                    except: st.error("Install pypdf!")
                else:
                    content = uploaded_file.read().decode("utf-8")
                
                if content:
                    st.session_state.paper_content = content
                    # Pass both content and user_idea to pipeline
                    result = st.session_state.pipeline.run_strategist(content, user_idea)
                    
                    if "proposals" in result:
                        st.session_state.proposals = result["proposals"]
                        st.toast("Strategist: 10 Proposals Generated", icon="🧠")
                    elif "strategic_plan" in result:
                        st.session_state.proposals = [result["strategic_plan"]] # Treat as single selected proposal
                        st.session_state.selected_proposal = result["strategic_plan"] # Auto-select for next phase
                        st.toast("Strategist: User Plan Formulated", icon="🎯")
                    else:
                        st.error("Strategist failed to generate output.")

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
    st.header("Phase 2 & 3: Assembly Line & Verification")
    
    if "selected_proposal" not in st.session_state:
        st.warning("⚠️ Please select a proposal in Tab 1 first.")
    else:
        proposal = st.session_state.selected_proposal
        proj_name = proposal.get("project_name", "new_project")
        
        # Display Plan
        st.subheader(f"Building: {proj_name}")
        with st.expander("View Blueprint", expanded=False):
            st.markdown(proposal.get("spec_markdown", "No Spec"))
        
        col_build, col_verify = st.columns(2)
        
        with col_build:
            if st.button("🚀 Start Assembly Line", type="primary"):
                status_container = st.empty()
                
                # Adapter
                class StreamlitReporter:
                    def update(self, phase, message, tpm_usage=0, tpm_limit=15000):
                        status_container.info(f"**[{phase}]** {message} (TPM: {tpm_usage})")
                
                reporter = StreamlitReporter()
                
                with st.spinner("Factory Active: 6-Specialist Chain running..."):
                    try:
                        # Modified pipeline call (v22.0)
                        # Phase 2: Build
                        build_result = st.session_state.pipeline.run_assembly_line(
                            proposal, 
                            status_reporter=reporter
                        )
                        st.session_state.build_result = build_result
                        st.success("Assembly Complete! Project Built locally.")
                        
                        # Phase 3: Launch Sandbox
                        st.toast("Launching Visual Sandbox...", icon="🧪")
                        # Launch app.py in background on port 8502
                        workspace = st.session_state.pipeline.janitor.workspace_path
                        app_path = os.path.join(workspace, "app.py")
                        
                        import subprocess
                        # Kill existing 8502 if any (simple approach) or rely on streamlit re-run
                        # For now, just try to launch
                        # python -m streamlit run cloud_workspace/app.py --server.port 8502
                        if os.path.exists(app_path):
                            # LOGIC DOCTOR: Capture stderr to file
                            err_log = open("sandbox_error.log", "w")
                            subprocess.Popen(
                                ["python", "-m", "streamlit", "run", app_path, "--server.port", "8502", "--server.headless", "true"],
                                cwd=workspace,
                                stderr=err_log
                            )
                            st.session_state.sandbox_active = True
                        
                    except Exception as e:
                        st.error(f"Assembly Failure: {e}")

        # Logic Doctor: Runtime Diagnostics (v24.0)
        if st.session_state.get("sandbox_active"):
            st.divider()
            st.subheader("🚑 Logic Doctor (Runtime)")
            
            if os.path.exists("sandbox_error.log"):
                with open("sandbox_error.log", "r") as f:
                    log_content = f.read()
                
                # Simple heuristic: Look for Traceback
                if "Traceback" in log_content:
                    st.error("Runtime Error Detected in Sandbox!")
                    st.code(log_content[-1000:], language="bash") # Show last 1000 chars
                    
                    # Manual Refactor Trigger
                    col_doc_1, col_doc_2 = st.columns(2)
                    target_file = col_doc_1.text_input("Target File to Fix", value="engine.py")
                    
                    if col_doc_2.button("💊 Auto-Refactor (Fix Bug)"):
                        with st.spinner("Logic Doctor: Healing Code..."):
                            success = st.session_state.pipeline.refactor_file(target_file, log_content[-2000:])
                            if success:
                                st.success(f"Successfully patched {target_file}. Restarting Sandbox...")
                                st.session_state.sandbox_active = False # Reset state to force manual restart or auto-reload if we implemented that
                            else:
                                st.error("Refactor failed.")
                else:
                    st.success("Sandbox running smoothly (No Traceback detected).")
        # Verification & Deploy
        if "build_result" in st.session_state:
            st.divider()
            st.subheader("Phase 3: Visual Sandbox")
            st.markdown(f"**Live Preview**: [http://localhost:8502](http://localhost:8502) (Wait ~5s to load)")
            
            st.info("👇 Manual Verification Required")
            
            if st.button("✅ Verified: Deploy to GitHub"):
                 # Phase 4: Deploy
                 with st.spinner("Janitor: Deploying & Cleaning..."):
                     repo_url = st.session_state.pipeline.deploy_project(
                         st.session_state.build_result, 
                         st.session_state.gh_repo,
                         clean_local = st.session_state.janitor_active
                     )
                     if repo_url:
                         st.balloons()
                         st.success("Deployed Successfully!")
                         st.markdown(f"### [View on GitHub]({repo_url})")
                     else:
                         st.error("Deployment failed.")
