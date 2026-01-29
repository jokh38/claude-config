# cdreview Configuration Guide

Centralized configuration system for cdreview using YAML files.

## Overview

The cdreview configuration system allows you to:
- Define quality gate thresholds
- Customize scoring rules
- Set analysis limits
- Configure tool behavior
- Create custom recommendation triggers
- Manage output preferences

## Configuration File Location

cdreview searches for configuration files in this order:

1. Explicit path via `--config` flag
2. `cdreview.yaml` (current directory)
3. `.cdreview.yaml` (current directory)
4. `cdreview.yml` (current directory)
5. `.cdreview.yml` (current directory)

Example:
```bash
# Use explicit config
cdreview --config /path/to/custom.yaml --workspace /path/to/project

# Use default location
cdreview --workspace /path/to/project  # Uses cdreview.yaml if exists
```

## Configuration Precedence

Values are resolved in this order (higher priority wins):

1. **Default values** (hardcoded in code)
2. **Config file** values (from YAML)
3. **CLI arguments** (override everything)

Example:
```yaml
# cdreview.yaml
max_files: 20
verbose: true
```

```bash
# CLI override for max_files only
cdreview --workspace . --max-files 50
# Result: max_files=50 (CLI), verbose=true (config), other values (defaults)
```

## Configuration Reference

### Global Settings

```yaml
workspace: "."                    # Default workspace directory
pattern: "**/*.py"              # File glob pattern
language: "python"               # Primary language
user_request: ""                 # User request context
verbose: false                    # Enable verbose logging
filtered: false                    # Filter to top issues only
```

### Output Settings

```yaml
output:
  path: "comprehensive_review.toon"  # Output file path
  sections:
    - codebase_summary
    - structure_analysis
    - definition_index
    - pattern_findings
    - code_quality
    - recommendations
    - integration_points
  detail_level: "normal"  # minimal, normal, detailed
```

### Limits

Control output size:

```yaml
limits:
  max_files: 20              # Max files in results
  max_hotspots: 15           # Max complexity hotspots
  max_apis: 20               # Max public APIs
  max_search_results: 100     # Max search results
  max_issues: 50             # Max issues per category
```

### Quality Gates

Define pass/fail criteria:

```yaml
quality_gates:
  linting_errors:
    threshold: 50            # Max allowed
    operator: "less_than"     # less_than, greater_than, equals
    severity: "error"         # none, warning, error, critical

  type_coverage:
    threshold: 80            # Min percentage required
    operator: "greater_than"
    severity: "warning"

  security_critical:
    threshold: 0             # Max allowed
    operator: "equals"
    severity: "critical"

  cognitive_complexity:
    threshold: 12            # Max allowed score
    operator: "less_than"
    severity: "error"

  dead_code:
    threshold: 5             # Max allowed items
    operator: "less_than"
    severity: "warning"
```

### Recommendation Triggers

Define when recommendations appear:

```yaml
recommendation_triggers:
  # Architecture recommendations
  complexity_hotspots:
    threshold: 5             # Trigger if >5
    operator: "greater_than"
    message: "Refactor {count} complex functions (complexity >10)"

  test_coverage:
    threshold: 0.5           # 50% ratio
    operator: "less_than"
    message: "Increase test coverage: only {test_count} test files for {total_files} source files"

  technical_debt:
    threshold: 10            # Trigger if >10 TODOs
    operator: "greater_than"
    message: "Address {count} TODO/FIXME items"

  # Quality recommendations (immediate fixes)
  auto_fixable_issues:
    threshold: 0             # Trigger if >0
    operator: "greater_than"
    action: "Run: ruff check --fix ."
    effort: "2min"

  dead_functions:
    threshold: 0             # Trigger if >0
    operator: "greater_than"
    action: "Remove {count} unused functions"
    effort: "30min"

  type_coverage_low:
    threshold: 80            # Trigger if <80%
    operator: "less_than"
    message: "Add type annotations to reach 80% coverage (currently {coverage}%)"

  type_coverage_high:
    threshold: 80            # Trigger if >80%
    operator: "greater_than"
    message: "Enable ty strict mode for enhanced type safety"
```

### Tool Configuration

Control which tools are enabled:

```yaml
tools:
  treesitter:
    enabled: true
    parsers:
      - python
      - javascript
      - cpp

  ctags:
    enabled: true
    type: "universal"         # universal, exuberant, auto

  ripgrep:
    enabled: true

  astgrep:
    enabled: true             # Optional tool
    patterns:
      - bare_except
      - mutable_defaults
      - console_log

  ruff:
    enabled: true
    config: "pyproject.toml"

  ty:
    enabled: true
    strict_mode: false

  semgrep:
    enabled: true
    rules:
      - python
      - security
      - best-practices

  complexipy:
    enabled: true
    grade_thresholds:
      A: 5
      B: 10
      C: 15
      D: 20
      F: 999

  skylos:
    enabled: true
    confidence_threshold: 80

  pattern_analyzer:
    enabled: true
```

### Exclusions

What to skip during analysis:

```yaml
exclude:
  directories:
    - ".git"
    - "__pycache__"
    - "node_modules"
    - ".venv"
    - "venv"
    - "build"
    - "dist"
    - "*.egg-info"

  files:
    - "*.pyc"
    - "*.pyo"
    - "*.pyd"
    - ".DS_Store"

  paths:
    - "migrations/"
    - "tests/fixtures/"
```

### Custom Rules

Define your own recommendation rules:

