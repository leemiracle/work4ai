<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 6 Interventions & Human-in-the-Loop · fetched 2026-11-13 -->

# Interventions & Human-in-the-Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/interventions/__init__.py](strands-py/src/strands/interventions/__init__.py)
- [strands-py/src/strands/interventions/actions.py](strands-py/src/strands/interventions/actions.py)
- [strands-py/src/strands/interventions/handler.py](strands-py/src/strands/interventions/handler.py)
- [strands-py/src/strands/interventions/registry.py](strands-py/src/strands/interventions/registry.py)
- [strands-py/tests/strands/interventions/__init__.py](strands-py/tests/strands/interventions/__init__.py)
- [strands-py/tests/strands/interventions/test_actions.py](strands-py/tests/strands/interventions/test_actions.py)
- [strands-py/tests/strands/interventions/test_registry.py](strands-py/tests/strands/interventions/test_registry.py)
- [strands-ts/src/interventions/__tests__/handler.test.ts](strands-ts/src/interventions/__tests__/handler.test.ts)
- [strands-ts/src/interventions/__tests__/registry.test.ts](strands-ts/src/interventions/__tests__/registry.test.ts)
- [strands-ts/src/interventions/actions.ts](strands-ts/src/interventions/actions.ts)
- [strands-ts/src/interventions/handler.ts](strands-ts/src/interventions/handler.ts)
- [strands-ts/src/interventions/index.ts](strands-ts/src/interventions/index.ts)
- [strands-ts/src/interventions/registry.ts](strands-ts/src/interventions/registry.ts)
- [strands-ts/src/types/lifecycle-observer.ts](strands-ts/src/types/lifecycle-observer.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts](strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts](strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts](strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts)
- [strands-ts/src/vended-interventions/steering/handlers/handler.ts](strands-ts/src/vended-interventions/steering/handlers/handler.ts)

</details>



The intervention system provides a composable control layer for agents, offering a typed action model for policy enforcement, guardrails, authorization, and steering. Unlike raw hooks that mutate event objects directly, intervention handlers return explicit decisions—such as `Proceed`, `Deny`, or `Confirm`—that the framework applies with well-defined semantics like automatic short-circuiting and feedback accumulation [strands-py/src/strands/interventions/registry.py:1-6]().

### System Architecture

The intervention system bridges the "Natural Language Space" of model intent and guidance with the "Code Entity Space" of the agent's execution loop. The `InterventionRegistry` acts as the central dispatcher, translating high-level actions into low-level hook callbacks using specific execution orders like `HookOrder.INTERVENTION_INPUT` and `HookOrder.INTERVENTION_OUTPUT` [strands-ts/src/interventions/registry.ts:50-76](), [strands-py/src/strands/interventions/registry.py:65-95]().

**Diagram: Intervention Lifecycle and Space Mapping**

```mermaid
graph TD
    subgraph "Natural LanguageSpace"
        G[""Guide the model to use a professional tone""]
        C[""Ask the human for permission""]
        D[""Deny access to production database""]
    end

    subgraph "CodeEntitySpace"
        IH[""InterventionHandler""]
        IR[""InterventionRegistry""]
        ACT[""InterventionAction (Proceed, Deny, Guide, Confirm, Transform)""]
        HOOK[""HookRegistry (INTERVENTION_INPUT / INTERVENTION_OUTPUT)""]
    end

    G --> IH
    C --> IH
    D --> IH
    IH -->|returns| ACT
    ACT --> IR
    IR -->|registers| HOOK
```
Sources: [strands-ts/src/interventions/handler.ts:1-67](), [strands-py/src/strands/interventions/handler.py:43-68](), [strands-py/src/strands/interventions/registry.py:65-95]()

---

### Intervention Framework

The framework is built around the `InterventionHandler` base class, which defines primary lifecycle moments where logic can be injected [strands-py/src/strands/interventions/handler.py:81-107](). Handlers evaluate in registration order, supporting short-circuiting on `Deny` and `OnError` policies (`throw`, `proceed`, or `deny`) to govern behavior if a handler crashes [strands-py/src/strands/interventions/handler.py:32-40](), [strands-py/src/strands/interventions/registry.py:113-115]().

For deep technical details on `InterventionHandler` hooks, the `InterventionRegistry` dispatch lifecycle, intervention actions (`Proceed`, `Deny`, `Guide`, `Confirm`, `Transform`), `OnError` policies, and `LifecycleObserver`, see [Intervention Framework](#6.1).

Sources: [strands-py/src/strands/interventions/handler.py:32-107](), [strands-py/src/strands/interventions/registry.py:65-115](), [strands-ts/src/interventions/handler.ts:19-67]()

---

### HITL & Steering Interventions

Human-in-the-Loop (HITL) interventions gate agent execution behind human approval using the `Confirm` action and the SDK's interrupt/resume mechanism [strands-py/src/strands/interventions/registry.py:131-141](). Steering interventions provide contextual guidance via `LLMSteeringHandler`, utilizing tool ledgers and steering contexts to keep agents aligned with their goals [site/src/content/docs/user-guide/concepts/agents/interventions/steering.mdx:13-13]().

For details on the vended HITL classifier, confirm/resume flows, LLM steering handlers, and tool ledgers, see [HITL & Steering Interventions](#6.2).

Sources: [strands-py/src/strands/interventions/registry.py:131-141](), [strands-ts/src/interventions/registry.ts:100-136](), [site/src/content/docs/user-guide/concepts/agents/interventions/human-in-the-loop.mdx:13-30]()

---

### Cedar Policy Intervention

The Cedar policy intervention integrates Cedar authorization into the agent harness. It provides automatic schema generation from tool definitions, evaluates fine-grained authorization policies over tool calls and arguments, and is validated through comprehensive integration tests.

For details on schema generation, policy evaluation, and test suites, see [Cedar Policy Intervention](#6.3).

Sources: [strands-py/src/strands/interventions/handler.py:43-68](), [strands-ts/src/interventions/handler.ts:22-41]()

---

