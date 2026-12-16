<!-- source: DeepWiki mcp.deepwiki.com · repo mnfst/awesome-free-llm-apis · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [contributing.md](contributing.md)
- [data.json](data.json)
- [license](license)

</details>



`awesome-free-llm-apis` is a data-driven catalog and maintenance framework for LLM APIs offering permanent free tiers. Rather than maintaining manually formatted markdown lists, the project establishes a machine-readable single source of truth (`data.json`) from which the primary user-facing documentation (`README.md`), automated health verification harnesses, and AI agent skills are derived.

```mermaid
graph TD
    UserReq["Free LLM APIs Catalog"] --> DataJson["data.json Registry"]
    DataJson --> ReadmeGen["README.md Generator"]
    DataJson --> VerifyHarness["Verification Harness"]
    DataJson --> AgentSkill["SKILL.md Agent Skill"]

    sub-1["Natural Language Space"]
    sub-2["Code Entity Space"]
```
*Sources: `README.md:1-35` [README.md](), `data.json:1-12` [data.json]()*

The system ensures that providers listed meet strict permanence criteria (no trial-only credits, no mandatory credit card upfront) through structured validation and automated build pipelines. 

For detailed information on the repository structure, conventions, and reading the generated provider catalog, see the child pages below:
- [Repository Layout and Conventions](#1.1)
- [The Provider Catalog (README)](#1.2)

```mermaid
graph LR
    NL1["Provider Submission"] --> Code1["contributing.md"]
    NL2["Canonical Data Store"] --> Code2["data.json"]
    NL3["Automated Documentation"] --> Code3["README.md"]
    NL4["Health Verification"] --> Code4[".verify/"]

    sub-1["Natural Language Space"]
    sub-2["Code Entity Space"]
```
*Sources: `contributing.md:1-19` [contributing.md](), `data.json:1-5` [data.json]()*

## Core Components

The architecture relies on several interconnected layers:
* **Canonical Registry (`data.json`)**: Contains structured metadata for every provider, including base URLs, authentication types, supported models, context windows, max output tokens, modalities, and explicit rate limits [data.json:1-47].
* **Documentation Pipeline**: Automatically compiles the JSON registry into a clean, human-readable markdown catalog (`README.md`), preventing manual drift [README.md:36-121, contributing.md:5-8].
* **Verification Harness**: Automated scripts that test connectivity and model responses against provider endpoints using environment configurations.
* **Agent Integration (`SKILL.md`)**: Structured skill definitions that allow AI agents to parse the repository data and select appropriate free-tier endpoints dynamically.

Sources: `README.md:1-35` [README.md](), `data.json:1-12` [data.json](), `contributing.md:1-8` [contributing.md]()

---

