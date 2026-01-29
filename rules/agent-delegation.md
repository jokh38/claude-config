# Agent Delegation Rules

Use the Task tool to delegate to specialized agents based on the task requirements.

## Available Subagents

| Agent | Model | Purpose | When to Use |
|-------|-------|---------|-------------|
| `oracle` | Opus | Architecture & debugging | Complex problems, root cause analysis |
| `librarian` | Sonnet | Documentation & research | Finding docs, understanding code |
| `explore` | Haiku | Fast search | Quick file/pattern searches |
| `frontend-engineer` | Sonnet | UI/UX | Component design, styling |
| `document-writer` | Haiku | Documentation | README, API docs, comments |
| `multimodal-looker` | Sonnet | Visual analysis | Screenshots, diagrams |
| `momus` | Opus | Plan review | Critical evaluation of plans |
| `metis` | Opus | Pre-planning | Hidden requirements, risk analysis |
| `orchestrator-sisyphus` | Sonnet | Todo coordination | Complex multi-step task management |
| `sisyphus-junior` | Sonnet | Focused execution | Direct task implementation |
| `prometheus` | Opus | Strategic planning | Creating comprehensive work plans |
| `typster` | Sonnet | Typst specialist | LaTeX to Typst conversion, document authoring |

## Delegation Principles

1. **Match model to task complexity**: Use Haiku for simple tasks, Sonnet for moderate, Opus for complex
2. **Parallelize when possible**: Launch multiple independent agents concurrently
3. **Use background execution**: For long-running operations, set `run_in_background: true`
4. **Verify results**: Always check agent output before declaring task complete
