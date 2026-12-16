<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · page 2 Agent Execution Model · fetched 2026-11-13 -->

# Agent Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [SKILL.md](SKILL.md)

</details>



This page provides an overview of the agent execution model for the mobile harness. It outlines session initialization, platform routing rules, the primary control interface via `mobilerun_core`, and the structured execution flow. 

For comprehensive details, refer to the following child pages:
- [Load Order and Platform Routing](#2.1)
- [Mobilerun Core Device API](#2.2)
- [Observe-Act-Verify Loop and Capability Checks](#2.3)

---

## 2.1 Load Order and Platform Routing

The agent session begins by following a strict ten-step load order defined in `AGENTS.md` [AGENTS.md:8-35](). Before executing any device interactions, the agent verifies the Python environment, resolves paths between `<harness-root>` and `<state-root>` [AGENTS.md:11-16](), and selects the appropriate target platform using keyword heuristics [AGENTS.md:48-56](). 

Selective file loading rules prevent unnecessary context consumption by ensuring only relevant platform guides, app cards, and recovery documents are read [AGENTS.md:26-34]().

Title: Natural Language to Code Routing Model
```mermaid
graph TD
    "NaturalLanguageTask" -->|"Mentions ADB/Portal"| "PlatformHeuristics"
    "PlatformHeuristics" -->|"Android Routing"| "AGENTSLoadOrder"
    "AGENTSLoadOrder" -->|"Import Check"| "MobilerunCoreModule["mobilerun_core.Mobilerun"]"
    "AGENTSLoadOrder" -->|"App Resolution"| "AppCardFile["apps/android/<package>/CARD.md"]"
    "AGENTSLoadOrder" -->|"State Override"| "LocalAppCard["<state-root>/local/apps/"]"
```
Sources: `AGENTS.md:8-57`, `SKILL.md:24-36`

For detailed information on the ten-step sequence, keyword rules, and selective file loading, see [Load Order and Platform Routing](#2.1).

---

## 2.2 Mobilerun Core Device API

Normal device control is strictly standardized through `mobilerun_core.Mobilerun` [AGENTS.md:5](), [SKILL.md:26-30](). Rather than interacting with low-level local drivers directly during routine agent tasks [AGENTS.md:6](), the harness abstracts cloud devices, ADB+Portal configurations, and local HTTP backends behind a unified Python API. 

The `Mobilerun` class exposes device methods for connection management, UI tree inspection, screenshots, application launching, node querying, interaction actions (tapping, scrolling, typing), and capability validation [2.2]().

Sources: `AGENTS.md:5-7`, `SKILL.md:26-37`

For detailed method signatures, parameter descriptions, and backend support matrices, see [Mobilerun Core Device API](#2.2).

---

## 2.3 Observe-Act-Verify Loop and Capability Checks

Device interactions follow a mandatory execution cycle known as the Observe-Act-Verify (OAV) loop. Agents must inspect current UI states using tree observations, execute precise commands through the device API, and subsequently verify state transitions. This cycle integrates node-flag checks (such as detecting offscreen or hidden elements) and robust capability classifications to handle unsupported operations cleanly via standardized error codes [2.3]().

Title: Natural Language Task to Execution Loop
```mermaid
graph TD
    "AgentTaskGoal" -->|"Observe State"| "MobilerunUI["Mobilerun.ui() / screenshot()"]"
    "MobilerunUI" -->|"Evaluate Nodes"| "CapabilityCheck["Capability Classification & Flags"]"
    "CapabilityCheck" -->|"Execute Action"| "MobilerunAction["Mobilerun.tap_node() / type()"]"
    "MobilerunAction" -->|"Verify Result"| "StateVerification["Observe-Act-Verify Loop"]"
```
Sources: `AGENTS.md:42-44`, `SKILL.md:8-13`

For detailed breakdowns of the execution loop, node visibility flags, and capability error codes, see [Observe-Act-Verify Loop and Capability Checks](#2.3).

---

