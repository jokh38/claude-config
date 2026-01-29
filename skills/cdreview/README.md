# Cdreview - Comprehensive Code Review

Integrated code review tool combining **cdscan** (codebase structure analysis) and **cdqa** (code quality analysis) for complete project assessment.

## What It Does

Cdreview provides a **two-phase comprehensive review**:

1. **Phase 1: Codebase Structure Analysis (cdscan)**
   - Understands architecture, design patterns, and code organization
   - Builds codebase maps and dependency graphs
   - Identifies integration points and technical debt

2. **Phase 2: Code Quality Analysis (cdqa)**
   - Checks for bugs, type errors, and security issues
   - Measures complexity and identifies dead code
   - Provides immediate fixes and improvement recommendations

3. **Phase 3: Synthesis**
   - Combines structure and quality insights
   - Prioritizes issues by impact and effort
   - Generates actionable recommendations

## Quick Start

### Basic Usage

```bash
# Navigate to skill directory
cd /home/vscode/.claude/skills/cdreview

# Run comprehensive review
python run_cdreview.py --workspace /path/to/project

# Output saved to: /path/to/project/comprehensive_review.toon
```

### With Options

```bash
# Custom pattern and language
python run_cdreview.py \
  --workspace /path/to/project \
  --pattern "**/*.py" \
  --language python \
  --verbose

# Custom output file
python run_cdreview.py \
  --workspace /path/to/project \
  --output my_review.toon

# With limits (for large codebases)
python run_cdreview.py \
  --workspace /path/to/project \
  --max-files 30 \
  --max-hotspots 10 \
  --max-issues 50 \
  --filtered
```

## Installation

### Prerequisites

**cdscan Requirements:**
- Python 3.8+
- tree-sitter and language parsers
- Universal Ctags (recommended)
- ripgrep
- Optional: ast-grep

**cdqa Requirements:**
- Python 3.8+
- ruff
- ty (type checking)
- semgrep
- complexipy
- skylos (dead code detection)

### Install All Dependencies

```bash
# cdscan dependencies
pip install tree-sitter tree-sitter-python tree-sitter-javascript tree-sitter-cpp
brew install universal-ctags  # macOS
sudo apt-get install universal-ctags  # Ubuntu/Debian
brew install ripgrep  # macOS
apt-get install ripgrep  # Ubuntu/Debian

# Optional cdscan tools
cargo install ast-grep  # or: npm install -g @ast-grep/cli

# cdqa dependencies
pip install ruff ty semgrep complexipy skylos
```

### Verify Installation

```bash
# Check cdscan tools
tree-sitter --version
ctags --version
rg --version
ast-grep --version  # optional

# Check cdqa tools
ruff --version
ty --version
semgrep --version
complexipy --version
skylos --version
```

## Command Options

### Core Options

| Option | Description | Default |
|--------|-------------|---------|
| `--workspace <dir>` | Project directory to analyze | Required |
| `--pattern <glob>` | File pattern to analyze | `**/*.py` |
| `--language <lang>` | Primary programming language | `python` |
| `--request <text>` | User request/context | `""` |
| `--output <file>` | Output file path | `<workspace>/comprehensive_review.toon` |
| `--verbose` | Enable detailed logging | `false` |

### cdscan Options

| Option | Description | Default |
|--------|-------------|---------|
| `--max-files <N>` | Max files to include in results | `20` |
| `--max-hotspots <N>` | Max complexity hotspots | `15` |
| `--max-apis <N>` | Max public APIs to list | `20` |
| `--max-search-results <N>` | Max search results per pattern | `100` |
| `--enable-astgrep` | Enable ast-grep analysis | `true` |
| `--disable-astgrep` | Disable ast-grep analysis | - |

### cdqa Options

| Option | Description | Default |
|--------|-------------|---------|
| `--max-issues <N>` | Max issues per category | `50` |
| `--filtered` | Filter to top issues only | `false` |

## Output

Cdreview generates a comprehensive review in **TOON format** (Token-Oriented Object Notation) with:

