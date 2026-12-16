<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 4 CLI Tool Reference · fetched 2026-11-19 -->

# CLI Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [README.md](README.md)
- [docs/npm-package-ux-mockup.html](docs/npm-package-ux-mockup.html)
- [packages/ai-research-skills/.gitignore](packages/ai-research-skills/.gitignore)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/bin/cli.js](packages/ai-research-skills/bin/cli.js)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/index.js](packages/ai-research-skills/src/index.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)

</details>



This page provides a high-level overview of the `npx @orchestra-research/ai-research-skills` CLI tool, which serves as the primary cross-agent installation and management utility for the AI Research Skills library. For complete details on architecture, module layouts, and state handling, refer to the child sections below.

---

## 4.1 CLI Overview

The CLI tool is implemented as a Node.js package (`@orchestra-research/ai-research-skills`) that coordinates skill downloads, agent detection, and local or global symlinking. Its codebase is structured around modular components including `bin/cli.js`, `src/index.js`, `installer.js`, `agents.js`, `prompts.js`, and `ascii.js` [packages/ai-research-skills/package.json:1-48](). It provides both an interactive guided wizard and a non-interactive command interface.

For details, see [CLI Overview](#4.1).

**Sources:** [packages/ai-research-skills/package.json:1-48](), [packages/ai-research-skills/src/index.js:1-50]()

---

## 4.2 Agent Detection System

The agent detection mechanism automatically locates supported AI coding agents on the user's host or within project directories. Using the `SUPPORTED_AGENTS` array and functions like `detectAgents()` and `detectLocalAgents()`, the system probes standard configuration paths (such as `.claude`, `.cursor`, `.codex`, and others) to establish target skill directories.

For details, see [Agent Detection System](#4.2).

**Sources:** [packages/ai-research-skills/src/agents.js:1-163]()

---

## 4.3 Interactive Installation Flow

The interactive installation wizard operates as a state machine managed via `inquirer` prompts. It guides users step-by-step through welcome screens, agent verification, installation mode choices (everything, quickstart, categories, or individual skills), confirmation, and execution progress.

For details, see [Interactive Installation Flow](#4.3).

**Sources:** [packages/ai-research-skills/src/index.js:55-275](), [packages/ai-research-skills/src/prompts.js:1-125]()

---

## 4.4 Command Reference

The CLI supports a comprehensive set of direct commands and configuration flags, including `install`, `list`, `update`, `remove`, `info`, and `detect`. Users can execute global installs with symlinks or use flags like `--local` and `--all` to target specific installation scopes and categories.

For details, see [Command Reference](#4.4).

**Sources:** [packages/ai-research-skills/README.md:31-69]()

---

## 4.5 Lock File and State Management

Installation tracking and state management are handled via `.lock.json` (and project-local `.orchestra-skills.json` manifests). These lock files record installed skill versions, categories, and targeted agents, enabling robust selective updates and clean removal workflows.

For details, see [Lock File and State Management](#4.5).

**Sources:** [packages/ai-research-skills/src/installer.js:1-57]()

---

