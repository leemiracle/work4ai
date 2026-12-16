<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 10 Skills Library · fetched 2026-11-13 -->

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/skills/README.md](strix/skills/README.md)
- [strix/skills/cloud/azure.md](strix/skills/cloud/azure.md)
- [strix/skills/custom/source_aware_sast.md](strix/skills/custom/source_aware_sast.md)
- [strix/skills/vulnerabilities/argument_injection.md](strix/skills/vulnerabilities/argument_injection.md)
- [strix/skills/vulnerabilities/rce.md](strix/skills/vulnerabilities/rce.md)

</details>



## Purpose and Scope

The Strix skills library provides specialized domain knowledge and structured workflows that enhance autonomous agents and guide consumer workflows. Strix employs a dual-tier skill architecture: internal agent knowledge packs located in `strix/skills/` [strix/skills/README.md:1-83]() that inject deep technical expertise into agent system prompts during execution, and consumer-facing coding-agent skills located in the top-level `skills/` directory [skills/api-security-testing/SKILL.md:1-15]() designed for integration via `npx skills add usestrix/strix`. This page provides a high-level overview of both systems; detailed coverage is available in the child pages [strix/skills/README.md:1-83]().

Sources: `strix/skills/README.md:1-84`, `skills/api-security-testing/SKILL.md:1-15`

---

## 10.1 Internal Skill Packs

Internal skill packs (`strix/skills/`) act as modular knowledge packages loaded dynamically when agents are instantiated for specific tasks via `create_agent` [strix/skills/README.md:1-25](). Each skill file contains YAML frontmatter defining its `name` and `description` [strix/skills/custom/source_aware_sast.md:1-4](), along with advanced techniques, command playbooks, and validation logic [strix/skills/README.md:60-72](). 

The internal directory structure organizes skills into distinct functional categories:
- **`vulnerabilities`**: Advanced testing techniques for specific classes like authentication bypasses, business logic flaws, and argument injection [strix/skills/README.md:32-51]().
- **`frameworks` & `technologies`**: Testing methods for popular web frameworks, third-party services, and desktop runtimes like Electron [strix/skills/README.md:33-34]().
- **`protocols` & `cloud`**: Protocol standards (GraphQL, WebSockets) and cloud provider environments (AWS, Azure, GCP, Kubernetes) [strix/skills/README.md:35-37]().
- **`tooling` & `reconnaissance`**: Command-line playbooks for sandbox binaries (`nmap`, `nuclei`, `ffuf`) and attack surface enumeration [strix/skills/README.md:36-38]().
- **`coordination` & `custom`**: Orchestration playbooks (such as `source_aware_sast` and `dependency_cve_scanning`) [strix/skills/README.md:41-45]().

For detailed breakdowns of directory layouts, YAML schemas, and dynamic loading mechanics, see [Internal Skill Packs](#10.1).

### Diagram: Internal Skill Injection Bridge

```mermaid
graph TD
    NaturalLanguageTask["NaturalLanguageTask"] --> AgentCoordinator["AgentCoordinator"]
    AgentCoordinator --> create_agent["create_agent()"]
    create_agent --> SkillRegistry["strix/skills Registry"]
    SkillRegistry --> FrontmatterParser["FrontmatterParser"]
    FrontmatterParser --> SystemPromptTemplate["system_prompt.jinja"]
    SystemPromptTemplate --> SandboxAgent["run_agent_loop()"]
```
Sources: Internal Skill Injection Bridge
Sources: `strix/skills/README.md:1-40`, `strix/skills/custom/source_aware_sast.md:1-10`

---

## 10.2 Coding Agent Skills

Consumer-facing coding-agent skills reside in the repository's root `skills/` directory [skills/api-security-testing/SKILL.md:1-8]() and are installed via package runners like `npx skills add usestrix/strix` [skills/api-security-testing/SKILL.md:1-15](). These markdown-based guides direct human users or coding assistants through end-to-end security operations.

Key consumer skill workflows include:
- **`penetration-testing-with-strix` & `web-app-penetration-testing`**: Core installation, LLM configuration, and black-box/staging URL assessments [skills/api-security-testing/SKILL.md:1-15]().
- **`owasp-top-10-testing` & `api-security-testing`**: Systematic category-by-category assessments mapped against OWASP Top 10 and API Security Top 10 [skills/api-security-testing/SKILL.md:1-15]().
- **`find-security-vulnerabilities-in-code` & `ci-security-scanning-with-strix`**: White-box code review and CI pipeline integration emitting SARIF 2.1.0 reports [skills/api-security-testing/SKILL.md:1-15]().
- **`fix-security-vulnerabilities-with-strix` & `managed-pentesting-with-strix`**: Root-cause remediation validation and managed cloud execution workflows [skills/api-security-testing/SKILL.md:1-15]().

For comprehensive operational guides, CLI arguments, and integration recipes, see [Coding Agent Skills](#10.2).

### Diagram: Consumer Skill Execution Pipeline

```mermaid
graph TD
    ConsumerUser["ConsumerUser / CLI Terminal"] --> MainDispatch["main()"]
    MainDispatch --> RunStrixScan["run_strix_scan()"]
    RunStrixScan --> SkillFile["skills/api-security-testing/SKILL.md"]
    RunStrixScan --> ReportState["ReportState"]
    ReportState --> SarifOutput["findings.sarif"]
```
Sources: Consumer Skill Execution Pipeline
Sources: `skills/api-security-testing/SKILL.md:1-15`

---

