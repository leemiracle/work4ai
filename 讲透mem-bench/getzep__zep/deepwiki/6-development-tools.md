<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 6 Development Tools · fetched 2026-11-18 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zep-eval-harness/README.md](zep-eval-harness/README.md)
- [zep-eval-harness/zep_evaluate.py](zep-eval-harness/zep_evaluate.py)
- [zep-eval-harness/zep_ingest.py](zep-eval-harness/zep_ingest.py)

</details>



This document covers the testing and evaluation tools available in the Zep repository for validating memory retrieval quality and developing integrations. The primary tool is the **Zep Eval Harness**, which provides an end-to-end framework for testing Zep's memory retrieval and question-answering capabilities.

For information about building new integration packages, see [Integration Package Development](#7.2). For the CI/CD testing workflows used to validate integrations, see [CI/CD Workflows](#7.3).

## Evaluation Harness Overview

The Zep Eval Harness is a standalone evaluation framework located in the `zep-eval-harness/` directory. It enables developers to systematically test how well Zep's temporal knowledge graph retrieves relevant context and supports accurate question answering. The harness uses a two-metric approach:

| Metric | Type | Purpose |
|--------|------|---------|
| **Context Completeness** | Primary | Evaluates whether Zep's graph search retrieved sufficient information to answer questions |
| **Answer Accuracy** | Secondary | Evaluates whether the AI generated correct answers using the retrieved context |

This separation allows developers to diagnose whether issues stem from retrieval (Zep's responsibility) or generation (the LLM's responsibility).

**Sources:** [zep-eval-harness/README.md:1-68]()

## Evaluation Pipeline Architecture

The harness consists of two main scripts that form a complete evaluation workflow:

```mermaid
graph TB
    subgraph "Data Preparation"
        USERS["data/users.json<br/>User definitions"]
        CONV["data/conversations/<br/>{user_id}_{conv_id}.json"]
        TELEM["data/telemetry/<br/>{user_id}_{type}.json"]
        TESTS["data/test_cases/<br/>{user_id}_tests.json"]
    end
    
    subgraph "zep_ingest.py"
        LOAD_USERS["load_user_definitions()"]
        CREATE_USER["create_user()"]
        LOAD_CONV["load_conversations_for_user()"]
        LOAD_TELEM["load_telemetry_for_user()"]
        ADD_CONV["add_conversations_to_zep()"]
        ADD_TELEM["add_telemetry_to_zep()"]
        MANIFEST["write_run_manifest()"]
    end
    
    subgraph "Zep Cloud Processing"
        ZEP_THREADS["Thread API<br/>Message storage"]
        ZEP_GRAPH["Graph API<br/>Episode processing"]
        ZEP_KG["Graphiti Knowledge Graph<br/>Entity/fact extraction"]
    end
    
    subgraph "zep_evaluate.py"
        LOAD_MAN["load_run_manifest()"]
        LOAD_TESTS["load_all_test_cases()"]
        SEARCH["perform_graph_search()"]
        CONSTRUCT["construct_context_block()"]
        EVAL_CTX["evaluate_context_completeness()"]
        GEN_RESP["generate_ai_response()"]
        GRADE["grade_ai_response()"]
        SAVE["save_results()"]
    end
    
    subgraph "Run Output"
        RUN_DIR["runs/{number}_{timestamp}/<br/>manifest.json<br/>evaluation_results_{timestamp}.json"]
    end
    
    USERS --> LOAD_USERS
    LOAD_USERS --> CREATE_USER
    CONV --> LOAD_CONV
    TELEM --> LOAD_TELEM
    LOAD_CONV --> ADD_CONV
    LOAD_TELEM --> ADD_TELEM
    CREATE_USER --> ADD_CONV
    CREATE_USER --> ADD_TELEM
    ADD_CONV --> ZEP_THREADS
    ADD_TELEM --> ZEP_GRAPH
    ZEP_THREADS --> ZEP_KG
    ZEP_GRAPH --> ZEP_KG
    CREATE_USER --> MANIFEST
    ADD_CONV --> MANIFEST
    ADD_TELEM --> MANIFEST
    MANIFEST --> RUN_DIR
    
    RUN_DIR --> LOAD_MAN
    TESTS --> LOAD_TESTS
    LOAD_MAN --> SEARCH
    LOAD_TESTS --> SEARCH
    SEARCH --> CONSTRUCT
    CONSTRUCT --> EVAL_CTX
    CONSTRUCT --> GEN_RESP
    EVAL_CTX --> SAVE
    GEN_RESP --> GRADE
    GRADE --> SAVE
    SAVE --> RUN_DIR
```

**Sources:** [zep-eval-harness/README.md:44-68](), [zep-eval-harness/zep_ingest.py:1-449](), [zep-eval-harness/zep_evaluate.py:1-1129]()

## Ingestion Script (zep_ingest.py)

The `zep_ingest.py` script populates Zep with test data and creates a run manifest for tracking.

### Core Functions

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `load_user_definitions()` | Loads user profiles from `data/users.json` | [zep-eval-harness/zep_ingest.py:24-38]() |
| `create_user()` | Creates Zep user with randomized ID suffix for idempotency | [zep-eval-harness/zep_ingest.py:41-88]() |
| `load_conversations_for_user()` | Loads conversation files matching pattern `{user_id}_*.json` | [zep-eval-harness/zep_ingest.py:90-109]() |
| `load_telemetry_for_user()` | Loads telemetry files matching pattern `{user_id}_*.json` | [zep-eval-harness/zep_ingest.py:112-130]() |
| `add_conversations_to_zep()` | Adds messages to threads using `thread.add_messages()` API | [zep-eval-harness/zep_ingest.py:133-196]() |
| `add_telemetry_to_zep()` | Adds JSON data to graph using `graph.add_batch()` API | [zep-eval-harness/zep_ingest.py:199-243]() |
| `write_run_manifest()` | Creates run directory and manifest file | [zep-eval-harness/zep_ingest.py:274-309]() |

### Run Tracking System

Each ingestion creates a numbered run with a timestamped directory:

```mermaid
graph LR
    subgraph "Run Directory Structure"
        RUNS["runs/"]
        RUN1["1_20251103T092345/"]
        RUN2["2_20251103T143012/"]
        MAN1["manifest.json"]
        EVAL1["evaluation_results_20251103T093012.json"]
        MAN2["manifest.json"]
        EVAL2["evaluation_results_20251103T144523.json"]
    end
    
    RUNS --> RUN1
    RUNS --> RUN2
    RUN1 --> MAN1
    RUN1 --> EVAL1
    RUN2 --> MAN2
    RUN2 --> EVAL2
```

The manifest tracks:
- Run number and timestamp
- Created user IDs with random suffixes (for idempotency)
- Thread IDs for each conversation
- Statistics (conversation count, telemetry file count)
- Ontology configuration (default vs. custom)

**Sources:** [zep-eval-harness/README.md:65-109](), [zep-eval-harness/zep_ingest.py:246-309]()

### Command-Line Usage

```bash
# Use default Zep ontology
uv run zep_ingest.py

# Use custom ontology (disables default)
uv run zep_ingest.py --custom-ontology
```

The `--custom-ontology` flag calls the `set_custom_ontology()` function from `ontology.py` if available [zep-eval-harness/zep_ingest.py:14-21]().

**Sources:** [zep-eval-harness/README.md:25-32](), [zep-eval-harness/zep_ingest.py:312-448]()

## Evaluation Script (zep_evaluate.py)

The `zep_evaluate.py` script executes the complete evaluation pipeline: search, context evaluation, response generation, and answer grading.

### Pipeline Execution Flow

```mermaid
graph TB
    subgraph "process_single_query()"
        START["Start query processing"]
        
        subgraph "Step 1: Search"
            SEARCH["perform_graph_search()<br/>nodes + edges search"]
            CONSTRUCT["construct_context_block()<br/>Format FACTS and ENTITIES"]
        end
        
        subgraph "Step 2 & 3: Parallel Execution"
            EVAL["evaluate_context_completeness()<br/>PRIMARY METRIC<br/>LLM Judge: gpt-4.1"]
            GEN["generate_ai_response()<br/>Response Generation<br/>Model: gpt-5-mini"]
        end
        
        subgraph "Step 4: Grading"
            GRADE["grade_ai_response()<br/>SECONDARY METRIC<br/>LLM Judge: gpt-4.1"]
        end
        
        RESULT["Return evaluation result<br/>with all metrics + timing"]
    end
    
    START --> SEARCH
    SEARCH --> CONSTRUCT
    CONSTRUCT --> EVAL
    CONSTRUCT --> GEN
    EVAL --> RESULT
    GEN --> GRADE
    GRADE --> RESULT
```

**Sources:** [zep-eval-harness/zep_evaluate.py:575-676]()

### Key Evaluation Functions

| Function | Purpose | Configuration |
|----------|---------|---------------|
| `perform_graph_search()` | Searches nodes and edges in parallel using `zep_client.graph.search()` | `FACTS_LIMIT=20`, `ENTITIES_LIMIT=10`, `EPISODES_LIMIT=0`, `reranker="cross_encoder"` |
| `construct_context_block()` | Formats search results into structured context with FACTS and ENTITIES sections | Includes temporal validity ranges and attributes |
| `evaluate_context_completeness()` | LLM judge evaluates if context has sufficient information (COMPLETE/PARTIAL/INSUFFICIENT) | Uses `gpt-4.1` with structured output via Pydantic `CompletenessGrade` model |
| `generate_ai_response()` | Generates answer using retrieved context | Uses `gpt-5-mini` with reasoning effort="medium" |
| `grade_ai_response()` | LLM judge evaluates if answer matches golden answer | Uses `gpt-4.1` with structured output via Pydantic `Grade` model |

**Sources:** [zep-eval-harness/zep_evaluate.py:21-29](), [zep-eval-harness/zep_evaluate.py:161-216](), [zep-eval-harness/zep_evaluate.py:218-336](), [zep-eval-harness/zep_evaluate.py:481-572](), [zep-eval-harness/zep_evaluate.py:343-394](), [zep-eval-harness/zep_evaluate.py:401-474]()

### Search Configuration

The search parameters are defined as module-level constants:

```python
# From zep_evaluate.py:21-24
FACTS_LIMIT = 20      # Number of facts (edges) to return
ENTITIES_LIMIT = 10   # Number of entities (nodes) to return
EPISODES_LIMIT = 0    # Number of episodes to return (disabled by default)
```

The `perform_graph_search()` function executes parallel searches across scopes [zep-eval-harness/zep_evaluate.py:161-216]():

```mermaid
graph LR
    QUERY["Query string"]
    
    subgraph "Parallel Graph Search"
        NODES["nodes_task<br/>scope='nodes'<br/>limit=ENTITIES_LIMIT"]
        EDGES["edges_task<br/>scope='edges'<br/>limit=FACTS_LIMIT"]
        EPISODES["episodes_task<br/>scope='episodes'<br/>limit=EPISODES_LIMIT<br/>(optional)"]
    end
    
    RESULT["Combined search results<br/>{nodes, edges, episodes}"]
    
    QUERY --> NODES
    QUERY --> EDGES
    QUERY --> EPISODES
    NODES --> RESULT
    EDGES --> RESULT
    EPISODES --> RESULT
```

**Sources:** [zep-eval-harness/zep_evaluate.py:21-24](), [zep-eval-harness/zep_evaluate.py:161-216]()

### Context Block Construction

The `construct_context_block()` function formats search results into a structured template [zep-eval-harness/zep_evaluate.py:218-336]():

```
# These are the most relevant facts
# Facts ending in "present" are currently valid
# Facts with a past end date are NO LONGER VALID.
<FACTS>
{fact} (Date range: {valid_at} - {invalid_at})
  Labels: {labels}
  Attributes:
    {attribute_name}: {attribute_value}

</FACTS>

# These are the most relevant entities (people, locations, organizations, items, and more).
<ENTITIES>
Name: {name}
Labels: {labels}
Attributes:
  {attribute_name}: {attribute_value}
Summary: {summary}

</ENTITIES>
```

This format emphasizes temporal validity and structured attributes, which are core features of Graphiti's temporal knowledge graph.

**Sources:** [zep-eval-harness/zep_evaluate.py:218-336]()

### Pydantic Models for Structured Evaluation

The evaluation script uses Pydantic models for structured LLM outputs [zep-eval-harness/zep_evaluate.py:31-59]():

```python
class Grade(BaseModel):
    """For grading AI-generated answers"""
    correct: bool
    reasoning: str

class CompletenessGrade(BaseModel):
    """For evaluating context completeness"""
    completeness: str  # "COMPLETE", "PARTIAL", or "INSUFFICIENT"
    reasoning: str
    missing_elements: List[str]
    present_elements: List[str]
```

These models are used with OpenAI's structured output API via `responses.parse()` [zep-eval-harness/zep_evaluate.py:460-473]().

**Sources:** [zep-eval-harness/zep_evaluate.py:31-59](), [zep-eval-harness/zep_evaluate.py:460-473](), [zep-eval-harness/zep_evaluate.py:552-571]()

### Batch Processing

The evaluation script processes test cases in batches to avoid overwhelming APIs [zep-eval-harness/zep_evaluate.py:683-748]():

```python
batch_size = 15  # Process 15 queries concurrently

for i in range(0, len(test_cases), batch_size):
    batch = test_cases[i : i + batch_size]
    tasks = [process_single_query(...) for test_case in batch]
    batch_results = await asyncio.gather(*tasks)
```

**Sources:** [zep-eval-harness/zep_evaluate.py:683-748]()

### Command-Line Usage

```bash
# Evaluate the latest run
uv run zep_evaluate.py

# Evaluate a specific run number
uv run zep_evaluate.py 1
```

**Sources:** [zep-eval-harness/README.md:34-41](), [zep-eval-harness/zep_evaluate.py:1061-1128]()

## Evaluation Metrics and Output

### Metric Definitions

The harness tracks two independent metrics:

**Primary Metric: Context Completeness**

Evaluates whether Zep's graph search retrieved sufficient information to answer the question:
- `COMPLETE`: All necessary information present in context
- `PARTIAL`: Some relevant information, but incomplete
- `INSUFFICIENT`: Missing critical information

This metric directly assesses Zep's retrieval quality, independent of the AI's answer generation [zep-eval-harness/README.md:235-243]().

**Secondary Metric: Answer Accuracy**

Evaluates whether the AI's generated answer matches the golden answer:
- `CORRECT`: Answer conveys the same key information
- `WRONG`: Answer is missing critical information or incorrect

**Sources:** [zep-eval-harness/README.md:235-251]()

### Result Structure

Results are saved to `runs/{run_number}/evaluation_results_{timestamp}.json` [zep-eval-harness/zep_evaluate.py:927-965]():

```json
{
  "evaluation_timestamp": "20251106T213303",
  "run_number": 1,
  "search_configuration": {
    "facts_limit": 20,
    "entities_limit": 10,
    "episodes_limit": 0
  },
  "model_configuration": {
    "response_model": "gpt-5-mini",
    "judge_model": "gpt-4.1"
  },
  "aggregate_scores": {
    "total_tests": 40,
    "completeness": {
      "complete": 35,
      "complete_rate": 87.5,
      "partial": 3,
      "insufficient": 2
    },
    "accuracy": {
      "correct": 32,
      "accuracy_rate": 80.0
    },
    "timing": {
      "total_median_ms": 1895,
      "search_median_ms": 245,
      "completeness_median_ms": 850,
      "grading_median_ms": 380
    },
    "correlation": {
      "complete_and_correct": 30,
      "complete_but_wrong": 5,
      "accuracy_when_complete": 85.7
    }
  },
  "user_scores": { /* per-user breakdown */ },
  "detailed_results": { /* full test case results */ }
}
```

**Sources:** [zep-eval-harness/README.md:253-309](), [zep-eval-harness/zep_evaluate.py:927-965]()

### Statistics Calculation

The `calculate_aggregate_statistics()` function computes comprehensive metrics [zep-eval-harness/zep_evaluate.py:755-925]():

```mermaid
graph TB
    RESULTS["Raw evaluation results<br/>per user, per test case"]
    
    subgraph "Per-User Statistics"
        USER_COMP["Completeness rates<br/>complete/partial/insufficient"]
        USER_ACC["Accuracy rates<br/>correct/incorrect"]
    end
    
    subgraph "Aggregate Statistics"
        AGG_COMP["Overall completeness<br/>across all users"]
        AGG_ACC["Overall accuracy<br/>across all users"]
        TIMING["Timing statistics<br/>median + stdev"]
        TOKENS["Token usage<br/>median + total"]
        CORR["Correlation analysis<br/>completeness vs accuracy"]
    end
    
    OUTPUT["aggregate_scores<br/>+ user_scores"]
    
    RESULTS --> USER_COMP
    RESULTS --> USER_ACC
    RESULTS --> AGG_COMP
    RESULTS --> AGG_ACC
    RESULTS --> TIMING
    RESULTS --> TOKENS
    RESULTS --> CORR
    
    USER_COMP --> OUTPUT
    USER_ACC --> OUTPUT
    AGG_COMP --> OUTPUT
    AGG_ACC --> OUTPUT
    TIMING --> OUTPUT
    TOKENS --> OUTPUT
    CORR --> OUTPUT
```

**Sources:** [zep-eval-harness/zep_evaluate.py:755-925]()

## Data Structure and Conventions

The harness uses file naming conventions for automatic data discovery:

### File Organization

| Directory | File Pattern | Purpose |
|-----------|--------------|---------|
| `data/users.json` | Single file | User profile definitions with metadata |
| `data/conversations/` | `{user_id}_{conversation_id}.json` | Conversation messages with timestamps |
| `data/telemetry/` | `{user_id}_{data_type}.json` | Structured JSON data for graph ingestion |
| `data/test_cases/` | `{user_id}_tests.json` | Test questions with golden answers |

**Sources:** [zep-eval-harness/README.md:113-193]()

### Conversation File Structure

```json
{
  "conversation_id": "conv_001",
  "user_id": "zep_eval_test_user_001",
  "messages": [
    {
      "role": "user",
      "content": "message content",
      "timestamp": "2024-03-15T10:30:00Z"
    }
  ]
}
```

Messages are ingested via the Thread API using `zep_client.thread.add_messages()` [zep-eval-harness/zep_ingest.py:162-190]().

**Sources:** [zep-eval-harness/README.md:138-154](), [zep-eval-harness/zep_ingest.py:133-196]()

### Test Case Structure

```json
{
  "user_id": "zep_eval_test_user_001",
  "test_cases": [
    {
      "id": "test_001_dog_name",
      "category": "basic_facts",
      "query": "What is my dog's name?",
      "golden_answer": "Your dog's name is Max.",
      "requires_telemetry": false
    }
  ]
}
```

**Sources:** [zep-eval-harness/README.md:163-180]()

## Multi-User Support

The harness automatically handles multiple users through:

1. **Separate user creation** with unique IDs and random suffixes [zep-eval-harness/zep_ingest.py:41-88]()
2. **User ID mapping** in manifest from base IDs to Zep IDs [zep-eval-harness/zep_ingest.py:397-407]()
3. **Independent evaluation** for each user's test cases [zep-eval-harness/zep_evaluate.py:704-747]()
4. **Per-user statistics** in evaluation results [zep-eval-harness/zep_evaluate.py:763-803]()

The evaluation script uses the manifest's user mapping to resolve base user IDs to actual Zep user IDs [zep-eval-harness/zep_evaluate.py:698-710]():

```python
# Map base user IDs to actual Zep user IDs
user_mapping = {}
for user_data in manifest["users"]:
    base_id = user_data["base_user_id"]
    zep_id = user_data["zep_user_id"]
    user_mapping[base_id] = zep_id
```

**Sources:** [zep-eval-harness/README.md:182-193](), [zep-eval-harness/zep_evaluate.py:698-710]()

## Custom Ontology Support

The harness supports testing with custom ontologies by disabling Zep's default ontology [zep-eval-harness/zep_ingest.py:14-21](), [zep-eval-harness/zep_ingest.py:41-86]():

```python
# Import custom ontology definitions
from ontology import set_custom_ontology, ENTITY_TYPES, EDGE_TYPES

# Create user with custom ontology
user = await zep_client.user.add(
    user_id=user_id,
    disable_default_ontology=True  # Suppress default ontology
)

# Apply custom ontology to the user
await set_custom_ontology(zep_client, user_ids=[user_id])
```

The manifest tracks ontology configuration [zep-eval-harness/zep_ingest.py:293-301]():

```json
{
  "ontology": {
    "type": "custom",
    "default_ontology_disabled": true,
    "custom_entity_types": ["Person", "Location", "Organization", "Event", "Item"],
    "custom_edge_types": ["LIVES_IN", "WORKS_FOR", "ATTENDED", "OWNS"]
  }
}
```

**Sources:** [zep-eval-harness/README.md:223-233](), [zep-eval-harness/zep_ingest.py:14-21](), [zep-eval-harness/zep_ingest.py:41-86](), [zep-eval-harness/zep_ingest.py:293-301]()

## Best Practices for Test Design

The harness documentation provides guidance for creating effective test cases [zep-eval-harness/README.md:333-360]():

### 1. Ensure Answer Availability

The answer to each test question must be present in the ingested data (conversations or telemetry). Tests become unfair when expecting answers about information never provided.

### 2. Write Clear Golden Answers

Golden answers should be specific and concise, focusing on key information:

**Good:** `"Your dog's name is Max."`

**Poor:** `"You mentioned that you adopted a golden retriever puppy named Max from the shelter last Tuesday, and he's 3 months old"` (too verbose)

### 3. Write Unambiguous Questions

Clear, specific questions produce more consistent evaluation results:

**Ambiguous:** `"What did I request?"` (multiple requests might exist)

**Better:** `"What is my dog's name?"`, `"When is my vet appointment?"`

### 4. Consider Context and Scope

Ensure test questions clearly specify necessary context like timeframes, locations, or specific instances when multiple similar topics exist in conversation history.

**Sources:** [zep-eval-harness/README.md:333-360]()

## Integration with Zep Platform

The evaluation harness interacts with Zep Cloud through three primary API surfaces:

```mermaid
graph TB
    subgraph "Zep Eval Harness"
        INGEST["zep_ingest.py"]
        EVALUATE["zep_evaluate.py"]
    end
    
    subgraph "Zep Cloud APIs"
        USER_API["User API<br/>user.add()"]
        THREAD_API["Thread API<br/>thread.create()<br/>thread.add_messages()"]
        GRAPH_API["Graph API<br/>graph.add_batch()<br/>graph.search()"]
    end
    
    subgraph "Zep Cloud Backend"
        GRAPHITI["Graphiti Processor<br/>Entity extraction<br/>Fact generation<br/>Temporal reasoning"]
        KG["Knowledge Graph<br/>Neo4j storage"]
    end
    
    INGEST --> USER_API
    INGEST --> THREAD_API
    INGEST --> GRAPH_API
    
    EVALUATE --> GRAPH_API
    
    USER_API --> GRAPHITI
    THREAD_API --> GRAPHITI
    GRAPH_API --> GRAPHITI
    
    GRAPHITI --> KG
    KG --> GRAPH_API
```

The harness validates the complete pipeline from data ingestion through knowledge graph construction to retrieval, providing insights into:
- How well Graphiti extracts entities and facts from conversations
- How effectively temporal reasoning maintains fact validity
- How accurately the reranker retrieves relevant context
- How context quality impacts answer generation

**Sources:** [zep-eval-harness/zep_ingest.py:133-243](), [zep-eval-harness/zep_evaluate.py:161-216]()

---

