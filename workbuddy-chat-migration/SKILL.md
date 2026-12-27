---
name: workbuddy-chat-migration
description: 当用户需要备份、导出或迁移 WorkBuddy 的聊天记录到另一台设备，并使其在新设备上正常显示时，使用此技能。包含聊天记录的存储位置、打包范围、排除项和恢复步骤。
agent_created: true
---

# WorkBuddy 聊天记录迁移

## 概述

定位并打包 WorkBuddy 本地聊天记录及其依赖数据，生成可在另一台设备上恢复的压缩包。同时指出迁移限制与恢复方法。

## 何时使用

- 用户说“把 WorkBuddy 聊天记录打包传到另一台设备”
- 用户要求“备份/导出/迁移 WorkBuddy 聊天记录”
- 用户希望在新设备上“正常显示”原有对话
- 用户询问 WorkBuddy 聊天数据存储在哪里

## 聊天记录存储位置

核心数据位于 `~/.workbuddy/`：

1. `~/.workbuddy/workbuddy.db` — SQLite 数据库，存储会话元数据（标题、状态、时间、工作目录等）。
2. `~/.workbuddy/projects/<workspace>/<session-id>.jsonl` — 每个会话的完整聊天消息流（用户输入、AI 回复、工具调用等）。
3. `~/.workbuddy/sessions/` — 会话状态 JSON 文件。
4. `~/.workbuddy/app/sessions.json` — 应用层面的会话列表与当前会话映射。
5. `~/.workbuddy/memory/` — 用户级记忆（SOUL.md、IDENTITY.md、USER.md 等）。
6. `~/.workbuddy/traces/` — 执行追踪记录。
7. `~/.workbuddy/blobs/`、`~/.workbuddy/clipboard-images/` — 聊天中引用的图片/媒体资源。
8. `~/.workbuddy/artifact-index/`、`~/.workbuddy/file-history/`、`~/.workbuddy/media-index/` — 产物与文件索引。

## 打包范围

应包含：
- `workbuddy.db`
- `projects/`（含 `.jsonl` 文件与 `tool-results/`）
- `sessions/`、`app/sessions.json`
- `memory/`、各工作区 `.workbuddy/memory/`
- `traces/`、`blobs/`、`clipboard-images/`
- `artifact-index/`、`file-history/`、`media-index/`
- `SOUL.md`、`IDENTITY.md`、`USER.md`、`BOOTSTRAP.md`
- `settings.json`、`models.json`、`argv.json` 等设置文件

应排除（安全或设备相关）：
- `binaries/` — Python/Node 运行时，可在目标设备重建
- `plugins/` — 插件与市场数据，可在目标设备重新安装
- `connectors/` — 包含 MCP connector 授权凭证
- `.neodata_token` — 金融数据 token
- `logs/`、`audit-log/` — 日志
- `app/cache/`、`app/Crashpad/` — 缓存与崩溃数据
- `app/Singleton*` — 设备锁文件
- `.migration-history/` — 设备迁移记录
- `Local Storage/leveldb/` 的 LOCK、LOG、*.log、CURRENT、MANIFEST* 等锁与日志文件
- 所有 `.DS_Store`

## 创建备份

方式一：使用 `scripts/backup_workbuddy_chat.sh`（如果存在）：

```bash
bash ~/.workbuddy/skills/workbuddy-chat-migration/scripts/backup_workbuddy_chat.sh ~/Downloads
```

方式二：手动执行 tar（在 macOS/Linux 终端）：

```bash
cd ~
tar -czf ~/Downloads/workbuddy-chat-backup-$(date +%Y%m%d).tar.gz \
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
```

## 恢复到另一台设备

1. 在目标设备安装 WorkBuddy，并登录与源设备相同的账号。
2. 完全关闭目标设备上的 WorkBuddy。
3. 备份目标设备已有的 `~/.workbuddy`（建议压缩后另存）。
4. 将压缩包解压到目标设备的用户主目录：

```bash
tar -xzf workbuddy-chat-backup-YYYY-MM-DD.tar.gz -C ~
```

5. 启动 WorkBuddy，检查聊天记录是否正常显示。

## 重要限制

- 本方法为非官方备份/恢复，不保证 100% 兼容所有 WorkBuddy 版本。
- `workbuddy.db` 中的 `cwd`/`workDir` 是源设备的绝对路径（如 `/Users/qianye/...`）。若目标设备用户名不同，部分会话可能无法直接定位原工作目录；可手动创建对应目录或忽略。
- 若目标设备 WorkBuddy 版本差异较大，`Local Storage/leveldb` 缓存可能不兼容；可删除 `~/.workbuddy/app/session/Local Storage/leveldb/` 后重启，让应用重新索引。
- 未包含 connector 授权，恢复后需重新登录/授权相关 connector。
- 建议先在目标设备做小规模测试，确认聊天记录能正常显示后再覆盖主设备数据。
