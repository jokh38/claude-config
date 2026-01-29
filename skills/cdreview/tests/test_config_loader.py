#!/usr/bin/env python3
"""
Unit tests for config_loader module.
"""

import pytest
import tempfile
from pathlib import Path
from config_loader import (
    ConfigLoader,
    CdreviewConfig,
    QualityGate,
    RecommendationTrigger,
    ScoringRule,
)


def test_load_valid_config():
    """Test loading a valid configuration file."""
    config_yaml = """
workspace: "."
pattern: "**/*.py"
language: "python"
verbose: true
limits:
  max_files: 30
  max_hotspots: 20
quality_gates:
  linting_errors:
    threshold: 50
    operator: "less_than"
    severity: "error"
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        
        assert config is not None
        assert config.workspace == "."
        assert config.pattern == "**/*.py"
        assert config.language == "python"
        assert config.verbose is True
        assert config.max_files == 30
        assert config.max_hotspots == 20
        assert "linting_errors" in config.quality_gates
        
        Path(f.name).unlink()


def test_load_missing_config():
    """Test handling of missing config file."""
    loader = ConfigLoader("nonexistent.yaml")
    config = loader.load()
    
    assert config is not None
    assert isinstance(config, CdreviewConfig)
    assert config.workspace == "."
    assert config.max_files == 20


def test_default_values():
    """Test that defaults are applied correctly."""
    loader = ConfigLoader(None)
    config = loader.load()
    
    assert config is not None
    assert config.workspace == "."
    assert config.pattern == "**/*.py"
    assert config.language == "python"
    assert config.verbose is False
    assert config.max_files == 20
    assert config.max_hotspots == 15
    assert config.max_apis == 20
    assert config.max_issues == 50
    assert config.filtered is False


def test_quality_gate_parsing():
    """Test quality gate dataclass parsing."""
    config_yaml = """
quality_gates:
  linting_errors:
    threshold: 50
    operator: "less_than"
    severity: "error"
  type_coverage:
    threshold: 80
    operator: "greater_than"
    severity: "warning"
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        
        assert "linting_errors" in config.quality_gates
        linting_gate = config.quality_gates["linting_errors"]
        assert linting_gate.threshold == 50
        assert linting_gate.operator == "less_than"
        assert linting_gate.severity == "error"
        
        assert "type_coverage" in config.quality_gates
        type_gate = config.quality_gates["type_coverage"]
        assert type_gate.threshold == 80
        assert type_gate.operator == "greater_than"
        assert type_gate.severity == "warning"
        
        Path(f.name).unlink()


def test_scoring_rules_parsing():
    """Test scoring rule dataclass parsing."""
    config_yaml = """
scoring:
  base_score: 100
  deductions:
    linting_errors:
      per_unit: 0.2
      max_deduction: 20
    security_errors:
      per_unit: 10
      max_deduction: 50
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        
        assert config.base_score == 100
        assert "linting_errors" in config.scoring_deductions
        assert "security_errors" in config.scoring_deductions
        
        linting_rule = config.scoring_deductions["linting_errors"]
        assert linting_rule.per_unit == 0.2
        assert linting_rule.max_deduction == 20
        
        security_rule = config.scoring_deductions["security_errors"]
        assert security_rule.per_unit == 10
        assert security_rule.max_deduction == 50
        
        Path(f.name).unlink()


def test_recommendation_triggers_parsing():
    """Test recommendation trigger dataclass parsing."""
    config_yaml = """
recommendation_triggers:
  complexity_hotspots:
    threshold: 5
    operator: "greater_than"
    message: "Refactor {count} complex functions"
    category: "architecture"
  auto_fixable_issues:
    threshold: 0
    operator: "greater_than"
    action: "Run: ruff check --fix ."
    effort: "2min"
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        
        assert "complexity_hotspots" in config.recommendation_triggers
        hotspot_trigger = config.recommendation_triggers["complexity_hotspots"]
        assert hotspot_trigger.threshold == 5
        assert hotspot_trigger.message == "Refactor {count} complex functions"
        assert hotspot_trigger.category == "architecture"
        
        assert "auto_fixable_issues" in config.recommendation_triggers
        fix_trigger = config.recommendation_triggers["auto_fixable_issues"]
        assert fix_trigger.action == "Run: ruff check --fix ."
        assert fix_trigger.effort == "2min"
        
        Path(f.name).unlink()


def test_validate_config():
    """Test config validation logic."""
    config_yaml = """
workspace: "."
quality_gates:
  linting_errors:
    threshold: -10
    operator: "less_than"
    severity: "error"
scoring:
  base_score: 150
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        errors = loader.validate_config()
        
        assert len(errors) > 0
        assert any("negative threshold" in e.lower() for e in errors)
        assert any("0-100" in e for e in errors)
        
        Path(f.name).unlink()


def test_validate_valid_config():
    """Test that valid config passes validation."""
    config_yaml = """
workspace: "."
pattern: "**/*.py"
limits:
  max_files: 20
quality_gates:
  linting_errors:
    threshold: 50
    operator: "less_than"
    severity: "error"
scoring:
  base_score: 100
integration:
  fail_on_gates:
    - critical
    - error
  min_quality_score: 70
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        errors = loader.validate_config()
        
        assert len(errors) == 0
        
        Path(f.name).unlink()


def test_tool_configuration():
    """Test tool configuration parsing."""
    config_yaml = """
tools:
  treesitter:
    enabled: true
    parsers:
      - python
      - javascript
  ruff:
    enabled: true
    config: "pyproject.toml"
  astgrep:
    enabled: false
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        
        assert "treesitter" in config.tools
        assert config.tools["treesitter"]["enabled"] is True
        assert "python" in config.tools["treesitter"]["parsers"]
        
        assert "ruff" in config.tools
        assert config.tools["ruff"]["config"] == "pyproject.toml"
        
        assert "astgrep" in config.tools
        assert config.tools["astgrep"]["enabled"] is False
        
        Path(f.name).unlink()


def test_exclusions():
    """Test exclusion parsing."""
    config_yaml = """
exclude:
  directories:
    - ".git"
    - "__pycache__"
  files:
    - "*.pyc"
    - ".DS_Store"
  paths:
    - "migrations/"
    - "tests/fixtures/"
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        
        assert ".git" in config.exclude_directories
        assert "__pycache__" in config.exclude_directories
        assert "*.pyc" in config.exclude_files
        assert ".DS_Store" in config.exclude_files
        assert "migrations/" in config.exclude_paths
        
        Path(f.name).unlink()


def test_custom_rules():
    """Test custom rules parsing."""
    config_yaml = """
custom_rules:
  - name: "too_many_classes"
    condition:
      metric: "total_classes"
      operator: "greater_than"
      threshold: 100
    message: "Consider modularizing: {count} classes detected"
    category: "architecture"
    severity: "warning"
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_yaml)
        f.flush()
        
        loader = ConfigLoader(f.name)
        config = loader.load()
        
        assert len(config.custom_rules) == 1
        rule = config.custom_rules[0]
        assert rule["name"] == "too_many_classes"
        assert rule["category"] == "architecture"
        assert rule["severity"] == "warning"
        
        Path(f.name).unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
