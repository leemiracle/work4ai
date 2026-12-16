<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Agents, RAG and Prompt Engineering · fetched 2026-11-19 -->

# Agents, RAG and Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [14-agents/a-evolve/SKILL.md](14-agents/a-evolve/SKILL.md)
- [14-agents/a-evolve/references/README.md](14-agents/a-evolve/references/README.md)
- [14-agents/a-evolve/references/api.md](14-agents/a-evolve/references/api.md)
- [14-agents/a-evolve/references/architecture.md](14-agents/a-evolve/references/architecture.md)
- [14-agents/a-evolve/references/design-patterns.md](14-agents/a-evolve/references/design-patterns.md)
- [14-agents/a-evolve/references/examples.md](14-agents/a-evolve/references/examples.md)
- [14-agents/a-evolve/references/issues.md](14-agents/a-evolve/references/issues.md)
- [14-agents/a-evolve/references/releases.md](14-agents/a-evolve/references/releases.md)
- [14-agents/a-evolve/references/tutorials.md](14-agents/a-evolve/references/tutorials.md)
- [14-agents/langchain/SKILL.md](14-agents/langchain/SKILL.md)
- [14-agents/langchain/references/agents.md](14-agents/langchain/references/agents.md)
- [14-agents/langchain/references/integration.md](14-agents/langchain/references/integration.md)
- [14-agents/langchain/references/rag.md](14-agents/langchain/references/rag.md)
- [14-agents/llamaindex/SKILL.md](14-agents/llamaindex/SKILL.md)
- [14-agents/llamaindex/references/agents.md](14-agents/llamaindex/references/agents.md)
- [14-agents/llamaindex/references/data_connectors.md](14-agents/llamaindex/references/data_connectors.md)
- [14-agents/llamaindex/references/query_engines.md](14-agents/llamaindex/references/query_engines.md)
- [15-rag/chroma/SKILL.md](15-rag/chroma/SKILL.md)
- [15-rag/chroma/references/integration.md](15-rag/chroma/references/integration.md)
- [15-rag/faiss/SKILL.md](15-rag/faiss/SKILL.md)
- [15-rag/pinecone/SKILL.md](15-rag/pinecone/SKILL.md)
- [16-prompt-engineering/dspy/SKILL.md](16-prompt-engineering/dspy/SKILL.md)
- [16-prompt-engineering/dspy/references/examples.md](16-prompt-engineering/dspy/references/examples.md)
- [16-prompt-engineering/dspy/references/modules.md](16-prompt-engineering/dspy/references/modules.md)
- [16-prompt-engineering/dspy/references/optimizers.md](16-prompt-engineering/dspy/references/optimizers.md)
- [16-prompt-engineering/guidance/SKILL.md](16-prompt-engineering/guidance/SKILL.md)
- [16-prompt-engineering/guidance/references/backends.md](16-prompt-engineering/guidance/references/backends.md)
- [16-prompt-engineering/guidance/references/constraints.md](16-prompt-engineering/guidance/references/constraints.md)
- [16-prompt-engineering/guidance/references/examples.md](16-prompt-engineering/guidance/references/examples.md)
- [16-prompt-engineering/instructor/SKILL.md](16-prompt-engineering/instructor/SKILL.md)
- [16-prompt-engineering/instructor/references/examples.md](16-prompt-engineering/instructor/references/examples.md)
- [16-prompt-engineering/instructor/references/providers.md](16-prompt-engineering/instructor/references/providers.md)
- [16-prompt-engineering/outlines/SKILL.md](16-prompt-engineering/outlines/SKILL.md)
- [18-multimodal/clip/SKILL.md](18-multimodal/clip/SKILL.md)

</details>



