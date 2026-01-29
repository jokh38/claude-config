#!/usr/bin/env python3
"""
Code Review Analyzer - Main Entry Point

Orchestrates tree-sitter, ctags, and ripgrep analysis to generate
comprehensive codebase structure and insights.

Usage:
    python run_code_review.py --workspace /path/to/project --pattern "**/*.py"
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent / "tools"))

from treesitter_analyzer import TreeSitterAnalyzer
from ctags_indexer import CtagsIndexer
from ripgrep_searcher import RipgrepSearcher
from astgrep_analyzer import AstGrepAnalyzer
from toon_serializer import ToonSerializer


class CodeReviewAnalyzer:
    """Main analyzer that orchestrates all analysis tools."""

    def __init__(
        self,
        workspace: str,
        pattern: str = "**/*.py",
        language: str = "python",
        user_request: str = "",
        verbose: bool = False,
        max_files: int = 20,
        max_hotspots: int = 15,
        max_apis: int = 20,
        max_search_results: int = 100,
        enable_astgrep: bool = True,
    ):
        """
        Initialize code review analyzer.

        Args:
            workspace: Project directory to analyze
            pattern: File glob pattern to analyze
            language: Primary programming language
            user_request: Original user request for context
            verbose: Enable verbose logging
            max_files: Maximum number of files to include in results
            max_hotspots: Maximum number of complexity hotspots
            max_apis: Maximum number of public APIs to list
            max_search_results: Maximum search results per pattern
            enable_astgrep: Enable ast-grep structural analysis (optional)
        """
        self.workspace = Path(workspace).resolve()
        self.pattern = pattern
        self.language = language
        self.user_request = user_request
        self.verbose = verbose
        self.max_files = max_files
        self.max_hotspots = max_hotspots
        self.max_apis = max_apis
        self.max_search_results = max_search_results
        self.enable_astgrep = enable_astgrep

        # Setup logging
        log_level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=log_level, format="%(asctime)s - %(levelname)s - %(message)s"
        )

        self.logger = logging.getLogger(__name__)

        # Initialize analyzers
        self.tree_analyzer = TreeSitterAnalyzer(str(self.workspace))
        self.ctags_indexer = CtagsIndexer(str(self.workspace))
        self.rg_searcher = RipgrepSearcher(str(self.workspace))

        # New: ast-grep analyzer (optional)
        if enable_astgrep:
            try:
                self.ast_grep = AstGrepAnalyzer(str(self.workspace))
                self.has_astgrep = self.ast_grep.available
            except Exception:
                self.has_astgrep = False
                self.logger.warning(
                    "ast-grep not available, skipping structural analysis"
                )
        else:
            self.has_astgrep = False
            self.logger.info("ast-grep disabled by user configuration")

        # Results storage
        self.results = {
            "timestamp": datetime.now().astimezone().isoformat(),
            "workspace": str(self.workspace),
            "user_request": user_request,
            "codebase_summary": {},
            "structure_analysis": {},
            "definition_index": {},
            "pattern_findings": {},
            "code_quality": {},
            "recommendations": [],
            "integration_points": [],
        }

    def _omit_empty(self, data: Dict) -> Dict:
        """Remove keys with empty values ([], {}, '', None) from dict."""
        result = {}
        for key, value in data.items():
            if isinstance(value, dict):
                cleaned = self._omit_empty(value)
                if cleaned:
                    result[key] = cleaned
            elif isinstance(value, list):
                if value:
                    result[key] = value
            elif value is not None and value != "":
                result[key] = value
        return result

    def analyze(self) -> Dict[str, Any]:
        """
        Run complete analysis pipeline.

        Returns:
            Dictionary with all analysis results
        """
        self.logger.info(f"Starting code review analysis of {self.workspace}")
        self.logger.info(f"Pattern: {self.pattern}, Language: {self.language}")

        # Check if workspace exists and has code
        if not self._validate_workspace():
            self.logger.error("Invalid workspace or no code to analyze")
            return self.results

        # Stage 1: Tree-sitter Analysis
        self.logger.info("=== Stage 1: Tree-sitter Analysis ===")
        tree_results = self._run_tree_sitter_analysis()

        # Stage 2: Ctags Indexing
        self.logger.info("=== Stage 2: Ctags Indexing ===")
        ctags_results = self._run_ctags_analysis()

        # Stage 3: Ripgrep Pattern Search
        self.logger.info("=== Stage 3: Ripgrep Pattern Search ===")
        rg_results = self._run_ripgrep_analysis(tree_results)

        # Stage 3.5: ast-grep Structural Patterns (optional)
        astgrep_results = {}
        if self.has_astgrep:
            self.logger.info("=== Stage 3.5: ast-grep Structural Analysis ===")
            astgrep_results = self._run_astgrep_analysis()

        # Stage 4: Synthesis
        self.logger.info("=== Stage 4: Synthesis ===")
        self._synthesize_results(
            tree_results, ctags_results, rg_results, astgrep_results
        )

        self.logger.info("Analysis complete!")
        return self.results

    def _validate_workspace(self) -> bool:
        """Validate that workspace exists and contains code."""
        if not self.workspace.exists():
            self.logger.error(f"Workspace does not exist: {self.workspace}")
            return False

        if not self.workspace.is_dir():
            self.logger.error(f"Workspace is not a directory: {self.workspace}")
            return False

        # Check for code files
        files = list(self.workspace.glob(self.pattern))
        if not files:
            self.logger.warning(f"No files matching pattern {self.pattern}")
            # This is a greenfield project - skip analysis
            self.results["codebase_summary"]["note"] = (
                "Greenfield project - no existing code to analyze"
            )
            return False

        self.logger.info(f"Found {len(files)} files to analyze")
        return True

    def _run_tree_sitter_analysis(self) -> Dict[str, Any]:
        """Run tree-sitter analysis."""
        try:
            results = self.tree_analyzer.analyze_directory(self.pattern)
            self.logger.info(
                f"Tree-sitter found {results.get('total_functions', 0)} functions, "
                f"{results.get('total_classes', 0)} classes"
            )
            return results
        except Exception as e:
            self.logger.error(f"Tree-sitter analysis failed: {e}")
            return {}

    def _run_ctags_analysis(self) -> Dict[str, Any]:
        """Run ctags indexing."""
        try:
            self.ctags_indexer.generate_tags()
            results = self.ctags_indexer.get_public_apis(
                limit=self.max_apis
            )
            internal_results = self.ctags_indexer.get_internal_functions(
                limit=self.max_hotspots
            )
            self.logger.info(
                f"Ctags found {len(results)} public APIs, "
                f"{len(internal_results)} internal functions"
            )
            return {
                "public_apis": results,
                "internal_functions": internal_results,
                "total_symbols": len(results) + len(internal_results),
            }
        except Exception as e:
            self.logger.error(f"Ctags analysis failed: {e}")
            return {}

    def _run_ripgrep_analysis(self, tree_results: Dict) -> Dict[str, Any]:
        """Run ripgrep pattern search."""
        try:
            results = {}

            # Find test files
            test_files = self.rg_searcher.get_test_files()
            if test_files:
                results["test_files"] = test_files

            # Find error patterns
            error_patterns = self.rg_searcher.search_error_patterns()
            if error_patterns:
                results["error_patterns"] = error_patterns

            # Find technical debt (TODO/FIXME)
            technical_debt = self.rg_searcher.search_todo_fixme()
            if technical_debt:
                results["technical_debt"] = technical_debt

            # Find security patterns
            security_patterns = self.rg_searcher.search_security_patterns()
            if security_patterns:
                results["security_patterns"] = security_patterns

            # Build import graph from tree results
            import_graph = self._build_import_graph(tree_results.get("imports", []))
            if import_graph:
                results["import_graph"] = import_graph

            self.logger.info(
                f"Ripgrep found {len(test_files.get('files', []))} test files, "
                f"{len(error_patterns.get('matches', []))} error patterns, "
                f"{len(technical_debt.get('matches', []))} TODO/FIXME items, "
                f"{len(security_patterns.get('matches', []))} security patterns"
            )

            return results
        except Exception as e:
            self.logger.error(f"Ripgrep analysis failed: {e}")
            return {}

    def _run_astgrep_analysis(self) -> Dict[str, Any]:
        """Run ast-grep structural pattern analysis."""
        try:
            results = {
                "structural_patterns": [],
            }

            # Define patterns to search for
            patterns = [
                "bare_except",
                "mutable_defaults",
                "console_log",
            ]

            for pattern in patterns:
                matches = self.ast_grep.search_pattern(pattern)
                if matches:
                    results["structural_patterns"].extend(matches)

            self.logger.info(
                f"ast-grep found {len(results['structural_patterns'])} structural pattern violations"
            )

            return results
        except Exception as e:
            self.logger.error(f"ast-grep analysis failed: {e}")
            return {}

    def _build_import_graph(self, imports: List[Dict]) -> Dict:
        """Build import dependency graph from tree-sitter import data."""
        graph = {}
        for imp in imports:
            from_module = imp.get("from", "")
            import_path = imp.get("import", "")

            if from_module:
                key = f"{from_module} -> {import_path}"
                graph[key] = graph.get(key, 0) + 1

        return graph

    def _synthesize_results(
        self,
        tree_results: Dict,
        ctags_results: Dict,
        rg_results: Dict,
        astgrep_results: Dict = {},
    ):
        """Synthesize all results into final structure."""

        # Codebase Summary (always include - core metadata)
        self.results["codebase_summary"] = {
            "total_files": len(tree_results.get("files", [])),
            "total_functions": tree_results.get("total_functions", 0),
            "total_classes": tree_results.get("total_classes", 0),
            "total_symbols": ctags_results.get("summary", {}).get("total_symbols", 0),
            "primary_language": self.language,
        }

        # Structure Analysis
        structure = {
            "files": tree_results.get("files", [])[: self.max_files],
            "design_patterns": self._identify_design_patterns(tree_results, rg_results),
            "entry_points": tree_results.get("entry_points", []),
            "file_purposes": tree_results.get("file_purposes", []),
            "key_abstractions": self._extract_key_abstractions(tree_results),
        }
        self.results["structure_analysis"] = self._omit_empty(structure)

        # Definition Index
        definition = {
            "public_apis": ctags_results.get("public_apis", [])[: self.max_apis],
            "internal_functions": ctags_results.get("internal_functions", [])[
                : self.max_hotspots
            ],
            "symbol_categories": ctags_results.get("summary", {}).get("categories", {}),
        }
        self.results["definition_index"] = self._omit_empty(definition)

        # Pattern Findings
        patterns = {
            "existing_tests": rg_results.get("test_files", {}),
            "error_handling": rg_results.get("error_patterns", {}),
            "technical_debt": rg_results.get("technical_debt", {}),
            "import_graph": rg_results.get("import_graph", {}),
            "call_graph": tree_results.get("call_graph", []),
        }

        # Add ast-grep results if available and non-empty
        if astgrep_results and astgrep_results.get("structural_patterns"):
            patterns["structural_patterns"] = astgrep_results["structural_patterns"]

        self.results["pattern_findings"] = self._omit_empty(patterns)

        # Code Quality
        quality = {
            "complexity_hotspots": tree_results.get("complexity_hotspots", [])[
                : min(10, self.max_hotspots)
            ],
            "security_concerns": self._format_security_concerns(
                rg_results.get("security_patterns", {})
            ),
            "test_coverage_estimate": self._estimate_test_coverage(
                tree_results, rg_results
            ),
        }
        self.results["code_quality"] = self._omit_empty(quality)

        # Recommendations (keep even if empty - provides feedback)
        self.results["recommendations"] = self._generate_recommendations(
            tree_results, ctags_results, rg_results
        )

        # Integration points
        self.results["integration_points"] = self._identify_integration_points(
            tree_results, rg_results
        )

    def _identify_design_patterns(self, tree_results: Dict, rg_results: Dict) -> List[Dict]:
        """Identify common design patterns from codebase."""
        patterns = []

        # Simple heuristics for pattern detection
        files = tree_results.get("files", [])
        if not files:
            return patterns

        # Count classes per file
        class_counts = [f.get("class_count", 0) for f in files]
        avg_classes = sum(class_counts) / len(class_counts) if class_counts else 0

        # Count functions per file
        func_counts = [f.get("function_count", 0) for f in files]
        avg_functions = sum(func_counts) / len(func_counts) if func_counts else 0

        if avg_classes > 5:
            patterns.append({
                "pattern": "Module-heavy design",
                "confidence": "medium",
                "evidence": f"Average {avg_classes:.1f} classes per file",
            })

        if avg_functions > 10:
            patterns.append({
                "pattern": "Complex module structure",
                "confidence": "medium",
                "evidence": f"Average {avg_functions:.1f} functions per file",
            })

        return patterns

    def _extract_key_abstractions(self, tree_results: Dict) -> List[Dict]:
        """Extract key abstractions and high-level concepts."""
        abstractions = []

        files = tree_results.get("files", [])
        class_names = []
        for f in files[:10]:
            for cls in f.get("classes", []):
                name = cls.get("name", "")
                if name:
                    class_names.append(name)

        # Count top-level abstractions
        top_levels = ["Controller", "Service", "Manager", "Repository", "Factory", "Builder"]
        for level in top_levels:
            if any(level in name for name in class_names):
                abstractions.append({
                    "abstraction": level,
                    "evidence": f"Found {level} in class names",
                })

        return abstractions

    def _format_security_concerns(self, security_patterns: Dict) -> List[Dict]:
        """Format security pattern findings."""
        concerns = []

        if not security_patterns:
            return concerns

        matches = security_patterns.get("matches", [])
        for match in matches:
            concerns.append({
                "severity": "medium",
                "type": match.get("pattern", "unknown"),
                "location": f"{match.get('file', '')}:{match.get('line', '')}",
                "description": f"Found {match.get('pattern')} pattern",
            })

        return concerns

    def _estimate_test_coverage(self, tree_results: Dict, rg_results: Dict) -> Dict:
        """Estimate test coverage based on file patterns."""
        test_files = rg_results.get("test_files", {}).get("files", [])
        source_files = tree_results.get("files", [])

        # Count source files (excluding test files)
        test_file_paths = set(test_files)  # test_files is a list of path strings
        source_count = sum(
            1 for f in source_files
            if f.get("path", "") not in test_file_paths
        )

        if not source_count:
            return {"estimate": 0, "note": "No source files found"}

        coverage = (len(test_files) / (source_count + len(test_files))) * 100

        return {
            "estimate": round(coverage, 2),
            "test_files": len(test_files),
            "source_files": source_count,
        }

    def _generate_recommendations(
        self, tree_results: Dict, ctags_results: Dict, rg_results: Dict
    ) -> List[Dict]:
        """Generate recommendations based on analysis results."""
        recommendations = []

        # Check for complexity hotspots
        hotspots = tree_results.get("complexity_hotspots", [])
        if len(hotspots) >= 5:
            recommendations.append({
                "priority": "high",
                "category": "complexity",
                "title": "High complexity detected",
                "description": f"Found {len(hotspots)} complexity hotspots",
                "action": "Refactor complex functions to reduce complexity",
            })

        # Check for technical debt
        debt = rg_results.get("technical_debt", {}).get("matches", [])
        if len(debt) >= 10:
            recommendations.append({
                "priority": "medium",
                "category": "technical_debt",
                "title": "Technical debt present",
                "description": f"Found {len(debt)} TODO/FIXME items",
                "action": "Address technical debt items",
            })

        # Check for test coverage
        coverage = self._estimate_test_coverage(tree_results, rg_results)
        if coverage.get("estimate", 0) < 30:
            recommendations.append({
                "priority": "high",
                "category": "testing",
                "title": "Low test coverage",
                "description": f"Estimated {coverage['estimate']}% test coverage",
                "action": "Add tests to improve coverage",
            })

        return recommendations

    def _identify_integration_points(
        self, tree_results: Dict, rg_results: Dict
    ) -> List[Dict]:
        """Identify external integration points (APIs, databases, etc.)."""
        integrations = []

        # Look for common database imports
        db_patterns = ["sqlalchemy", "psycopg2", "pymysql", "sqlite3", "pymongo"]
        imports = tree_results.get("imports", [])
        for imp in imports:
            module = imp.get("import", "")
            if any(db in module.lower() for db in db_patterns):
                integrations.append({
                    "type": "database",
                    "name": module,
                    "description": "Database integration detected",
                })

        return integrations


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Code Review Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument("--workspace", required=True, help="Project directory to analyze")
    parser.add_argument("--pattern", default="**/*.py", help="File glob pattern")
    parser.add_argument("--language", default="python", help="Primary language")
    parser.add_argument("--request", default="", help="User request for context")
    parser.add_argument("--output", default=None, help="Output file path")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("--max-files", type=int, default=20, help="Max files to include")
    parser.add_argument("--max-hotspots", type=int, default=15, help="Max complexity hotspots")
    parser.add_argument("--max-apis", type=int, default=20, help="Max public APIs")
    parser.add_argument("--max-search-results", type=int, default=100, help="Max search results")
    parser.add_argument("--enable-astgrep", action="store_true", help="Enable ast-grep analysis")
    parser.add_argument("--disable-astgrep", action="store_false", dest="enable_astgrep", help="Disable ast-grep analysis")

    args = parser.parse_args()

    # Run analysis
    analyzer = CodeReviewAnalyzer(
        workspace=args.workspace,
        pattern=args.pattern,
        language=args.language,
        user_request=args.request,
        verbose=args.verbose,
        max_files=args.max_files,
        max_hotspots=args.max_hotspots,
        max_apis=args.max_apis,
        max_search_results=args.max_search_results,
        enable_astgrep=args.enable_astgrep,
    )

    results = analyzer.analyze()

    # Save results
    output_path = Path(args.output or args.workspace) / "codebase_structure.toon"
    serializer = ToonSerializer(results)
    serializer.save_to_file(output_path)

    print(f"Analysis complete! Results saved to {output_path}")


if __name__ == "__main__":
    main()
