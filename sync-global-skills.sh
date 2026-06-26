#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────
# sync-global-skills.sh — 将 ~/.codex/skills 和 ~/.agents/skills
#                         同步到 Vioano/global-agent-skills 仓库
#
# 用法:
#   sync-global-skills.sh                    # 同步 + commit + push
#   sync-global-skills.sh --dry-run          # 只看会同步什么
#   sync-global-skills.sh -m "自定义消息"     # 指定 commit message
#
# 添加新目录:
#   编辑脚本顶部的 SYNC_ENTRIES 数组即可
# ─────────────────────────────────────────────────────────
set -euo pipefail

# ── 同步条目：(源路径, 目标相对路径) ──────────────────────
# 每行格式: "源绝对路径|目标仓库内的相对路径"
SYNC_ENTRIES=(
  "$HOME/.codex/skills|.codex/skills"
  "$HOME/.agents/skills|.agents/skills"
)

# ── rsync 排除规则 ────────────────────────────────────────
RSYNC_EXCLUDE=(
  --exclude='.venv'
  --exclude='.system'
  --exclude='__pycache__'
  --exclude='*.pyc'
  --exclude='.DS_Store'
  --exclude='._*'
)

# ── 路径配置 ──────────────────────────────────────────────
TARGET_REPO="/Volumes/bocchi/global-agent-skills"

# ── 参数解析 ──────────────────────────────────────────────
DRY_RUN=false
COMMIT_MSG=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=true; shift ;;
    -m)        COMMIT_MSG="$2"; shift 2 ;;
    *)         echo "未知参数: $1"; exit 1 ;;
  esac
done

# ── 检查 ─────────────────────────────────────────────────
if [[ ! -d "$TARGET_REPO/.git" ]]; then
  echo "❌ 目标仓库不存在: $TARGET_REPO"
  echo "   请先 clone: git clone git@github-vioano:Vioano/global-agent-skills.git $TARGET_REPO"
  exit 1
fi

# ── 同步 ─────────────────────────────────────────────────
echo "📋 同步 ${#SYNC_ENTRIES[@]} 个目录到 $TARGET_REPO"
echo ""

for entry in "${SYNC_ENTRIES[@]}"; do
  IFS='|' read -r src dest <<< "$entry"

  if [[ ! -d "$src" ]]; then
    echo "⚠️  跳过不存在的源目录: $src"
    continue
  fi

  target_dir="$TARGET_REPO/$dest"

  if $DRY_RUN; then
    echo "🔍 [dry-run] $src → $dest"
    rsync -avn --delete "${RSYNC_EXCLUDE[@]}" "$src/" "$target_dir/"
    echo ""
  else
    mkdir -p "$target_dir"
    rsync -a --delete "${RSYNC_EXCLUDE[@]}" "$src/" "$target_dir/"
    echo "✅ $src → $dest"
  fi
done

if $DRY_RUN; then
  echo "Dry-run 完成，未做任何修改。"
  exit 0
fi

# ── 在目标仓库中 commit + push ────────────────────────────
echo ""
echo "📦 正在提交..."

cd "$TARGET_REPO"
dot_clean . 2>/dev/null || true
git add -A

if git diff --cached --quiet; then
  echo "ℹ️  没有变更需要提交"
  exit 0
fi

if [[ -z "$COMMIT_MSG" ]]; then
  COMMIT_MSG="sync global skills $(date +%Y-%m-%d\ %H:%M)"
fi

git commit -m "$COMMIT_MSG"

echo ""
echo "🚀 正在推送到 GitHub..."
git push origin main 2>&1 || git push -u origin main 2>&1

echo ""
echo "✨ 同步完成！"
echo "   GitHub: https://github.com/Vioano/global-agent-skills"