This page provides a detailed overview of key frameworks and tools for building AI agents, Retrieval Augmented Generation (RAG) systems, and advanced prompt engineering techniques. It covers popular libraries like LangChain, LlamaIndex, CrewAI, AutoGPT, and A-Evolve for agent development; vector stores such as FAISS, Chroma, Qdrant, and Pinecone for RAG; and prompt engineering tools including DSPy, Guidance, Outlines, and Instructor for structured and optimized LLM interactions. The purpose is to explain their core functionalities, architectural patterns, and how they are used to create robust and performant AI applications.

## A-Evolve: Evolving AI Agents

A-Evolve is a universal infrastructure designed for automatically evolving and optimizing AI agents across any domain. It treats agent optimization as a file-system mutation problem, where all evolvable state (prompts, skills, memory, tools) resides as plain files in a workspace directory [14-agents/a-evolve/SKILL.md:5-9](). This approach makes every change human-readable, diffable, and rollbackable using Git versioning [14-agents/a-evolve/references/architecture.md:5-7]().

### Core Concepts

A-Evolve operates on three pluggable interfaces: `BaseAgent`, `BenchmarkAdapter`, and `EvolutionEngine` [14-agents/a-evolve/references/architecture.md:37-37]().

#### 1. The Agent Workspace

The `AgentWorkspace` (`agent_evolve.contract.workspace`) is the central component where all evolvable state is stored and managed [14-agents/a-evolve/references/releases.md:41-42](). It provides typed file I/O for various agent components [14-agents/a-evolve/references/releases.md:43-50]().

```
my-agent/
├── manifest.yaml          # Metadata + entrypoint
├── prompts/
│   ├── system.md          # Main system prompt (evolved)
│   └── fragments/         # Modular prompt pieces
├── skills/
│   └── skill-name/
│       └── SKILL.md       # Reusable procedure with frontmatter
├── memory/
│   ├── episodic.jsonl     # Lessons from failures
│   └── semantic.jsonl     # General knowledge
├── tools/
│   ├── registry.yaml      # Tool manifest
│   └── tool_name.py       # Tool implementations
└── evolution/             # Managed by engine (metrics, history)
```
Sources: [14-agents/a-evolve/SKILL.md:67-84]()

The `manifest.yaml` file defines the agent's entrypoint, which layers are evolvable, and the reload strategy [14-agents/a-evolve/references/architecture.md:133-148]().

#### 2. The Evolution Loop

The `EvolutionLoop` (`agent_evolve.engine.loop`) orchestrates the iterative process of agent improvement [14-agents/a-evolve/references/releases.md:36-37](). Each cycle involves:
1.  **Solve**: The agent processes a batch of tasks from the benchmark.
2.  **Observe**: The benchmark evaluates the agent's trajectories, providing feedback.
3.  **Snapshot**: Git commits the current state as "pre-evo-N".
4.  **Evolve**: The evolution engine mutates workspace files based on observations.
5.  **Snapshot**: Git commits the new state as "evo-N".
6.  **Record**: Logs cycle number, score, and engine metadata.
7.  **Reload**: The agent reinitializes from the evolved filesystem state.
8.  **Converge**: Checks for score plateau to determine if evolution should stop.
[14-agents/a-evolve/references/architecture.md:153-163]()

