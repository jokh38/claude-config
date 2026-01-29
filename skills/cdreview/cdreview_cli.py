#!/usr/bin/env python3
"""
cdreview CLI - Simplified interface for comprehensive code review

Usage:
    python cdreview_cli.py --workspace /path/to/project
    python cdreview_cli.py --config cdreview.yaml --workspace /path/to/project
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "cdscan"))
sys.path.insert(0, str(Path(__file__).parent.parent / "cdqa"))

from config_loader import ConfigLoader
from cdscan.run_code_review import CodeReviewAnalyzer
from cdqa.run_QA import CodeQualityChecker
from run_cdreview import CdreviewOrchestrator


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Comprehensive Code Review (cdscan + cdqa)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    # Required arguments
    parser.add_argument(
        "--workspace", "-w", type=str, required=True, help="Project directory to analyze"
    )

    # Optional arguments
    parser.add_argument(
        "--pattern",
        "-p",
        type=str,
        default=None,
        help='File glob pattern (default: "**/*.py")',
    )
    parser.add_argument(
        "--language", "-l", type=str, default=None, help="Primary programming language"
    )
    parser.add_argument(
        "--request", "-r", type=str, default=None, help="User request/context for analysis"
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output file path (default: <workspace>/comprehensive_review.toon)",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    # Config file
    parser.add_argument(
        "--config",
        "-c",
        type=str,
        default=None,
        help="Path to YAML configuration file (default: workspace/cdreview.yaml)",
    )

    # cdscan options
    parser.add_argument("--max-files", type=int, default=None, help="Max files in results")
    parser.add_argument(
        "--max-hotspots", type=int, default=None, help="Max complexity hotspots"
    )
    parser.add_argument("--max-apis", type=int, default=None, help="Max public APIs to list")
    parser.add_argument(
        "--max-search-results", type=int, default=None, help="Max search results per pattern"
    )
    parser.add_argument(
        "--enable-astgrep",
        action="store_true",
        default=None,
        dest="enable_astgrep",
        help="Enable ast-grep analysis",
    )
    parser.add_argument(
        "--disable-astgrep",
        action="store_false",
        dest="enable_astgrep",
        help="Disable ast-grep analysis",
    )

    # cdqa options
    parser.add_argument("--max-issues", type=int, default=None, help="Max issues per category")
    parser.add_argument(
        "--filtered",
        "-f",
        action="store_true",
        default=None,
        help="Filter results to top issues",
    )

    args = parser.parse_args()

    # Load configuration (auto-discover from workspace, or use --config flag)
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
        print(f"\n✅ Loaded configuration from: {args.config}")
    else:
        loader = ConfigLoader(config_path=None, workspace=Path(args.workspace))
        config = loader.load()
        print(f"\n✅ Auto-discovered configuration from: {loader.config_path}")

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
    )

    results = orchestrator.analyze()
    output_file = orchestrator.save_toon(args.output)

    # Print summary
    print("\n" + "=" * 70)
    print("COMPREHENSIVE REVIEW COMPLETE")
    print("=" * 70)
    summary = results.get("summary", {})
    print(f"Files analyzed: {summary.get('files_analyzed', 0)}")
    print(f"Total issues: {summary.get('total_issues', 0)}")
    print(f"Quality score: {summary.get('quality_score', 0)}/100")
    print(f"Output: {output_file}")
    if args.config:
        print(f"Configuration: {args.config}")
    else:
        print(f"Configuration: auto-discovered from {Path(args.workspace) / 'cdreview.yaml'}")
    print("=" * 70)


if __name__ == "__main__":
    sys.exit(main())
