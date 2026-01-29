#!/bin/bash
################################################################################
# zeroshot-smart-runner.sh - Auto-migrate to tmux when invoking zeroshot
#
# This script:
# 1. Checks if already in tmux session named "claude-zeroshot"
# 2. If not, creates the tmux session and saves the task
# 3. If yes, launches zeroshot with monitoring
################################################################################

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

SESSION_NAME="claude-zeroshot"
TASK_FILE="/tmp/zeroshot-pending-task.txt"
CURRENT_DIR="$(pwd)"

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if we're in the correct tmux session
is_in_tmux_session() {
    if [ -n "$TMUX" ]; then
        local current_session=$(tmux display-message -p '#S' 2>/dev/null)
        if [ "$current_session" = "$SESSION_NAME" ]; then
            return 0  # Yes, we're in the right session
        fi
    fi
    return 1  # No, we're not
}

# Function to create tmux session
create_tmux_session() {
    print_info "Creating tmux session: $SESSION_NAME"

    # Kill existing session if present
    if tmux has-session -t "$SESSION_NAME" 2>/dev/null; then
        print_warning "Killing existing tmux session: $SESSION_NAME"
        tmux kill-session -t "$SESSION_NAME" 2>/dev/null || true
        sleep 1
    fi

    # Create new session
    tmux new-session -d -s "$SESSION_NAME" -n "workspace"

    # Left pane: Claude Code with instructions
    tmux send-keys -t "$SESSION_NAME:0" "clear" C-m
    tmux send-keys -t "$SESSION_NAME:0" "echo '=== CLAUDE CODE PANE (LEFT) ==='" C-m
    tmux send-keys -t "$SESSION_NAME:0" "echo 'Your Claude Code session goes here.'" C-m
    tmux send-keys -t "$SESSION_NAME:0" "echo 'Run: claude'" C-m
    tmux send-keys -t "$SESSION_NAME:0" "echo ''" C-m

    # Split vertically for right pane
    tmux split-window -h -t "$SESSION_NAME:0"

    # Split right pane horizontally (top: status, bottom: logs)
    tmux split-window -v -t "$SESSION_NAME:0.1"

    # Right top: Status monitoring
    tmux send-keys -t "$SESSION_NAME:0.1" "clear" C-m
    tmux send-keys -t "$SESSION_NAME:0.1" "echo '=== ZEROSHOT STATUS (TOP RIGHT) ==='" C-m
    tmux send-keys -t "$SESSION_NAME:0.1" "echo 'Waiting for zeroshot cluster...'" C-m
    tmux send-keys -t "$SESSION_NAME:0.1" "echo ''" C-m
    tmux send-keys -t "$SESSION_NAME:0.1" "watch -n 3 'zeroshot status \$(cat /tmp/zeroshot-last-cluster.txt 2>/dev/null || echo \"waiting...\") 2>/dev/null || zeroshot list'" C-m

    # Right bottom: Logs
    tmux send-keys -t "$SESSION_NAME:0.2" "clear" C-m
    tmux send-keys -t "$SESSION_NAME:0.2" "echo '=== ZEROSHOT LOGS (BOTTOM RIGHT) ==='" C-m
    tmux send-keys -t "$SESSION_NAME:0.2" "echo 'Waiting for zeroshot cluster...'" C-m
    tmux send-keys -t "$SESSION_NAME:0.2" "echo ''" C-m
    tmux send-keys -t "$SESSION_NAME:0.2" "sleep 2; zeroshot logs \$(cat /tmp/zeroshot-last-cluster.txt 2>/dev/null || echo \"\") -f 2>/dev/null" C-m

    # Set pane titles and select left pane
    tmux select-pane -t "$SESSION_NAME:0.0" -T "Claude Code"
    tmux select-pane -t "$SESSION_NAME:0.1" -T "Status"
    tmux select-pane -t "$SESSION_NAME:0.2" -T "Logs"
    tmux select-pane -t "$SESSION_NAME:0.0"

    # Save working directory
    echo "$CURRENT_DIR" > /tmp/zeroshot-working-dir.txt

    print_success "Tmux session created"
}

