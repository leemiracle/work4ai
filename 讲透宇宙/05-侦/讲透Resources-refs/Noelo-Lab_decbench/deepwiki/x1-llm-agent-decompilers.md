<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · extra page LLM Agent Decompilers · fetched 2026-11-16 -->

# LLM Agent Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [decbench/decompilers/llm_dec.py](decbench/decompilers/llm_dec.py)
- [decbench/rendering/content/pricing.toml](decbench/rendering/content/pricing.toml)
- [decbench/scoring/cost.py](decbench/scoring/cost.py)
- [docker/llm-agents.Dockerfile](docker/llm-agents.Dockerfile)
- [docs/agents.md](docs/agents.md)
- [site/distance/index.html](site/distance/index.html)
- [tests/test_cost.py](tests/test_cost.py)
- [tests/test_llm_decompilers.py](tests/test_llm_decompilers.py)

</details>



### Purpose and Scope
This document details the architecture, execution harness, token accounting, and pricing models for LLM coding agents (such as Codex, Claude Code, and Kimi Code) operating as decompilers within DecBench. Unlike traditional static analysis decompilers (e.g., Ghidra or IDA Pro), LLM agents perform manual, prompt-driven source code reconstruction under strict tool policies.

Sources: `[decbench/decompilers/llm_dec.py:1-7]`, `[decbench/scoring/cost.py:1-24]()`

---

## 1. Agent Backends and Class Hierarchy

DecBench implements concrete subclasses of the base decompiler abstraction for each supported LLM coding agent. These are registered in the global decompiler registry using string specifiers that support version pinning (e.g., `codex@gpt-5.6-sol` or `kimi-code@kimi-code/k3`).

```mermaid
graph TD
    subclass1["CodexDecompiler"] -->|inherits| base["Decompiler"]
    subclass2["ClaudeCodeDecompiler"] -->|inherits| base
    subclass3["KimiCodeDecompiler"] -->|inherits| base
    registry["DecompilerRegistry"] -->|registers| subclass1
    registry -->|registers| subclass2
    registry -->|registers| subclass3
    spec["DecompilerRegistry.get(codex@gpt-5.6-sol)"] -->|resolves| subclass1
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping agent conceptual roles to `decbench/decompilers/llm_dec.py` classes and registration functions.*

Sources: `[decbench/decompilers/llm_dec.py:25-41]`, `[tests/test_llm_decompilers.py:25-39]`, `[tests/test_llm_decompilers.py:90-132]()`

---

## 2. Prompt-and-Run Harness & Hard Tool Policy

The execution harness forces agents to act as manual reverse engineers rather than automated decompiler frontends. This is enforced via `LLM_DECOMPILE_PROMPT`, which explicitly bans automated decompilers (such as Ghidra, Hex-Rays, Binary Ninja, and angr) while permitting basic inspection binaries (`objdump`, `readelf`, `nm`, `strings`, `xxd`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        prompt["LLM Decompilation Prompt"]
        policy["Hard Tool Policy (No Decompilers Allowed)"]
    end
    
    subgraph "Code Entity Space"
        engine["CodexDecompiler._decompile_one"] -->|invokes| cli["Container or Host CLI"]
        cli -->|produces| artifacts["decompiled.c & address_lines.json"]
        artifacts -->|validated by| validator["_read_address_lines"]
        validator -->|returns| mapping["list[LineMapping]"]
    end

    prompt --> engine
    policy --> engine

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Flow from the static prompt policy down to code entity validation routines in `decbench/decompilers/llm_dec.py`.*

The parsing utilities validate structural outputs. `_read_address_lines` parses generated JSON mappings between virtual instruction addresses and 1-based C line numbers, ensuring they map cleanly to valid ELF text regions.

Sources: `[decbench/decompilers/llm_dec.py:50-145]`, `[tests/test_llm_decompilers.py:41-88]()`

---

## 3. Token & Cost Accounting

LLM agent telemetry tracks token consumption across different usage axes (uncached input, cached input, cache creation, and output). The `decbench/scoring/cost.py` module scans session logs and trace markdown files to assemble usage metrics into `FunctionData.cost_info` records.

Session JSONL files use distinct log schemas depending on the backend provider:
* **Claude Code**: Sums token usages across all records where `type == "assistant"`. Handles ephemeral caching write breakdowns (`cache_creation` and `cache_creation_input_tokens`).
* **Codex**: Extracts cumulative totals from the final `payload.type == "token_count"` ledger entry.

Sources: `[decbench/scoring/cost.py:10-24]`, `[decbench/scoring/cost.py:133-165]`, `[tests/test_cost.py:53-132]()`

---

## 4. Pricing Tables & Render-Time Valuation

DecBench decouples raw usage facts from monetary cost calculations. Token counts are gathered during benchmark runs, while pricing specifications are maintained separately in `decbench/rendering/content/pricing.toml`. Valuation occurs at render time (`decbench.rendering.aggregate._cost_block`), meaning price adjustments do not require benchmark re-execution or re-scanning.

| Model Name | Input ($ / MTok) | Cached Input ($ / MTok) | Cache Write ($ / MTok) | Output ($ / MTok) |
| :--- | :--- | :--- | :--- | :--- |
| `claude-opus-4-8` | $5.00 | $0.50 | $10.00 | $25.00 |
| `gpt-5.6-sol` | $4.00 | $0.40 | $5.00 | $20.00 |
| `gpt-6-astra` | $10.00 | $1.00 | $12.50 | $50.00 |

Models lacking pricing entries (or explicitly zeroed out) are treated as unpriced (`ModelPricing.is_priced == false`) and render as `n/a` to prevent inaccurate cost representations.

Sources: `[decbench/rendering/content/pricing.toml:1-50]`, `[decbench/scoring/cost.py:1-9]()`

---

