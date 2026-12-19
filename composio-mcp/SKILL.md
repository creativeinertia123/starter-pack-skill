---
name: composio-mcp
description: 通过 Composio MCP 调用任意外部应用（Figma、Google Workspace、Slack、GitHub 等）时的操作流程与踩坑。先用 COMPOSIO_SEARCH_TOOLS 查工具、计划和连接状态，再用 COMPOSIO_MULTI_EXECUTE_TOOL 执行，大响应落盘后在 COMPOSIO_REMOTE_WORKBENCH 里解析。触发词：Composio、访问 Figma、抓取 Figma 节点、调用 MCP 工具、连接第三方应用、多应用自动化。
---

# Composio MCP

## 流程

1. **先搜索，不要先说没有权限。** 外部应用或服务调用之前，先调 `mcp__Composio__COMPOSIO_SEARCH_TOOLS`：
   - `queries`: `[{use_case, known_fields}]`，每个 use_case 只做一件事并写清应用名；`known_fields` 传已知 ID 或参数。
   - `session`: `{generate_id: true}`（新流程）或 `{id: "<已有 session_id>"}`（同一流程继续）。
   - 返回里读 `tool_schemas`、`recommended_plan_steps`、`known_pitfalls`、`toolkit_connection_statuses` 和 `session.id`。`recommended_plan_steps` 按当前任务裁剪，`known_pitfalls` 要看。
2. **确认连接。** `toolkit_connection_statuses[].has_active_connection` 为 true 就直接执行，不要重复走连接流程；为 false 才调 `COMPOSIO_MANAGE_CONNECTIONS`。
3. **补全 schema。** 返回的工具若 `hasFullSchema: false` 或只有 `schemaRef`，先调 `COMPOSIO_GET_TOOL_SCHEMAS`（`tool_slugs: [...]`）拿完整输入参数，再执行。
4. **执行。** 调 `COMPOSIO_MULTI_EXECUTE_TOOL`：
   - `session_id`: 第 1 步返回的 session id，后续所有调用都带同一个。
   - `sync_response_to_workbench`: 必填布尔值；小响应传 `false` 保持内联，需要落盘解析传 `true`。
   - `tools`: `[{tool_slug, arguments}]`，可一次放多个相互独立的调用。
5. **解析大响应。** 响应超过内联上限时，返回里的 `remote_file_info.file_path` 指向沙箱文件（如 `/mnt/files/mex/that.json`）。调 `mcp__Composio__COMPOSIO_REMOTE_WORKBENCH`，参数名是 `code_to_execute`，在 Python 里：
   ```python
   import json
   fd = json.load(open("/mnt/files/mex/that.json"))
   res = fd['results'][i]['response']['data']
   ```
   也可以用 `COMPOSIO_REMOTE_BASH_TOOL` 配 `jq`、`rg`。

## 踩坑

- `COMPOSIO_MULTI_EXECUTE_TOOL` 漏传 `sync_response_to_workbench`，报 `must have required property 'sync_response_to_workbench'`。
- `COMPOSIO_REMOTE_WORKBENCH` 传 `code` 或 `title`，报 `must have required property 'code_to_execute'` 或 `must NOT have additional property`。
- 多个工具的返回按 `results[i]` 顺序对应；每个结果的完整数据在 `results[i]['response']['data']`，`structure_info` 只是结构预览。
- 不要打印整个 payload：先在 workbench 里写遍历和去重逻辑，只输出需要的字段。

## Figma 示例（2026-12-18 实测）

- 链接 `https://www.figma.com/design/<file_key>/<name>?node-id=333-42738`：`file_key` 取路径段；`node-id` 的连字符转冒号，`333-42738` 写成 `333:42738`。
- 先用 `FIGMA_GET_FILE_NODES`，`ids` 传数组，`depth` 设 1–4 看结构；要看完整文本就省略 `depth`（响应通常很大，会被自动落盘到沙箱）。
- `depth=4` 会截断深层 `TEXT` 节点，文本缺失时对目标帧单独取全量深度。
- `FIGMA_GET_FILE_JSON` 的 `ids` 必须是逗号分隔字符串，传数组会报参数错误。
- 抽取页面文本：递归 `children`，只收 `type == 'TEXT'` 的 `characters`，按文本去重，并保留父级节点名以便定位控件和页面。
- 拿到页面事实后再改文档，不凭旧文档或印象猜测。
- 本机 Figma 连接账号 `figma_dimiss-stray` 在 2026-12-18 为 ACTIVE，可直接调用。

## 约束

- 工具返回的凭据、token、cookie、PII 不写进记忆或文档。
- 权限或套餐不足导致调用失败时，如实报告失败点，不要重复发送同一调用。