**Evolution Loop Data Flow**
```mermaid
graph TD
    A[Start Evolution] --> B{EvolutionLoop};
    B -- "For each cycle" --> C[SOLVE: agent.solve(task)];
    C --> D[OBSERVE: benchmark.evaluate(task, trajectory)];
    D --> E[SNAPSHOT: git commit "pre-evo-N"];
    E --> F[EVOLVE: engine.step(workspace, observations, history, trial)];
    F --> G[SNAPSHOT: git commit "evo-N"];
    G --> H[RECORD: Log cycle, score, metadata];
    H --> I[RELOAD: agent.reload_from_fs()];
    I --> J{CONVERGE: score plateau?};
    J -- "No" --> B;
    J -- "Yes" --> K[End Evolution];

    subgraph Agent Components
        C -- "Uses" --> Agent[BaseAgent];
        D -- "Uses" --> Benchmark[BenchmarkAdapter];
        F -- "Uses" --> Engine[EvolutionEngine];
        F -- "Mutates" --> Workspace[AgentWorkspace];
        I -- "Reads from" --> Workspace;
    end

    subgraph Data Types
        Task[Task]
        Trajectory[Trajectory]
        Feedback[Feedback]
        Observation[Observation]
        StepResult[StepResult]
        CycleRecord[CycleRecord]
        EvolutionResult[EvolutionResult]
    end

    C -- "Input: Task" --> Task;
    C -- "Output: Trajectory" --> Trajectory;
    D -- "Input: Task, Trajectory" --> Task;
    D -- "Input: Task, Trajectory" --> Trajectory;
    D -- "Output: Feedback" --> Feedback;
    D -- "Bundles into" --> Observation;
    F -- "Input: Workspace, Observations, History" --> Workspace;
    F -- "Input: Workspace, Observations, History" --> Observation;
    F -- "Output: StepResult" --> StepResult;
    H -- "Records" --> CycleRecord;
    K -- "Returns" --> EvolutionResult;
```
Sources: [14-agents/a-evolve/references/architecture.md:153-163](), [14-agents/a-evolve/references/api.md:48-134]()

#### 3. Pluggable Interfaces

*   **`BaseAgent`** (`agent_evolve.protocol.base_agent`): An abstract class for evolvable agents. Subclasses must implement `solve(task: Task) -> Trajectory` [14-agents/a-evolve/references/architecture.md:54-54](). It handles file system contract, memory management via `remember()`, skill access via `get_skill_content()`, and hot reloading with `reload_from_fs()` [14-agents/a-evolve/references/architecture.md:41-47]().
*   **`BenchmarkAdapter`** (`agent_evolve.benchmarks.base`): Defines how to get tasks and evaluate agent trajectories. It requires `get_tasks()` and `evaluate()` methods [14-agents/a-evolve/references/architecture.md:64-67]().
*   **`EvolutionEngine`** (`agent_evolve.engine.base`): Determines how to mutate the workspace. It implements `step()` to modify the `AgentWorkspace` based on `observations` and `history` [14-agents/a-evolve/references/architecture.md:85-88]().

### Workflow: Evolve an Existing Agent

To evolve an agent, you need an agent implementing `BaseAgent.solve()`, a benchmark implementing `BenchmarkAdapter`, and a seed workspace with `manifest.yaml` and `prompts/system.md` [14-agents/a-evolve/SKILL.md:125-129]().

```python
import agent_evolve as ae

config = ae.EvolveConfig(
    batch_size=10,
    max_cycles=20,
    evolve_prompts=True,
    evolve_skills=True,
    evolve_memory=True,
    evolver_model="us.anthropic.claude-opus-4-6-v1",
)

evolver = ae.Evolver(
    agent="./my-agent-workspace",
    benchmark="swe-verified",
    config=config,
)

results = evolver.run(cycles=10)
print(f"Final score: {results.final_score}")
```
Sources: [14-agents/a-evolve/SKILL.md:136-154]()

This process copies the seed workspace, runs evolution cycles, and returns an `EvolutionResult` [14-agents/a-evolve/references/README.md:122-125]().

### Design Patterns

A-Evolve promotes several design patterns for effective agent development:

*   **Verify-Fix Loop**: Agents run verification after each edit, fixing issues iteratively. This is used by SWE Agent [14-agents/a-evolve/references/design-patterns.md:8-10]().
*   **Hypothesis-First Exploration**: Agents form a hypothesis about the root cause before exploring the codebase, reducing exploration time [14-agents/a-evolve/references/design-patterns.md:60-63]().
*   **Skill Injection via System Prompt**: Evolved skills are injected into the LLM's system prompt, making knowledge available at inference time [14-agents/a-evolve/references/design-patterns.md:121-125]().
*   **Concurrent Timeout Enforcement**: Wraps solve logic in a timeout to prevent hanging on difficult tasks, used by Terminal Agent [14-agents/a-evolve/references/design-patterns.md:187-190]().

