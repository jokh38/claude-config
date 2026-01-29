---
name: zeroshot
description: Autonomous multi-agent engineering using zeroshot - launches tasks in daemon mode with real-time progress monitoring. Use for well-defined tasks like "create a webpage", "implement feature X", "fix bug Y".
interactive: true
stream-output: true
allowed-tools: Bash(zeroshot:*), Read, Write
---

# Zeroshot Autonomous Engineering Skill

Autonomous multi-agent orchestration using zeroshot with real-time progress monitoring. This skill launches well-defined tasks in daemon mode and monitors execution progress.

## How to Invoke This Skill

When the user requests autonomous engineering (e.g., "create a webpage", "implement feature with zeroshot"), follow these steps:

### 1. Validate the Task

Zeroshot requires **well-defined tasks** with clear acceptance criteria.

**Good candidates:**
- "Create a responsive landing page with contact form"
- "Add JWT authentication to the API"
- "Fix the login bug on mobile devices"
- "Implement rate limiting with Redis"

**Poor candidates:**
- "Make the app faster" (needs exploration first)
- "Improve the codebase" (no clear acceptance criteria)

If the task is vague, ask the user to clarify requirements first.

### 2. Expand Task Description (if needed)

If the user provides a brief description, expand it into a detailed task specification:

```bash
# Create a task description
cat > /tmp/zeroshot-task.txt << 'EOF'
Create a responsive landing page with:
- Hero section with gradient background and CTA button
- Features section (3 cards with icons)
- Contact form with validation (email, name, message)
- Mobile-responsive using CSS Grid/Flexbox
- Deploy to GitHub Pages
EOF
```

### 3. Launch Zeroshot with Monitoring

Execute the zeroshot monitoring script which handles:
- Starting zeroshot in daemon mode (-d)
- Real-time log monitoring with progress updates
- Status checking at regular intervals
- Final result reporting

```bash
# Run the monitoring script with the task
~/.claude/skills/zeroshot/zeroshot-monitor.sh "Create a responsive landing page with hero section, features, and contact form"
```

**The script will:**
1. Start zeroshot in background daemon mode with **verbose logging**
2. Monitor logs and status in real-time
3. Report key events to the user
4. Provide cluster ID for manual checking if needed
5. Display final results when complete
6. **Automatically terminate when zeroshot completes** (success or failure)

**Log Levels:**
- `verbose` - Detailed agent communication (used by monitor script)
- `normal` - Default output level
- `quiet` - Minimal output

To change log level manually:
```bash
zeroshot settings set logLevel verbose
zeroshot settings get logLevel
```

### 4. Monitor Progress

While zeroshot runs, the script will show:
- Agent creation and initialization
- Task assignments and completions
- Token usage updates
- Validation results
- Final completion status

**Note:** The monitoring process automatically terminates when zeroshot completes (on success or failure). You don't need to manually stop it.

You can also manually check:

```bash
# Check cluster status
zeroshot status <cluster-id>

# Follow logs in real-time
zeroshot logs <cluster-id> -f

# List all running clusters
zeroshot list
```

### 5. Report Results to User

When zeroshot completes:

1. **Check the exit status** - Did validators approve?
2. **Review the changes** - What files were modified/created?
3. **Show the summary** - Present key results to the user
4. **Locate outputs** - Files are in `/tmp/zeroshot-worktrees/<cluster-id>/`

```bash
# Get final status
zeroshot status <cluster-id> --json

# Export detailed report
zeroshot export <cluster-id> --format markdown > /tmp/zeroshot-report.md
cat /tmp/zeroshot-report.md

# List created files
find /tmp/zeroshot-worktrees/<cluster-id>/ -type f -name "*.py" -o -name "*.md" etc.
```

## Quick Examples

### Example 1: Create a Webpage
```bash
# User: "Create a sample webpage"
# Claude should:

~/.claude/skills/zeroshot/zeroshot-monitor.sh "Create a responsive webpage with hero section, about section, and contact form using HTML/CSS/JavaScript"
```

### Example 2: Fix a Bug
```bash
# User: "Use zeroshot to fix the login bug"
# Claude should:

~/.claude/skills/zeroshot/zeroshot-monitor.sh "Fix the login bug where authentication fails on mobile devices - investigate auth flow, identify issue, implement fix, add tests"
```

### Example 3: Implement a Feature
```bash
# User: "Add rate limiting with zeroshot"
# Claude should:

~/.claude/skills/zeroshot/zeroshot-monitor.sh "Add rate limiting to API endpoints using Redis with sliding window algorithm, return 429 status when limit exceeded, document implementation"
```

