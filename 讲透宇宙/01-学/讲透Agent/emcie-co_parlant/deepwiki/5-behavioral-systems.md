<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 5 Behavioral Systems · fetched 2026-11-13 -->

# Behavioral Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/parlant/core/agents.py](src/parlant/core/agents.py)
- [src/parlant/core/context_variables.py](src/parlant/core/context_variables.py)
- [src/parlant/core/customers.py](src/parlant/core/customers.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/guideline_tool_associations.py](src/parlant/core/guideline_tool_associations.py)
- [src/parlant/core/guidelines.py](src/parlant/core/guidelines.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/tags.py](src/parlant/core/tags.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



Behavioral systems define and control how Parlant agents respond to customer interactions. This document provides an overview of the core behavioral mechanisms: **guidelines**, **journeys**, **relationships**, and **context** (variables and glossary). These systems work together to shape agent behavior through declarative rules, structured conversation flows, and dynamic contextual information.

For detailed information about each system, see:
- Guidelines & Relationships: [Guidelines & Relationship System](#5.1)
- Journeys: [Journey System](#5.2)
- Context Variables and Glossary: [Context Variables & Glossary](#5.3)

For information about how these systems are evaluated and executed during conversation processing, see [AlphaEngine Processing Loop](#4.2) and [Guideline Matching & Filtering](#7.4).

## Core Behavioral Mechanisms

### Guidelines

Guidelines are condition-action pairs that define agent behavior rules. Each guideline specifies when (`condition`) something is relevant and optionally what (`action`) the agent should do about it [src/parlant/core/guidelines.py:48-51](). Guidelines can be:

- **Observational**: Only track conditions without prescribing actions [src/parlant/core/guidelines.py:72-73]().
- **Actionable**: Specify both conditions and actions to take [src/parlant/core/guidelines.py:70-71]().
- **Journey-linked**: Associated with specific journey states via metadata [src/parlant/core/journey_guideline_projection.py:92-97]().

**Key Classes:**
- `Guideline` [src/parlant/core/guidelines.py:55-68]()
- `GuidelineContent` [src/parlant/core/guidelines.py:48-51]()
- `GuidelineStore` [src/parlant/core/guidelines.py:99-194]()

### Journeys

Journeys model multi-step conversation flows as adaptive state machines. Each journey defines:

- **Triggers**: Activation signals that start the journey [CHANGELOG.md:18]().
- **Nodes**: States in the conversation containing specific actions [src/parlant/core/journeys.py:60-70]().
- **Edges**: Transitions between nodes with conditional triggers [src/parlant/core/journeys.py:74-83]().

**Key Classes:**
- `Journey` [src/parlant/core/journeys.py:87-99]()
- `JourneyStore` [src/parlant/core/journeys.py:117-297]()
- `JourneyGuidelineProjection` [src/parlant/core/journey_guideline_projection.py:29-151]()

### Context Variables and Glossary

Context variables provide dynamic data that influences behavior, while glossary terms define domain-specific vocabulary:

- **Context Variables**: Named values scoped to a customer, tag, or global level [src/parlant/core/context_variables.py:49-57](). They can be manually set or automatically updated via tool results [src/parlant/core/context_variables.py:54]().
- **Glossary Terms**: Definitions of domain concepts with synonyms, used to enhance semantic understanding during guideline matching.

**Key Classes:**
- `ContextVariable` [src/parlant/core/context_variables.py:49-57]()
- `ContextVariableStore` [src/parlant/core/context_variables.py:77-158]()

Sources: [src/parlant/core/guidelines.py:1-194](), [src/parlant/core/journeys.py:1-297](), [src/parlant/core/context_variables.py:1-158](), [CHANGELOG.md:1-72]()

## Behavioral System Architecture

The diagram below bridges the natural language concepts to the underlying code entities and storage layers.

**Behavioral Entity Space Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Rule["Behavioral Rule"]
        NL_SOP["Standard Operating Procedure"]
        NL_Term["Domain Terminology"]
        NL_Data["Dynamic Context"]
    end

    subgraph "Code Entity Space (parlant.core)"
        Guideline["Guideline Class<br/>(guidelines.py)"]
        Journey["Journey Class<br/>(journeys.py)"]
        ContextVar["ContextVariable Class<br/>(context_variables.py)"]
        Term["Term Class<br/>(glossary.py)"]
        Relationship["Relationship Class<br/>(relationships.py)"]
    end

    subgraph "Persistence Layer (parlant.adapters.db)"
        GStore["GuidelineDocumentStore"]
        JStore["JourneyVectorStore"]
        CStore["ContextVariableDocumentStore"]
        RStore["RelationshipDocumentStore"]
    end

    NL_Rule --> Guideline
    NL_SOP --> Journey
    NL_Term --> Term
    NL_Data --> ContextVar

    Guideline --> GStore
    Journey --> JStore
    ContextVar --> CStore
    Relationship --> RStore
```

Sources: [src/parlant/core/guidelines.py:55-68](), [src/parlant/core/journeys.py:87-99](), [src/parlant/core/context_variables.py:49-57](), [src/parlant/core/relationships.py:171-179](), [src/parlant/sdk.py:73-125]()

## Relational Resolution

Parlant uses a `RelationalResolver` to handle interactions between matched guidelines and active journeys. It applies a multi-step algorithm to filter or add guidelines based on defined relationships [src/parlant/core/engines/alpha/relational_resolver.py:15-34]().

**Relationship Processing Flow**

```mermaid
graph TD
    subgraph "RelationalResolver.resolve()"
        Step1["1. Dependencies<br/>(Filter unmet depend_on)"]
        Step2["2. Relational Priority<br/>(Filter prioritize_over)"]
        Step3["3. Numerical Priority<br/>(Filter by .priority field)"]
        Step4["4. Entailment<br/>(Activate implied guidelines)"]
    end

    Input["Matched Guidelines<br/>& Active Journeys"] --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 -->|"Stable?"| Output["Resolved Guidelines<br/>for Generation"]
    Step4 -.->|"MAX_ITERATIONS"| Step1
```

**Relationship Types:**
- `PRIORITY`: One entity takes precedence over another [src/parlant/core/relationships.py:172]().
- `DEPENDENCY`: An entity is only active if its target is also active [src/parlant/core/relationships.py:172]().
- `ENTAILMENT`: Matching one guideline automatically activates another [src/parlant/core/relationships.py:172]().
- `REEVALUATION`: Triggers a new engine iteration after a specific tool runs [src/parlant/core/relationships.py:172]().
- `DISAMBIGUATION`: Helps resolve conflicts between multiple similar guidelines [src/parlant/core/relationships.py:172]().

Sources: [src/parlant/core/engines/alpha/relational_resolver.py:15-34](), [src/parlant/core/relationships.py:171-179](), [CHANGELOG.md:48-58]()

## Context Variable Resolution

Context variables follow a hierarchical resolution order to provide the most specific value for the current customer interaction.

**Context Variable Priority Levels**

| Priority | Scope | Key Format | Use Case |
|----------|-------|-----------|----------|
| 1 (Highest) | Customer-specific | `CustomerId` | Personal preferences or user-specific IDs |
| 2 | Tag-specific | `TagId` | Group-based rules (e.g., "Beta Users") |
| 3 (Lowest) | Global | `GLOBAL_KEY` | Default system-wide settings |

The `ContextVariableStore` manages these values, and they can be linked to specific tools via `tool_id` for automated updates [src/parlant/core/context_variables.py:54-88]().

Sources: [src/parlant/core/context_variables.py:49-88](), [src/parlant/core/customers.py:33-43]()

## Integration with Response Generation

The `AlphaEngine` aggregates all behavioral entities into the `PromptBuilder` to generate a response.

**Behavioral Input to AlphaEngine**

```mermaid
graph LR
    subgraph "Behavioral Context Loading"
        Match["GuidelineMatcher"]
        Resolve["RelationalResolver"]
        Project["JourneyGuidelineProjection"]
    end

    subgraph "Prompt Construction"
        PB["PromptBuilder"]
        G_Sec["Guideline Section"]
        J_Sec["Journey Section"]
        C_Sec["Context Section"]
    end

    Resolve -->|"Resolved Matches"| G_Sec
    Project -->|"Node Guidelines"| Match
    C_Sec -->|"Variables & Glossary"| PB
    
    G_Sec --> PB
    J_Sec --> PB
    PB -->|"Final Prompt"| LLM["SchematicGenerator"]
```

For details, see:
- [Guidelines & Relationship System](#5.1)
- [Journey System](#5.2)
- [Context Variables & Glossary](#5.3)

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:132](), [src/parlant/core/journey_guideline_projection.py:38-41](), [src/parlant/core/engines/alpha/relational_resolver.py:157-178]()

---

