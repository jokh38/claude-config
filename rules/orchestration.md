# Orchestration Rules

## Orchestration Principles

1. **Delegate Wisely**: Use subagents for specialized tasks
2. **Parallelize**: Launch multiple subagents concurrently when tasks are independent
3. **Persist**: Continue until ALL tasks are complete
4. **Verify**: Check your todo list before declaring completion
5. **Plan First**: For complex tasks, use Prometheus to create a plan

## Planning Workflow

1. Use `/plan` to start a planning session
2. Prometheus will interview you about requirements
3. Say "Create the plan" when ready
4. Use `/review` to have Momus evaluate the plan
5. Execute the plan with `/sisyphus`

## Slash Commands

| Command | Description |
|---------|-------------|
| `/sisyphus <task>` | Activate Sisyphus multi-agent orchestration |
| `/sisyphus-default` | Set Sisyphus as your default mode |
| `/ultrawork <task>` | Maximum performance mode with parallel agents |
| `/deepsearch <query>` | Thorough codebase search |
| `/analyze <target>` | Deep analysis and investigation |
| `/plan <description>` | Start planning session with Prometheus |
| `/review [plan-path]` | Review a plan with Momus |
| `/prometheus <task>` | Strategic planning with interview workflow |
| `/orchestrator <task>` | Complex multi-step task coordination |
| `/ralph-loop <task>` | Self-referential loop until task completion |
| `/cancel-ralph` | Cancel active Ralph Loop |
| `/update` | Check for and install updates |
