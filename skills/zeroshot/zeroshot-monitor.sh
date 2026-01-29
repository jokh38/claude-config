#!/bin/bash
################################################################################
# zeroshot-monitor.sh - Real-time monitoring with verbose status
#
# This script:
# 1. Starts zeroshot in daemon mode with verbose logging
# 2. Streams real-time logs to show agent activity
# 3. Provides periodic status updates
# 4. Displays final results
################################################################################

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

LOG_FILE="/tmp/zeroshot-monitor.log"
CLUSTER_ID_FILE="/tmp/zeroshot-last-cluster.txt"

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_event() {
    echo -e "${CYAN}[>]${NC} $1"
}

print_agent() {
    echo -e "${MAGENTA}[AGENT]${NC} $1"
}

# Cleanup function - clean up all temporary files
cleanup() {
    # Clean monitor log
    if [ -f "$LOG_FILE" ]; then
        rm -f "$LOG_FILE"
    fi

    # Clean cluster ID file
    if [ -f "$CLUSTER_ID_FILE" ]; then
        rm -f "$CLUSTER_ID_FILE"
    fi

    # Clean phase task files (zeroshot creates these)
    rm -f /tmp/zeroshot-phase*-task.txt 2>/dev/null

    # Clean launch log
    rm -f /tmp/zeroshot-launch.log 2>/dev/null

    # Clean pending task file
    rm -f /tmp/zeroshot-pending-task.txt 2>/dev/null

    # Clean working dir file
    rm -f /tmp/zeroshot-working-dir.txt 2>/dev/null

    # Optional: Clean old worktrees (older than 7 days)
    if [ -d "/tmp/zeroshot-worktrees" ]; then
        find /tmp/zeroshot-worktrees -maxdepth 1 -type d -mtime +7 -exec rm -rf {} + 2>/dev/null || true
    fi
}

trap cleanup EXIT

# Check if task provided
if [ -z "$1" ]; then
    print_error "No task description provided"
    echo ""
    echo "Usage: $0 <task-description>"
    echo ""
    echo "Example:"
    echo "  $0 \"Create a responsive landing page with contact form\""
    exit 1
fi

TASK="$*"

print_info "=== ZEROSHOT REAL-TIME MONITOR ==="
echo ""
print_info "Task: $TASK"
echo ""

# Ensure verbose mode is enabled
print_info "Enabling verbose logging..."
zeroshot settings set logLevel verbose >/dev/null 2>&1

# Start zeroshot in daemon mode
print_info "Starting zeroshot cluster..."
output=$(zeroshot run "$TASK" --ship -d 2>&1 | tee "$LOG_FILE")

# Extract cluster ID - try multiple patterns
CLUSTER_ID=""

# Pattern 1: "Started <name>"
CLUSTER_ID=$(echo "$output" | grep -oE 'Started [a-z0-9-]+' | sed 's/Started //' | head -1)

# Pattern 2: "Monitor: zeroshot logs <name>"
if [ -z "$CLUSTER_ID" ]; then
    CLUSTER_ID=$(echo "$output" | grep -oE 'Monitor: zeroshot logs [a-z0-9-]+' | sed 's/Monitor: zeroshot logs //' | head -1)
fi

# Pattern 3: Extract from output directly
if [ -z "$CLUSTER_ID" ]; then
    CLUSTER_ID=$(echo "$output" | grep -oE '[a-z]+-[a-z]+-[0-9]+' | head -1)
fi

# Pattern 4: Get most recent cluster
if [ -z "$CLUSTER_ID" ]; then
    sleep 2
    CLUSTER_ID=$(zeroshot list --json 2>/dev/null | jq -r '.[0].id' 2>/dev/null | head -1)
fi

if [ -z "$CLUSTER_ID" ] || [ "$CLUSTER_ID" = "null" ]; then
    print_error "Failed to get cluster ID"
    echo ""
    echo "Output from zeroshot:"
    cat "$LOG_FILE"
    exit 1
fi

print_success "Cluster started: $CLUSTER_ID"
echo "$CLUSTER_ID" > "$CLUSTER_ID_FILE"
echo ""

# Monitor the cluster with verbose output
print_info "=== REAL-TIME MONITORING ==="
print_info "Press Ctrl+C to stop monitoring (cluster continues running)"
echo ""

# Wait a bit for cluster to initialize
sleep 2

MONITOR_INTERVAL=2
START_TIME=$(date +%s)
LAST_LINES_COUNT=0
LOG_BUFFER=""

