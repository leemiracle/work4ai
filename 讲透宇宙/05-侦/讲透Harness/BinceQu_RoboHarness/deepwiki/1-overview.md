<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



RoboHarness is a training-free embodied control framework designed for Large Language Model (LLM) agents operating within complex simulation environments such as BEHAVIOR-1K [README.md:23-31] and RoboDojo [README.md:61-64]. By combining visual 2D clicks, optical-flow tracking, depth back-projections, and geometric constraints [README.md:25-31], RoboHarness provides a structured control panel that enables language agents to perform precise robotic manipulation without requiring policy training or weight updates [README.md:25-31].

The repository is organized into distinct subdirectories separating agent harnesses, evaluation stacks, task specifications, configuration files, and utility scripts [README.md:44-55]. This overview page establishes the high-level architecture of RoboHarness and references specialized child pages for deep technical details.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["LLM Agent / Claude Code"] -->|"Visual Prompts & Tool Calls"| B["Embodied Control Panel"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["harness/v1/claude_code"]
        B --> D["harness/v2/"]
        C --> E["eval/runner/core.py"]
        D --> E
        E --> F["eval/behavior/behavior_interface"]
        E --> G["eval/robodojo/"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G default;
```
*Figure 1: High-level mapping from agent interaction to core execution modules.*

Sources: `README.md:23-55`, `CITATION.cff:1-35`

---

## 1.1. Getting Started and Installation

Setting up RoboHarness involves initializing submodules, executing automated installation scripts, partitioning Python virtual environments across subsystem boundaries, and supplying valid model endpoint environment variables [README.md:73-126]. The installation process relies on `scripts/setup.sh` to configure simulation dependencies, agent packages, and evaluation environments [README.md:101-103].

Users must configure a compliant model serving endpoint that supports image inputs, tool calling, and streaming responses (such as an Anthropic-compatible `/v1/messages` interface) [README.md:104-111]. Environment variables such as `ROBOHARNESS_MODEL_URL`, `ROBOHARNESS_MODEL`, and `ANTHROPIC_API_KEY` govern the connection to the inference backend [README.md:115-120]. Session configurations and local paths are managed via `.local/session-config.json` or custom paths specified by `ROBOHARNESS_SESSION_CONFIG` [README.md:133-147].

For comprehensive instructions on prerequisite toolchains, virtual environment splits (interface, agent, and evaluator), dataset acquisition, and troubleshooting connection errors, see [Getting Started and Installation](#1.1).

Sources: `README.md:73-147`, `README.zh-CN.md:133-153`

---

## 1.2. Configuration Reference

RoboHarness relies on a set of declarative JSON configuration files located in the `configs/` directory to parameterize execution environments, perception stacks, robot assets, and evaluator sources [README.md:53]. Core configuration artifacts include `configs/example.json` and `configs/v2.example.json` for base deployment templates, `configs/perception.json` for vision and tracking parameters, `configs/robot_asset.json` for kinematic structures, and `configs/evaluator-sources.json` for benchmark endpoints [README.md:53].

Local deployments typically copy these templates into `configs/local.json` or session-specific configuration files to override default paths, GPU allocations, and port assignments without modifying tracked template files [README.md:84].

```mermaid
graph TD
    subgraph ConfigurationSpace ["Configuration Space"]
        T1["configs/example.json"] -->|Overrides| LC["configs/local.json"]
        T2["configs/v2.example.json"] -->|Overrides| LC
        P["configs/perception.json"] -->|Loaded By| E["eval/runner/"]
        R["configs/robot_asset.json"] -->|Loaded By| E
        S["configs/evaluator-sources.json"] -->|Loaded By| E
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class T1,T2,P,R,S,LC,E default;
```
*Figure 2: Configuration file dependency and override hierarchy.*

For a detailed breakdown of each configuration schema, parameter descriptions, and local override mechanics, see [Configuration Reference](#1.2).

Sources: `README.md:53`, `README.md:84`

---

## 1.3. Repository Conventions and Contributing

The RoboHarness codebase adheres to strict contribution workflows, automated linting and testing checks, and standardized repository metadata conventions [README.md:44-55]. Git metadata files such as `.gitattributes`, `.gitignore`, `.gitmodules`, and `.mailmap` ensure correct handling of submodules (such as the pinned BEHAVIOR submodule at `BEHAVIOR/`) [README.md:51, README.md:65] and line-ending normalizations across operating systems.

Validation scripts and test suites verify code correctness and adherence to paper reproduction standards before changes are merged. Third-party licenses and code acknowledgments are maintained under project citation and licensing files (`CITATION.cff`, `LICENSE`) [CITATION.cff:1-35, LICENSE:1-23].

For information on the contribution lifecycle, test commands, check scripts, and repository metadata guidelines, see [Repository Conventions and Contributing](#1.3).

Sources: `CITATION.cff:1-35`, `LICENSE:1-23`, `README.md:44-65`

---

