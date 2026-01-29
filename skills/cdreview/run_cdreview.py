#!/usr/bin/env python3
"""
Code Review Analyzer v2.0 - Integrated cdscan + cdqa with Configuration Support

Orchestrates both codebase structure analysis (cdscan) and
code quality analysis (cdqa) into a unified review report.

Usage:
    python run_cdreview.py --workspace /path/to/project
    python run_cdreview.py --config cdreview.yaml --workspace /path/to/project
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import json

# Add local directories to path
sys.path.insert(0, str(Path(__file__).parent.parent / "cdscan"))
sys.path.insert(0, str(Path(__file__).parent.parent / "cdqa"))
sys.path.insert(0, str(Path(__file__).parent / "cdscan" / "tools"))
sys.path.insert(0, str(Path(__file__).parent / "cdqa" / "tools"))

from config_loader import ConfigLoader, CdreviewConfig
from cdscan.run_code_review import CodeReviewAnalyzer
from cdscan.tools.semantic_analyzer import SemanticAnalyzer
from cdqa.run_QA import CodeQualityChecker
from cdqa.tools.heuristic_formatter import HeuristicFormatter


class CdreviewOrchestrator:
    """Main orchestrator for combined code review and quality analysis."""

    def __init__(
        self,
        config: Optional[CdreviewConfig] = None,
        workspace: Optional[str] = None,
        pattern: Optional[str] = None,
        language: Optional[str] = None,
        user_request: Optional[str] = None,
        verbose: Optional[bool] = None,
        max_files: Optional[int] = None,
        max_hotspots: Optional[int] = None,
        max_apis: Optional[int] = None,
        max_search_results: Optional[int] = None,
        max_issues: Optional[int] = None,
        enable_astgrep: Optional[bool] = None,
        filtered: Optional[bool] = None,
        format: Optional[str] = None,
    ):
        """
        Initialize cdreview orchestrator.

        Args:
            config: CdreviewConfig object (takes precedence over individual args)
            workspace: Project directory to analyze
            pattern: File glob pattern to analyze
            language: Primary programming language
            user_request: Original user request for context
            verbose: Enable verbose logging
            max_files: Maximum number of files to include in results
            max_hotspots: Maximum number of complexity hotspots
            max_apis: Maximum number of public APIs to list
            max_search_results: Maximum search results per pattern
            max_issues: Maximum number of issues to display per category
            enable_astgrep: Enable ast-grep structural analysis (optional)
            filtered: Filter results to top issues (default: False/unfiltered)
            format: Output format - "heuristic", "toon", or "compact" (default: "heuristic")

        Note:
            If config is provided, individual args override config values.
            If config is None, individual args are used directly.
            If no config provided and workspace is set, cdreview.yaml in workspace will be loaded automatically.
        """
        # Load or auto-discover config
        if config:
            self.config = config
            self.workspace = Path(workspace or config.workspace).resolve()
        else:
            loader = ConfigLoader(config_path=None, workspace=Path(workspace) if workspace else None)
            self.config = loader.load()
            self.workspace = Path(workspace).resolve()

        # Store parameters
        self.pattern = pattern or self.config.pattern
        self.language = language or self.config.language
        self.user_request = user_request or self.config.user_request
        self.verbose = verbose if verbose is not None else self.config.verbose
        self.max_files = max_files or self.config.max_files
        self.max_hotspots = max_hotspots or self.config.max_hotspots
        self.max_apis = max_apis or self.config.max_apis
        self.max_search_results = max_search_results or self.config.max_search_results
        self.max_issues = max_issues or self.config.max_issues
        self.enable_astgrep = enable_astgrep if enable_astgrep is not None else self.config.enable_astgrep
        self.filtered = filtered if filtered is not None else self.config.filtered
        self.format = format or self.config.output_format or "heuristic"  # Default to heuristic

        # Setup logger
        self.logger = logging.getLogger(__name__)
        # Always suppress INFO logs, only show warnings and errors
        logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')

        # Results storage
        self.results: Dict[str, Any] = {
            "timestamp": datetime.now().astimezone().isoformat(),
            "workspace": str(self.workspace),
            "user_request": self.user_request,
        }

    def analyze(self) -> Dict[str, Any]:
        """
        Run complete review pipeline (cdscan + cdqa).

        Returns:
            Dictionary with combined analysis results
        """
        self.logger.info(f"Starting comprehensive code review of {self.workspace}")
        self.logger.info(f"Pattern: {self.pattern}, Language: {self.language}")

        # Phase 1: Codebase Structure Analysis (cdscan)
        self.logger.info("=" * 70)
        self.logger.info("PHASE 1: Codebase Structure Analysis (cdscan)")
        self.logger.info("=" * 70)
        structure_analyzer = CodeReviewAnalyzer(
            workspace=str(self.workspace),
            pattern=self.pattern,
            language=self.language,
            user_request=self.user_request,
            verbose=self.verbose,
            max_files=self.max_files,
            max_hotspots=self.max_hotspots,
            max_apis=self.max_apis,
            max_search_results=self.max_search_results,
            enable_astgrep=self.enable_astgrep,
        )
        structure_results = structure_analyzer.analyze()
        self.logger.info(f"Structure analysis complete")
        self.logger.info("-" * 70)

        # Phase 2: Code Quality Analysis (cdqa)
        self.logger.info("")
        self.logger.info("=" * 70)
        self.logger.info("PHASE 2: Code Quality Analysis (cdqa)")
        self.logger.info("=" * 70)
        quality_checker = CodeQualityChecker(
            workspace=str(self.workspace),
            pattern=self.pattern,
            verbose=self.verbose,
            max_issues=self.max_issues,
            filtered=self.filtered,
        )
        quality_results = quality_checker.analyze()
        self.logger.info(f"Quality analysis complete")
        self.logger.info("-" * 70)

        # Phase 3: Synthesis
        self.logger.info("")
        self.logger.info("=" * 70)
        self.logger.info("PHASE 3: Synthesis")
        self.logger.info("=" * 70)

        # Phase 3.5: Semantic Analysis (for heuristic format)
        if self.format == "heuristic":
            self.logger.info("PHASE 3.5: Semantic Analysis (heuristic)")
            semantic_analyzer = SemanticAnalyzer(
                workspace=str(self.workspace),
                verbose=self.verbose
            )
            # Get raw tree-sitter results (not synthesized structure_results)
            raw_tree_results = structure_analyzer.tree_analyzer.results
            semantic_results = semantic_analyzer.analyze(
                tree_results=raw_tree_results,
                ctags_results={},  # Not used in current implementation
                rg_results=structure_results.get("pattern_findings", {})
            )
            # Add semantic results to structure_results
            structure_results["semantic_analysis"] = semantic_results
            self.logger.info(f"Semantic analysis complete: {len(semantic_results.get('components', {}))} components found")

        self._synthesize_results(structure_results, quality_results)
        self.logger.info("Comprehensive code review complete!")

        return self.results

    def _synthesize_results(
        self, structure_results: Dict[str, Any], quality_results: Dict[str, Any]
    ):
        """Synthesize structure and quality results into unified report."""

        # Build combined summary
        self.results["summary"] = {
            "files_analyzed": structure_results.get("codebase_summary", {}).get(
                "total_files", 0
            ),
            "total_issues": quality_results.get("summary", {}).get("total_issues", 0),
            "quality_score": quality_results.get("summary", {}).get("quality_score", 0),
            "tools_used": ["cdscan", "cdqa"]
            + quality_results.get("summary", {}).get("tools_used", []),
        }
        
        if structure_results.get("user_request"):
            self.results["user_request"] = structure_results["user_request"]

        # Include structure analysis from cdscan
        self.results["codebase_structure"] = {
            "codebase_summary": structure_results.get("codebase_summary", {}),
            "structure_analysis": structure_results.get("structure_analysis", {}),
            "definition_index": structure_results.get("definition_index", {}),
            "pattern_findings": structure_results.get("pattern_findings", {}),
            "semantic_analysis": structure_results.get("semantic_analysis", {}),
        }

        self.results["execution_time_ms"] = quality_results.get("summary", {}).get("execution_time_ms", 0)
        self.results["quality_gates"] = quality_results.get("quality_gates", [])
        self.results["critical_issues"] = quality_results.get("critical_issues", [])
        self.results["ruff"] = quality_results.get("ruff", {})
        self.results["ty"] = quality_results.get("ty", {})
        self.results["semgrep"] = quality_results.get("semgrep", {})
        self.results["complexipy"] = quality_results.get("complexipy", {})
        self.results["skylos"] = quality_results.get("skylos", {})
        self.results["consistency_issues"] = quality_results.get("consistency_issues", [])
        self.results["issue_clusters"] = quality_results.get("issue_clusters", [])

        # Combined recommendations
        structure_recommendations = structure_results.get("recommendations", [])
        quality_immediate_fixes = quality_results.get("immediate_fixes", [])
        quality_next_steps = quality_results.get("next_steps", [])

        self.results["recommendations"] = {
            "architecture": structure_recommendations,
            "immediate_fixes": quality_immediate_fixes,
            "next_steps": quality_next_steps,
        }

        # Combined integration points
        self.results["integration_points"] = structure_results.get(
            "integration_points", []
        )

    def save_toon(self, output_path: Optional[str | Path] = None) -> Path:
        """Save results in specified format."""
        # Determine default filename based on format
        if output_path is None:
            if self.format == "heuristic":
                output_path = self.workspace / "heuristic_review.toon"
            elif self.format == "compact":
                output_path = self.workspace / "compact_review.toon"
            else:  # toon/verbose
                output_path = self.workspace / "comprehensive_review.toon"
        elif isinstance(output_path, str):
            output_path = Path(output_path)

        # Choose formatter based on format
        if self.format == "heuristic":
            formatter = HeuristicFormatter(str(self.workspace))
            content = formatter.format(self.results)
            self.logger.info(f"Using heuristic format")
        else:
            # Use TOON format for verbose/compact modes
            toon_content = self._dict_to_toon(self.results)
            content = toon_content
            self.logger.info(f"Using TOON format")

        # Write to file
        Path(output_path).write_text(content, encoding="utf-8")
        self.logger.info(f"Review saved to: {output_path}")

        return Path(output_path)

    def _dict_to_toon(self, data: Dict[str, Any], indent: int = 0) -> str:
        """Convert dictionary to TOON format."""
        lines = []
        prefix = "  " * indent

        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{prefix}{key}:")
                if value:
                    lines.append(self._dict_to_toon(value, indent + 1))
            elif isinstance(value, list):
                if value:
                    if len(value) >= 5 or (
                        len(value) > 1 and isinstance(value[0], dict)
                    ):
                        # Use TOON array syntax for larger datasets
                        headers = list(value[0].keys()) if isinstance(value[0], dict) else []
                        if headers:
                            lines.append(f"{prefix}  [{len(value)}] {{{', '.join(headers)}}}")
                            for item in value:
                                item_values = [
                                    str(item.get(h, "")) for h in headers
                                ]
                                lines.append(
                                    f"{prefix}  {' | '.join(item_values)}"
                                )
                        else:
                            lines.append(f"{prefix}  [{len(value)}]")
                            for item in value:
                                lines.append(f"{prefix}  - {item}")
                    else:
                        # Small list
                        lines.append(f"{prefix}  [{len(value)}]")
                        for item in value:
                            if isinstance(item, dict):
                                lines.append(
                                    f"{prefix}  - {json.dumps(item, separators=(',', ':'))}"
                                )
                            else:
                                lines.append(f"{prefix}  - {item}")
            elif value is not None and value != "":
                lines.append(f"{prefix}{key}: {value}")

        return "\n".join(lines)


def main():
    """CLI entry point."""
    # Suppress all INFO/DEBUG logging by default
    logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')

    parser = argparse.ArgumentParser(
        description="Comprehensive Code Review (cdscan + cdqa)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic review
  python run_cdreview.py --workspace /path/to/project

  # With config file
  python run_cdreview.py --config cdreview.yaml --workspace /path/to/project

  # With custom options
  python run_cdreview.py \\
    --workspace /path/to/project \\
    --pattern "**/*.py" \\
    --language python \\
    --output comprehensive_review.toon \\
    --verbose

  # With limits
  python run_cdreview.py \\
    --workspace /path/to/project \\
    --max-files 30 \\
    --max-issues 100 \\
    --filtered

  # Config file + CLI overrides
  python run_cdreview.py \\
    --config cdreview.yaml \\
    --workspace /path/to/project \\
    --max-files 50  # Overrides config value
        """,
    )

    parser.add_argument(
        "--workspace",
        type=str,
        required=True,
        help="Project directory to analyze",
    )
    parser.add_argument(
        "--pattern",
        type=str,
        default="**/*.py",
        help='File glob pattern (default: "**/*.py")',
    )
    parser.add_argument(
        "--language",
        type=str,
        default="python",
        help="Primary programming language (default: python)",
    )
    parser.add_argument(
        "--request",
        type=str,
        default="",
        help="User request/context for the analysis",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file path (default: <workspace>/comprehensive_review.toon)",
    )
    parser.add_argument(
        "--format",
        "-f",
        type=str,
        choices=["heuristic", "toon", "compact"],
        default=None,
        help="Report format: heuristic (semantic, default), toon (verbose dump), compact (human-readable)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Verbose mode (equivalent to --format toon)",
    )

    # Config file
    parser.add_argument(
        "--config",
        "-c",
        type=str,
        default=None,
        help="Path to YAML configuration file (default: workspace/cdreview.yaml)",
    )

    # cdscan options
    cdscan_group = parser.add_argument_group("cdscan options")
    cdscan_group.add_argument(
        "--max-files",
        type=int,
        default=None,
        help="Maximum number of files to include in results (default: from config or 20)",
    )
    cdscan_group.add_argument(
        "--max-hotspots",
        type=int,
        default=None,
        help="Maximum number of complexity hotspots (default: from config or 15)",
    )
    cdscan_group.add_argument(
        "--max-apis",
        type=int,
        default=None,
        help="Maximum number of public APIs to list (default: from config or 20)",
    )
    cdscan_group.add_argument(
        "--max-search-results",
        type=int,
        default=None,
        help="Maximum search results per pattern (default: from config or 100)",
    )
    cdscan_group.add_argument(
        "--enable-astgrep",
        action="store_true",
        default=None,
        dest="enable_astgrep",
        help="Enable ast-grep structural analysis (default: from config or True)",
    )
    cdscan_group.add_argument(
        "--disable-astgrep",
        action="store_false",
        dest="enable_astgrep",
        help="Disable ast-grep structural analysis",
    )

    # cdqa options
    cdqa_group = parser.add_argument_group("cdqa options")
    cdqa_group.add_argument(
        "--max-issues",
        type=int,
        default=None,
        help="Maximum number of issues to display per category (default: from config or 50)",
    )
    cdqa_group.add_argument(
        "--filtered",
        action="store_true",
        default=None,
        help="Filter results to top issues (default: from config or False)",
    )

    args = parser.parse_args()

    # Handle --verbose flag (override format to "toon")
    if args.verbose:
        args.format = "toon"

    # Load configuration if provided
    config = None
    if args.config:
        loader = ConfigLoader(args.config)
        config = loader.load()
        errors = loader.validate_config()
        if errors:
            print(f"\n❌ Configuration errors in {args.config}:")
            for error in errors:
                print(f"  - {error}")
            return 1

    # Run review with config and/or CLI args
    orchestrator = CdreviewOrchestrator(
        config=config,
        workspace=args.workspace,
        pattern=args.pattern,
        language=args.language,
        user_request=args.request,
        verbose=args.verbose,
        max_files=args.max_files,
        max_hotspots=args.max_hotspots,
        max_apis=args.max_apis,
        max_search_results=args.max_search_results,
        max_issues=args.max_issues,
        enable_astgrep=args.enable_astgrep,
        filtered=args.filtered,
        format=args.format,
    )

    results = orchestrator.analyze()
    output_path = orchestrator.save_toon(args.output)

    # Only print summary if there are issues
    summary = results.get("summary", {})
    total_issues = summary.get('total_issues', 0)
    quality_score = summary.get('quality_score', 0)

    if total_issues > 0 or quality_score < 50:
        print(f"Review saved to: {output_path}")
        print(f"Files: {summary.get('files_analyzed', 0)}, Issues: {total_issues}, Score: {quality_score}/100")


if __name__ == "__main__":
    sys.exit(main())
