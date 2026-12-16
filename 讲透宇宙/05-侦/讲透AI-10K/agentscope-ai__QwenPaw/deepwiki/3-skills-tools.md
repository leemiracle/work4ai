<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 3 Skills & Tools · fetched 2026-11-19 -->

# Skills & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/skill.ts](console/src/api/modules/skill.ts)
- [console/src/api/types/skill.ts](console/src/api/types/skill.ts)
- [console/src/components/Chat/ToolCards/cards/GenericToolCard.tsx](console/src/components/Chat/ToolCards/cards/GenericToolCard.tsx)
- [console/src/components/Chat/ToolCards/cards/SetTimezoneCard.tsx](console/src/components/Chat/ToolCards/cards/SetTimezoneCard.tsx)
- [console/src/components/Chat/ToolCards/cards/index.ts](console/src/components/Chat/ToolCards/cards/index.ts)
- [console/src/pages/Agent/Skills/components/ImportHubModal.module.less](console/src/pages/Agent/Skills/components/ImportHubModal.module.less)
- [console/src/pages/Agent/Skills/components/ImportHubModal.tsx](console/src/pages/Agent/Skills/components/ImportHubModal.tsx)
- [console/src/pages/Agent/Skills/components/SkillCard.tsx](console/src/pages/Agent/Skills/components/SkillCard.tsx)
- [console/src/pages/Agent/Skills/components/index.ts](console/src/pages/Agent/Skills/components/index.ts)
- [console/src/pages/Agent/Skills/index.module.less](console/src/pages/Agent/Skills/index.module.less)
- [console/src/pages/Agent/Skills/index.tsx](console/src/pages/Agent/Skills/index.tsx)
- [console/src/pages/Agent/Skills/useSkills.ts](console/src/pages/Agent/Skills/useSkills.ts)
- [console/src/pages/Settings/SkillPool/index.tsx](console/src/pages/Settings/SkillPool/index.tsx)
- [console/src/pages/Settings/SkillPool/useSkillPool.tsx](console/src/pages/Settings/SkillPool/useSkillPool.tsx)
- [console/src/styles/layout.css](console/src/styles/layout.css)
- [src/qwenpaw/agents/skill_system/__init__.py](src/qwenpaw/agents/skill_system/__init__.py)
- [src/qwenpaw/agents/skill_system/hub.py](src/qwenpaw/agents/skill_system/hub.py)
- [src/qwenpaw/agents/skill_system/pool_service.py](src/qwenpaw/agents/skill_system/pool_service.py)
- [src/qwenpaw/agents/skill_system/registry.py](src/qwenpaw/agents/skill_system/registry.py)
- [src/qwenpaw/agents/skill_system/store.py](src/qwenpaw/agents/skill_system/store.py)
- [src/qwenpaw/agents/skill_system/workspace_service.py](src/qwenpaw/agents/skill_system/workspace_service.py)
- [src/qwenpaw/agents/tools/__init__.py](src/qwenpaw/agents/tools/__init__.py)
- [src/qwenpaw/agents/tools/desktop_screenshot.py](src/qwenpaw/agents/tools/desktop_screenshot.py)
- [src/qwenpaw/agents/tools/file_io.py](src/qwenpaw/agents/tools/file_io.py)
- [src/qwenpaw/agents/tools/run_tool_batch.py](src/qwenpaw/agents/tools/run_tool_batch.py)
- [src/qwenpaw/agents/tools/send_file.py](src/qwenpaw/agents/tools/send_file.py)
- [src/qwenpaw/agents/tools/utils.py](src/qwenpaw/agents/tools/utils.py)
- [src/qwenpaw/agents/tools/view_media.py](src/qwenpaw/agents/tools/view_media.py)
- [src/qwenpaw/agents/utils/image_freezing.py](src/qwenpaw/agents/utils/image_freezing.py)
- [src/qwenpaw/app/routers/skills.py](src/qwenpaw/app/routers/skills.py)
- [src/qwenpaw/browser/control_link/cdp_verbs.py](src/qwenpaw/browser/control_link/cdp_verbs.py)
- [src/qwenpaw/config/context.py](src/qwenpaw/config/context.py)
- [src/qwenpaw/market/providers/clawhub.py](src/qwenpaw/market/providers/clawhub.py)
- [tests/unit/agents/skill_system/test_hub.py](tests/unit/agents/skill_system/test_hub.py)
- [tests/unit/agents/skill_system/test_pool_skill_lifecycle.py](tests/unit/agents/skill_system/test_pool_skill_lifecycle.py)
- [tests/unit/agents/skill_system/test_store_gap_paths.py](tests/unit/agents/skill_system/test_store_gap_paths.py)
- [tests/unit/agents/tools/test_desktop_screenshot.py](tests/unit/agents/tools/test_desktop_screenshot.py)
- [tests/unit/agents/tools/test_file_io.py](tests/unit/agents/tools/test_file_io.py)
- [tests/unit/agents/tools/test_view_media.py](tests/unit/agents/tools/test_view_media.py)
- [tests/unit/app/routers/test_skills_router_mutations.py](tests/unit/app/routers/test_skills_router_mutations.py)
- [tests/unit/app/routers/test_skills_router_pool_ops.py](tests/unit/app/routers/test_skills_router_pool_ops.py)
- [tests/unit/channels/test_mattermost.py](tests/unit/channels/test_mattermost.py)
- [tests/unit/channels/test_wecom.py](tests/unit/channels/test_wecom.py)
- [tests/unit/providers/test_openai_tool_schema_compat.py](tests/unit/providers/test_openai_tool_schema_compat.py)

