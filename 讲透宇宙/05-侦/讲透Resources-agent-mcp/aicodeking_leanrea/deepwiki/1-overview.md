<!-- source: DeepWiki mcp.deepwiki.com · repo aicodeking/leanrea · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench/BENCHMARK.md](bench/BENCHMARK.md)
- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



leanrea is a lightweight, 8 KB reverse-engineering skill (`leanrea/SKILL.md`) designed to replace heavy Model Context Protocol (MCP) tool servers like REA (Reverse Engineer Anything) [README.md:1-6]. Instead of provisioning hundreds of specialized MCP tools that bloat context windows and increase token costs, leanrea provides the agent with direct, highly-optimized CLI command recipes and evidence discipline rules [README.md:5-12, leanrea/SKILL.md:1-19]. The agent leverages standard local shell tools (such as `file`, `otool`, `nm`, `asar`, and `rg`) to inspect binaries, web bundles, and packages directly [README.md:5-6].

Sources: [README.md:1-13](), [leanrea/SKILL.md:1-19]()

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]
    sub0 --> sub1
    
    sub0 --- A["User Prompt '/leanrea'"]
    sub1 --- B["leanrea/SKILL.md"]
    sub1 --- C["bench/run_all.sh"]
    
    A -->|"Invokes Skill"| B
    B -->|"Executes Local Shell via Bash"| D["System CLI Tools (otool, asar, rg)"]
    C -->|"Orchestrates Matrix"| E["bench/run.py"]

    style sub0 fill:none,stroke:none
    style sub1 fill:none,stroke:none
```
Sources: [README.md:5-74](), [leanrea/SKILL.md:1-30](), [bench/BENCHMARK.md:79]()

## Headline Benchmark Results

Evaluated via Claude Code headless (`claude -p`) using Sonnet 5.5 on macOS arm64 across 4 reverse-engineering tasks (`electron`, `native`, `go`, `deep`), leanrea achieves parity or superiority in accuracy while radically reducing resource consumption compared to the full REA MCP server [README.md:14-24, bench/BENCHMARK.md:1-15].

| Arm | Total Wall Time | Cost | Turns | Tokens | Score |
|---|---|---|---|---|---|
| **leanrea** | **388 s** | **$2.17** | **55** | **2.40 M** | 74/75 [README.md:20] |
| no skill | 479 s | $2.21 | 81 | 3.11 M | 67/75 [README.md:21] |
| REA (MCP + skill) | 627 s | $3.36 | 124 | 5.93 M | 75/75 [README.md:22] |

Compared to REA, leanrea achieves **38% less wall time, 35% lower cost, 56% fewer turns, and 60% fewer tokens** at equivalent task accuracy [README.md:24]. Furthermore, context overhead telemetry indicates that loading REA's 207 MCP tools inflates context windows up to `400.7k tokens` ($1.60), whereas leanrea's single skill file maintains a lean footprint of `34.5k tokens` ($0.09) [README.md:7-13, bench/BENCHMARK.md:55-65].

Sources: [README.md:14-41](), [bench/BENCHMARK.md:1-74]()

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]
    sub0 --> sub1

    sub0 --- F["High-Level Evaluation Task"]
    sub1 --- G["bench/tasks.json"]
    sub1 --- H["bench/results/final.jsonl"]

    F -->|"Executes Matrix"| G
    G -->|"Logs Telemetry"| H
    H -->|"Measures Efficiency"| I["leanrea vs REA MCP"]

    style sub0 fill:none,stroke:none
    style sub1 fill:none,stroke:none
```
Sources: [README.md:16-24](), [bench/BENCHMARK.md:10-40](), [bench/results/final.jsonl]()

## Goals and Repository Layout

The repository is structured to provide both the standalone skill definition and a rigorous benchmarking framework [README.md:1-6, README.md:97-106]. 

- `leanrea/`: Contains the primary standalone skill package (`leanrea/SKILL.md`) that can be integrated into any agent supporting skills [README.md:9, README.md:64-70].
- `bench/`: Contains the end-to-end benchmark suite, including setup scripts (`bench/setup.sh`), run orchestration (`bench/run_all.sh`, `bench/run.py`), task definitions (`bench/tasks.json`), context probes (`bench/ctx.sh`), and raw metric outputs (`bench/results/final.jsonl`) [README.md:97-108, bench/BENCHMARK.md:79-80].

Sources: [README.md:1-13](), [README.md:97-108]()

## Child Pages

For detailed information regarding installation workflows, repository structure, and operational mechanics, please refer to the child pages:

- **[Installation and Usage](#1.1)** — Covers installation via `npx skills add aicodeking/leanrea`, global and agent-specific CLI flags, manual copying to `~/.claude/skills`, updating mechanisms, and invoking `/leanrea` within chat sessions [README.md:48-74].
- **[Repository Layout and Licensing](#1.2)** — Covers file distributions across `leanrea/` and `bench/`, ignored local working directories (`bench/work/`, `bench/rea_tools.json`, `__pycache__`), and MIT license terms [README.md:110-113].

Sources: [README.md:48-74](), [README.md:110-113]()

---

