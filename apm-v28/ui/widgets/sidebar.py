from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QCheckBox, QFrame
from PyQt6.QtCore import Qt

class Sidebar(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedWidth(250)
        self.setStyleSheet("background-color: #161b22; border-right: 1px solid #30363d;")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(15)
        
        # Identity Section
        layout.addWidget(self.create_header("GITHUB CONFIG"))
        
        self.gh_user = QLineEdit()
        self.gh_user.setPlaceholderText("GitHub Username")
        layout.addWidget(self.gh_user)
        
        self.gh_repo = QLineEdit()
        self.gh_repo.setPlaceholderText("Target Repository (Optional)")
        layout.addWidget(self.gh_repo)
        
        self.gh_branch = QLineEdit()
        self.gh_branch.setPlaceholderText("Push to Branch (default: main)")
        self.gh_branch.setText("main")
        layout.addWidget(self.gh_branch)
        
        layout.addSpacing(20)
        
        # Options Section
        layout.addWidget(self.create_header("OPTIONS"))
        
        self.auto_clean = QCheckBox("Auto-clean workspace")
        self.auto_clean.setChecked(True)
        layout.addWidget(self.auto_clean)
        
        self.verbose_logs = QCheckBox("Verbose logs")
        layout.addWidget(self.verbose_logs)
        
        layout.addStretch()
        
        # Reset Button
        self.reset_btn = QPushButton("Deep Reset")
        self.reset_btn.setStyleSheet("color: #ef4444; border-color: #ef4444;")
        layout.addWidget(self.reset_btn)
        
    def create_header(self, text):
        label = QLabel(text)
        label.setStyleSheet("color: #8b949e; font-size: 9pt; font-weight: bold; letter-spacing: 1px;")
        return label
