from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal

class ProposalTab(QWidget):
    project_selected = pyqtSignal(str) # project_name
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("Phase 2: Strategic Proposals")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title)
        
        self.status_label = QLabel("Analysis complete. Review proposals below.")
        self.status_label.setStyleSheet("color: #8b949e;")
        layout.addWidget(self.status_label)
        
        # Scroll Area for Proposals
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background-color: transparent;")
        
        self.container = QWidget()
        self.container_layout = QVBoxLayout(self.container)
        self.container_layout.setSpacing(20)
        
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)
        
        # Placeholder message
        self.empty_label = QLabel("Submit a research paper in Tab 1 to see proposals here.")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setStyleSheet("color: #484f58; font-size: 12pt; margin-top: 100px;")
        self.container_layout.addWidget(self.empty_label)

    def clear_proposals(self):
        while self.container_layout.count():
            child = self.container_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
    def add_proposal(self, name, description, benefits):
        # Remove empty label if present
        if self.empty_label:
            self.empty_label.hide()
            
        card = QFrame()
        card.setStyleSheet("background-color: #161b22; border: 1px solid #30363d; border-radius: 8px;")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        
        name_label = QLabel(name)
        name_label.setStyleSheet("font-size: 12pt; font-weight: bold; color: #60a5fa; border: none;")
        card_layout.addWidget(name_label)
        
        desc_label = QLabel(description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("border: none; color: #c9d1d9;")
        card_layout.addWidget(desc_label)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        select_btn = QPushButton("Select this Project")
        select_btn.setFixedWidth(200)
        select_btn.clicked.connect(lambda: self.on_select(name, description))
        btn_layout.addWidget(select_btn)
        
        card_layout.addLayout(btn_layout)
        
        self.container_layout.addWidget(card)

    def on_select(self, name, description):
        self.project_selected.emit(name)