# Function to launch zeroshot
launch_zeroshot() {
    local task="$1"

    print_info "Launching zeroshot with task: $task"

    # Start zeroshot in daemon mode
    local output
    output=$(zeroshot run "$task" --ship -d 2>&1 | tee /tmp/zeroshot-launch.log)

    # Extract cluster ID
    local cluster_id
    cluster_id=$(echo "$output" | grep -oE 'cluster-[a-z-]+' | head -1)

    if [ -z "$cluster_id" ]; then
        cluster_id=$(zeroshot list --json 2>/dev/null | jq -r '.[0].id' 2>/dev/null || echo "")
    fi

    if [ -z "$cluster_id" ]; then
        print_error "Failed to get cluster ID"
        return 1
    fi

    print_success "Zeroshot cluster started: $cluster_id"
    echo "$cluster_id" > /tmp/zeroshot-last-cluster.txt

    # Update the monitoring panes
    if [ -n "$TMUX" ]; then
        # Refresh the status and log panes
        tmux send-keys -t "$SESSION_NAME:0.1" C-c
        tmux send-keys -t "$SESSION_NAME:0.1" "watch -n 3 'zeroshot status $cluster_id 2>/dev/null || zeroshot list'" C-m

        tmux send-keys -t "$SESSION_NAME:0.2" C-c
        tmux send-keys -t "$SESSION_NAME:0.2" "zeroshot logs $cluster_id -f" C-m
    fi

    return 0
}

# Main execution
main() {
    if [ -z "$1" ]; then
        print_error "No task description provided"
        echo ""
        echo "Usage: $0 <task-description>"
        echo ""
        echo "Example:"
        echo "  $0 \"Create a responsive landing page with contact form\""
        exit 1
    fi

    local task="$*"

    print_info "=== ZEROSHOT SMART RUNNER ==="
    echo ""

    # Check if we're already in the correct tmux session
    if is_in_tmux_session; then
        # We're in tmux - launch zeroshot directly
        print_success "Detected tmux session: $SESSION_NAME"
        launch_zeroshot "$task"

        echo ""
        print_success "=== ZEROSHOT LAUNCHED ==="
        echo ""
        echo -e "${GREEN}Cluster ID:${NC} $(cat /tmp/zeroshot-last-cluster.txt 2>/dev/null)"
        echo ""
        echo -e "${YELLOW}Monitoring:${NC}"
        echo "  Status: Top right pane (auto-refreshes)"
        echo "  Logs: Bottom right pane (live)"
        echo ""
    else
        # Not in tmux - create session and provide instructions
        print_warning "Not in tmux session: $SESSION_NAME"

        # Save task for later execution
        echo "$task" > "$TASK_FILE"
        print_info "Task saved to: $TASK_FILE"

        # Create tmux session
        create_tmux_session

        echo ""
        echo -e "${YELLOW}═══════════════════════════════════════════════════════${NC}"
        echo -e "${GREEN}🚀 MIGRATE TO TMUX SESSION${NC}"
        echo -e "${YELLOW}═══════════════════════════════════════════════════════${NC}"
        echo ""
        echo -e "Your zeroshot task has been saved. To continue:"
        echo ""
        echo -e "${GREEN}Step 1:${NC} Attach to tmux session:"
        echo -e "  ${YELLOW}tmux attach-session -t $SESSION_NAME${NC}"
        echo ""
        echo -e "${GREEN}Step 2:${NC} In the LEFT pane, restart Claude Code:"
        echo -e "  ${YELLOW}cd $CURRENT_DIR${NC}"
        echo -e "  ${YELLOW}claude${NC}"
        echo ""
        echo -e "${GREEN}Step 3:${NC} In Claude, run:"
        echo -e "  ${YELLOW}~/.claude/skills/zeroshot/zeroshot-smart-runner.sh \"$(cat $TASK_FILE)\"${NC}"
        echo ""
        echo -e "${GREEN}Or execute directly:${NC}"
        echo -e "  ${YELLOW}~/.claude/skills/zeroshot/zeroshot-smart-runner.sh --resume${NC}"
        echo ""
        echo -e "${BLUE}📺 Session Layout:${NC}"
        echo "  ┌────────────────────┬────────────────────┐"
        echo "  │                    │  Status Monitor    │"
        echo "  │   Claude Code       │  (auto-refresh)    │"
        echo "  │   (LEFT)            ├────────────────────┤"
        echo "  │                    │  Log Viewer        │"
        echo "  │                    │  (live logs)       │"
        echo "  └────────────────────┴────────────────────┘"
        echo ""
        echo -e "${BLUE}⌨️  Tmux shortcuts:${NC}"
        echo "  Ctrl+b, then ←/→   - Switch left/right"
        echo "  Ctrl+b, then ↑/↓   - Switch status/logs"
        echo "  Ctrl+b, then z     - Toggle zoom"
        echo "  Ctrl+b, then d     - Detach"
        echo ""
    fi
}

# Special mode: resume pending task
if [ "$1" = "--resume" ]; then
    if [ -f "$TASK_FILE" ]; then
        task=$(cat "$TASK_FILE")
        print_info "Resuming task: $task"
        launch_zeroshot "$task"
        rm "$TASK_FILE"
    else
        print_error "No pending task found"
        exit 1
    fi
else
    main "$@"
fi
