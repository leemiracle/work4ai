<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 7 Response Generation · fetched 2026-11-19 -->

# Response Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/canned_response_generator.py](src/parlant/core/engines/alpha/canned_response_generator.py)
- [src/parlant/core/engines/alpha/message_event_composer.py](src/parlant/core/engines/alpha/message_event_composer.py)
- [src/parlant/core/engines/alpha/message_generator.py](src/parlant/core/engines/alpha/message_generator.py)
- [src/parlant/core/engines/alpha/prompt_builder.py](src/parlant/core/engines/alpha/prompt_builder.py)
- [tests/core/common/engines/alpha/steps/engines.py](tests/core/common/engines/alpha/steps/engines.py)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature)
- [tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature)
- [tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature)

</details>



## Purpose and Scope

This page provides an overview of the response generation system in Parlant, which transforms conversation context and matched guidelines into agent messages. It covers the composition modes available, the architecture of message generation components, and the high-level flow from context to response events.

For detailed information about specific generation strategies, see:
- Fluid (LLM-based) message generation: [Fluid Message Generation](#7.1)
- Canned (template-based) response generation: [Canned Response System](#7.2)
- Prompt construction for LLM calls: [Prompt Construction](#7.3)
- Guideline matching and analysis: [Guideline Matching & Filtering](#7.4)

For information about the overall processing pipeline, see [AlphaEngine Processing Loop](#4.2).

Sources: Table of contents, system architecture diagrams

## Composition Modes

Parlant supports three composition modes that control how agents generate responses:

| Mode | Value | Description | Use Case |
|------|-------|-------------|----------|
| **Fluid** | `FLUID` | Pure LLM-based generation with no templates | Maximum flexibility, natural conversation flow |
| **Canned Strict** | `CANNED_STRICT` | Template-only responses, no LLM composition | Compliance-critical scenarios, exact wording control |
| **Canned Fluid** | `CANNED_FLUID` | Template selection with LLM-generated fields | Balance between control and flexibility |
| **Canned Composited** | `CANNED_COMPOSITED` | Hybrid: templates for structure, LLM for follow-ups | Complex multi-turn responses |

The composition mode can be set at two levels:
1. **Agent level** - Default mode for all responses: `Agent.composition_mode` [src/parlant/core/agents.py:35]()
2. **Guideline level** - Override for specific guidelines: `Guideline.composition_mode` [src/parlant/core/guidelines.py:50]()

When multiple guidelines with different composition modes match, the most restrictive mode takes precedence: `CANNED_STRICT` > `CANNED_COMPOSITED` > `CANNED_FLUID` > `FLUID`.

Sources: 
- [src/parlant/core/engines/alpha/canned_response_generator.py:581-614]()
- [src/parlant/core/agents.py:35]()
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature:5]()
- [tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature:5]()

## Message Event Composer Architecture

The response generation system is built around the `MessageEventComposer` interface, which defines the contract for generating message events:

### Response Generation Class Hierarchy
```mermaid
classDiagram
    class MessageEventComposer {
        <<abstract>>
        +generate_preamble(context) Sequence~MessageEventComposition~
        +generate_response(context, latch) Sequence~MessageEventComposition~
    }
    
    class MessageGenerator {
        -logger: Logger
        -meter: Meter
        -tracer: Tracer
        -schematic_generator: SchematicGenerator~MessageSchema~
        +generate_preamble(context)
        +generate_response(context, latch)
    }
    
    class CannedResponseGenerator {
        -logger: Logger
        -meter: Meter
        -tracer: Tracer
        -canned_response_store: CannedResponseStore
        -message_generator: MessageGenerator
        +generate_preamble(context)
        +generate_response(context, latch)
    }
    
    class MessageEventComposition {
        +generation_info: Mapping~str, GenerationInfo~
        +events: Sequence~EmittedEvent~
    }
    
    MessageEventComposer <|-- MessageGenerator
    MessageEventComposer <|-- CannedResponseGenerator
    MessageEventComposer ..> MessageEventComposition : creates
    CannedResponseGenerator --> MessageGenerator : delegates to
```

### Key Components

**MessageEventComposer** [src/parlant/core/engines/alpha/message_event_composer.py:36-49]()
- Abstract base defining the interface for response generation.
- Two methods: `generate_preamble()` for quick acknowledgments, `generate_response()` for full responses.
- Returns `MessageEventComposition` containing generation metadata and event handles.

**MessageGenerator** [src/parlant/core/engines/alpha/message_generator.py:132-156]()
- Implements fluid (LLM-based) message generation.
- Uses `SchematicGenerator[MessageSchema]` [src/parlant/core/engines/alpha/message_generator.py:116-125]() to produce structured JSON responses.
- Implements revision loops with temperature-based retry logic.
- Preamble generation returns empty list (fluid mode doesn't use preambles) [src/parlant/core/engines/alpha/message_generator.py:162-166]().

**CannedResponseGenerator** [src/parlant/core/engines/alpha/canned_response_generator.py:489-534]()
- Implements template-based response generation.
- Selects appropriate templates from `CannedResponseStore` [src/parlant/core/canned_responses.py:59]().
- Can delegate to `MessageGenerator` for hybrid modes.
- Handles both preambles and full responses.

Sources:
- [src/parlant/core/engines/alpha/message_event_composer.py:1-49]()
- [src/parlant/core/engines/alpha/message_generator.py:132-184]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:489-534]()

## Generation Pipeline Overview

### Logic Flow: Context to Event
```mermaid
flowchart TB
    Context["EngineContext<br/>(state, guidelines, tools, history)"]
    
    ResolveMode["Resolve Composition Mode<br/>CannedResponseGenerator._resolve_composition_mode()"]
    
    FluidPath["Fluid Generation Path<br/>MessageGenerator"]
    CannedPath["Canned Generation Path<br/>CannedResponseGenerator"]
    
    BuildPrompt["Build Prompt<br/>PromptBuilder"]
    SelectTemplate["Select Template<br/>_select_canned_responses()"]
    
    GenerateLLM["Generate with LLM<br/>SchematicGenerator.generate()"]
    
    RevisionLoop["Revision Loop<br/>(up to 3 attempts)"]
    RenderTemplate["Render Template<br/>Jinja2 rendering"]
    
    EmitEvents["Emit Message Events<br/>EventEmitter.emit_message_event()"]
    
    RecordMetrics["Record Metrics<br/>ttfm, generation duration"]
    
    Return["Return MessageEventComposition"]
    
    Context --> ResolveMode
    
    ResolveMode -->|FLUID| FluidPath
    ResolveMode -->|CANNED_*| CannedPath
    
    FluidPath --> BuildPrompt
    BuildPrompt --> GenerateLLM
    GenerateLLM --> RevisionLoop
    RevisionLoop --> EmitEvents
    
    CannedPath --> SelectTemplate
    SelectTemplate --> RenderTemplate
    RenderTemplate --> EmitEvents
    
    CannedPath -.->|CANNED_COMPOSITED<br/>follow-up check| BuildPrompt
    
    EmitEvents --> RecordMetrics
    RecordMetrics --> Return
```

### Generation Flow Steps

1. **Context Loading**: `EngineContext` [src/parlant/core/engines/alpha/engine_context.py:43]() contains all data needed for generation (guidelines, tools, variables, history).
2. **Mode Resolution**: System determines effective composition mode from agent and guideline settings.
3. **Path Selection**: Routes to either fluid or canned generation based on mode.
4. **Generation**: 
   - **Fluid**: Constructs prompt via `PromptBuilder` [src/parlant/core/engines/alpha/prompt_builder.py:92]() → LLM generation → revision loop.
   - **Canned**: Template retrieval → field extraction → template rendering using Jinja2 [src/parlant/core/engines/alpha/canned_response_generator.py:24]().
5. **Event Emission**: Generated message(s) emitted as `MessageEventData` via `EventEmitter` [src/parlant/core/emissions.py:66]().
6. **Metadata Recording**: Generation info (model, tokens, duration) tracked for observability.

Sources:
- [src/parlant/core/engines/alpha/canned_response_generator.py:840-853]()
- [src/parlant/core/engines/alpha/message_generator.py:169-184]()
- [src/parlant/core/engines/alpha/prompt_builder.py:92-165]()

## Composition Mode Resolution

The system resolves the effective composition mode using a restrictiveness hierarchy:

### Mode Resolution Logic
```mermaid
flowchart TD
    Start["Check Agent.composition_mode"]
    
    AgentStrict{"Agent mode ==<br/>CANNED_STRICT?"}
    
    CheckGuidelines["Iterate matched guidelines<br/>check guideline.composition_mode"]
    
    TrackMostRestrictive["Track most restrictive:<br/>CANNED_STRICT (3) ><br/>CANNED_COMPOSITED (2) ><br/>CANNED_FLUID (1)"]
    
    DefaultToAgent["Default to<br/>agent.composition_mode"]
    
    ReturnMode["Return resolved mode"]
    
    Start --> AgentStrict
    AgentStrict -->|Yes| ReturnMode
    AgentStrict -->|No| CheckGuidelines
    CheckGuidelines --> TrackMostRestrictive
    TrackMostRestrictive -->|Found restrictive| ReturnMode
    TrackMostRestrictive -->|None found| DefaultToAgent
    DefaultToAgent --> ReturnMode
```

**Implementation**: `CannedResponseGenerator._resolve_composition_mode()` [src/parlant/core/engines/alpha/canned_response_generator.py:581-614]()

**Resolution Rules**:
1. If `agent.composition_mode == CANNED_STRICT`, return `CANNED_STRICT` immediately.
2. Iterate through all matched guidelines.
3. Track the most restrictive `composition_mode` found:
   - `CANNED_STRICT` overrides everything.
   - `CANNED_COMPOSITED` overrides `CANNED_FLUID`.
   - `CANNED_FLUID` is least restrictive of the canned modes.
4. If no guideline specifies a mode, default to `agent.composition_mode`.

Sources:
- [src/parlant/core/engines/alpha/canned_response_generator.py:581-614]()
- [src/parlant/core/agents.py:35]()

## Preamble Generation

Preambles are brief acknowledgment messages sent immediately while the full response is being prepared. This improves perceived responsiveness.

### Preamble Types by Mode

| Composition Mode | Preamble Strategy | Implementation |
|------------------|-------------------|----------------|
| `FLUID` | No preamble | Returns empty list |
| `CANNED_FLUID` | LLM-selected from preset examples | Selects from `fluid_preamble_examples` |
| `CANNED_STRICT` | LLM-selected from tagged templates | Filters templates with `Tag.preamble()` |
| `CANNED_COMPOSITED` | Same as `CANNED_STRICT` | Uses tagged templates |

**Source**: `fluid_preamble_examples` [src/parlant/core/engines/alpha/canned_response_generator.py:531]()

### Preamble Generation Sequence
```mermaid
sequenceDiagram
    participant Engine as AlphaEngine
    participant CRG as CannedResponseGenerator
    participant LLM as SchematicGenerator
    participant Emitter as EventEmitter
    
    Engine->>CRG: generate_preamble(context)
    CRG->>CRG: _resolve_composition_mode()
    
    alt FLUID mode
        CRG->>LLM: Generate from fluid_preamble_examples
        LLM-->>CRG: {"preamble": "Got it."}
    else CANNED_STRICT mode
        CRG->>CRG: find_canned_responses_for_context()
        CRG->>CRG: Filter templates with Tag.preamble()
        CRG->>LLM: Select from rendered choices
        LLM-->>CRG: {"preamble": "Hello there!"}
    end
    
    CRG->>Emitter: emit_message_event(preamble)
    Emitter-->>CRG: Event handle
    CRG-->>Engine: [MessageEventComposition]
```

Sources:
- [src/parlant/core/engines/alpha/canned_response_generator.py:623-838]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:531]()

## Time to First Message (TTFM)

TTFM is the duration from receiving a customer message to emitting the first agent response. The system optimizes this through:

1. **Preamble Fast Path**: Emit acknowledgment immediately after guideline matching.
2. **Temperature-Based Retry Policy**: First attempt uses low temperature (0.1) for speed, increasing if needed. Policy: `OptimizationPolicy.get_message_generation_retry_temperatures()` [src/parlant/core/engines/alpha/optimization_policy.py:98-121]().
3. **Metrics Tracking**:
   ```python
   self._hist_ttfm_duration = self._meter.create_duration_histogram(
       "ttfm", description="Time to first message"
   )
   ```
   [src/parlant/core/engines/alpha/message_generator.py:154-156]()

Sources:
- [src/parlant/core/engines/alpha/message_generator.py:154-156]()
- [src/parlant/core/engines/alpha/optimization_policy.py:98-121]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:576-579]()

## Error Handling and Retry Logic

### Fluid Generation Retries

Fluid generation uses a tiered temperature approach for retries to balance consistency and creativity:

```python
generation_attempt_temperatures = (
    self._optimization_policy.get_message_generation_retry_temperatures()
) # [0.1, 0.3, 0.5]
```
[src/parlant/core/engines/alpha/message_generator.py:261-263]()

### Canned Generation Fallbacks

1. **No-Match Fallback**: If no templates match, use `NoMatchResponseProvider` [src/parlant/core/engines/alpha/canned_response_generator.py:85]().
2. **Default Template**: Uses `DEFAULT_NO_MATCH_CANREP` [src/parlant/core/engines/alpha/canned_response_generator.py:82]().
3. **MessageCompositionError**: Raised when all retry strategies are exhausted [src/parlant/core/engines/alpha/message_event_composer.py:31]().

Sources:
- [src/parlant/core/engines/alpha/message_generator.py:261-301]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:81-98]()
- [src/parlant/core/engines/alpha/message_event_composer.py:31-33]()

---

