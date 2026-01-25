from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, 
                             QPushButton, QFileDialog, QProgressBar, QFrame)
from PyQt6.QtCore import Qt

class PaperInputTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # Header
        title = QLabel("Phase 1: Strategic Research")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title)
        
        description = QLabel("Upload a research paper and optionally provide your own vision to generate project proposals.")
        description.setStyleSheet("color: #8b949e;")
        layout.addWidget(description)
        
        # Source Selection
        source_layout = QHBoxLayout()
        
        self.upload_btn = QPushButton("📁 Upload Paper (PDF, TXT, TeX)")
        self.upload_btn.setFixedHeight(50)
        self.upload_btn.setMinimumWidth(300)
        self.upload_btn.clicked.connect(self.handle_upload)
        source_layout.addWidget(self.upload_btn)
        
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("color: #8b949e;")
        source_layout.addWidget(self.file_label)
        source_layout.addStretch()
        
        layout.addLayout(source_layout)
        
        # User Vision
        vision_label = QLabel("User Vision (Optional)")
        vision_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(vision_label)
        
        self.vision_input = QTextEdit()
        self.vision_input.setPlaceholderText("If empty, I will generate 10 proposals from the paper content.\nIf provided, I will build YOUR idea based on the research.")
        self.vision_input.setMinimumHeight(200)
        layout.addWidget(self.vision_input)
        
        # Progress Feedback Area
        self.feedback_frame = QFrame()
        self.feedback_frame.setStyleSheet("background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 15px;")
        self.feedback_frame.setVisible(False)
        feedback_layout = QVBoxLayout(self.feedback_frame)
        
        self.feedback_label = QLabel("🧠 Analyzing research paper...")
        self.feedback_label.setStyleSheet("color: #60a5fa; font-size: 11pt; font-weight: bold; border: none;")
        feedback_layout.addWidget(self.feedback_label)
        
        self.feedback_detail = QLabel("Gemini is processing your document. This may take 15-30 seconds.")
        self.feedback_detail.setStyleSheet("color: #8b949e; font-size: 10pt; border: none;")
        feedback_layout.addWidget(self.feedback_detail)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.progress_bar.setStyleSheet("border: none;")
        feedback_layout.addWidget(self.progress_bar)
        
        layout.addWidget(self.feedback_frame)
        
        # Action
        self.analyze_btn = QPushButton("🚀 Analyze & Formulate Strategy")
        self.analyze_btn.setFixedHeight(60)
        self.analyze_btn.setStyleSheet("font-size: 12pt; font-weight: bold; background-color: #2563eb; color: white; border: none;")
        layout.addWidget(self.analyze_btn)
        
        layout.addStretch()
        
    def handle_upload(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Research Paper", "", "Research Papers (*.pdf *.txt *.tex *.md)"
        )
        if file_path:
            import os
            self.file_label.setText(os.path.basename(file_path))
            self.file_label.setStyleSheet("color: #60a5fa; font-weight: bold;")
            self.selected_file = file_path

    def show_progress(self, message="Analyzing research paper..."):
        self.feedback_label.setText(f"🧠 {message}")
        self.feedback_frame.setVisible(True)
        self.analyze_btn.setEnabled(False)

    def hide_progress(self):
        self.feedback_frame.setVisible(False)
        self.analyze_btn.setEnabled(True)

    def update_progress_message(self, message):
        self.feedback_label.setText(f"🧠 {message}")
