#!/usr/bin/env python3
"""
Semantic Analyzer - Extract semantic information from code structure.

Uses heuristics and conventions to infer:
- Component roles from naming patterns
- Dependencies from imports
- Contracts from function signatures
- Data flow from call graphs
- Domain from keywords/imports
"""

import ast
import re
from pathlib import Path
from typing import Dict, List, Any, Set
import logging


class SemanticAnalyzer:
    """Extract semantic information using heuristics."""

    # Role patterns from directory/file naming
    ROLE_PATTERNS = {
        r"solver[/\\]": "Physics solver - numerical methods",
        r"utils?[/\\]": "Utility functions - helpers and tools",
        r"data.?loaders?": "I/O - load external data formats",
        r"api[/\\]": "API layer - HTTP endpoints or public interface",
        r"models?[/\\]": "Data models - domain objects",
        r"services?[/\\]": "Business logic - service layer",
        r"tests?[/\\]": "Test suite",
        r"lib[/\\]": "Library code - shared utilities",
        r"core[/\\]": "Core functionality",
    }

    # Purpose patterns from class/function names
    PURPOSE_PATTERNS = {
        r".*Solver": "Solver algorithm - computes solution",
        r".*Loader": "Data loading - reads external data",
        r".*Writer": "Data writing - outputs data",
        r".*Generator": "Creates synthetic data",
        r".*Factory": "Factory - creates objects",
        r".*Analyzer": "Analysis - processes data",
        r".*Validator": "Validation - checks correctness",
        r"create_.*": "Factory function - creates objects",
        r"compute_.*": "Computation - calculates values",
        r"extract_.*": "Extraction - pulls out information",
        r"validate_.*": "Validation - checks correctness",
        r"build_.*": "Builder - constructs complex objects",
        r"parse_.*": "Parsing - interprets data",
    }

    # Domain detection patterns
    DOMAIN_PATTERNS = {
        "Scientific computing": ["numpy", "scipy", "matplotlib", "pandas"],
        "FEM": ["fem", "finite.?element", "stiffness", "element", "mesh"],
        "Machine learning": ["torch", "tensorflow", "keras", "sklearn", "pytorch"],
        "Web": ["http", "flask", "fastapi", "django", "requests", "endpoint"],
        "Database": ["sql", "database", "orm", "migration", "sqlalchemy", "postgres"],
        "Medical imaging": ["dicom", "medical", "imaging", "ct", "mri", "pet"],
        "Optimization": ["optimize", "gradient", "hessian", "minimize"],
    }

    def __init__(self, workspace: str, verbose: bool = False):
        """Initialize semantic analyzer."""
        self.workspace = Path(workspace).resolve()
        self.verbose = verbose
        self.logger = logging.getLogger(__name__)

    def analyze(self, tree_results: Dict, ctags_results: Dict, rg_results: Dict) -> Dict[str, Any]:
        """
        Extract semantic information from codebase structure.

        Args:
            tree_results: Results from tree-sitter analysis
            ctags_results: Results from ctags analysis
            rg_results: Results from ripgrep analysis

        Returns:
            Dictionary with semantic information
        """
        return {
            "architecture": self._infer_architecture(),
            "components": self._analyze_components(tree_results),
            "data_flow": self._trace_data_flow(tree_results),
            "key_abstractions": self._extract_abstractions(tree_results, ctags_results),
            "contracts": self._extract_contracts(tree_results),
            "domain": self._detect_domain(tree_results),
            "known_issues": self._extract_known_issues(tree_results, ctags_results, rg_results),
        }

    def _infer_architecture(self) -> Dict[str, str]:
        """Infer architecture type from directory structure."""
        dirs = [d.name.lower() for d in self.workspace.iterdir() if d.is_dir()]

        # Detect architectural pattern
        if "api" in dirs and "services" in dirs:
            pattern = "Layered architecture (API → Service → Data)"
        elif "api" in dirs:
            pattern = "Web API"
        elif "solver" in dirs or "simulation" in dirs:
            pattern = "Scientific computing / Numerical methods"
        elif "models" in dirs and "views" in dirs:
            pattern = "MVC (Model-View-Controller)"
        elif "lib" in dirs or "core" in dirs:
            pattern = "Library / SDK"
        elif "src" in dirs:
            pattern = "Standard src layout"
        else:
            pattern = "Unknown architecture"

        # Detect domain from directory names
        domain = self._detect_domain_from_dirs()

        return {
            "type": pattern,
            "domain": domain,
        }

    def _detect_domain_from_dirs(self) -> str:
        """Detect domain from directory structure."""
        dirs = [d.name.lower() for d in self.workspace.iterdir() if d.is_dir()]

        if "solver" in dirs or "fem" in dirs:
            return "FEM-based physics simulation"
        elif "api" in dirs:
            return "Web services"
        elif "ml" in dirs or "model" in dirs:
            return "Machine learning"
        elif "data" in dirs:
            return "Data processing"
        else:
            return "General purpose"

    def _analyze_components(self, tree_results: Dict) -> Dict[str, Dict]:
        """Analyze each module's import structure and complexity."""
        components = {}

        # Get files from tree_results (already computed by cdscan)
        files_data = tree_results.get("files", [])

        # Build import map from the nested imports in files
        import_map = self._build_import_map_from_files(files_data)

        # Process files from tree_results directly (data is already in memory)
        for file_info in files_data:
            file_path = file_info.get("path", "")
            if not file_path:
                continue

            # Skip __init__.py files
            if Path(file_path).name == "__init__.py":
                continue

            path_obj = Path(file_path)
            if not self._is_source_file(path_obj):
                continue

            path_str = file_path

            # Get dependencies from import map (use path_str as key)
            deps = self._get_local_deps(path_str, import_map)

            # Extract import structure (external vs stdlib)
            imports_data = file_info.get("imports", {})
            import_info = self._extract_import_structure(imports_data)

            # Calculate complexity metrics
            complexity_info = self._calculate_complexity_metrics(file_info)

            # Build exports from classes and functions in file_info
            exports = []
            for cls in file_info.get("classes", []):
                cls_name = cls.get('name', '')
                if cls_name:
                    exports.append(f"class {cls_name}")
            for func in file_info.get("functions", []):
                func_name = func.get('name', '')
                if func_name:
                    exports.append(f"def {func_name}")

            # Include if we have exports or complexity info
            if exports or complexity_info.get("max", 0) > 0:
                component_data = {
                    "exports": exports[:10],  # Limit to 10 exports
                }

                # Add dependencies if present
                if deps:
                    component_data["depends_on"] = sorted(deps)

                # Add import structure if present
                if import_info:
                    component_data["imports"] = import_info

                # Add complexity metrics if present
                if complexity_info.get("max", 0) > 0:
                    component_data["complexity"] = complexity_info

                components[path_str] = component_data

        return components

    def _extract_import_structure(self, imports_data: Dict) -> Dict[str, any]:
        """Extract import structure from simplified import format."""
        if not isinstance(imports_data, dict):
            return {}

        import_info = {}

        # External dependencies (packages from PyPI)
        external = imports_data.get("external", [])
        if external:
            import_info["external"] = external

        # Standard library imports
        stdlib = imports_data.get("stdlib", [])
        if stdlib:
            import_info["stdlib"] = stdlib

        # Internal/local imports
        internal = imports_data.get("internal", [])
        if internal:
            import_info["internal"] = internal

        return import_info

    def _calculate_complexity_metrics(self, file_info: Dict) -> Dict[str, any]:
        """Calculate complexity metrics for a file."""
        functions = file_info.get("functions", [])

        if not functions:
            return {"max": 0, "avg": 0, "hotspots": 0}

        complexities = [f.get("complexity", 1) for f in functions]
        max_complexity = max(complexities) if complexities else 0
        avg_complexity = sum(complexities) / len(complexities) if complexities else 0

        # Count hotspots (functions with complexity > 15)
        hotspots = sum(1 for c in complexities if c > 15)

        return {
            "max": max_complexity,
            "avg": round(avg_complexity, 1),
            "hotspots": hotspots,
        }

    def _is_source_file(self, path: Path) -> bool:
        """Check if file is a source file (not test, not __pycache__)."""
        parts = path.parts
        return (
            "__pycache__" not in parts
            and not parts[-1].startswith("test_")
            and not parts[-1].endswith("_test.py")
        )

    def _build_import_map_from_files(self, files_data: List[Dict]) -> Dict[str, Set[str]]:
        """Build map of file -> local imports from nested files structure."""
        import_map = {}

        for file_info in files_data:
            file_path = file_info.get("path", "")
            if not file_path:
                continue

            imports_data = file_info.get("imports", [])

            # Handle simplified import format (dict with categories)
            if isinstance(imports_data, dict):
                # Extract from 'internal' category (local imports)
                for imp in imports_data.get("internal", []):
                    local_module = self._extract_local_module(imp)
                    if local_module:
                        if file_path not in import_map:
                            import_map[file_path] = set()
                        import_map[file_path].add(local_module)
            # Handle raw import format (list of dicts with 'statement' key)
            elif isinstance(imports_data, list):
                for import_info in imports_data:
                    if isinstance(import_info, dict):
                        import_stmt = import_info.get("statement", "")
                    elif isinstance(import_info, str):
                        import_stmt = import_info
                    else:
                        continue

                    if not import_stmt:
                        continue

                    # Extract local module from import
                    local_module = self._extract_local_module(import_stmt)
                    if local_module:
                        if file_path not in import_map:
                            import_map[file_path] = set()
                        import_map[file_path].add(local_module)

        return import_map

    def _extract_local_module(self, import_stmt: str) -> str:
        """Extract local module from import statement."""
        # Match "from X import Y" or "import X"
        match = re.match(r"from\s+(\S+)\s+import|import\s+(\S+)", import_stmt)
        if match:
            module = match.group(1) or match.group(2)
            # Check if it's a local import (no dots or starts with known local prefix)
            if module and not module.startswith(("numpy", "scipy", "pathlib", "typing", "dataclasses")):
                return module.split(".")[0]  # Get top-level module
        return None

    def _get_local_deps(self, file_path: str, import_map: Dict[str, Set[str]]) -> List[str]:
        """Get local dependencies for a file."""
        deps = import_map.get(file_path, set())
        return sorted(deps)

    def _infer_role(self, file_path: Path) -> str:
        """Infer module role from naming patterns."""
        path_str = str(file_path)

        # Check directory patterns
        for pattern, role in self.ROLE_PATTERNS.items():
            if re.search(pattern, path_str, re.IGNORECASE):
                return role

        # Check filename patterns
        stem = file_path.stem
        for pattern, role in self.PURPOSE_PATTERNS.items():
            if re.match(pattern, stem, re.IGNORECASE):
                return role

        return ""

    def _get_exports(self, py_file: Path) -> List[str]:
        """Get exported classes and functions from a file."""
        try:
            content = py_file.read_text()
            tree = ast.parse(content)

            exports = []

            for node in ast.walk(tree):
                if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                    # Only include public exports
                    if not node.name.startswith("_"):
                        exports.append(node.name)

            return exports[:10]  # Limit to first 10

        except Exception as e:
            self.logger.debug(f"Failed to extract exports from {py_file}: {e}")
            return []

    def _trace_data_flow(self, tree_results: Dict) -> Dict[str, Any]:
        """Trace data flow from call graph."""
        call_graph = tree_results.get("call_graph", [])

        # Look for common patterns
        flows = []

        # Pattern: create_* → *solve* → *optimize*
        for call in call_graph:
            caller = call.get("caller", "")
            callee = call.get("callee", "")

            if "create" in caller.lower() or "generate" in caller.lower():
                if "solve" in callee.lower():
                    flows.append(f"{caller} → {callee}")

        # Extract workflow from common patterns
        workflow = []
        if any("mesh" in f.lower() for f in flows):
            workflow.append("Generate mesh")
        if any("forward" in f.lower() for f in flows):
            workflow.append("Solve forward problem")
        if any("observation" in f.lower() for f in flows):
            workflow.append("Extract observations")
        if any("inverse" in f.lower() or "adjoint" in f.lower() for f in flows):
            workflow.append("Solve inverse problem")

        return {
            "flows": flows[:10],  # Limit to 10
            "workflow": workflow,
        }

    def _extract_abstractions(self, tree_results: Dict, ctags_results: Dict) -> Dict[str, Dict]:
        """Extract key abstractions (dataclasses, key classes)."""
        abstractions = {}

        # Extract classes from nested tree_results structure
        files = tree_results.get("files", [])

        for file_info in files[:20]:  # Limit to 20 files
            file_path = file_info.get("path", "")
            for cls in file_info.get("classes", []):
                name = cls.get("name", "")

                if not name:
                    continue

                # Heuristic: important classes have specific patterns
                if any(p in name.lower() for p in ["param", "mesh", "config", "solver", "model", "data", "state", "context"]):
                    abstractions[name] = {
                        "file": file_path,
                        "type": "class",
                    }

        return abstractions

    def _extract_contracts(self, tree_results: Dict) -> Dict[str, Dict]:
        """Extract function contracts from signatures."""
        contracts = {}

        # Extract functions from nested tree_results structure
        files = tree_results.get("files", [])

        for file_info in files[:30]:  # Limit to 30 files
            file_path = file_info.get("path", "")
            for func in file_info.get("functions", []):
                name = func.get("name", "")
                # Use "params" key (TreeSitterAnalyzer uses "params", not "parameters")
                params = func.get("params", [])

                if not name or not file_path:
                    continue

                # Only include public functions with signatures
                if not name.startswith("_") and params:
                    contracts[f"{Path(file_path).name}:{name}"] = {
                        "input": params[:5],  # Limit to first 5 params
                    }

        return contracts

    def _detect_domain(self, tree_results: Dict) -> List[str]:
        """Detect domain from imports and keywords."""
        detected = set()

        # Check imports from nested structure
        files = tree_results.get("files", [])
        import_names = []
        for file_info in files:
            imports_data = file_info.get("imports", [])

            # Handle simplified import format (dict with categories)
            if isinstance(imports_data, dict):
                # Check all categories
                for category in ["stdlib", "internal", "external"]:
                    for imp in imports_data.get(category, []):
                        import_names.append(imp.lower())
            # Handle raw import format (list of dicts/strings)
            elif isinstance(imports_data, list):
                for imp in imports_data:
                    if isinstance(imp, dict):
                        statement = imp.get("statement", "").lower()
                        import_names.append(statement)
                    elif isinstance(imp, str):
                        import_names.append(imp.lower())

        for domain, keywords in self.DOMAIN_PATTERNS.items():
            for keyword in keywords:
                if any(keyword in imp for imp in import_names):
                    detected.add(domain)
                    break

        return sorted(list(detected))

    def _extract_known_issues(
        self, tree_results: Dict, ctags_results: Dict, rg_results: Dict
    ) -> Dict[str, Any]:
        """Extract known issues and limitations."""
        issues = {
            "critical": [],
            "limitations": [],
            "gotchas": [],
        }

        # Check for technical debt
        tech_debt = rg_results.get("technical_debt", {}).get("matches", [])
        if len(tech_debt) > 10:
            issues["gotchas"].append(f"High technical debt: {len(tech_debt)} TODO/FIXME items")

        return issues