### Example 4: Create Simple Script
```bash
# User: "Create a Python calculator with zeroshot"
# Claude should:

~/.claude/skills/zeroshot/zeroshot-monitor.sh "Create a Python CLI calculator that supports add, subtract, multiply, divide operations with proper error handling"
```

## Understanding Zeroshot's Multi-Agent Process

Zeroshot uses **isolated agents that check each other's work**:

- **Planner**: Breaks down task into steps
- **Worker**: Implements the solution
- **Validators** (multiple):
  - Requirements validator
  - Code quality validator
  - Security validator (for critical tasks)
  - Tester validator (actually runs tests!)
  - Adversarial validator (tries to break it)

**Key benefit**: Validators can't lie about tests passing because they didn't write the code!

## Task Complexity Levels

Zeroshot classifies tasks and assigns appropriate resources:

| Complexity | Description | Example | Agents |
|------------|-------------|---------|--------|
| **TRIVIAL** | Single file, mechanical operation | Create hi.py | 1 haiku, no validators |
| **SIMPLE** | Straightforward feature | Add dark mode | 1 worker + 1 validator |
| **STANDARD** | Multi-file implementation | Refactor auth | planner + worker + 2 validators |
| **CRITICAL** | Security/payment systems | Payment flow | planner + worker + 5 validators |

## Automation Levels

The runner script uses `--ship` mode by default (full automation):
- `--ship`: Git worktree + PR + auto-merge (fully autonomous)

For less automation, modify the script to use:
- `--worktree`: Git worktree isolation only
- `--docker`: Full container isolation
- No flags: Local execution (default)

## Task Completion Criteria

Zeroshot completes when:
1. All validators approve the work
2. Tests pass (actually run by tester validator)
3. Code quality checks pass
4. For `--ship` mode: PR is created and merged

## Output Locations

**Important**: Zeroshot creates files in isolated worktrees:

```
/tmp/zeroshot-worktrees/<cluster-id>/
  ├── created_file.py
  ├── modified_file.py
  └── ...
```

To copy files to your workspace:
```bash
# Copy specific file
cp /tmp/zeroshot-worktrees/<cluster-id>/file.py .

# Copy all Python files
cp /tmp/zeroshot-worktrees/<cluster-id>/*.py .

# Copy entire directory
cp -r /tmp/zeroshot-worktrees/<cluster-id>/* .
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Task not starting | Check `zeroshot list` and `zeroshot logs <id>` |
| zeroshot not found | `npm install -g @covibes/zeroshot` |
| Cluster stuck | `zeroshot resume <id>` to continue |
| Need to stop task | `zeroshot kill <cluster-id>` |
| Can't find output | Check `/tmp/zeroshot-worktrees/<cluster-id>/` |

## When NOT to Use Zeroshot

- Exploratory tasks ("figure out why this is slow")
- Vague requirements ("make it better")
- Tasks requiring human judgment ("design the UI")
- Quick one-line fixes (use Claude directly)

**Rule of thumb**: If you can't describe what "done" looks like, zeroshot's validators can't verify it.

## Real-Time Monitoring Events

While zeroshot runs, you'll see events like:

```
[START] Cluster copper-pulsar-19 started
[AGENT] junior-conductor spawned (haiku)
[TASK] Task assigned to junior-conductor
[VALIDATE] Checking cluster configuration...
[COMPLETE] Task #1 completed
[TOKENS] Used 28,324 input + 247 output tokens
[AGENT] senior-conductor spawned (sonnet)
[STATUS] Task: Create simple Python script. File already exists.
[COMPLETE] All tasks completed
[DONE] Cluster finished in 34 seconds
[RESULT] Cost: $0.089 | Files: 1 | Worktree: /tmp/zeroshot-worktrees/copper-pulsar-19/
```

## Integration with Claude Code

This skill bridges Claude Code's conversational AI with zeroshot's autonomous multi-agent system:

1. **Claude Code** handles:
   - Understanding user intent
   - Clarifying requirements
   - Presenting results

2. **Zeroshot** handles:
   - Task planning and breakdown
   - Implementation with validation
   - Quality enforcement

3. **Monitoring script** provides:
   - Real-time progress updates
   - Key event reporting
   - Status summaries

This combination gives you the best of both worlds: Claude's reasoning + zeroshot's persistent validation.
