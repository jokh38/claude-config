# Background Task Execution Rules

For long-running operations, use `run_in_background: true` to avoid blocking.

## Run in Background (set `run_in_background: true`)

- Package installation: npm install, pip install, cargo build
- Build processes: npm run build, make, tsc
- Test suites: npm test, pytest, cargo test
- Docker operations: docker build, docker pull
- Git operations: git clone, git fetch

## Run Blocking (foreground)

- Quick status checks: git status, ls, pwd
- File reads: cat, head, tail
- Simple commands: echo, which, env

## How to Use

1. Bash: Set `run_in_background: true` parameter
2. Task: Set `run_in_background: true` parameter
3. Check results: Use `TaskOutput(task_id: "...")` with `block=false`

## Limits

Maximum 5 concurrent background tasks.