### Summary

```toon
summary:
  files_analyzed: 45
  total_issues: 199
  quality_score: 72
  tools_used: [cdscan, cdqa, ruff, ty, semgrep, complexipy, skylos]
```

### Codebase Structure (cdscan)

- **codebase_summary**: File counts, languages, directories
- **structure_analysis**: Design patterns, architecture style, components
- **definition_index**: Public APIs, internal functions, classes
- **pattern_findings**: Tests, error patterns, TODOs, security issues

### Code Quality (cdqa)

- **quality_gates**: Status of quality thresholds (PASS/FAIL)
- **ruff**: Linting issues, auto-fixable count, categories
- **ty**: Type errors, type coverage, error categories
- **semgrep**: Security findings with CWE mapping
- **complexipy**: Cognitive complexity hotspots with grades
- **skylos**: Dead code locations with confidence scores

### Recommendations

- **architecture**: Design improvements and architectural suggestions
- **immediate_fixes**: Priority-ordered fixable issues
- **next_steps**: Medium to long-term improvement actions

### Integration Points

- Databases, APIs, frameworks, external services

## Example Workflows

### 1. Initial Project Review

```bash
# User: "I just joined this team. Give me a full overview"
cd /home/vscode/.claude/skills/cdreview
python run_cdreview.py --workspace /workspaces/new-project --verbose

# Review comprehensive_review.toon for:
# - Architecture and design patterns
# - Technical debt locations
# - Quality issues and security concerns
# - Integration points and dependencies
```

### 2. Pre-Merge PR Review

```bash
# Fast pre-commit check
python cdreview_cli.py \
  --workspace . \
  --filtered \
  --max-issues 20

# Check if quality score is acceptable
grep "quality_score:" comprehensive_review.toon
```

### 3. Security Audit

```bash
# Focused security review
python run_cdreview.py \
  --workspace /workspaces/api-service \
  --pattern "**/*.py" \
  --enable-astgrep \
  --verbose

# Look for:
# - Security findings in semgrep section
# - SQL injection risks
# - Hardcoded secrets
# - XSS vulnerabilities
```

### 4. Refactoring Planning

```bash
# Identify refactoring opportunities
python run_cdreview.py \
  --workspace /workspaces/legacy-code \
  --max-hotspots 20 \
  --max-files 50

# Review:
# - Complexity hotspots (complexipy)
# - Dead code (skylos)
# - Technical debt (pattern_findings)
# - Architecture recommendations
```

### 5. CI/CD Quality Gate

```yaml
# .github/workflows/cdreview.yml
name: Comprehensive Review

on: [push, pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Install dependencies
        run: |
          pip install ruff ty semgrep complexipy skylos
          pip install tree-sitter tree-sitter-python

      - name: Run cdreview
        run: |
          python tools/cdreview/run_cdreview.py \
            --workspace . \
            --filtered \
            --max-issues 50

      - name: Enforce quality score
        run: |
          SCORE=$(grep "quality_score:" comprehensive_review.toon | awk '{print $2}')
          if [ "$SCORE" -lt 70 ]; then
            echo "Quality score too low: $SCORE/100"
            exit 1
          fi
```

## CLI vs Full Interface

### cdreview_cli.py (Simple)

Best for:
- Quick reviews
- Daily use
- Interactive sessions

```bash
python cdreview_cli.py --workspace /path/to/project --verbose
```

### run_cdreview.py (Full)

Best for:
- CI/CD pipelines
- Advanced configurations
- Custom output locations

```bash
python run_cdreview.py \
  --workspace /path/to/project \
  --output /tmp/review.toon \
  --max-files 100 \
  --max-issues 200
```

## Performance Tips

### For Large Codebases

```bash
# Use limits and filtered mode
python run_cdreview.py \
  --workspace /workspaces/large-project \
  --max-files 10 \
  --max-hotspots 5 \
  --max-issues 30 \
  --filtered

# Analyze specific directory
python run_cdreview.py \
  --workspace /workspaces/large-project \
  --pattern "src/core/**/*.py"
```

