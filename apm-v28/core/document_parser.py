import os
import pypdf
import re

class DocumentParser:
    """
    Unified parser for research papers in PDF, TXT, TeX, and MD formats.
    """
    @staticmethod
    def parse(file_path: str) -> str:
        if not os.path.exists(file_path):
            return ""
            
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == ".pdf":
            return DocumentParser._parse_pdf(file_path)
        elif ext == ".tex":
            return DocumentParser._parse_tex(file_path)
        else:
            # Default to text-based files (txt, md, etc.)
            return DocumentParser._parse_text(file_path)

    @staticmethod
    def _parse_pdf(file_path: str) -> str:
        text = ""
        try:
            reader = pypdf.PdfReader(file_path)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        except Exception as e:
            print(f"PDF Parse Error: {e}")
        return text

    @staticmethod
    def _parse_text(file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            print(f"Text Parse Error: {e}")
            return ""

    @staticmethod
    def _parse_tex(file_path: str) -> str:
        text = DocumentParser._parse_text(file_path)
        if not text:
            return ""
            
        # Strip common LaTeX commands
        # 1. Strip comments
        text = re.sub(r'%.*', '', text)
        # 2. Strip preamble
        text = re.sub(r'\\documentclass\[.*?\]\{.*?\}', '', text, flags=re.DOTALL)
        text = re.sub(r'\\usepackage\[.*?\]\{.*?\}', '', text, flags=re.DOTALL)
        # 3. Strip simple commands like \section{...}, \textbf{...}
        text = re.sub(r'\\[a-z]+\{', '', text)
        text = text.replace('}', '')
        # 4. Strip environment tags \begin{...}, \end{...}
        text = re.sub(r'\\(begin|end)\{.*?\}', '', text)
        
        # Cleanup whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
