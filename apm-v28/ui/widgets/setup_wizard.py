"""
Setup Wizard - First-launch onboarding for API key configuration.
"""
from PyQt6.QtWidgets import (
    QWizard, QWizardPage, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QComboBox, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QDesktopServices
from PyQt6.QtCore import QUrl
import os


class WelcomePage(QWizardPage):
    """Welcome page introducing APM."""
    
    def __init__(self):
        super().__init__()
        self.setTitle("Welcome to Auto-Project-Maker")
        self.setSubTitle("Let's set up your environment in just a few steps.")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Description
        desc = QLabel(
            "Auto-Project-Maker uses AI to transform research papers into "
            "working applications.\n\n"
            "You'll need:\n"
            "• A Google API Key (for Gemini) OR a local LLM (Ollama)\n"
            "• A GitHub Token (optional, for deployment)"
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 11pt; color: #c9d1d9;")
        layout.addWidget(desc)
        
        layout.addStretch()


class LLMProviderPage(QWizardPage):
    """Select LLM provider."""
    
    def __init__(self):
        super().__init__()
        self.setTitle("Choose Your AI Provider")
        self.setSubTitle("Select how you want to power the AI agents.")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Provider selection
        provider_label = QLabel("AI Provider:")
        provider_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(provider_label)
        
        self.provider_combo = QComboBox()
        self.provider_combo.addItems([
            "Google Gemini (Cloud API)",
            "Ollama (Local Models)"
        ])
        self.provider_combo.setFixedHeight(40)
        self.provider_combo.currentIndexChanged.connect(self._on_provider_changed)
        layout.addWidget(self.provider_combo)
        
        # Register field
        self.registerField("provider", self.provider_combo, "currentIndex")
        
        # Description frame
        self.desc_frame = QFrame()
        self.desc_frame.setStyleSheet(
            "background-color: #161b22; border: 1px solid #30363d; "
            "border-radius: 8px; padding: 15px;"
        )
        desc_layout = QVBoxLayout(self.desc_frame)
        
        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet("color: #8b949e; border: none;")
        desc_layout.addWidget(self.desc_label)
        
        layout.addWidget(self.desc_frame)
        layout.addStretch()
        
        self._on_provider_changed(0)
    
    def _on_provider_changed(self, index):
        if index == 0:
            self.desc_label.setText(
                "Google Gemini uses cloud-based AI models.\n\n"
                "✓ Best quality results\n"
                "✓ Fast performance\n"
                "✗ Requires API key\n"
                "✗ Usage limits apply"
            )
        else:
            self.desc_label.setText(
                "Ollama runs AI models locally on your computer.\n\n"
                "✓ Free and unlimited\n"
                "✓ Works offline\n"
                "✗ Requires Ollama installation\n"
                "✗ Needs good hardware (16GB+ RAM)"
            )


class GeminiKeyPage(QWizardPage):
    """Configure Google Gemini API key."""
    
    def __init__(self):
        super().__init__()
        self.setTitle("Google Gemini Setup")
        self.setSubTitle("Enter your Google API Key to use Gemini.")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Instructions
        instructions = QLabel(
            "1. Go to Google AI Studio\n"
            "2. Create or sign in to your account\n"
            "3. Click 'Get API Key' → 'Create API Key'\n"
            "4. Copy and paste the key below"
        )
        instructions.setStyleSheet("color: #8b949e;")
        layout.addWidget(instructions)
        
        # Link button
        link_btn = QPushButton("🔗 Open Google AI Studio")
        link_btn.setFixedHeight(40)
        link_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl("https://aistudio.google.com/apikey"))
        )
        layout.addWidget(link_btn)
        
        # API Key input
        key_label = QLabel("API Key:")
        key_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(key_label)
        
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("AIza...")
        self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_input.setFixedHeight(45)
        self.key_input.textChanged.connect(self.completeChanged)
        layout.addWidget(self.key_input)
        
        # Show/hide toggle
        self.show_key_btn = QPushButton("👁 Show")
        self.show_key_btn.setFixedWidth(80)
        self.show_key_btn.clicked.connect(self._toggle_visibility)
        layout.addWidget(self.show_key_btn)
        
        self.registerField("gemini_key", self.key_input)
        
        layout.addStretch()
    
    def _toggle_visibility(self):
        if self.key_input.echoMode() == QLineEdit.EchoMode.Password:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.show_key_btn.setText("🔒 Hide")
        else:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_key_btn.setText("👁 Show")
    
    def isComplete(self):
        return len(self.key_input.text().strip()) > 10


class OllamaPage(QWizardPage):
    """Configure Ollama settings."""
    
    def __init__(self):
        super().__init__()
        self.setTitle("Ollama Setup")
        self.setSubTitle("Configure your local Ollama installation.")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Instructions
        instructions = QLabel(
            "1. Install Ollama from ollama.com\n"
            "2. Open terminal and run: ollama pull gemma2:27b\n"
            "3. Keep Ollama running in the background"
        )
        instructions.setStyleSheet("color: #8b949e;")
        layout.addWidget(instructions)
        
        # Link button
        link_btn = QPushButton("🔗 Download Ollama")
        link_btn.setFixedHeight(40)
        link_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl("https://ollama.com/download"))
        )
        layout.addWidget(link_btn)
        
        # Model selection
        model_label = QLabel("Model:")
        model_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(model_label)
        
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "gemma2:27b (Recommended)",
            "codellama:34b",
            "deepseek-coder:33b",
            "mixtral:8x7b"
        ])
        self.model_combo.setFixedHeight(40)
        layout.addWidget(self.model_combo)
        
        self.registerField("ollama_model", self.model_combo, "currentText")
        
        # Host input
        host_label = QLabel("Ollama Host:")
        host_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(host_label)
        
        self.host_input = QLineEdit()
        self.host_input.setText("http://localhost:11434")
        self.host_input.setFixedHeight(40)
        layout.addWidget(self.host_input)
        
        self.registerField("ollama_host", self.host_input)
        
        layout.addStretch()


