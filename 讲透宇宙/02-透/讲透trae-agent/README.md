# 讲透 trae-agent

> bytedance/trae-agent @e839e55（2026-02-05）· 字节 Trae AI 编程 agent · Python CLI
> trae-cli 入口 + agent 循环内核 + 七 LLM provider + CKG 代码知识图 + Docker 沙箱 + 三基准评测双轨

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（270 节点/598 边/14 层/16 步 tour，validator 0 issues/0 warnings，fingerprints 102 文件基线 @e839e559） |
| merge | ✅ | 11/11 批（batch-1 分双片），29 处 tested_by 边方向修正，零丢弃 |
| ONBOARDING | ✅ | `onboarding/ONBOARDING.md`（8 节，不计空格 5768 字符，带行号锚 23 个全核验 0 坏） |
| explain | ✅ | `explain/` 6 篇（01 CLI 入口/02 agent 循环核心/03 LLM 七 provider/04 CKG 代码知识图/05 工具层与 PyInstaller 双胞胎/06 评测双线） |

## 一图速览

```
trae-cli (cli.py, 731 行最大单文件)
  → Agent 编排 → TraeAgent(系统提示词注入) → BaseAgent.run()
     ↻ while step<=max_steps (base_agent.py:163)
        LLMClient 七 provider 门面 (openai/anthropic/azure/google/ollama/doubao/openrouter)
        ToolExecutor 或 DockerToolExecutor
          bash / edit / json_edit / sequentialthinking / task_done / ckg
        TrajectoryRecorder JSONL + Lakeview 摘要
evaluation/ 独立双轨：三基准主编排 + patch_selection 选择器(argv+pickle 协议)
```

## 源码级实证要点（锚全核实）

- **MCP 仅 stdio 真实现**：`trae_agent/utils/mcp_client.py:47-50` 对 http_url/websocket raise NotImplementedError，`:58` 唯一真路径 stdio_client——配置格式预留字段≠实现存在。
- **OpenAI 走 Responses API**：`trae_agent/utils/llm_clients/openai_client.py:48` 用 `client.responses.create`，非 chat.completions。
- **PyInstaller 双胞胎**：edit_tool_cli / json_edit_tool_cli 单文件独立版（内嵌 Tool 基类+override 空装饰器），构建现场在 `cli.py:89` build_with_pyinstaller，拷入 Docker 容器 /agent_tools。
- **CKG 快照指纹分库**：`ckg/ckg_database.py:51` git-clean-<commit> / git-dirty-<commit>-<md5>（:72/:76），按指纹在 `~/.trae-agent`（constants.py:6）分 sqlite 库。
- **评测子树同源异构**：哨兵 `<<exit>>` vs 主仓哨兵串不同；edit.py 多 undo_edit；execute_str_replace_editor.py:18/:43 pickle file_history 持久化；execute_bash.py:31 sys.argv 独立进程协议。
- **两代配置默认值漂移**：新版 YAML max_steps 200（trae_config.yaml.example:5）vs 旧版 JSON 20（trae_config.json.example:3）。
- **server/ 未开工**：仅 Readme.md（FastAPI 无状态化规划占位）；docs/roadmap.md 三方向全在纸面。
- **工具注册表 6 项**：`tools/__init__.py:27` tools_registry 含 ckg；默认配置只开 4 件（yaml example:6-9）；MCP 工具不进注册表走动态发现。
- **主循环命名易误读**：CLI 调的 `run` 是工厂 Agent 的方法（`agent/agent.py:59`），真正主循环是 `BaseAgent.execute_task`（`base_agent.py:147`，while 在 :163）。
- **Anthropic 内置工具映射**：`anthropic_client.py:75-86` 把 str_replace_based_edit_tool/bash 直映射官方 TextEditor20250429/ToolBash20250124Param 走服务端原生执行；Ollama 的 openai.OpenAI 实例（ollama_client.py:32-38）是死代码，实际走 ollama.chat（:65）。
- **JSONPath 并非自实现**：`json_edit_tool.py:10-12` 明确 `from jsonpath_ng import ...`（CLI 双胞胎 :7-9 同款），打包需 `--hidden-import=jsonpath_ng`（cli.py:107）；真正"自实现复刻"的是 edit_tool_cli.py:7-46 的工具基座。selector.py 实为 11 个 argparse 参数（非 12）。

## 上下游

- 原仓：/usr-data/data2/repos/agent-repos/agent-projects/trae-agent（只读，零污染）
- 深入阅读：`onboarding/ONBOARDING.md` → `explain/01-06`
- 图谱导航：原仓 `.understand-anything/knowledge-graph.json`（14 层 layers + 16 步 tour）
