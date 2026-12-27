#!/bin/bash
# WorkBuddy 聊天记录备份脚本
# 用法: backup_workbuddy_chat.sh [输出目录] [备份文件名]
# 默认输出目录: ~/Downloads
# 默认文件名: workbuddy-chat-backup-YYYY-MM-DD.tar.gz

set -e

OUTPUT_DIR="${1:-$HOME/Downloads}"
FILENAME="${2:-workbuddy-chat-backup-$(date +%Y-%m-%d).tar.gz}"
OUTPUT_PATH="$OUTPUT_DIR/$FILENAME"

mkdir -p "$OUTPUT_DIR"

cd "$HOME"

tar -czf "$OUTPUT_PATH" \
  --exclude=".workbuddy/binaries" \
  --exclude=".workbuddy/plugins" \
  --exclude=".workbuddy/plugin-marketplace-state" \
  --exclude=".workbuddy/plugin-marketplace-state-new" \
  --exclude=".workbuddy/.migration-history" \
  --exclude=".workbuddy/.neodata_token" \
  --exclude=".workbuddy/connectors" \
  --exclude=".workbuddy/connectors-marketplace" \
  --exclude=".workbuddy/logs" \
  --exclude=".workbuddy/audit-log" \
  --exclude=".workbuddy/app/cache" \
  --exclude=".workbuddy/app/Crashpad" \
  --exclude=".workbuddy/app/Singleton*" \
  --exclude=".workbuddy/app/session/Local Storage/leveldb/LOCK" \
  --exclude=".workbuddy/app/session/Local Storage/leveldb/LOG" \
  --exclude=".workbuddy/app/session/Local Storage/leveldb/*.log" \
  --exclude=".workbuddy/app/session/Local Storage/leveldb/CURRENT" \
  --exclude=".workbuddy/app/session/Local Storage/leveldb/MANIFEST*" \
  --exclude=".workbuddy/usage-log.json" \
  --exclude=".workbuddy/mcp-approvals.json" \
  --exclude=".workbuddy/.DS_Store" \
  --exclude="*/.DS_Store" \
  .workbuddy

echo "备份完成: $OUTPUT_PATH"
