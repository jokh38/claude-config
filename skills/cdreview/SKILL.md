---
name: cdreview
description: Comprehensive code review integrating cdscan (structure analysis) and cdqa (quality analysis) for complete codebase assessment
supported-languages: python, javascript, typescript, cpp, java, go, rust
interactive: false
stream-output: true
allowed-tools: Read, Write, Bash
invocable: true
---

# Cdreview Skill

Comprehensive code review that combines **cdscan** (codebase structure analysis) and **cdqa** (code quality analysis) into a unified assessment of your codebase.

## How to Invoke This Skill

### Quick Invocation (Recommended)

When the user requests a comprehensive code review:

```
User: "Review this codebase"
User: "What's the state of this project?"
User: "Give me a full code review"

Assistant: [Uses Skill tool with skill: "cdreview"]
```

This will automatically:
1. Analyze codebase structure (cdscan)
2. Analyze code quality (cdqa)
3. Generate comprehensive review report
4. Save results to `heuristic_review.toon` (quiet mode, errors only)

### Direct Command (Recommended)

`cdreview` is installed as an engineer version CLI tool and can be called directly from any directory:

```bash
cdreview [OPTIONS]
```

**Quick Examples:**
```bash
# Basic review of current directory
cdreview --workspace .

# Review Python files with custom output
cdreview --workspace /path/to/project --pattern "**/*.py" --format heuristic

# Review with configuration file
cdreview --workspace . --config cdreview.yaml
```

### Manual Invocation (Advanced)

For more control, run the analyzer directly:

```bash
cd /home/vscode/.claude/skills/cdreview
python run_cdreview.py [OPTIONS]
```

### Command Options

**Core Options:**
- `--workspace <dir>`: Project directory to analyze (required)
- `--pattern <glob>`: File pattern to analyze (default: "**/*.py")
- `--language <lang>`: Primary language - python, javascript, cpp, etc. (default: python)
- `--request <text>`: User request/context for analysis
- `--output <file>`: Output file path (default: workspace/heuristic_review.toon)
- `--format <fmt>`: Output format - `heuristic` (default), `toon`, `compact`

**cdscan Options:**
- `--max-files <N>`: Maximum files to include in results (default: 20)
- `--max-hotspots <N>`: Maximum complexity hotspots (default: 15)
- `--max-apis <N>`: Maximum public APIs to list (default: 20)
- `--max-search-results <N>`: Maximum search results per pattern (default: 100)
- `--enable-astgrep` / `--disable-astgrep`: Enable/disable structural analysis

**cdqa Options:**
- `--max-issues <N>`: Maximum issues per category (default: 50)
- `--filtered`: Filter results to top issues only

## Quick Example

```bash
# User: "Give me a comprehensive review of this project"
# You should:

# 1. Run cdreview directly (from any directory)
cd /home/vscode/.claude/skills/cdreview
python run_cdreview.py --workspace /workspaces/my-project --format heuristic

# Output (quiet mode):
# Review saved to: /workspaces/my-project/heuristic_review.toon
# Files: 23, Issues: 37, Score: 20/100

# 2. Read the generated report
Read /workspaces/my-project/heuristic_review.toon

# 3. Summarize findings for the user
```

## What This Skill Does

### Three-Phase Analysis

**Phase 1: Codebase Structure Analysis (cdscan)**
- Tree-sitter syntax parsing - Extract functions, classes, imports
- Ctags symbol indexing - Build definition index, categorize APIs
- Ripgrep pattern search - Find tests, errors, TODOs, security patterns
- ast-grep structural analysis (optional) - Find anti-patterns

**Phase 2: Code Quality Analysis (cdqa)**
- Ruff linting - Check style, find bugs, enforce best practices
- Ty type checking - Ultra-fast type verification (10-100x faster than mypy)
- Semgrep security scanning - Detect vulnerabilities and anti-patterns
- Complexipy complexity - Measure cognitive complexity
- Skylos dead code - Find unused functions and imports

**Phase 3: Synthesis & Semantic Analysis**
- Combine structure and quality insights
- Semantic analysis (heuristic mode):
  - Component mapping with import structure
  - Complexity metrics per file
  - Key abstraction detection
  - Function contract extraction
  - Data flow analysis
