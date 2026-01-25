from PyQt6.QtCore import QThread, pyqtSignal, QObject

class WorkerSignals(QObject):
    """Signals for async worker threads."""
    started = pyqtSignal()
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

class AnalysisWorker(QThread):
    """Worker thread for research paper analysis (Phase 1)."""
    signals = None
    
    def __init__(self, coordinator, paper_text, user_vision):
        super().__init__()
        self.signals = WorkerSignals()
        self.coordinator = coordinator
        self.paper_text = paper_text
        self.user_vision = user_vision

    def run(self):
        try:
            self.signals.started.emit()
            self.signals.progress.emit("Analyzing research paper...")
            proposals = self.coordinator.start_research(self.paper_text, self.user_vision)
            self.signals.finished.emit(proposals)
        except Exception as e:
            self.signals.error.emit(str(e))

class BuildWorker(QThread):
    """Worker thread for project assembly (Phase 2)."""
    signals = None
    
    def __init__(self, assembly_line, proposal):
        super().__init__()
        self.signals = WorkerSignals()
        self.assembly_line = assembly_line
        self.proposal = proposal

    def run(self):
        try:
            self.signals.started.emit()
            self.assembly_line.build_project(
                self.proposal, 
                on_progress=lambda msg: self.signals.progress.emit(msg)
            )
            self.signals.finished.emit(True)
        except Exception as e:
            self.signals.error.emit(str(e))

class DeployWorker(QThread):
    """Worker thread for GitHub deployment."""
    signals = None
    
    def __init__(self, assembly_line, repo_name, token, username):
        super().__init__()
        self.signals = WorkerSignals()
        self.assembly_line = assembly_line
        self.repo_name = repo_name
        self.token = token
        self.username = username

    def run(self):
        try:
            self.signals.started.emit()
            self.signals.progress.emit("Deploying to GitHub...")
            url = self.assembly_line.deploy(self.repo_name, self.token, self.username)
            self.signals.finished.emit(url)
        except Exception as e:
            self.signals.error.emit(str(e))
