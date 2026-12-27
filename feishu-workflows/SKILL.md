---
name: feishu-workflows
description: Use the official Feishu OpenAPI MCP for Feishu documents, Wiki, Drive, Bitable, messages, contacts, and calendars. Apply when a user asks to read, search, create, update, organize, or automate Feishu content; keep external writes and communications explicitly authorized.
---

# 飞书工作流

Use the configured `feishu-openapi` MCP server, backed by the official
`@larksuiteoapi/lark-mcp` package and the `open.feishu.cn` domain.

## Authentication and permissions

- The MCP server receives `APP_ID` and `APP_SECRET` from local environment variables. Never ask the user to paste the secret into chat, print it, or store it in a project file.
- If authentication fails, state which variable or Feishu application permission is missing. Do not switch to an unofficial MCP implementation.
- Use the minimum Feishu application scopes and smallest tool set needed for the requested workflow.
- A resource link does not imply permission to edit it. Respect the app's tenant, user identity, and resource permissions.

## Workflow

1. Resolve the target from the user's Feishu URL or description. Distinguish Docs, Wiki, Drive folders, Bitable, chats, and calendars.
2. Read the current resource and relevant schema or metadata before changing anything.
3. Keep changes scoped to the user's request. Preserve unrelated blocks, fields, views, permissions, attendees, and formatting.
4. After a write, fetch the resource again and verify the intended change.
5. Report the result with a clickable Feishu link when the tool returns one.

## Action boundaries

- Read, search, and inspect operations may proceed when they stay within the resources the user placed in scope.
- Creating or updating a document, record, event, folder, or permission requires a clear user request for that mutation.
- Before sending a message, inviting attendees, changing sharing permissions, or deleting/overwriting content, show the exact target and intended effect unless the user already explicitly authorized that exact action.
- Prefer append or minimal block updates over replacing a whole document.
- For Bitable, inspect field names and types before writing records, and verify returned record identifiers afterward.
- For calendars, confirm timezone, date, attendees, and notification behavior before creation.
- For messages, separate drafting from sending. A request to draft is not authorization to send.

## Failure handling

- If a tool is unavailable, determine whether the cause is an ungranted Feishu scope, a disabled MCP tool, an expired user token, or a malformed resource identifier.
- Do not repeatedly retry mutations. After one ambiguous failure, inspect the resource state before deciding whether another attempt is safe.
