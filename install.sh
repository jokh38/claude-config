#!/bin/bash
# Claude Code Configuration Installer
# 사용법: ./install.sh

set -e

CONFIG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="$HOME/.claude"
BACKUP_DIR="$CLAUDE.backup.$(date +%Y%m%d_%H%M%S)"

echo "=== Claude Code Configuration Installer ==="
echo

# 백업 생성
if [ -d "$CLAUDE_DIR" ]; then
    echo "기존 설정 백업 중: $BACKUP_DIR"
    cp -r "$CLAUDE_DIR" "$BACKUP_DIR"
fi

# 디렉토리가 없으면 생성
mkdir -p "$CLAUDE_DIR"

# 파일 복사
echo "설정 파일 복사 중..."
cp -r "$CONFIG_DIR/rules" "$CLAUDE_DIR/"
cp -r "$CONFIG_DIR/commands" "$CLAUDE_DIR/"
cp -r "$CONFIG_DIR/skills" "$CLAUDE_DIR/"
cp "$CONFIG_DIR/CLAUDE.md" "$CLAUDE_DIR/"

# settings는 선택사항 (기존 설정이 있으면 건너뜀)
if [ -f "$CONFIG_DIR/settings.json" ] && [ ! -f "$CLAUDE_DIR/settings.json" ]; then
    cp "$CONFIG_DIR/settings.json" "$CLAUDE_DIR/"
    echo "settings.json 복사 완료"
fi

echo
echo "=== ⚠️ 설치 완료 ==="
echo
echo "🔴 플러그인은 반드시 수동으로 설치해야 합니다!"
echo
echo "다음 명령어를 실행하세요:"
echo "  claude plugin install claude-hud@claude-hud"
echo "  claude plugin install claude-mem@thedotmack"
echo "  claude plugin install prothesis@epistemic-protocols"
echo "  claude plugin install syneidesis@epistemic-protocols"
echo "  claude plugin install hermeneia@epistemic-protocols"
echo
echo "백업 위치: $BACKUP_DIR"