Sources: [14-agents/a-evolve/references/design-patterns.md]()

## LangChain

LangChain is a framework for developing applications powered by language models. It provides tools for chaining together different components to build complex LLM workflows, including agents and RAG systems.

### Key Components

*   **Models**: Integrates with various LLMs (e.g., OpenAI, Anthropic) and embedding models.
*   **Prompts**: Manages prompt templates and dynamic prompt generation.
*   **Chains**: Sequences of calls to LLMs or other utilities.
*   **Retrievers**: Fetches relevant documents from external sources for RAG.
*   **Agents**: LLMs that use tools to interact with their environment.
*   **Memory**: Persists state between turns of a conversation.

### RAG with LangChain

LangChain facilitates building RAG applications by combining retrievers with LLMs. A common pattern involves:
1.  **Loading documents**: From various sources (e.g., PDFs, websites).
2.  **Splitting documents**: Into smaller chunks for embedding.
3.  **Embedding chunks**: Using an embedding model.
4.  **Storing embeddings**: In a vector store.
5.  **Retrieving relevant chunks**: Based on a user query.
6.  **Generating response**: Passing retrieved chunks and query to an LLM.
[14-agents/langchain/references/rag.md]()

### Agents with LangChain

LangChain agents enable LLMs to perform actions by using tools. The agent decides which tool to use, observes the tool's output, and repeats until the task is complete.
[14-agents/langchain/references/agents.md]()

## LlamaIndex

LlamaIndex is a data framework for LLM applications, focusing on making it easy to ingest, structure, and access private or domain-specific data. It is particularly strong in RAG use cases.

### Core Modules

*   **Data Connectors**: Ingest data from various sources (APIs, databases, PDFs, etc.) into `Document` objects.
*   **Data Indexes**: Structure data for efficient retrieval. The most common is `VectorStoreIndex`.
*   **Query Engines**: Combine indexes with LLMs to answer queries over data.
*   **Agents**: LLMs that can reason over data and use tools.

### RAG with LlamaIndex

LlamaIndex simplifies the RAG pipeline:
1.  **Load data**: Using `SimpleDirectoryReader` or other data connectors.
2.  **Create index**: Build a `VectorStoreIndex` from the loaded documents.
3.  **Query engine**: Instantiate a `query_engine` from the index.
4.  **Query**: Ask questions, and the query engine retrieves relevant context and synthesizes an answer.
[14-agents/llamaindex/references/query_engines.md]()

### Agents with LlamaIndex

LlamaIndex agents can interact with various tools and data sources. They are built on top of query engines and can perform complex reasoning tasks.
[14-agents/llamaindex/references/agents.md]()

## Vector Stores

Vector stores are databases designed to store and query high-dimensional vectors, typically embeddings generated from text, images, or other data. They are crucial for RAG systems to efficiently find relevant information.

### FAISS

FAISS (Facebook AI Similarity Search) is a library for efficient similarity search and clustering of dense vectors. It is optimized for large datasets and provides various indexing structures for speed and memory efficiency.
[15-rag/faiss/SKILL.md]()

### Chroma

Chroma is an open-source embedding database that makes it easy to build LLM applications by providing a simple API for storing and querying embeddings. It supports various embedding models and can be run locally or in the cloud.
[15-rag/chroma/SKILL.md]()

### Qdrant

Qdrant is a vector similarity search engine that provides a production-ready service with a convenient API. It supports various data types, filtering, and advanced search capabilities.

### Pinecone

Pinecone is a managed vector database that offers high-performance similarity search for large-scale applications. It is designed for production use cases, providing scalability, reliability, and low latency.
[15-rag/pinecone/SKILL.md]()

## Prompt Engineering Tools

These tools help developers write, optimize, and enforce structure in prompts for LLMs.

### DSPy

