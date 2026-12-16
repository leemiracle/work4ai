<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 7 Agentic and Reasoning RL · fetched 2026-11-13 -->

# Agentic and Reasoning RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [examples/agent/searchr1/train.py](examples/agent/searchr1/train.py)
- [rlinf/agents/searchr1/searchr1_agent_loop.py](rlinf/agents/searchr1/searchr1_agent_loop.py)
- [rlinf/runners/agent_runner.py](rlinf/runners/agent_runner.py)
- [rlinf/runners/reasoning_runner.py](rlinf/runners/reasoning_runner.py)
- [rlinf/workers/agent/agent_loop.py](rlinf/workers/agent/agent_loop.py)

</details>



This page provides a high-level overview of the agentic and reasoning reinforcement learning infrastructure in RLinf. It covers multi-turn agentic execution loops, complex reasoning benchmarks, tool-augmented workflows, multi-agent coordination architectures, and integrations with frameworks like AgentLightning.

As a parent page, this section introduces the core concepts and links to detailed child pages:
- [Agentic Training Pipeline](#7.1) — ReasoningRunner, AgentRunner, agent loops, critic-actor coordination, reward computation
- [Reasoning Tasks and Workflows](#7.2) — SearchR1, rStar2, math reasoning, VQA, online coding RL, AgentLightning Calc-X, tool servers, evaluation
- [Multi-Agent Systems](#7.3) — WideSeek-R1 multi-agent training, MA Megatron actor, coordination, AgentLightning integration

---

## 7.1. Agentic Training Pipeline

The agentic training pipeline manages multi-turn interaction loops, asynchronous trajectory rollout generation, and parameter synchronization between inference engines and distributed training actors. Specialized runners such as `ReasoningRunner` [rlinf/runners/reasoning_runner.py:54-56]() and `AgentRunner` [rlinf/runners/agent_runner.py:43-60]() coordinate trajectory collection, model updates, and multi-turn message handling. Within this architecture, the `AgentLoopWorker` processes sequential queries, handles multi-turn LLM generation, and executes stateful or stateless tool calls via communication channels [rlinf/workers/agent/agent_loop.py:82-88]().

For detailed technical specifications on runner architectures, worker initialization, and execution loops, see [Agentic Training Pipeline](#7.1).

**Diagram: Agentic Training Pipeline Component Mapping**

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        PromptDataset["PromptDataset"] --> AgentRunner["AgentRunner"]
        AgentRunner --> SGLangWorker["SGLangWorker"]
    end

    subgraph CodeEntitySpace
        SGLangWorker --> AgentLoopWorker["AgentLoopWorker"]
        AgentLoopWorker --> MegatronActor["MegatronActor"]
    end
```
Sources: `[rlinf/runners/agent_runner.py:43-60]()`, `[rlinf/runners/reasoning_runner.py:54-56]`, `[rlinf/workers/agent/agent_loop.py:82-88]()`

---

## 7.2. Reasoning Tasks and Workflows

RLinf supports a broad spectrum of reasoning and agentic tasks. These span advanced mathematical reasoning, vision-language question answering (VQA) on geometric problems, online code completion reinforcement learning, web-search tool invocation via Search-R1 [examples/agent/searchr1/train.py:38-147](), Python-tool assisted reasoning via rStar2, and AgentLightning Calc-X integrations. 

These workflows combine modular dataset definitions, specialized tool workers such as `SearchToolWorker` [examples/agent/searchr1/train.py:21-21](), and domain-specific validation checks implemented in agent loops like `Searchr1AgentLoopWorker` [rlinf/agents/searchr1/searchr1_agent_loop.py:32-35]() to optimize multi-turn reasoning traces and response correctness.

For comprehensive documentation on supported tasks, configuration files, and evaluation scripts, see [Reasoning Tasks and Workflows](#7.2).

**Diagram: Reasoning Task Execution Flow**

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        TaskPrompt["TaskPrompt"] --> ReasoningRunner["ReasoningRunner"]
        ReasoningRunner --> SGLangRolloutWorker["SGLangRolloutWorker"]
    end

    subgraph CodeEntitySpace
        SGLangRolloutWorker --> Searchr1AgentLoopWorker["Searchr1AgentLoopWorker"]
        Searchr1AgentLoopWorker --> MegatronActor["MegatronActor"]
        MegatronActor --> RewardModel["RewardWorker"]
    end
```
Sources: `[examples/agent/searchr1/train.py:21-147]()`, `[rlinf/agents/searchr1/searchr1_agent_loop.py:32-35]()`, `[rlinf/runners/reasoning_runner.py:54-56]()`

---

## 7.3. Multi-Agent Systems

Multi-agent training workflows in RLinf facilitate collaborative and competitive reasoning architectures such as WideSeek-R1 for broad information seeking and scalable document retrieval. The framework supplies specialized multi-agent actor workers such as `MAMegatronActor` [examples/agent/searchr1/train.py:32-32]() and `MAFSDPActor` [examples/agent/searchr1/train.py:31-31](), alongside decentralized communication mechanisms to scale across multi-node clusters using `AgentRunner` [rlinf/runners/agent_runner.py:43-60](). Furthermore, integration with the AgentLightning framework enables complex multi-agent execution graphs to be orchestrated natively alongside distributed reinforcement learning backends.

For comprehensive details on multi-agent training pipelines and cluster coordination, see [Multi-Agent Systems](#7.3).

**Diagram: Multi-Agent System Entity Mapping**

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        MultiAgentPrompt["MultiAgentPrompt"] --> WideSeekR1Agent["WideSeek-R1 Agent"]
        WideSeekR1Agent --> ToolWorker["ToolWorker"]
    end

    subgraph CodeEntitySpace
        ToolWorker --> AgentLoopWorker["AgentLoopWorker"]
        AgentLoopWorker --> MAMegatronActor["MAMegatronActor"]
        MAMegatronActor --> AgentRunner["AgentRunner"]
    end
```
Sources: `[examples/agent/searchr1/train.py:31-32]()`, `[rlinf/runners/agent_runner.py:43-60]()`, `[rlinf/workers/agent/agent_loop.py:82-88]()`

---