class GitHubPage(QWizardPage):
    """Configure GitHub token (optional)."""
    
    def __init__(self):
        super().__init__()
        self.setTitle("GitHub Integration (Optional)")
        self.setSubTitle("Add a GitHub token to deploy projects directly.")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Instructions
        instructions = QLabel(
            "This is optional. You can skip and add it later.\n\n"
            "1. Go to GitHub → Settings → Developer Settings\n"
            "2. Click 'Personal access tokens' → 'Tokens (classic)'\n"
            "3. Generate new token with 'repo' scope\n"
            "4. Copy and paste below"
        )
        instructions.setStyleSheet("color: #8b949e;")
        layout.addWidget(instructions)
        
        # Link button
        link_btn = QPushButton("🔗 Open GitHub Token Settings")
        link_btn.setFixedHeight(40)
        link_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(
                QUrl("https://github.com/settings/tokens/new")
            )
        )
        layout.addWidget(link_btn)
        
        # Token input
        token_label = QLabel("GitHub Token:")
        token_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(token_label)
        
        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("ghp_... (optional)")
        self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.token_input.setFixedHeight(45)
        layout.addWidget(self.token_input)
        
        self.registerField("github_token", self.token_input)
        
        layout.addStretch()


class SetupWizard(QWizard):
    """Main setup wizard dialog."""
    
    setup_complete = pyqtSignal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Auto-Project-Maker Setup")
        self.setFixedSize(600, 500)
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)
        
        # Apply dark theme
        self.setStyleSheet("""
            QWizard {
                background-color: #0d1117;
            }
            QWizardPage {
                background-color: #0d1117;
                color: #c9d1d9;
            }
            QLabel {
                color: #c9d1d9;
            }
            QLineEdit, QComboBox {
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 8px;
                color: #c9d1d9;
            }
            QLineEdit:focus, QComboBox:focus {
                border-color: #2563eb;
            }
            QPushButton {
                background-color: #21262d;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 8px 16px;
                color: #c9d1d9;
            }
            QPushButton:hover {
                background-color: #30363d;
            }
        """)
        
        # Add pages
        self.welcome_page = WelcomePage()
        self.provider_page = LLMProviderPage()
        self.gemini_page = GeminiKeyPage()
        self.ollama_page = OllamaPage()
        self.github_page = GitHubPage()
        
        self.addPage(self.welcome_page)
        self.addPage(self.provider_page)
        self.addPage(self.gemini_page)
        self.addPage(self.ollama_page)
        self.addPage(self.github_page)
        
        self.currentIdChanged.connect(self._on_page_changed)
    
    def _on_page_changed(self, page_id):
        """Skip irrelevant pages based on provider selection."""
        pass  # Navigation handled by nextId()
    
    def nextId(self):
        """Control page flow based on provider selection."""
        current = self.currentId()
        
        if current == 1:  # Provider page
            provider = self.field("provider")
            if provider == 0:  # Gemini
                return 2  # Gemini page
            else:  # Ollama
                return 3  # Ollama page
        elif current == 2:  # Gemini page
            return 4  # GitHub page
        elif current == 3:  # Ollama page
            return 4  # GitHub page
        elif current == 4:  # GitHub page
            return -1  # Finish
        
        return super().nextId()
    
    def accept(self):
        """Save configuration and emit signal."""
        config = {
            "provider": "gemini" if self.field("provider") == 0 else "ollama",
            "gemini_key": self.field("gemini_key") or "",
            "ollama_model": self.field("ollama_model") or "gemma2:27b",
            "ollama_host": self.field("ollama_host") or "http://localhost:11434",
            "github_token": self.field("github_token") or ""
        }
        
        self.setup_complete.emit(config)
        super().accept()


def save_config_to_env(config: dict, env_path: str):
    """Save wizard configuration to .env file."""
    lines = []
    
    # Read existing .env if present
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            lines = f.readlines()
    
    # Update or add keys
    key_map = {
        "GOOGLE_API_KEY": config.get("gemini_key", ""),
        "GITHUB_TOKEN": config.get("github_token", ""),
        "LLM_PROVIDER": config.get("provider", "gemini"),
        "OLLAMA_MODEL": config.get("ollama_model", ""),
        "OLLAMA_HOST": config.get("ollama_host", "")
    }
    
    existing_keys = set()
    new_lines = []
    
    for line in lines:
        key = line.split("=")[0].strip() if "=" in line else ""
        if key in key_map:
            existing_keys.add(key)
            if key_map[key]:  # Only write if value exists
                new_lines.append(f"{key}={key_map[key]}\n")
        else:
            new_lines.append(line)
    
    # Add new keys
    for key, value in key_map.items():
        if key not in existing_keys and value:
            new_lines.append(f"{key}={value}\n")
    
    with open(env_path, 'w') as f:
        f.writelines(new_lines)


def needs_setup(env_path: str) -> bool:
    """Check if first-time setup is needed."""
    if not os.path.exists(env_path):
        return True
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Check if any provider is configured
    has_gemini = "GOOGLE_API_KEY=" in content and len(
        content.split("GOOGLE_API_KEY=")[1].split("\n")[0].strip()
    ) > 5
    has_ollama = "LLM_PROVIDER=ollama" in content
    
    return not (has_gemini or has_ollama)
