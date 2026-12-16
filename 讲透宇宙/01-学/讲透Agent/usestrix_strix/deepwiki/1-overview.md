<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/advanced/configuration.mdx](docs/advanced/configuration.mdx)
- [docs/contributing.mdx](docs/contributing.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/llm-providers/anthropic.mdx](docs/llm-providers/anthropic.mdx)
- [docs/llm-providers/openrouter.mdx](docs/llm-providers/openrouter.mdx)
- [docs/llm-providers/overview.mdx](docs/llm-providers/overview.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [scripts/install.sh](scripts/install.sh)

</details>



This page introduces Strix as an autonomous AI penetration-testing system, detailing its core purpose, key capabilities, local CLI vs. managed cloud operational modes, and a map of the wiki.

## Purpose and Scope

Strix is an open-source autonomous AI-powered penetration testing system that uses Large Language Models (LLMs) to control security testing agents [pyproject.toml:2-4](), [README.md:9-12](), [README.md:45-48](). These agents operate inside isolated Docker containers equipped with comprehensive security tools, executing dynamic tests to discover, exploit, and validate vulnerabilities in applications.

Unlike legacy static analysis tools that generate false positives or manual testing that requires extensive security expertise, Strix automates the complete penetration testing lifecycle and validates vulnerabilities through working proof-of-concept (PoC) exploits [README.md:47-55](). The console entrypoint is registered in `pyproject.toml` as `strix.interface.main:main` [pyproject.toml:57-60]().

### Entrypoint and Execution Dispatch

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL3["Command Line Scan Invocation"]
        NL4["Sandbox Isolation"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        CE3["strix.interface.main:main"]
        CE4["strix.runtime.docker_client:StrixDockerSandboxClient"]
    end
    NL3 --> CE3
    NL4 --> CE4
```
Sources: [pyproject.toml:57-60](), [README.md:45-55](), [strix.spec:163-164]()

## Key Features

Strix combines multi-agent collaboration with a rich tool ecosystem to provide robust automated security assessments:

- **Full Pentesting Toolkit**: Built-in capabilities for reconnaissance, active exploitation, and vulnerability validation out of the box [README.md:50-51]().
- **Multi-Agent Orchestration**: Graph-based coordination of specialist agents that scale and divide complex attack surfaces [README.md:51-52]().
- **Real Exploit Validation**: Generates working PoCs and reproducible evidence rather than theoretical findings [README.md:52-53]().
- **Developer-First CLI & Reports**: Actionable findings, remediation guidance, and compliance-ready reports in Markdown, JSON, and SARIF formats [README.md:53-55](), [pyproject.toml:1-20]().

Sources: [README.md:48-56](), [pyproject.toml:1-20]()

## Local CLI vs Managed Cloud

Strix provides two flexible operational models depending on infrastructure requirements and deployment context:

| Deployment Mode | Description | Key Requirements |
|-----------------|-------------|------------------|
| **Open Source CLI (Self-Hosted)** | Free, fully local execution using your own LLM API key and local Docker daemon. Ideal for local dev loops and air-gapped environments. | Docker, LLM API key (`STRIX_LLM`, `LLM_API_KEY`) [README.md:76-92](), [docs/advanced/configuration.mdx:10-16]() |
| **Managed Cloud (`app.strix.ai`)** | Fully managed platform adding team dashboards, continuous scanning, scheduling, PR reviews, and downloadable encrypted PDF/DOCX reports. | Strix Cloud account and CLI login [README.md:107-118]() |

### Operational Modes and Package Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["Self-Hosted Open-Source CLI"]
        NL2["Managed Cloud Platform"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["strix.interface.main:main & strix.runtime"]
        CE2["strix.interface.viewer & Cloud Client"]
    end
    NL1 --> CE1
    NL2 --> CE2
```
Sources: [README.md:100-118](), [pyproject.toml:57-60](), [strix.spec:114-151]()

## Wiki Map and Child Pages

This wiki is organized into architectural and functional sections. For detailed technical information, refer to the child pages:

- **[Architecture Overview](#1.1)** — End-to-end system architecture covering the interface layer, core execution engine, agent graph, LLM layer, tool catalog, Docker sandbox runtime, and telemetry.
- **[Project Structure](#1.2)** — Codebase layout by package (`strix/agents`, `core`, `config`, `llm`, `tools`, `runtime`, `report`, `skills`, `interface`, `telemetry`, `utils`), support directories, and build configurations in `pyproject.toml`.

Sources: [pyproject.toml:35-100](), [strix.spec:1-281]()

---

