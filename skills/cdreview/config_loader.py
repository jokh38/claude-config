#!/usr/bin/env python3
"""
Configuration loader for cdreview.

Loads and validates YAML configuration files for cdreview tool.
Provides centralized control over thresholds, limits, and behavior.
"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging


class QualityGate:
    """Quality gate configuration.

    Defines thresholds and severity for quality checks.
    """
    threshold: float
    operator: str = "less_than"
    severity: str = "error"

    def __init__(self, threshold: float, operator: str = "less_than", severity: str = "error"):
        self.threshold = threshold
        self.operator = operator
        self.severity = severity


class RecommendationTrigger:
    """Recommendation trigger configuration.

    Defines when to generate specific recommendations.
    """
    threshold: float
    operator: str = "greater_than"
    message: Optional[str] = None
    action: Optional[str] = None
    effort: Optional[str] = None
    category: str = "general"

    def __init__(self, threshold: float, operator: str = "greater_than", message: Optional[str] = None, action: Optional[str] = None, effort: Optional[str] = None, category: str = "general"):
        self.threshold = threshold
        self.operator = operator
        self.message = message
        self.action = action
        self.effort = effort
        self.category = category


class ScoringRule:
    """Scoring deduction rule configuration.

    Defines how to deduct points for quality issues.
    """
    per_unit: float
    max_deduction: float
    threshold: Optional[float] = None

    def __init__(self, per_unit: float, max_deduction: float, threshold: Optional[float] = None):
        self.per_unit = per_unit
        self.max_deduction = max_deduction
        self.threshold = threshold


class CdreviewConfig:
    """Complete cdreview configuration.

    All configurable options for cdreview tool.
    """
    workspace: str = "."
    pattern: str = "**/*.py"
    language: str = "python"
    user_request: str = ""
    verbose: bool = False

    output_path: str = "comprehensive_review.toon"
    output_format: str = "heuristic"  # heuristic, toon, compact
    output_sections: List[str] = None
    detail_level: str = "normal"

    max_files: int = 20
    max_hotspots: int = 15
    max_apis: int = 20
    max_search_results: int = 100
    max_issues: int = 50

    enable_astgrep: bool = True
    filtered: bool = False

    quality_gates: Dict[str, QualityGate] = None

    tools: Dict[str, Dict[str, Any]] = None

    recommendation_triggers: Dict[str, RecommendationTrigger] = None

    exclude_directories: List[str] = None
    exclude_files: List[str] = None
    exclude_paths: List[str] = None

    custom_rules: List[Dict[str, Any]] = None

    base_score: int = 100
    scoring_deductions: Dict[str, ScoringRule] = None

    fail_on_gates: List[str] = None
    min_quality_score: int = 70

    def add_default_quality_gates(self):
        """Add default quality gates if none configured."""
        if not self.quality_gates:
            self.quality_gates = {
                "linting_errors": QualityGate(threshold=50, operator="less_than", severity="error"),
                "type_coverage": QualityGate(threshold=80, operator="greater_than", severity="warning"),
                "security_critical": QualityGate(threshold=0, operator="equals", severity="critical"),
                "cognitive_complexity": QualityGate(threshold=12, operator="less_than", severity="error"),
                "dead_code": QualityGate(threshold=5, operator="less_than", severity="warning"),
            }

    def add_default_scoring_rules(self):
        """Add default scoring rules if none configured."""
        if not self.scoring_deductions:
            self.scoring_deductions = {
                "linting_errors": ScoringRule(per_unit=0.2, max_deduction=20),
                "type_coverage": ScoringRule(per_unit=0.2, max_deduction=20),
                "security_errors": ScoringRule(per_unit=10, max_deduction=50),
                "security_warnings": ScoringRule(per_unit=5, max_deduction=25),
                "cognitive_complexity": ScoringRule(per_unit=5, max_deduction=30, threshold=12),
                "dead_functions": ScoringRule(per_unit=2, max_deduction=15),
                "unused_imports": ScoringRule(per_unit=0.5, max_deduction=5),
            }


class ConfigLoader:
    """Load and validate cdreview configuration from YAML."""

    DEFAULT_CONFIG_PATH = "cdreview.yaml"
    DEFAULT_CONFIG_NAMES = ["cdreview.yaml", ".cdreview.yaml", "cdreview.yml", ".cdreview.yml"]

    def __init__(self, config_path: Optional[str] = None, workspace: Optional[Path] = None):
        self.explicit_config_path = config_path
        self.workspace = Path(workspace) if workspace else None
        self.config_path = self._resolve_config_path(config_path, self.workspace)
        self.config: Optional[CdreviewConfig] = None
        self.logger = logging.getLogger(__name__)

    def _resolve_config_path(self, config_path: Optional[str], workspace: Optional[Path]) -> Optional[Path]:
        if config_path:
            path = Path(config_path)
            if path.is_absolute():
                return path if path.exists() else None
            else:
                return path if path.exists() else None

        if workspace and workspace.is_dir():
            workspace_config = workspace / self.DEFAULT_CONFIG_PATH
            if workspace_config.exists():
                return workspace_config

        for name in self.DEFAULT_CONFIG_NAMES:
            path = Path(name)
            if path.exists():
                return path

        return None

    def load(self) -> CdreviewConfig:
        if not self.config_path or not self.config_path.exists():
            self.logger.info("No config file found, using defaults")
            config = CdreviewConfig()
            config.add_default_quality_gates()
            config.add_default_scoring_rules()
            return config

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            if not data:
                self.logger.warning(f"Config file is empty: {self.config_path}")
                config = CdreviewConfig()
                config.add_default_quality_gates()
                config.add_default_scoring_rules()
                return config

            return self._parse_config(data)

        except yaml.YAMLError as e:
            self.logger.error(f"Invalid YAML in {self.config_path}: {e}")
            config = CdreviewConfig()
            config.add_default_quality_gates()
            config.add_default_scoring_rules()
            return config
        except Exception as e:
            self.logger.error(f"Error loading config from {self.config_path}: {e}")
            config = CdreviewConfig()
            config.add_default_quality_gates()
            config.add_default_scoring_rules()
            return config

    def _parse_config(self, data: Dict[str, Any]) -> CdreviewConfig:
        config = CdreviewConfig()

        # Initialize dicts that might be None
        if config.quality_gates is None:
            config.quality_gates = {}
        if config.recommendation_triggers is None:
            config.recommendation_triggers = {}
        if config.scoring_deductions is None:
            config.scoring_deductions = {}

        config.workspace = data.get("workspace", ".")
        config.pattern = data.get("pattern", "**/*.py")
        config.language = data.get("language", "python")
        config.user_request = data.get("user_request", "")
        config.verbose = data.get("verbose", False)
        config.filtered = data.get("filtered", False)

        output = data.get("output", {})
        config.output_path = output.get("path", "comprehensive_review.toon")
        config.output_format = output.get("format", "heuristic")
        config.output_sections = output.get("sections", [])
        config.detail_level = output.get("detail_level", "normal")

        limits = data.get("limits", {})
        config.max_files = limits.get("max_files", 20)
        config.max_hotspots = limits.get("max_hotspots", 15)
        config.max_apis = limits.get("max_apis", 20)
        config.max_search_results = limits.get("max_search_results", 100)
        config.max_issues = limits.get("max_issues", 50)

        config.enable_astgrep = data.get("enable_astgrep", True)
        config.filtered = config.filtered if config.filtered is not None else False

        gates = data.get("quality_gates", {})
        for name, gate_data in gates.items():
            config.quality_gates[name] = QualityGate(
                threshold=gate_data.get("threshold", 0),
                operator=gate_data.get("operator", "less_than"),
                severity=gate_data.get("severity", "error")
            )

        config.tools = data.get("tools", {})

        exclude = data.get("exclude", {})
        config.exclude_directories = exclude.get("directories", [])
        config.exclude_files = exclude.get("files", [])
        config.exclude_paths = exclude.get("paths", [])

        config.custom_rules = data.get("custom_rules", [])

        triggers = data.get("recommendation_triggers", {})
        for name, trigger_data in triggers.items():
            config.recommendation_triggers[name] = RecommendationTrigger(
                threshold=trigger_data.get("threshold", 0),
                operator=trigger_data.get("operator", "greater_than"),
                message=trigger_data.get("message"),
                action=trigger_data.get("action"),
                effort=trigger_data.get("effort"),
                category=trigger_data.get("category", "general")
            )

        scoring = data.get("scoring", {})
        config.base_score = scoring.get("base_score", 100)
        deductions = scoring.get("deductions", {})
        for name, ded_data in deductions.items():
            config.scoring_deductions[name] = ScoringRule(
                per_unit=ded_data.get("per_unit", 0),
                max_deduction=ded_data.get("max_deduction", 0),
                threshold=ded_data.get("threshold")
            )

        integration = data.get("integration", {})
        config.fail_on_gates = integration.get("fail_on_gates", ["critical", "error"])
        config.min_quality_score = integration.get("min_quality_score", 70)

        return config

    def validate_config(self) -> List[str]:
        if not self.config:
            return []

        errors = []

        for name, gate in self.config.quality_gates.items():
            if gate.threshold < 0:
                errors.append(f"Quality gate '{name}' has negative threshold")

        valid_operators = {"less_than", "greater_than", "equals"}
        for name, gate in self.config.quality_gates.items():
            if gate.operator not in valid_operators:
                errors.append(f"Quality gate '{name}' has invalid operator: {gate.operator}")

        valid_severities = {"none", "warning", "error", "critical"}
        for name, gate in self.config.quality_gates.items():
            if gate.severity not in valid_severities:
                errors.append(f"Quality gate '{name}' has invalid severity: {gate.severity}")

        if self.config.base_score < 0 or self.config.base_score > 100:
            errors.append(f"Base score must be 0-100, got {self.config.base_score}")

        valid_fail_gates = {"none", "warning", "error", "critical"}
        for level in self.config.fail_on_gates:
            if level not in valid_fail_gates:
                errors.append(f"Invalid fail_on_gates value: {level}")

        if self.config.min_quality_score < 0 or self.config.min_quality_score > 100:
            errors.append(f"min_quality_score must be 0-100, got {self.config.min_quality_score}")

        if self.config.max_files < 0:
            errors.append(f"max_files must be >= 0, got {self.config.max_files}")
        if self.config.max_hotspots < 0:
            errors.append(f"max_hotspots must be >= 0, got {self.config.max_hotspots}")
        if self.config.max_issues < 0:
            errors.append(f"max_issues must be >= 0, got {self.config.max_issues}")

        return errors

    def get_default_quality_gates(self) -> Dict[str, QualityGate]:
        return {
            "linting_errors": QualityGate(threshold=50, operator="less_than", severity="error"),
            "type_coverage": QualityGate(threshold=80, operator="greater_than", severity="warning"),
            "security_critical": QualityGate(threshold=0, operator="equals", severity="critical"),
            "cognitive_complexity": QualityGate(threshold=12, operator="less_than", severity="error"),
            "dead_code": QualityGate(threshold=5, operator="less_than", severity="warning"),
        }

    def get_default_scoring_rules(self) -> Dict[str, ScoringRule]:
        return {
            "linting_errors": ScoringRule(per_unit=0.2, max_deduction=20),
            "type_coverage": ScoringRule(per_unit=0.2, max_deduction=20),
            "security_errors": ScoringRule(per_unit=10, max_deduction=50),
            "security_warnings": ScoringRule(per_unit=5, max_deduction=25),
            "cognitive_complexity": ScoringRule(per_unit=5, max_deduction=30, threshold=12),
            "dead_functions": ScoringRule(per_unit=2, max_deduction=15),
            "unused_imports": ScoringRule(per_unit=0.5, max_deduction=5),
        }
