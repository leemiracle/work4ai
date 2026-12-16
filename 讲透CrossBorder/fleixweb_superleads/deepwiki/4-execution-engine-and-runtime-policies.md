<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 4 Execution Engine and Runtime Policies · fetched 2026-11-17 -->

# Execution Engine and Runtime Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL-WINDOWS.md](INSTALL-WINDOWS.md)
- [docs/INSTALL-AND-UPDATE.en.md](docs/INSTALL-AND-UPDATE.en.md)
- [docs/INSTALL-AND-UPDATE.md](docs/INSTALL-AND-UPDATE.md)
- [plugins/superleads/scripts/preflight_capabilities.py](plugins/superleads/scripts/preflight_capabilities.py)
- [plugins/superleads/skills/using-superleads/SKILL.md](plugins/superleads/skills/using-superleads/SKILL.md)
- [requirements.txt](requirements.txt)
- [scripts/preflight_capabilities.py](scripts/preflight_capabilities.py)
- [scripts/route_superleads_intake.py](scripts/route_superleads_intake.py)
- [scripts/superleads_execution_state.py](scripts/superleads_execution_state.py)
- [shared/policies/platform-adapters.md](shared/policies/platform-adapters.md)
- [shared/policies/tool-capability-policy.md](shared/policies/tool-capability-policy.md)
- [shared/references/default-discovery-reference.md](shared/references/default-discovery-reference.md)
- [tests/test_preflight_capabilities.py](tests/test_preflight_capabilities.py)
- [tests/test_superleads_execution_state.py](tests/test_superleads_execution_state.py)
- [tests/test_superleads_task_modes.py](tests/test_superleads_task_modes.py)

</details>



The Execution Engine and Runtime Policies serve as the run-time machinery for Superleads. They govern how host capabilities are preflighted, how execution state and budgets are bounded across query groups and source caches, and how platform adapters mediate between host environments and deterministic scripts. 

For full technical specifications, see the child pages:
- [Capability Preflight and Platform Adapters](#4.1)
- [Execution State and Budgets](#4.2)
- [No-Script Fallback and Artifact Delivery Ladder](#4.3)

---

## 4.1 Capability Preflight and Platform Adapters

Capability preflight evaluates the current runtime host to determine whether required operations—such as `search.web`, `source.open`, `browser.render`, or `document.extract`—are exposed and healthy. Platform adapters (`platform-adapters.md`) map host-specific tools (such as Codex `web__run` or ChatGPT Desktop built-in browsing) to Superleads canonical capabilities. If prerequisite capabilities are missing or permanently unavailable, formal research routes are blocked with explicit diagnostic states, preventing ungrounded speculation or fabricated facts.

```mermaid
title "Capability Preflight Natural Language to Code Entity Space"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["\"Can we run formal research?\""]
        NL2["\"Is web search available?\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PC["scripts/preflight_capabilities.py:preflight()"]
        SC["_superleads_common.py:adapter_reports_from_run()"]
        TP["shared/policies/tool-capability-policy.md"]
        PA["shared/policies/platform-adapters.md"]
    end

    NL1 --> PC
    NL2 --> PC
    PC --> SC
    PC --> TP
    PC --> PA
```
Sources: `scripts/preflight_capabilities.py:18-74` [scripts/preflight_capabilities.py:18-74](), `shared/policies/tool-capability-policy.md:1-48` [shared/policies/tool-capability-policy.md:1-48](), `shared/policies/platform-adapters.md:1-20` [shared/policies/platform-adapters.md:1-20]()

For detailed specifications on adapter error recovery, concrete tool mapping, and capability matrix rules, see [Capability Preflight and Platform Adapters](#4.1).

---

## 4.2 Execution State and Budgets

Execution state (`superleads_execution_state.py`) provides a bounded, serializable record of active research runs, query groups, URL canonicalization, and source caches. It enforces tool-call budgets (such as L2 limits), tracks milestone timings, manages checkpoints, and orchestrates non-blocking progression menus. It works alongside `superleads_task_modes.py` to maintain consistent execution boundaries without side effects during intake routing.

```mermaid
title "Execution State Natural Language to Code Entity Space"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLS1["\"Track opened sources in this run\""]
        NLS2["\"Enforce maximum tool call budget\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ES["scripts/superleads_execution_state.py:create_execution_state()"]
        NR["scripts/superleads_execution_state.py:normalize_run_url()"]
        AO["scripts/superleads_execution_state.py:add_opened_source()"]
        TS["tests/test_superleads_execution_state.py:SuperleadsExecutionStateTest"]
    end

    NLS1 --> ES
    NLS2 --> ES
    ES --> NR
    ES --> AO
    AO --> TS
```
Sources: `scripts/superleads_execution_state.py:34-158` [scripts/superleads_execution_state.py:34-158](), `tests/test_superleads_execution_state.py:34-73` [tests/test_superleads_execution_state.py:34-73]()

For details on query group status states, cache deduplication rules, and budget limits, see [Execution State and Budgets](#4.2).

---

## 4.3 No-Script Fallback and Artifact Delivery Ladder

When deterministic Python scripts (`scripts/*.py`) are unavailable due to environment constraints or missing dependencies (`jsonschema`, `openpyxl`), Superleads falls back to a strict no-script delivery path. It uses an artifact-directory ladder—progressing from `SUPERLEADS_SESSION_ARTIFACT_DIR` to the workspace root, and finally to chat-only presentation—while attaching appropriate disclaimer markers like `"本环境未运行确定性校验"`.

```mermaid
title "Artifact Delivery Natural Language to Code Entity Space"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ND1["\"Where should output files be written?\""]
        ND2["\"Fallback when Python dependencies are missing\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PF["scripts/preflight_capabilities.py:resolve_session_artifact_dir()"]
        NS["shared/references/no-script-delivery-contract.md"]
        IU["docs/INSTALL-AND-UPDATE.md"]
    end

    ND1 --> PF
    ND2 --> NS
    PF --> IU
```
Sources: `scripts/preflight_capabilities.py:28-74` [scripts/preflight_capabilities.py:28-74](), `docs/INSTALL-AND-UPDATE.md:63-68` [docs/INSTALL-AND-UPDATE.md:63-68](), `shared/references/default-discovery-reference.md:85-102` [shared/references/default-discovery-reference.md:85-102]()

For detailed export fallback behaviors and directory priority rules, see [No-Script Fallback and Artifact Delivery Ladder](#4.3).

---