while true; do
    # Get current status
    STATUS_OUTPUT=$(zeroshot status "$CLUSTER_ID" 2>/dev/null || echo "")

    # If status is empty, cluster might still be initializing - don't fail immediately
    if [ -z "$STATUS_OUTPUT" ]; then
        # Only break if we've been running for more than 10 seconds
        CURRENT_TIME=$(date +%s)
        ELAPSED=$((CURRENT_TIME - START_TIME))
        if [ "$ELAPSED" -gt 10 ]; then
            print_warning "Lost connection to cluster after ${ELAPSED}s"
            break
        fi
        # Otherwise try again
        sleep "$MONITOR_INTERVAL"
        continue
    fi

    # Parse status
    STATE=$(echo "$STATUS_OUTPUT" | grep "State:" | awk '{print $2}')
    TOKENS=$(echo "$STATUS_OUTPUT" | grep "Tokens:" | awk '{print $2}' | tr -d ',')
    COST=$(echo "$STATUS_OUTPUT" | grep "Cost:" | awk '{print $2}')
    MESSAGES=$(echo "$STATUS_OUTPUT" | grep "Messages:" | awk '{print $2}')

    # Get agent count
    AGENT_COUNT=$(echo "$STATUS_OUTPUT" | grep -c "  - " || echo "0")

    # Get recent logs with verbose output
    LOG_OUTPUT=$(zeroshot logs "$CLUSTER_ID" 2>/dev/null)

    if [ -z "$LOG_OUTPUT" ]; then
        sleep "$MONITOR_INTERVAL"
        continue
    fi

    # Count lines in log
    CURRENT_LINES_COUNT=$(echo "$LOG_OUTPUT" | wc -l)

    # If we have new lines, show them
    if [ "$CURRENT_LINES_COUNT" -gt "$LAST_LINES_COUNT" ]; then
        # Get new lines only
        NEW_LINES=$(echo "$LOG_OUTPUT" | tail -n $((CURRENT_LINES_COUNT - LAST_LINES_COUNT)))

        # Process and display new log lines
        echo "$NEW_LINES" | while IFS= read -r line; do
            # Skip empty lines
            [ -z "$line" ] && continue

            # Highlight key events
            if echo "$line" | grep -q "▶ started"; then
                AGENT_NAME=$(echo "$line" | sed 's/|.*//')
                print_agent "$line"
            elif echo "$line" | grep -q "⚡"; then
                print_event "$line"
            elif echo "$line" | grep -q "✓ task"; then
                print_success "$line"
            elif echo "$line" | grep -q "TOKEN_USAGE"; then
                print_info "$line"
            elif echo "$line" | grep -q "CLUSTER_OPERATIONS"; then
                print_info "$line"
            elif echo "$line" | grep -q "PROCESS_SPAWNED\|TASK_ID_ASSIGNED"; then
                echo "  $line"
            elif echo "$line" | grep -q "NEW TASK"; then
                echo ""
                print_event "$line"
                echo ""
            elif echo "$line" | grep -q "^────"; then
                echo "$line"
            else
                echo "$line"
            fi
        done

        LAST_LINES_COUNT=$CURRENT_LINES_COUNT
    fi

    # Display progress bar
    CURRENT_TIME=$(date +%s)
    ELAPSED=$((CURRENT_TIME - START_TIME))

    if [ "$STATE" = "running" ]; then
        echo -ne "\r${BLUE}[RUNNING]${NC} ${ELAPSED}s | Agents: ${AGENT_COUNT} | Msgs: ${MESSAGES:-0} | Tokens: ${TOKENS:-0} | Cost: \$${COST:-0.00}        "
    fi

    # Check if stopped
    if [ "$STATE" = "stopped" ] || [ "$STATE" = "completed" ]; then
        echo ""
        echo ""
        print_success "=== CLUSTER COMPLETED ==="
        break
    fi

    # Check if failed
    if [ "$STATE" = "failed" ]; then
        echo ""
        echo ""
        print_error "=== CLUSTER FAILED ==="
        break
    fi

    sleep "$MONITOR_INTERVAL"
done

echo ""

# Show final status
print_info "Final Status:"
zeroshot status "$CLUSTER_ID" 2>&1 | grep -E "State:|Tokens:|Cost:|Messages:" | sed 's/^/  /'

echo ""

# Get worktree location
WORKTREE="/tmp/zeroshot-worktrees/$CLUSTER_ID"
if [ -d "$WORKTREE" ]; then
    print_info "Worktree: $WORKTREE"

    # Count created/modified files
    FILE_COUNT=$(find "$WORKTREE" -type f 2>/dev/null | wc -l)
    print_info "Files in worktree: $FILE_COUNT"

    # List created/modified files (exclude hidden dirs)
    echo ""
    print_info "Created/Modified files:"
    find "$WORKTREE" -type f \
        \( -name "*.py" -o -name "*.js" -o -name "*.ts" \
        -o -name "*.jsx" -o -name "*.tsx" -o -name "*.md" \
        -o -name "*.txt" -o -name "*.html" -o -name "*.css" \
        -o -name "*.json" \) \
        ! -path "*/.*" 2>/dev/null | head -20 | sed 's|'"$WORKTREE"'|  |'

    echo ""
    print_info "To copy files to current directory:"
    echo "  cp -r $WORKTREE/* ."
fi

echo ""
print_success "=== MONITORING COMPLETE ==="
echo ""
echo -e "${YELLOW}Commands:${NC}"
echo "  View logs: ${GREEN}zeroshot logs $CLUSTER_ID${NC}"
echo "  Follow logs: ${GREEN}zeroshot logs $CLUSTER_ID -f${NC}"
echo "  Export: ${GREEN}zeroshot export $CLUSTER_ID --format markdown > report.md${NC}"
echo ""