```yaml
custom_rules:
  - name: "too_many_classes"
    condition:
      metric: "total_classes"
      operator: "greater_than"
      threshold: 100
    message: "Consider modularizing: {count} classes detected"
    category: "architecture"
    severity: "warning"

  - name: "low_test_coverage"
    condition:
      metric: "test_coverage_ratio"
      operator: "less_than"
      threshold: 0.3
    message: "Critical: Test coverage below 30% (currently {ratio}%)"
    category: "testing"
    severity: "critical"

  - name: "excessive_imports"
    condition:
      metric: "max_imports_per_file"
      operator: "greater_than"
      threshold: 50
    message: "Reduce imports in {file}: {count} imports"
    category: "architecture"
    severity: "warning"
```

### Scoring Rules

Define quality score calculation:

```yaml
scoring:
  base_score: 100

  deductions:
    linting_errors:
      per_unit: 0.2          # Deduct 0.2 per error
      max_deduction: 20       # Max 20 points total

    type_coverage:
      per_unit: 0.2          # Deduct 0.2 per % below 100
      max_deduction: 20

    security_errors:
      per_unit: 10            # Deduct 10 per error
      max_deduction: 50

    security_warnings:
      per_unit: 5             # Deduct 5 per warning
      max_deduction: 25

    cognitive_complexity_over_threshold:
      threshold: 12            # Only for functions >12
      per_unit: 5             # Deduct 5 per function
      max_deduction: 30

    dead_functions:
      per_unit: 2             # Deduct 2 per function
      max_deduction: 15

    unused_imports:
      per_unit: 0.5           # Deduct 0.5 per import
      max_deduction: 5
```

### Integration Settings

CI/CD integration:

```yaml
integration:
  fail_on_gates:
    - critical               # Fail build on critical gates
    - error                  # Fail build on error gates
    - warning                # Fail build on warning gates

  min_quality_score: 70      # Build fails if score <70
```

## Example Configurations

### Strict CI/CD Configuration

```yaml
quality_gates:
  type_coverage:
    threshold: 95
    operator: "greater_than"
    severity: "critical"
  security_critical:
    threshold: 0
    severity: "critical"
  cognitive_complexity:
    threshold: 10
    operator: "less_than"
    severity: "error"

integration:
  fail_on_gates:
    - critical
    - error
    - warning
  min_quality_score: 85
```

### Development-Friendly Configuration

```yaml
quality_gates:
  linting_errors:
    threshold: 100
    operator: "less_than"
    severity: "warning"
  cognitive_complexity:
    threshold: 20
    operator: "less_than"
    severity: "warning"

integration:
  fail_on_gates:
    - critical
  min_quality_score: 50

tools:
  ty:
    strict_mode: false
```

### Security-Focused Audit

```yaml
limits:
  max_issues: 999         # Show all security issues

quality_gates:
  security_critical:
    threshold: 0
    operator: "equals"
    severity: "critical"
  security_warnings:
    threshold: 5
    operator: "less_than"
    severity: "error"

recommendation_triggers:
  security_issues:
    threshold: 0
    operator: "greater_than"
    message: "CRITICAL: Fix {count} security issues immediately"
    action: "Review and fix security findings"
    effort: "ASAP"
```

### Refactoring Planning Configuration

```yaml
limits:
  max_hotspots: 50         # Show more complexity hotspots
  max_files: 50

quality_gates:
  cognitive_complexity:
    threshold: 15
    operator: "less_than"
    severity: "warning"

recommendation_triggers:
  complexity_hotspots:
    threshold: 3
    operator: "greater_than"
    message: "Refactoring priority: {count} functions need simplification"
```

## Migration from CLI Arguments

If you have existing scripts using CLI arguments, they will continue to work:

```bash
# Old way (still works)
cdreview --workspace . --max-files 20 --max-issues 50

# New way with config file
cdreview --config cdreview.yaml --workspace .

# Mix config + CLI overrides
cdreview --config cdreview.yaml --workspace . --max-files 50
```

No breaking changes! Configuration is additive.

## Troubleshooting

### Config file not found

```bash
❌ No config file found, using defaults
```

**Solution**: Create `cdreview.yaml` in your project root, or use `--config` flag.

### Configuration errors

```bash
❌ Configuration errors in cdreview.yaml:
  - Quality gate 'linting_errors' has negative threshold
  - max_files must be >= 0, got -10
```

**Solution**: Fix the errors in your YAML file.

### Invalid YAML syntax

```bash
❌ Invalid YAML in cdreview.yaml: mapping values are not allowed here
```

**Solution**: Check YAML indentation (use spaces, not tabs).

## Tips

1. **Version control your config**: Commit `cdreview.yaml` to git
2. **Use team configs**: Share config via repository
3. **Environment-specific configs**: Use `cdreview.prod.yaml`, `cdreview.dev.yaml`
4. **Validate early**: Run with verbose mode to see config loading
5. **Start with defaults**: Copy `cdreview.yaml.example` and adjust gradually

## Advanced Usage

### Multiple Config Files

Create different configs for different scenarios:

```bash
# Development
cdreview --config cdreview.dev.yaml --workspace .

# Production
cdreview --config cdreview.prod.yaml --workspace .

# Security audit
cdreview --config cdreview.security.yaml --workspace .
```

### Conditional Recommendations

Use custom rules for specific scenarios:

```yaml
custom_rules:
  # Rule only triggered in large projects
  - name: "large_project_warning"
    condition:
      metric: "total_files"
      operator: "greater_than"
      threshold: 500
    message: "Large project detected: Consider splitting into modules"
    category: "architecture"
    severity: "warning"

  # Rule for specific file patterns
  - name: "legacy_code_detected"
    condition:
      metric: "legacy_files_count"
      operator: "greater_than"
      threshold: 0
    message: "Legacy code found: {count} files in legacy/ directory"
    category: "technical_debt"
    severity: "warning"
```

## See Also

- [cdreview README](README.md)
- [Configuration Examples](examples/)
- [Troubleshooting Guide](TROUBLESHOOTING.md)
