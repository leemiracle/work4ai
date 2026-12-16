<!-- source: DeepWiki mcp.deepwiki.com · repo darbra/awesome-ai-reverse · page 2 MCP and Agent Skill Concepts · fetched 2026-11-16 -->

# MCP and Agent Skill Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an architectural overview of the integration models that power the reverse engineering tools cataloged in the repository. It outlines how Large Language Models (LLMs) connect with native reverse engineering binaries, debuggers, browsers, and mobile environments through the Model Context Protocol (MCP) and agentic skill frameworks. 

For deep technical specifications, client/server topologies, and target tool integrations, see [Model Context Protocol (MCP) Servers](#2.1). For details on instruction-based toolkits and routing logic, see [Agent Skills and Skill Routers](#2.2).

---

## 2.1 Model Context Protocol (MCP) Servers

Model Context Protocol (MCP) servers establish a standardized communication bridge between LLM clients (such as Claude Desktop, Cursor, Codex, and Antigravity) and host-level reverse engineering environments [README.md:19-24](). Instead of relying purely on static prompt generation, MCP servers expose tools, resources, and prompt templates over standard input/output (`stdio`) or Server-Sent Events (SSE), allowing AI models to programmatically interact with debuggers, decompilers, and runtimes [README.md:80-84]().

Listed MCP implementations span multiple target domains:
- **Binary Analysis:** Exposing IDA Pro, Ghidra, and Binary Ninja internals via server abstractions [README.md:62-66]().
- **Web/JS Analysis:** Interacting with Chrome DevTools Protocol (CDP) for runtime inspection, hook injection, and AST transformations [README.md:44-53]().
- **Mobile Security:** Controlling ADB devices, executing Frida scripts, and inspecting Android/iOS packages [README.md:80-84]().

For detailed client/server topologies, protocol specifications, and implementation breakdowns, see [Model Context Protocol (MCP) Servers](#2.1).

### Diagram: MCP Server Bridge (Natural Language to Code Entity Space)

```mermaid
graph TD
    NL["Natural Language Space: 'Analyze binary structure and find references'"] --> Client["MCP Client: Claude / Cursor / Antigravity"]
    Client --> Protocol["JSON-RPC Protocol over stdio / SSE"]
    Protocol --> Server["Code Entity Space: ida_pro_mcp / mcp_server_main()"]
    Server --> NativeAPI["Host API: idaapi.get_inf_structure() / Ghidra FlatProgramAPI"]
    NativeAPI --> Target["Binary Target / Process Memory"]
```
*Sources: [README.md:19-27](), [README.md:62-66]()*

---

## 2.2 Agent Skills and Skill Routers

Agent skills represent a complementary integration paradigm where domain-specific knowledge, prompt workflows, and execution scripts are bundled into modular skill packages (e.g., `hello_js_reverse_skill`, `xbsReverseSkill`, `r0crawl_skills`) [README.md:46-54](). Unlike MCP servers—which function as persistent RPC daemons—skills often operate as structured file-based prompts or plug-and-play modules that instruct an agent on *how* to sequence tool invocations for complex, multi-step reverse engineering tasks like Webpack unpacking, JSVMP analysis, or environment patching (`补环境`) [README.md:49-50]().

Skill routers (such as `reverse-skill-private`) orchestrate these capabilities by inspecting incoming requests and dispatching them to the appropriate specialized subsystem [README.md:69-70]().

For comprehensive documentation on individual skill repositories and routing mechanisms, see [Agent Skills and Skill Routers](#2.2).

### Diagram: Agent Skill Routing Pipeline

```mermaid
graph TD
    Prompt["Natural Language Space: 'Deobfuscate Ruishu WAF token generation'"] --> Router["Code Entity Space: reverse_skill_router.py"]
    Router --> Matcher["Skill Selector: match_skill_domain()"]
    Matcher --> SkillMod["Module: xbsReverseSkill / ast_deobfuscate()"]
    SkillMod --> Sandbox["Execution Sandbox: Node.js / Camoufox CDP / Frida"]
```
*Sources: [README.md:49-51](), [README.md:69-70]()*

---

