<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 8 Documentation, Skills and Agent Tooling · fetched 2026-11-13 -->

# Documentation, Skills and Agent Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [apps/docs/content/docs/index.mdx](apps/docs/content/docs/index.mdx)
- [apps/docs/content/docs/installation.mdx](apps/docs/content/docs/installation.mdx)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/proxy.ts](apps/docs/proxy.ts)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the documentation infrastructure, modular agent skill packages, and internal repository agent tooling for `agent-desktop`. It bridges user-facing guides, promptable agent capabilities, and internal engineering scripts [apps/docs/content/docs/meta.json:1-27] [skills/agent-desktop/SKILL.md:1-81].

```mermaid
graph TD
    sub-topic1["DocsSiteappsdocs"]
    sub-topic2["AgentSkillsPackages"]
    sub-topic3["InternalRepoAgentTooling"]
    
    DocSystem["DocumentationInfrastructure"] --> sub-topic1
    SkillSystem["PromptableSkills"] --> sub-topic2
    ToolSystem["InternalEngineeringTools"] --> sub-topic3

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Figure 1: Overview of Documentation, Skills and Agent Tooling Architecture*

Sources: `apps/docs/content/docs/meta.json:1-27`, `skills/agent-desktop/SKILL.md:1-81`

---

## 8.1 Docs Site (`apps/docs`)

The documentation site is a Next.js and Geistdocs application located in `apps/docs`. It provides custom routing, a Next.js proxy setup for markdown and localization routes, MDX component mapping (such as interactive diagram renderers), and structured content organization [apps/docs/proxy.ts:1-66] [apps/docs/components/geistdocs/mdx-components.tsx:1-7].

```mermaid
graph TD
    RequestNode["NextRequest"] --> ProxyNode["proxy.ts"]
    ProxyNode --> MDXRoute["llms.mdx route"]
    ProxyNode --> SourceNode["source.getPage"]
    SourceNode --> MDXComp["getMDXComponents mdx-components.tsx"]

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Figure 2: Natural Language Space to Code Entity Space: Docs Site Request Flow*

For details, see [Docs Site (apps/docs)](#8.1).

Sources: `apps/docs/proxy.ts:1-66`, `apps/docs/components/geistdocs/mdx-components.tsx:1-7`, `apps/docs/content/docs/index.mdx:1-71`

---

## 8.2 Agent Skills Packages

The `skills/` directory contains markdown-based skill definitions (`SKILL.md`) and reference documentation for various integration surfaces. This includes core `agent-desktop` instructions, FFI binding guides (`agent-desktop-ffi`), and OS-specific adapters (`agent-desktop-macos`, `agent-desktop-windows`, `agent-desktop-linux`) [skills/agent-desktop/SKILL.md:1-81] [skills/agent-desktop-ffi/SKILL.md:1-129] [skills/agent-desktop-macos/SKILL.md:1-59] [skills/agent-desktop-windows/SKILL.md:1-102] [skills/agent-desktop-linux/SKILL.md:1-79].

```mermaid
graph TD
    AgentQuery["AgentTaskTrigger"] --> CoreSkill["skills/agent-desktop/SKILL.md"]
    CoreSkill --> PlatformSkillMacOS["skills/agent-desktop-macos/SKILL.md"]
    CoreSkill --> PlatformSkillWin["skills/agent-desktop-windows/SKILL.md"]
    CoreSkill --> PlatformSkillLinux["skills/agent-desktop-linux/SKILL.md"]
    CoreSkill --> FFISkill["skills/agent-desktop-ffi/SKILL.md"]

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Figure 3: Natural Language Space to Code Entity Space: Skills Resolution Dispatch*

For details, see [Agent Skills Packages](#8.2).

Sources: `skills/agent-desktop/SKILL.md:1-81`, `skills/agent-desktop-ffi/SKILL.md:1-129`, `skills/agent-desktop-macos/SKILL.md:1-59`, `skills/agent-desktop-windows/SKILL.md:1-102`, `skills/agent-desktop-linux/SKILL.md:1-79`

---

## 8.3 Internal Repo Agent Tooling and Solution Notes

Internal repository tooling comprises `.agents` custom skills (such as architecture diagram generators and technical writers), helper scripts in `scripts/lib`, test fixtures, and a structured solutions knowledge base in `docs/solutions`. These components coordinate automated code maintenance, documentation syncing, and troubleshooting flows [apps/docs/content/docs/installation.mdx:1-126] [apps/docs/proxy.ts:1-66].

For details, see [Internal Repo Agent Tooling and Solution Notes](#8.3).

Sources: `apps/docs/content/docs/installation.mdx:1-126`, `apps/docs/proxy.ts:1-66`

---

