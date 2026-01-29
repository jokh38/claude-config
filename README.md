# Claude Code Configuration

내 Claude Code 설정 (rules, skills, commands, plugins)을 다른 머신에서도 동일하게 사용하기 위한 저장소입니다.

> **⚠️ 중요: 플러그인은 수동으로 설치해야 합니다!**
>
> 이 저장소에는 플러그인 **설치 목록**만 포함되어 있고, 플러그인 **자체는 포함되어 있지 않습니다.**
> 새 머신에서는 아래 **"3. 플러그인 설치"** 단계를 반드시 수행해주세요.
>
> 자동 설치 스크립트(`install.sh`)를 실행하더라도 **플러그인은 수동으로 설치**해야 합니다.

## 구조

```
.
├── CLAUDE.md              # 전역 지시사항
├── rules/                 # 코딩 규칙 및 가이드라인
├── commands/              # 커스텀 슬래시 명령어
├── skills/                # 커스텀 스킬들
├── installed_plugins.json # 설치된 플러그인 목록
└── settings.json          # Claude Code 설정
```

## 새 머신에서 설정 방법

### 1. 저장소 복제

```bash
git clone <your-repo-url> ~/claude-config-temp
```

### 2. 파일 복사

```bash
# 백업 (기존 설정이 있는 경우)
cp -r ~/.claude ~/.claude.backup.$(date +%Y%m%d)

# rules 복사
cp -r ~/claude-config-temp/rules ~/.claude/

# commands 복사
cp -r ~/claude-config-temp/commands ~/.claude/

# skills 복사
cp -r ~/claude-config-temp/skills ~/.claude/

# CLAUDE.md 복사
cp ~/claude-config-temp/CLAUDE.md ~/.claude/

# settings 복사 (선택)
cp ~/claude-config-temp/settings.json ~/.claude/
```

### 3. 플러그인 설치

`installed_plugins.json`을 참고하여 플러그인을 설치합니다:

```bash
# claude-hud
claude plugin install claude-hud@claude-hud

# claude-mem
claude plugin install claude-mem@thedotmack

# prothesis
claude plugin install prothesis@epistemic-protocols

# syneidesis
claude plugin install syneidesis@epistemic-protocols

# hermeneia
claude plugin install hermeneia@epistemic-protocols
```

### 4. 정리

```bash
rm -rf ~/claude-config-temp
```

## 주요 스킬

| 스킬 | 설명 |
|------|------|
| `sisyphus` | 멀티에이전트 오케스트레이션 (기본 모드) |
| `prometheus` | 전략적 계획 수립 |
| `ultrawork` | 최대 성능 병렬 실행 |
| `oracle` | 아키텍처 및 디버깅 |
| `git-master` | Git 커밋 전문 |

## 주요 명령어

| 명령어 | 설명 |
|--------|------|
| `/sisyphus <task>` | Sisyphus 모드 활성화 |
| `/plan <description>` | 계획 세션 시작 |
| `/ultrawork <task>` | 최대 성능 모드 |
| `/ralph-loop <task>` | 완료까지 반복 |
| `/review` | 계획 검토 |

## 업데이트 방법

설정을 변경한 후:

```bash
cd ~/claude-config
git add .
git commit -m "Update configuration"
git push
```

다른 머신에서 업데이트 가져오기:

```bash
cd ~/claude-config-temp
git pull
# 위의 파일 복사 단계 반복
```

---

*생성일: 2026-01-29*
