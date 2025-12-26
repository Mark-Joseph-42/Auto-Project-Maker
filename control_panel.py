import streamlit as st
import os
import json
import logging
import warnings
# Suppress the end-of-support warning from google.generativeai
warnings.filterwarnings("ignore", category=FutureWarning, module="google.generativeai")
from dotenv import load_dotenv

# Import Agent Components
from research_agent.pipeline import ResearchPipeline
from research_agent.sandbox_runner import SandboxRunner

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

if "sandbox_runner" not in st.session_state:
    st.session_state.sandbox_runner = SandboxRunner(os.path.abspath("cloud_workspace"))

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

    branch_name = st.text_input("Push to Branch", value="main", help="Default is 'main'. Use 'master' for older repos.")
    st.session_state.gh_branch = branch_name
    
    # /conductor:setup
    st.session_state.pipeline.set_user(username, repo_name)
    
    # Show Active Track
    active_track = st.session_state.pipeline.conductor.get_active_track()
    if active_track:
        st.info(f"🎶 Conductor: Tracking {active_track}")
    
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
        # 1. Stop Sandbox if running
        if "sandbox_runner" in st.session_state:
             st.session_state.sandbox_runner.stop()
        
        # 2. Delete Workspace using Janitor for aggressive cleanup
        if "pipeline" in st.session_state:
             st.session_state.pipeline.janitor.cleanup_workspace()
        else:
             # Fallback if pipeline not initialized
             import shutil
             workspace = "cloud_workspace"
             if os.path.exists(workspace):
                 try:
                     shutil.rmtree(workspace)
                 except Exception:
                     import subprocess
                     subprocess.run(["rmdir", "/s", "/q", workspace], shell=True)
        
        # 3. Clear Session State
        for key in list(st.session_state.keys()):
            del st.session_state[key]
            
        st.rerun()

# Main Interface Tabs
tab_proposal, tab_build, tab_doctor = st.tabs(["1. Strategic Consultation", "2. Construction", "3. Logic Doctor"])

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
                        workspace = st.session_state.pipeline.janitor.workspace_path
                        app_path = os.path.join(workspace, "app.py")
                        
                        if os.path.exists(app_path):
                            if st.session_state.sandbox_runner.start("app.py", is_streamlit=True):
                                st.session_state.sandbox_active = True
                            else:
                                st.error("Failed to start Sandbox.")
                        else:
                            st.error("app.py not found in workspace.")
                        
                    except Exception as e:
                        st.error(f"Assembly Failure: {e}")

        # Phase 3: Visual Sandbox & Terminal
        if st.session_state.get("sandbox_active"):
            st.divider()
            col_preview, col_term = st.columns([1, 1])
            
            with col_preview:
                st.subheader("🧪 Visual Sandbox")
                st.markdown(f"**Preview**: [http://localhost:8502](http://localhost:8502)")
                if st.button("⏹️ Stop Sandbox"):
                    st.session_state.sandbox_runner.stop()
                    st.session_state.sandbox_active = False
                    st.rerun()
            
            with col_term:
                st.subheader("📟 Live Terminal")
                logs = st.session_state.sandbox_runner.get_logs()
                if "terminal_logs" not in st.session_state:
                    st.session_state.terminal_logs = []
                st.session_state.terminal_logs.extend(logs)
                # Display last 50 lines
                st.code("\n".join(st.session_state.terminal_logs[-50:]), language="bash")
                if st.button("🔄 Refresh Logs"):
                    st.rerun()

            # Logic Doctor Integration
            error_content = "\n".join(st.session_state.terminal_logs[-100:])
            if "Traceback" in error_content:
                st.warning("🚨 Runtime Error detected! Logic Doctor ready.")
                with st.expander("🚑 Logic Doctor (Runtime Diagnostics)", expanded=True):
                    st.error("Traceback found in logs.")
                    col_doc_1, col_doc_2 = st.columns(2)
                    target_file = col_doc_1.text_input("File to fix", value="app.py")
                    if col_doc_2.button("💊 Auto-Refactor"):
                        with st.spinner("Healing code..."):
                            success = st.session_state.pipeline.refactor_file(target_file, error_content)
                            if success:
                                st.success(f"Patched {target_file}. Restart the sandbox to apply.")
                            else:
                                st.error("Failed to heal.")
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
                         clean_local = st.session_state.janitor_active,
                         branch_name = st.session_state.get("gh_branch", "main")
                     )
                     if repo_url:
                         st.balloons()
                         st.success("Deployed Successfully!")
                         st.markdown(f"### [View on GitHub]({repo_url})")
                     else:
                         st.error("Deployment failed.")

# --- TAB 3: LOGIC DOCTOR ---
with tab_doctor:
    st.header("🚑 Logic Doctor (Manual Refactor)")
    
    workspace = st.session_state.pipeline.janitor.workspace_path
    
    if not os.path.exists(workspace):
        st.warning("No workspace found. Build a project first.")
    else:
        # File browser
        all_files = []
        for root, dirs, filenames in os.walk(workspace):
            if ".git" in dirs:
                dirs.remove(".git")
            if "__pycache__" in dirs:
                dirs.remove("__pycache__")
                
            for f in filenames:
                rel_path = os.path.relpath(os.path.join(root, f), workspace)
                all_files.append(rel_path)
        
        col_list, col_edit = st.columns([1, 2])
        
        with col_list:
            selected_file = st.selectbox("Select File to Edit", sorted(all_files))
            new_file_name = st.text_input("Create New File (path/name.py)", placeholder="e.g. tests/test_api.py")
            if st.button("➕ Create File") and new_file_name:
                if st.session_state.pipeline.create_file(new_file_name, "# New File Content"):
                    st.success(f"Created {new_file_name}")
                    st.rerun()
        
        with col_edit:
            if selected_file:
                filepath = os.path.join(workspace, selected_file)
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    
                    st.subheader(f"📝 Editing: {selected_file}")
                    edited_code = st.text_area("Source Code", value=content, height=500, label_visibility="collapsed")
                    
                    c1, c2 = st.columns(2)
                    if c1.button("💾 Save Local Changes"):
                        with open(filepath, "w", encoding="utf-8") as f:
                            f.write(edited_code)
                        st.toast(f"Saved {selected_file}", icon="💾")
                    
                    if c2.button("💊 AI Refactor (Repair)"):
                        fix_instruction = st.text_input("Instructions for AI", placeholder="e.g. Fix the PCAP loading logic...")
                        if fix_instruction:
                            with st.spinner("Logic Doctor is operating..."):
                                success = st.session_state.pipeline.refactor_file(selected_file, fix_instruction)
                                if success:
                                    st.success("Refactored successfully! Refresh to see changes.")
                                    st.rerun()
                                else:
                                    st.error("Refactor failed.")
                        else:
                            st.warning("Please provide instructions for the AI.")
                except Exception as e:
                    st.error(f"Error reading file: {e}")