DSPy (Declarative Self-improving Language Programs) is a framework for programming LLMs and optimizers. It allows developers to define programs declaratively using signatures and modules, then automatically optimize prompts and weights using data-driven methods.
[16-prompt-engineering/dspy/SKILL.md:14-21]()

#### Core Concepts

*   **Signatures**: Define the input-output behavior of an LLM call, acting as a declarative specification for a task [16-prompt-engineering/dspy/SKILL.md:89-90]().
*   **Modules**: Implement the logic for a signature. Examples include `dspy.Predict` for basic prediction, `dspy.ChainOfThought` for step-by-step reasoning, and `dspy.ReAct` for agent-like behavior with tools [16-prompt-engineering/dspy/SKILL.md:111-151]().
*   **Optimizers**: Automatically improve the performance of DSPy modules by generating better prompts or fine-tuning models. Examples include `BootstrapFewShot` for learning from examples and `MIPRO` for iterative prompt improvement [16-prompt-engineering/dspy/SKILL.md:164-205]().

**DSPy Program Flow**
```mermaid
graph TD
    A[Define Signature] --> B[Instantiate Module];
    B --> C[Prepare Training Data];
    C --> D[Define Metric];
    D --> E[Choose Optimizer];
    E --> F[Compile Module with Optimizer];
    F --> G[Use Optimized Module];

    subgraph Code Entities
        A_sig[dspy.Signature]
        B_mod[dspy.Predict, dspy.ChainOfThought, dspy.ReAct]
        C_data[dspy.Example]
        D_metric[validate_answer]
        E_opt[BootstrapFewShot, MIPRO]
        F_compile[optimizer.compile()]
        G_use[module(input)]
    end

    A -- "e.g., class QA(dspy.Signature):" --> A_sig;
    B -- "e.g., qa = dspy.Predict(QA)" --> B_mod;
    C -- "e.g., trainset = [dspy.Example(...)]" --> C_data;
    D -- "e.g., def validate_answer(...):" --> D_metric;
    E -- "e.g., optimizer = BootstrapFewShot(...)" --> E_opt;
    F -- "Calls" --> F_compile;
    G -- "Calls" --> G_use;
```
Sources: [16-prompt-engineering/dspy/SKILL.md:89-205]()

### Guidance

Guidance, from Microsoft Research, is a framework for controlling LLM output with regex and grammars. It guarantees valid JSON/XML/code generation, enforces structured formats, and builds multi-step workflows with Pythonic control flow.
[16-prompt-engineering/guidance/SKILL.md:3-7]()

#### Core Concepts

*   **Context Managers**: Use `system()`, `user()`, `assistant()` for chat-style interactions, ensuring clear role separation [16-prompt-engineering/guidance/SKILL.md:72-75]().
*   **Constrained Generation**: Enforces output patterns using regex or selection from a list of choices. This is achieved by converting regex to a grammar at the token level and filtering invalid tokens during generation [16-prompt-engineering/guidance/SKILL.md:103-108]().
*   **Token Healing**: Automatically adjusts token boundaries between prompt and generation to prevent awkward spacing issues [16-prompt-engineering/guidance/SKILL.md:170-174]().
*   **Grammar-Based Generation**: Allows defining complex structures using context-free grammars for outputs like nested JSON or programming language syntax [16-prompt-engineering/guidance/SKILL.md:187-197]().
*   **Guidance Functions**: Reusable generation patterns defined with the `@guidance` decorator [16-prompt-engineering/guidance/SKILL.md:219-224]().

### Outlines

Outlines, from dottxt.ai, is a library for structured text generation that guarantees valid JSON/XML/code structure. It uses Pydantic models for type-safe outputs and supports various local models (Transformers, vLLM, llama.cpp).
[16-prompt-engineering/outlines/SKILL.md:3-7]()

#### Core Concepts

