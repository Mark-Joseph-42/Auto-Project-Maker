from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal

class HistoryTab(QWidget):
    restore_requested = pyqtSignal(str) # checkpoint_id

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("Phase 4: Conductor & History")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title)
        
        self.status_label = QLabel("Persisted project tracks and checkpoints.")
        self.status_label.setStyleSheet("color: #8b949e;")
        layout.addWidget(self.status_label)
        
        # Scroll Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background-color: transparent;")
        
        self.container = QWidget()
        self.container_layout = QVBoxLayout(self.container)
        self.container_layout.setSpacing(15)
        self.container_layout.addStretch()
        
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

    def update_history(self, checkpoints):
        # Clear
        while self.container_layout.count() > 1: # keep stretch
            child = self.container_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
        if not checkpoints:
            empty = QLabel("No project history found.")
            empty.setStyleSheet("color: #484f58; margin-top: 50px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.container_layout.insertWidget(0, empty)
            return

        for cp_id in checkpoints:
            item = QFrame()
            item.setStyleSheet("background-color: #161b22; border: 1px solid #30363d; border-radius: 6px;")
            item_layout = QHBoxLayout(item)
            
            label = QLabel(f"📦 {cp_id}")
            label.setStyleSheet("font-weight: bold; border: none;")
            item_layout.addWidget(label)
            
            item_layout.addStretch()
            
            restore_btn = QPushButton("Restore State")
            restore_btn.setFixedWidth(120)
            restore_btn.clicked.connect(lambda checked, cid=cp_id: self.restore_requested.emit(cid))
            item_layout.addWidget(restore_btn)
            
            self.container_layout.insertWidget(self.container_layout.count() - 1, item)