- Generate unified recommendations
- Identify critical issues requiring attention
- Prioritize fixes by impact and effort

## Output Format (Heuristic)

The analyzer generates a comprehensive review in **heuristic format** - optimized for readability with semantic insights.

### Report Structure

```yaml
# Code Review: <project_name>

architecture:
  type: "Scientific computing / Numerical methods"
  domain: "FEM-based physics simulation"
  description: "23 python files"

components:
  <file_path>:
    imports:
      external: ["numpy", "scipy", "matplotlib"]
      stdlib: ["pathlib", "dataclasses"]
      internal: ["solver.fem", "utils.mesh"]
    complexity: "max=18, avg=7.7, hotspots=1"
    depends_on: ["other_module.py"]
    exports: ["class ClassName", "def function_name"]

data_flow:
  flows: ["create_mesh -> solve_forward"]
  workflow: ["Generate mesh", "Solve problem"]

key_abstractions:
  ClassName:
    file: "module.py"
    type: "class"

contracts:
  module.py:function_name:
    input: ["param1", "param2"]

known_issues:
  limitations:
    - "function_name may be a stub"

quality:
  linting: "25 issues (24 auto-fixable)"
  quick_fix: "Run: ruff check --fix ."
  type_coverage: "100.0%"
  security: "0 critical, 11 warnings"

test_coverage:
  test_files: 4
  phases:
    - "phase1: Forward solver validation"
    - "phase2: Adjoint consistency"

recommendations:
  priority:
    - "[2min] Run: ruff check --fix ."
    - "[2hrs] Refactor: solver/forward.py (cognitive complexity 52-><12)"
```

## Component Format Details

The **components** section provides per-file analysis:

| Field | Description |
|-------|-------------|
| `imports.external` | Third-party packages (numpy, scipy, etc.) |
| `imports.stdlib` | Python standard library (pathlib, dataclasses, etc.) |
| `imports.internal` | Local module imports |
| `complexity.max` | Highest cognitive complexity in any function |
| `complexity.avg` | Average complexity across all functions |
| `complexity.hotspots` | Number of functions with complexity > 15 |
| `depends_on` | Local modules this file imports |
| `exports` | Classes and functions defined in the file |

## Quiet Mode

**By default**, cdreview runs in **quiet mode**:
- No INFO/DEBUG messages
- Only ERROR messages are displayed
- Brief summary shown only if:
  - Quality score < 50
  - Total issues > 0

**Output:**
```
# Normal completion (no issues):
Review saved to: /path/to/review.toon

# With issues:
Review saved to: /path/to/review.toon
Files: 23, Issues: 37, Score: 20/100
```

## When to Use This Skill

Use when you need to:

✅ **Comprehensive review** - Full assessment of codebase structure and quality
✅ **Onboarding new project** - Understand architecture, patterns, and issues
✅ **Pre-merge review** - Validate code quality before merging PRs
✅ **Technical debt assessment** - Identify and prioritize technical debt
✅ **Security audit** - Find vulnerabilities and anti-patterns
✅ **Refactoring planning** - Identify hotspots and improvement opportunities
✅ **Quality gates** - Enforce quality standards in CI/CD

**Don't use for:**
❌ Single file analysis (use cdscan or cdqa separately)
❌ Real-time linting (use ruff, eslint directly)
❌ Greenfield projects (no existing code to review)
❌ Performance profiling (use dedicated profiling tools)

## Comparison: cdreview vs cdscan vs cdqa

| Aspect | cdreview | cdscan | cdqa |
|--------|----------|--------|------|
| **Scope** | Structure + Quality + Semantic | Structure only | Quality only |
| **Purpose** | Comprehensive review | Understand architecture | Check code quality |
| **Tools** | cdscan + cdqa + semantic | tree-sitter, ctags, ripgrep | ruff, ty, semgrep, complexipy |
| **Output** | heuristic_review.toon | Codebase map | Issue report |
| **Time** | Longer (3 phases) | Medium | Fast |
| **Use Case** | Full assessment, onboarding | Architecture review | Pre-commit, bug hunting |

## Integration Examples

### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: comprehensive-review
        name: Comprehensive Code Review
        entry: cd /home/vscode/.claude/skills/cdreview && python run_cdreview.py --workspace .
        language: system
        pass_filenames: false
        stages: [commit]
        files: '\.py$'
```

### CI/CD Pipeline

```yaml
# .github/workflows/comprehensive-review.yml
name: Comprehensive Code Review

on: [push, pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Install dependencies
        run: |
          pip install ruff ty semgrep complexipy
          pip install tree-sitter tree-sitter-python

      - name: Run comprehensive review
        run: |
          cd /home/vscode/.claude/skills/cdreview
          python run_cdreview.py --workspace $GITHUB_WORKSPACE --format heuristic

      - name: Check quality score
        run: |
          SCORE=$(grep "Score:" heuristic_review.toon | awk '{print $NF}' | tr -d '/100')
          if [ "$SCORE" -lt 70 ]; then
            echo "Quality score too low: $SCORE/100"
            exit 1
          fi
```

## Implementation Files

```
cdreview/
├── SKILL.md                          # This file
├── README.md                         # Quick start guide
├── run_cdreview.py                   # Main orchestrator
├── config_loader.py                  # YAML configuration loader
├── cdreview.yaml                     # Default configuration
└── tools/                            # Shared tools
    ├── cdscan/tools/                 # Structure analysis
    │   ├── treesitter_analyzer.py
    │   ├── ctags_indexer.py
    │   ├── ripgrep_searcher.py
    │   └── semantic_analyzer.py      # Semantic analysis
    └── cdqa/tools/                   # Quality analysis
        ├── ruff_analyzer.py
        ├── ty_analyzer.py
        ├── semgrep_analyzer.py
        ├── complexipy_analyzer.py
        └── heuristic_formatter.py    # Heuristic output formatter
```

## Best Practices

### Performance Optimization

**Use specific patterns:**
```bash
python run_cdreview.py --workspace . --pattern "src/**/*.py"
```

**Adjust limits for large codebases:**
```bash
python run_cdreview.py \
  --workspace . \
  --max-files 10 \
  --max-hotspots 5 \
  --max-issues 30 \
  --filtered
```

### Focused Reviews

**Architecture review only:**
```bash
# Use cdscan directly
cd /home/vscode/.claude/skills/cdscan
python run_code_review.py --workspace .
```

**Quality check only:**
```bash
# Use cdqa directly
cd /home/vscode/.claude/skills/cdqa
python run_QA.py --workspace .
```

### CI/CD Integration

**Fast pre-commit check:**
```bash
python run_cdreview.py --workspace . --filtered --max-issues 20
```

**Full CI/CD review:**
```bash
python run_cdreview.py --workspace . --max-files 50 --max-issues 100
```

## Troubleshooting

### Import errors

```bash
# Error: "ImportError: No module named 'tree_sitter'"
pip install tree-sitter tree-sitter-python

# Error: "ImportError: No module named 'ruff'"
pip install ruff ty semgrep complexipy
```

### Missing tools

```bash
# Error: "ctags not available"
# Install Universal Ctags
brew install universal-ctags  # macOS
sudo apt-get install universal-ctags  # Ubuntu/Debian

# Error: "ripgrep not available"
brew install ripgrep  # macOS
apt-get install ripgrep  # Ubuntu/Debian
```

### Performance issues

```bash
# Analysis too slow on large codebase
# Use limits and filtered mode
python run_cdreview.py \
  --workspace . \
  --max-files 10 \
  --max-issues 30 \
  --filtered
```

## Configuration

You can customize behavior via `cdreview.yaml`:

```yaml
# Output settings
output:
  format: "heuristic"  # heuristic, toon, compact
  path: "heuristic_review.toon"

# Analysis limits
limits:
  max_files: 20
  max_issues: 50

# Quality gates
quality_gates:
  linting_errors:
    threshold: 50
    operator: "less_than"
    severity: "error"
```

## See Also

- **cdscan/SKILL.md** - Codebase structure analysis documentation
- **cdqa/SKILL.md** - Code quality analysis documentation
- **TOON Format** - Token-Oriented Object Notation specification