</details>



## Purpose and scope

This page maps QwenPaw’s skill-management layers and tool-facing Console features at a high level. Skills can come from packaged capabilities, the shared skill pool, imports, or user-created files; the Console also exposes controls for tools and MCP clients. Detailed lifecycle and implementation information is covered by the child pages below. [website/public/docs/skills.en.md:3-16](), [website/public/docs/console.en.md:6-24]()

Sources: [website/public/docs/skills.en.md:3-16](), [website/public/docs/console.en.md:6-24]()

---

## Overview

QwenPaw separates reusable skills from the copies used by individual workspaces. The shared pool is stored under `skill_pool/`; workspace skills are stored under each agent’s `workspaces/{agent_id}/skills/` directory via `get_workspace_skills_dir` [src/qwenpaw/agents/skill_system/store.py:97-108](). A skill directory contains `SKILL.md`; the storage layer also provides helpers for resolving pool and workspace skill paths [website/public/docs/skills.en.md:20-48](), [src/qwenpaw/agents/skill_system/store.py:90-113]().

The Console exposes these concepts through agent-scoped Skills (`SkillsPage`) and shared Skill Pool pages (`SkillPoolPage`) [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Settings/SkillPool/index.tsx:32-50](). The workspace page includes skill creation, editing, enable/disable, imports, and pool-transfer actions via `skillApi` [console/src/pages/Agent/Skills/index.tsx:172-209](), [console/src/api/modules/skill.ts:127-137](); the pool page provides pool browsing, built-in imports, and broadcasting. The backend’s `/skills` router (`router` in `src/qwenpaw/app/routers/skills.py`) groups workspace and pool APIs [src/qwenpaw/app/routers/skills.py:1-3](), [src/qwenpaw/app/routers/skills.py:76-76]().

Sources: [website/public/docs/skills.en.md:20-48](), [src/qwenpaw/agents/skill_system/store.py:90-113](), [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/index.tsx:172-209](), [console/src/pages/Settings/SkillPool/index.tsx:32-50](), [src/qwenpaw/app/routers/skills.py:1-3](), [src/qwenpaw/app/routers/skills.py:76-76](), [console/src/api/modules/skill.ts:127-137]()

### Natural-language intent and skill storage

The diagram connects user-facing skill concepts to the storage and API entities named in the codebase, showing how `SkillsPage` interacts with `skillApi.listSkills` and the backend `router` (`/skills`).

**Diagram: Skill management concepts mapped to code entities**

```mermaid
graph TD
  Request["Natural-language request"]
  SkillConcept["Skill: SKILL.md"]
  SkillsPage["SkillsPage"]
  skillApi["skillApi.listSkills"]
  SkillsRouter["router prefix /skills"]
  SkillService["SkillService"]
  WorkspacePath["get_workspace_skills_dir"]
  PoolPath["get_skill_pool_dir"]
  PoolPage["SkillPoolPage"]

  Request --> SkillConcept
  SkillConcept --> SkillsPage
  SkillsPage --> skillApi
  skillApi --> SkillsRouter
  SkillsRouter --> SkillService
  SkillService --> WorkspacePath
  SkillService --> PoolPath
  PoolPage --> SkillsRouter
```

Sources: [website/public/docs/skills.en.md:20-28](), [console/src/pages/Agent/Skills/index.tsx:26-26](), [console/src/api/modules/skill.ts:127-137](), [src/qwenpaw/app/routers/skills.py:76-76](), [src/qwenpaw/agents/skill_system/store.py:90-113](), [console/src/pages/Settings/SkillPool/index.tsx:32-35]()

### Natural-language capabilities and Console tool controls

Skills and tools are distinct Console management concerns: the documentation lists skill enable/import operations, tool toggles (such as `read_file` in `src/qwenpaw/agents/tools/file_io.py`), and MCP-client management [website/public/docs/console.en.md:6-24](), [src/qwenpaw/agents/tools/file_io.py:128-132]().

