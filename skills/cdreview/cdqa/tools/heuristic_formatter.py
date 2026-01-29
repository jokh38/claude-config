#!/usr/bin/env python3
"""
Heuristic Formatter - Generate semantic overview for LLM consumption.

Formats analysis results in a compact, semantic-focused format optimized
for LLM understanding of codebase structure and relationships.
"""

import json
from typing import Dict, Any
from pathlib import Path


class HeuristicFormatter:
    """Generate heuristic (semantic) format output."""

    def __init__(self, workspace: str):
        """Initialize formatter."""
        self.workspace = Path(workspace)

    def format(self, results: Dict[str, Any]) -> str:
        """
        Format results in heuristic (semantic) format.

        Args:
            results: Combined analysis results from cdreview

        Returns:
            Formatted string in heuristic format
        """
        lines = []

        # Header
        lines.append(f"# Code Review: {self.workspace.name}")
        lines.append("")

        # Architecture
        lines.extend(self._format_architecture(results))
        lines.append("")

        # Components
        lines.extend(self._format_components(results))
        lines.append("")

        # Data flow
        lines.extend(self._format_data_flow(results))
        lines.append("")

        # Key abstractions
        lines.extend(self._format_abstractions(results))
        lines.append("")

        # Contracts
        lines.extend(self._format_contracts(results))
        lines.append("")

        # Known issues
        lines.extend(self._format_known_issues(results))
        lines.append("")

        # Quality summary
        lines.extend(self._format_quality(results))
        lines.append("")

        # Test coverage
        lines.extend(self._format_test_coverage(results))
        lines.append("")

        # Recommendations
        lines.extend(self._format_recommendations(results))
        lines.append("")

        return "\n".join(lines)

    def _format_architecture(self, results: Dict) -> list:
        """Format architecture section."""
        structure = results.get("codebase_structure", {})
        semantic = structure.get("semantic_analysis", {})

        architecture = semantic.get("architecture", {})

        lines = ["architecture:"]
        lines.append(f"  type: \"{architecture.get('type', 'Unknown')}\"")
        lines.append(f"  domain: \"{architecture.get('domain', 'Unknown')}\"")

        # Add description from codebase summary
        summary = structure.get("codebase_summary", {})
        total_files = summary.get("total_files", 0)
        language = summary.get("primary_language", "Unknown")

        lines.append(f"  description: \"{total_files} {language} files\"")

        return lines

    def _format_components(self, results: Dict) -> list:
        """Format components section."""
        structure = results.get("codebase_structure", {})
        semantic = structure.get("semantic_analysis", {})
        components = semantic.get("components", {})

        if not components:
            return ["components: {}", ""]

        lines = ["components:"]

        # Sort by path
        for path, info in sorted(components.items()):
            imports = info.get("imports", {})
            complexity = info.get("complexity", {})
            deps = info.get("depends_on", [])
            exports = info.get("exports", [])

            lines.append(f"  {path}:")

            # Format imports
            if imports:
                lines.append("    imports:")
                external = imports.get("external", [])
                stdlib = imports.get("stdlib", [])
                internal = imports.get("internal", [])
                if external:
                    lines.append(f"      external: {json.dumps(external)}")
                if stdlib:
                    lines.append(f"      stdlib: {json.dumps(stdlib)}")
                if internal:
                    lines.append(f"      internal: {json.dumps(internal)}")

            # Format complexity
            if complexity:
                max_comp = complexity.get("max", 0)
                avg_comp = complexity.get("avg", 0)
                hotspots = complexity.get("hotspots", 0)
                lines.append(f"    complexity: \"max={max_comp}, avg={avg_comp}, hotspots={hotspots}\"")

            # Format dependencies
            if deps:
                deps_str = json.dumps(deps)
                lines.append(f"    depends_on: {deps_str}")

            # Format exports
            if exports:
                # Limit exports to first 5
                exports_limited = exports[:5]
                exports_str = json.dumps(exports_limited)
                lines.append(f"    exports: {exports_str}")

        return lines

    def _format_data_flow(self, results: Dict) -> list:
        """Format data flow section."""
        structure = results.get("codebase_structure", {})
        semantic = structure.get("semantic_analysis", {})
        data_flow = semantic.get("data_flow", {})

        flows = data_flow.get("flows", [])
        workflow = data_flow.get("workflow", [])

        lines = ["data_flow:"]

        if flows:
            lines.append("  flows:")
            for flow in flows[:5]:  # Limit to 5
                lines.append(f"    - \"{flow}\"")

        if workflow:
            lines.append("  typical_workflow:")
            for i, step in enumerate(workflow, 1):
                lines.append(f"    - \"{i}. {step}\"")

        return lines

    def _format_abstractions(self, results: Dict) -> list:
        """Format key abstractions section."""
        structure = results.get("codebase_structure", {})
        semantic = structure.get("semantic_analysis", {})
        abstractions = semantic.get("key_abstractions", {})

        if not abstractions:
            return ["key_abstractions: {}", ""]

        lines = ["key_abstractions:"]

        # Limit to 10 abstractions
        for name, info in list(abstractions.items())[:10]:
            lines.append(f"  {name}:")
            lines.append(f"    file: \"{info.get('file', 'unknown')}\"")
            lines.append(f"    type: \"{info.get('type', 'unknown')}\"")

        return lines

    def _format_contracts(self, results: Dict) -> list:
        """Format contracts section."""
        structure = results.get("codebase_structure", {})
        semantic = structure.get("semantic_analysis", {})
        contracts = semantic.get("contracts", {})

        if not contracts:
            return ["contracts: {}", ""]

        lines = ["contracts:"]

        # Limit to 10 contracts
        for name, info in list(contracts.items())[:10]:
            lines.append(f"  {name}:")
            inputs = info.get("input", [])
            if inputs:
                inputs_str = json.dumps(inputs)
                lines.append(f"    input: {inputs_str}")

        return lines

    def _format_known_issues(self, results: Dict) -> list:
        """Format known issues section."""
        structure = results.get("codebase_structure", {})
        semantic = structure.get("semantic_analysis", {})
        issues = semantic.get("known_issues", {})

        lines = ["known_issues:"]

        critical = issues.get("critical", [])
        if critical:
            lines.append("  critical:")
            for issue in critical:
                lines.append(f"    - \"{issue}\"")

        limitations = issues.get("limitations", [])
        if limitations:
            lines.append("  limitations:")
            for limit in limitations:
                lines.append(f"    - \"{limit}\"")

        gotchas = issues.get("gotchas", [])
        if gotchas:
            lines.append("  gotchas:")
            for gotcha in gotchas:
                lines.append(f"    - \"{gotcha}\"")

        return lines

    def _format_quality(self, results: Dict) -> list:
        """Format quality summary."""
        quality = results.get("quality_gates", [])
        ruff = results.get("ruff", {})
        complexipy = results.get("complexipy", {})

        lines = ["quality:"]

        # Linting
        total = ruff.get("total", 0)
        auto_fixable = ruff.get("auto_fixable", 0)
        lines.append(f"  linting: \"{total} issues ({auto_fixable} auto-fixable)\"")

        if total > 0:
            lines.append(f"  quick_fix: \"Run: ruff check --fix .\"")

        # Complexity
        hotspots = complexipy.get("complexity_hotspots", [])
        if hotspots:
            max_complexity = max(h.get("complexity", 0) for h in hotspots)
            if max_complexity > 15:
                lines.append(f"  complexity: \"{max_complexity} max cognitive complexity\"")

        # Type coverage
        ty = results.get("ty", {})
        type_coverage = ty.get("type_coverage", "0%")
        lines.append(f"  type_coverage: \"{type_coverage}\"")

        # Security
        semgrep = results.get("semgrep", {})
        severity_counts = semgrep.get("severity_counts", {})
        critical = severity_counts.get("ERROR", 0)
        warning = severity_counts.get("WARNING", 0)
        lines.append(f"  security: \"{critical} critical, {warning} warnings\"")

        return lines

    def _format_test_coverage(self, results: Dict) -> list:
        """Format test coverage section."""
        structure = results.get("codebase_structure", {})
        recommendations = results.get("recommendations", {})

        lines = ["test_coverage:"]

        # Get test file info from pattern findings
        pattern_findings = structure.get("pattern_findings", {})
        test_files = pattern_findings.get("existing_tests", {})
        test_count = test_files.get("count", 0)

        # Check for test coverage bug
        if test_count == 0:
            lines.append("  test_files: 0")
            lines.append("  note: \"Test files may exist but detection has issues\"")
        else:
            lines.append(f"  test_files: {test_count}")

        # Get test phases from file list
        files = test_files.get("files", [])
        if files:
            phases = set()
            for f in files:
                if "phase1" in f:
                    phases.add("phase1: Forward solver validation")
                elif "phase2" in f:
                    phases.add("phase2: Adjoint consistency")
                elif "phase3" in f:
                    phases.add("phase3: Integration tests")
                elif "phase4" in f:
                    phases.add("phase4: Robustness testing")

            if phases:
                lines.append("  phases:")
                for phase in sorted(phases):
                    lines.append(f"    - \"{phase}\"")

        return lines

    def _format_recommendations(self, results: Dict) -> list:
        """Format recommendations."""
        recs = results.get("recommendations", {})
        immediate = recs.get("immediate_fixes", [])

        if not immediate:
            return ["recommendations: {}", ""]

        lines = ["recommendations:"]
        lines.append("  priority:")

        for fix in immediate[:5]:  # Limit to 5
            action = fix.get("action", "")
            effort = fix.get("effort", "")
            if action:
                lines.append(f"    - \"[{effort}] {action}\"")

        return lines

    def _format_domain(self, results: Dict) -> list:
        """Format domain detection."""
        structure = results.get("codebase_structure", {})
        semantic = structure.get("semantic_analysis", {})
        domain = semantic.get("domain", [])

        if not domain:
            return []

        lines = ["domain_detection:"]
        lines.append("  detected:")
        for d in domain:
            lines.append(f"    - \"{d}\"")
        lines.append("  confidence: \"medium\"")

        return lines
