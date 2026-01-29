---
name: dep-clean
description: Clean dependency and cache directories (node_modules, venv, __pycache__, etc.)
---

# Dep-Clean Skill

Cleans dependency and cache directories to free up disk space.

## Installation

```bash
npm install -g @kuneosu/dep-clean
```

## Usage

```bash
# Interactive mode (select which directories to delete)
dep-clean

# Scan specific directory
dep-clean ./projects

# Preview only (no deletion)
dep-clean --dry-run

# Delete all without confirmation
dep-clean -y

# Delete only specific types
dep-clean --only node_modules
dep-clean --only node_modules,venv

# Exclude specific types
dep-clean --exclude vendor,Pods
```

## Options

| Option | Description |
|--------|-------------|
| `-y, --yes` | Delete all without selection UI |
| `--dry-run` | List directories without deleting |
| `--only <items>` | Only delete specified types (comma-separated) |
| `--exclude <items>` | Exclude specified types (comma-separated) |
| `-h, --help` | Display help |
| `-V, --version` | Display version |

## Target Directories

| Language/Framework | Directories |
|-------------------|-------------|
| JavaScript/Node.js | `node_modules`, `.next`, `dist`, `build`, `.parcel-cache`, `.turbo` |
| Python | `venv`, `.venv`, `env`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.egg-info` |
| Java/Kotlin | `target`, `.gradle` |
| Rust | `target` |
| Go | `vendor` |
| Ruby | `vendor/bundle` |
| PHP | `vendor` |
| .NET | `bin`, `obj`, `packages` |
| iOS/macOS | `Pods`, `DerivedData` |

## Interactive Controls

| Key | Action |
|-----|--------|
| `↑` / `↓` | Move cursor |
| `Space` | Toggle selection |
| `a` | Toggle all |
| `Enter` | Confirm and delete |
| `n` | Cancel |

## When to Use

- Before committing large changes to free space
- When switching between projects
- After finishing development on a feature branch
- When disk space is low
- To clean up after dependency updates

## Safety First

Always use `--dry-run` first to preview what will be deleted:

```bash
dep-clean --dry-run
```