*   **Constrained Token Sampling**: Outlines uses Finite State Machines (FSM) to constrain token generation at the logit level. It converts schemas (JSON/Pydantic/regex) to context-free grammars (CFG), then to FSMs, which filter invalid tokens during generation [16-prompt-engineering/outlines/SKILL.md:82-90](). This provides zero overhead and guaranteed validity.
*   **Structured Generators**: Provides specialized generators for different output types, including `outlines.generate.choice` for multiple-choice, `outlines.generate.json` for Pydantic models, `outlines.generate.regex` for regex patterns, and `outlines.generate.integer`/`float` for numeric types [16-prompt-engineering/outlines/SKILL.md:123-173]().
*   **Model Backends**: Supports Hugging Face Transformers, llama.cpp (GGUF models), vLLM for high-throughput, and basic OpenAI API integration [16-prompt-engineering/outlines/SKILL.md:184-229]().
*   **Pydantic Integration**: First-class support for Pydantic models, automatically translating them into JSON schemas for constrained generation [16-prompt-engineering/outlines/SKILL.md:232-248]().

### Instructor

Instructor is a library that enables LLMs to return structured data by using Pydantic models. It works by patching the OpenAI client (or compatible clients) to automatically retry and fix invalid outputs, ensuring the LLM adheres to the specified schema.

#### Key Features

*   **Pydantic Integration**: Define desired output schemas using Pydantic models.
*   **Automatic Retries**: If the LLM generates invalid JSON, Instructor automatically retries with a corrective prompt.
*   **Validation**: Ensures the output conforms to the Pydantic schema.
*   **Streaming**: Supports streaming structured outputs.
*   **Provider Agnostic**: Works with OpenAI, Anthropic, and other compatible LLM providers.

**Instructor Workflow**
```mermaid
graph TD
    A[Define Pydantic Model] --> B[Patch LLM Client];
    B --> C[Call LLM with response_model];
    C -- "LLM generates JSON" --> D{Is JSON valid?};
    D -- "Yes" --> E[Return Pydantic Object];
    D -- "No" --> F[Generate Correction Prompt];
    F --> C;
```
Sources: [16-prompt-engineering/instructor/SKILL.md]() (general concepts)

Sources:
- [14-agents/a-evolve/SKILL.md]()
- [14-agents/a-evolve/references/README.md]()
- [14-agents/a-evolve/references/api.md]()
- [14-agents/a-evolve/references/architecture.md]()
- [14-agents/a-evolve/references/design-patterns.md]()
- [14-agents/a-evolve/references/examples.md]()
- [14-agents/a-evolve/references/issues.md]()
- [14-agents/a-evolve/references/releases.md]()
- [14-agents/a-evolve/references/tutorials.md]()
- [14-agents/langchain/SKILL.md]()
- [14-agents/langchain/references/agents.md]()
- [14-agents/langchain/references/integration.md]()
- [14-agents/langchain/references/rag.md]()
- [14-agents/llamaindex/SKILL.md]()
- [14-agents/llamaindex/references/agents.md]()
- [14-agents/llamaindex/references/data_connectors.md]()
- [14-agents/llamaindex/references/query_engines.md]()
- [15-rag/chroma/SKILL.md]()
- [15-rag/chroma/references/integration.md]()
- [15-rag/faiss/SKILL.md]()
- [15-rag/pinecone/SKILL.md]()
- [16-prompt-engineering/dspy/SKILL.md]()
- [16-prompt-engineering/dspy/references/examples.md]()
- [16-prompt-engineering/dspy/references/modules.md]()
- [16-prompt-engineering/dspy/references/optimizers.md]()
- [16-prompt-engineering/guidance/SKILL.md]()
- [16-prompt-engineering/guidance/references/backends.md]()
- [16-prompt-engineering/guidance/references/constraints.md]()
- [16-prompt-engineering/guidance/references/examples.md]()
- [16-prompt-engineering/instructor/SKILL.md]()
- [16-prompt-engineering/instructor/references/examples.md]()
- [16-prompt-engineering/instructor/references/providers.md]()
- [16-prompt-engineering/outlines/SKILL.md]()

---

