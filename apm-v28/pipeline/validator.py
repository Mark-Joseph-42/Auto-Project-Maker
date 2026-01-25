import ast
import logging
import sys

logger = logging.getLogger(__name__)

class ProjectValidator:
    """
    Validates Python files for syntax errors and import consistency.
    """
    def validate(self, files: dict) -> dict:
        errors = {}
        
        # 1. Syntax Check
        for filename, code in files.items():
            if filename.endswith(".py"):
                try:
                    ast.parse(code)
                except SyntaxError as e:
                    errors[filename] = f"Syntax Error: {e}"
                    
        # 2. Import Check (if no syntax errors in relevant files)
        if not errors:
            import_mismatches = self._check_imports(files)
            errors.update(import_mismatches)
            
        return errors

    def _check_imports(self, files: dict) -> dict:
        mismatches = {}
        exports_map = {} # mod_name -> set(exports)
        
        for filename, code in files.items():
            if not filename.endswith(".py"): continue
            mod_name = filename.replace(".py", "")
            try:
                tree = ast.parse(code)
                exports = {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
                exports_map[mod_name] = exports
            except: pass
            
        for filename, code in files.items():
            if not filename.endswith(".py"): continue
            try:
                tree = ast.parse(code)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ImportFrom) and node.module in exports_map:
                        for alias in node.names:
                            if alias.name not in exports_map[node.module]:
                                mismatches[filename] = f"Import Error: '{alias.name}' not found in '{node.module}'"
            except: pass
            
        return mismatches