**Diagram: Capability concepts mapped to documented Console entities**

```mermaid
graph LR
  Intent["Natural-language intent"]
  Skill["Skill"]
  Tool["read_file"]
  MCP["MCP client"]
  WorkspaceSkills["Workspace Skills page"]
  Console["Console"]
  SkillsPage["SkillsPage"]
  skillApi["skillApi"]
  SkillsRouter["router /skills"]

  Intent --> Skill
  Intent --> Tool
  Tool --> MCP
  Skill --> WorkspaceSkills
  WorkspaceSkills --> SkillsPage
  SkillsPage --> skillApi
  skillApi --> SkillsRouter
  Tool --> Console
  MCP --> Console
```

Sources: [website/public/docs/console.en.md:6-24](), [console/src/pages/Agent/Skills/index.tsx:26-26](), [console/src/api/modules/skill.ts:127-137](), [src/qwenpaw/app/routers/skills.py:76-76](), [src/qwenpaw/agents/tools/file_io.py:128-132]()

---

## 3.1 Skill Management (Agent Workspace)

Workspace skills are per-agent runtime copies. The Console’s `SkillsPage` uses `useSkillsPage` and exposes lifecycle actions such as create, edit, enable/disable, delete, upload, and Hub import [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/index.tsx:172-209](). For details, see [Skill Management (Agent Workspace)](#3.1). [website/public/docs/skills.en.md:24-28]()

Sources: [website/public/docs/skills.en.md:24-28](), [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/index.tsx:172-209]()

## 3.2 Skill Pool

The Skill Pool managed by `SkillPoolService` is the shared source for reusable skills [src/qwenpaw/agents/skill_system/pool_service.py:135-155](); a workspace uses a local copy rather than executing a pool entry directly. The pool UI (`SkillPoolPage`) and `/skills` backend support pool operations, including built-in imports and broadcasting [console/src/pages/Settings/SkillPool/index.tsx:32-50](), [src/qwenpaw/app/routers/skills.py:1-3](). For details, see [Skill Pool](#3.2). [website/public/docs/skills.en.md:20-28](), [website/public/docs/skills.en.md:52-63]()

Sources: [website/public/docs/skills.en.md:20-28](), [website/public/docs/skills.en.md:52-63](), [console/src/pages/Settings/SkillPool/index.tsx:32-50](), [src/qwenpaw/app/routers/skills.py:1-3](), [src/qwenpaw/agents/skill_system/pool_service.py:135-155]()

## 3.3 Built-in Tools & MCP Integration

The Console documentation identifies tool toggles and MCP-client management as supported features [website/public/docs/console.en.md:13-23](). Built-in tools like `read_file` utilize decorators such as `@tool_descriptor` [src/qwenpaw/agents/tools/file_io.py:114-132](). The initialization logic also supports environment configuration for tools [website/public/docs/cli.en.md:26-32](). For details, see [Built-in Tools & MCP Integration](#3.3). [website/public/docs/console.en.md:13-23](), [website/public/docs/cli.en.md:26-32](), [src/qwenpaw/agents/tools/file_io.py:114-132]()

Sources: [website/public/docs/console.en.md:13-23](), [website/public/docs/cli.en.md:26-32](), [src/qwenpaw/agents/tools/file_io.py:114-132]()

## 3.4 Tool Result Cards (Frontend)

Tool result cards are a separate frontend concern from skill storage and management. The Console chat and skill-management components render tool payloads, media previews, and adapter outputs [website/public/docs/console.en.md:26-28](). For details, see [Tool Result Cards (Frontend)](#3.4). [website/public/docs/console.en.md:26-28]()

Sources: [website/public/docs/console.en.md:26-28]()

## 3.5 Browser Automation Subsystem

The documented built-in `browser` skill uses the Unified Browser SDK (`browser_use`) and describes a perceive–act–verify workflow involving `control_link` CDP verbs and Playwright adapters [website/public/docs/skills.en.md:81-88](). For details, see [Browser Automation Subsystem](#3.5). [website/public/docs/skills.en.md:81-88]()

Sources: [website/public/docs/skills.en.md:81-88]()

---

For implementation and operational detail, see the child pages:

- [Skill Management (Agent Workspace)](#3.1) — Per-agent skill lifecycle, imports, conflict handling, security scanning, and `SkillsPage`.
- [Skill Pool](#3.2) — Shared skill repository, built-in imports, broadcasting, and pool management (`SkillPoolService`).
- [Built-in Tools & MCP Integration](#3.3) — Built-in tools (`read_file`), MCP configuration, Driver subsystem, and Tools settings.
- [Tool Result Cards (Frontend)](#3.4) — Tool-result card components and media previews.
- [Browser Automation Subsystem](#3.5) — `browser_use`, `control_link`, Playwright integration, and browser governance.

---