### For Fast Pre-commit Checks

```bash
# Minimal check with top issues only
python cdreview_cli.py \
  --workspace . \
  --filtered \
  --max-issues 10 \
  --disable-astgrep
```

### For Comprehensive Reviews

```bash
# Full analysis with all optional tools
python run_cdreview.py \
  --workspace /workspaces/project \
  --enable-astgrep \
  --verbose
```

## Troubleshooting

### Import Errors

```bash
# Error: "No module named 'tree_sitter'"
pip install tree-sitter tree-sitter-python

# Error: "No module named 'ruff'"
pip install ruff ty semgrep complexipy skylos
```

### Missing System Tools

```bash
# Error: "ctags not available"
brew install universal-ctags  # macOS
sudo apt-get install universal-ctags  # Ubuntu

# Error: "ripgrep not available"
brew install ripgrep  # macOS
apt-get install ripgrep  # Ubuntu
```

### Slow Analysis

```bash
# Use filtered mode and lower limits
python run_cdreview.py \
  --workspace . \
  --filtered \
  --max-files 10 \
  --max-issues 20
```

### Empty Results

```bash
# Check if pattern matches files
ls "**/*.py"

# Specify correct pattern
python run_cdreview.py \
  --workspace . \
  --pattern "src/**/*.py"
```

## Best Practices

### 1. Use Specific Patterns

```bash
# Good: Specific directory
python run_cdreview.py --workspace . --pattern "src/**/*.py"

# Good: Multiple extensions
python run_cdreview.py --workspace . --pattern "**/*.{py,js,ts}"

# Avoid: Too broad
python run_cdreview.py --workspace . --pattern "**/*"
```

### 2. Adjust Limits Appropriately

- **Small projects** (<50 files): Default limits
- **Medium projects** (50-200 files): Increase limits 2-3x
- **Large projects** (>200 files): Use filtered mode, lower limits

### 3. Use Quality Gates

```bash
# Check quality gates after review
python run_cdreview.py --workspace .
grep "status:" comprehensive_review.toon

# All gates should be "PASS" for healthy codebase
```

### 4. Combine with Other Tools

```bash
# 1. Run cdreview
python run_cdreview.py --workspace .

# 2. Fix auto-fixable issues
cd /workspaces/project
ruff check --fix src/

# 3. Re-run to verify improvements
python cdreview_cli.py --workspace .
```

## Comparison: cdreview vs cdscan vs cdqa

| Aspect | cdreview | cdscan | cdqa |
|--------|----------|--------|------|
| **Scope** | Structure + Quality | Structure only | Quality only |
| **Time** | Longer (2 phases) | Medium | Fast |
| **Output** | Full review | Codebase map | Issue report |
| **Use Case** | Full assessment | Architecture review | Quality check |

### When to Use Each

- **cdreview**: Comprehensive review, onboarding, audits, pre-merge
- **cdscan**: Understanding architecture, planning refactoring, documentation
- **cdqa**: Pre-commit checks, CI/CD, fixing bugs

## Integration

### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: cdreview
        name: Comprehensive Code Review
        entry: python tools/cdreview/run_cdreview.py --workspace .
        language: system
        pass_filenames: false
        stages: [commit]
```

### GitLab CI

```yaml
# .gitlab-ci.yml
cdreview:
  stage: test
  script:
    - pip install ruff ty semgrep complexipy skylos tree-sitter
    - python tools/cdreview/run_cdreview.py --workspace .
    - grep -q "status: FAIL" comprehensive_review.toon && exit 1 || exit 0
  artifacts:
    paths:
      - comprehensive_review.toon
    expire_in: 1 week
```

## See Also

- **SKILL.md** - Complete skill documentation
- **cdscan/README.md** - Codebase structure analysis
- **cdqa/README.md** - Code quality analysis
- **TOON Format** - Token-Oriented Object Notation

## License

See parent repository license.
