<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 7 Evaluation and Benchmarking · fetched 2026-11-19 -->

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [experiments/locomo/add_locomo.py](experiments/locomo/add_locomo.py)
- [experiments/locomo/llm_judge.py](experiments/locomo/llm_judge.py)
- [experiments/locomo/prompts.py](experiments/locomo/prompts.py)
- [experiments/locomo/readme.md](experiments/locomo/readme.md)
- [experiments/locomo/retrievers.py](experiments/locomo/retrievers.py)
- [experiments/locomo/search_locomo.py](experiments/locomo/search_locomo.py)

</details>



This page describes LightMem's evaluation infrastructure, including dataset processing, experiment scripts, metrics collection, and benchmarking workflows. The evaluation system validates LightMem's performance on long-context memory tasks and provides tools for comparative analysis against baseline approaches.

For information about the core memory system being evaluated, see [Core Concepts](#3). For details on running offline memory updates during evaluation, see [Memory Management](#6).

## Overview

LightMem's evaluation framework consists of three primary components:

1. **Dataset Processing**: Scripts that convert conversation datasets into memory collections using LightMem's APIs
2. **Retrieval Evaluation**: Scripts that test memory retrieval quality and QA performance
3. **Automated Judging**: LLM-based evaluation that scores answer correctness

The evaluation infrastructure supports parallel processing, comprehensive token tracking, and multiple retrieval strategies. All experiments are fully reproducible with configurable parameters.

**Primary Evaluation Scripts:**

| Script | Purpose | Input | Output |
|--------|---------|-------|--------|
| `add_locomo.py` | Build memory collections | Raw conversations | Qdrant vector stores |
| `search_locomo.py` | Evaluate retrieval & QA | Memory collections + questions | Performance metrics + predictions |
| `llm_judge.py` | Score answer correctness | Predictions + references | Accuracy labels |

Sources: [experiments/locomo/readme.md:1-74](), [.gitignore:6-10]()

## Evaluation Architecture

```mermaid
graph TB
    subgraph "Input Data"
        Dataset["LoCoMo Dataset<br/>JSON format"]
        Conversations["Conversation Sessions<br/>with timestamps"]
        QAPairs["QA Pairs<br/>5 categories"]
    end
    
    subgraph "Memory Building Phase"
        AddScript["add_locomo.py<br/>ProcessPoolExecutor"]
        LightMemInit["LightMemory.from_config()<br/>per sample"]
        AddMemory["lightmem.add_memory()<br/>turn-by-turn"]
        OfflineUpdate["lightmem.offline_update_all_entries()"]
    end
    
    subgraph "Storage"
        PreUpdate["qdrant_pre_update/<br/>Before consolidation"]
        PostUpdate["qdrant_post_update/<br/>After consolidation"]
        Logs["logs/<br/>Per-sample logs"]
    end
    
    subgraph "Retrieval & Evaluation Phase"
        SearchScript["search_locomo.py"]
        EntryLoader["QdrantEntryLoader<br/>Load memory entries"]
        VectorRetriever["VectorRetriever<br/>Cosine similarity"]
        PromptBuilder["build_prompt_with_speaker_memories()"]
        LLMAnswer["OpenAI API<br/>Generate answer"]
    end
    
    subgraph "Judging & Metrics"
        LLMJudge["llm_judge.py<br/>evaluate_llm_judge()"]
        TokenStats["Token Usage Tracking<br/>prompt/completion/total"]
        Metrics["Correctness Metrics<br/>per category"]
        Summary["summary.json<br/>Aggregate results"]
    end
    
    Dataset --> Conversations
    Dataset --> QAPairs
    
    Conversations --> AddScript
    AddScript --> LightMemInit
    LightMemInit --> AddMemory
    AddMemory --> PreUpdate
    AddMemory --> OfflineUpdate
    OfflineUpdate --> PostUpdate
    AddScript --> Logs
    
    QAPairs --> SearchScript
    PostUpdate --> EntryLoader
    EntryLoader --> VectorRetriever
    VectorRetriever --> PromptBuilder
    PromptBuilder --> LLMAnswer
    
    LLMAnswer --> LLMJudge
    LLMAnswer --> TokenStats
    LLMJudge --> Metrics
    Metrics --> Summary
    TokenStats --> Summary
```

**Evaluation Workflow**: The evaluation pipeline consists of two distinct phases. The **Memory Building Phase** processes raw conversations through LightMem's APIs, creating vector stores with optional offline consolidation. The **Retrieval & Evaluation Phase** tests retrieval quality by loading memories, retrieving relevant entries, generating answers, and scoring correctness. This separation enables independent testing of memory construction and retrieval strategies.

Sources: [experiments/locomo/add_locomo.py:1-587](), [experiments/locomo/search_locomo.py:1-708]()

## LoCoMo Dataset Structure

The LoCoMo (Long Conversation Memory) dataset is the primary benchmark for evaluating LightMem. Each sample contains multi-session conversations with QA pairs that test long-term memory retention.

### Dataset Format

```json
{
  "sample_id": "sample_001",
  "conversation": {
    "speaker_a": "Alice",
    "speaker_b": "Bob",
    "session_1": [
      {"speaker": "Alice", "text": "...", "blip_caption": "..."},
      {"speaker": "Bob", "text": "..."}
    ],
    "session_1_date_time": "(10:30 AM on 15 January, 2024)",
    "session_2": [...],
    "session_2_date_time": "..."
  },
  "qa": [
    {
      "question": "What book was Alice reading?",
      "answer": "The Name of the Wind",
      "category": 2
    }
  ]
}
```

### QA Categories

| Category | Description | Evaluation Focus |
|----------|-------------|------------------|
| 1 | Factual recall | Direct information extraction |
| 2 | Entity relationships | Understanding connections |
| 3 | Temporal reasoning | Time-based queries |
| 4 | Inference | Implicit information |
| 5 | N/A | Skipped in evaluation |

### Session Parsing

The function `extract_locomo_sessions()` converts the LoCoMo format into LightMem's message format:

```python
# From experiments/locomo/add_locomo.py:89-139
sessions, timestamps, speaker_a, speaker_b = extract_locomo_sessions(conversation)
# Returns:
# - sessions: List of message arrays [{"role": "user", "content": "...", ...}, ...]
# - timestamps: List of parsed timestamps (YYYY-MM-DD HH:MM:SS)
# - speaker_a, speaker_b: Speaker names
```

**Image Descriptions**: When `blip_caption` is present, it's appended to message content as `(image description: ...)`. The metadata extraction prompt instructs the LLM to integrate visual context into facts rather than creating separate entries.

Sources: [experiments/locomo/add_locomo.py:80-139](), [experiments/locomo/prompts.py:10-11]()

## Memory Building Pipeline

### Configuration and Initialization

The `add_locomo.py` script builds memory collections using parallel processing. Each sample gets its own LightMemory instance with isolated storage.

**Key Configuration Parameters:**

```python
# Compression and segmentation
"pre_compress": True,
"pre_compressor": {"model_name": "llmlingua-2", "rate": 0.6},
"topic_segment": True,

# Extraction
"metadata_generate": True,
"text_summary": True,
"extract_threshold": 0.1,

# Storage
"index_strategy": "embedding",
"embedding_retriever": {
    "collection_name": sample_id,
    "path": f"./qdrant_post_update/{sample_id}"
},

# Update strategy
"update": "offline"
```

Sources: [experiments/locomo/add_locomo.py:143-202]()

### Parallel Processing Architecture

```mermaid
graph TB
    Main["main()<br/>Main coordinator"]
    
    subgraph "API Key Pool"
        Key1["API_KEYS[0]"]
        Key2["API_KEYS[1]"]
        Key3["API_KEYS[2]"]
        KeyN["API_KEYS[n-1]"]
    end
    
    subgraph "ProcessPoolExecutor"
        Worker1["Worker Process 1<br/>process_single_sample()"]
        Worker2["Worker Process 2<br/>process_single_sample()"]
        Worker3["Worker Process 3<br/>process_single_sample()"]
        WorkerN["Worker Process N<br/>process_single_sample()"]
    end
    
    subgraph "Per-Sample Processing"
        Load["load_lightmem()<br/>LightMemory.from_config()"]
        TurnByTurn["Turn-by-turn add_memory()<br/>force_segment/extract on last"]
        Backup["shutil.copytree()<br/>pre-update backup"]
        Update["construct_update_queue_all_entries()<br/>offline_update_all_entries()"]
        Stats["Token statistics<br/>Duration tracking"]
    end
    
    Main --> Key1
    Main --> Key2
    Main --> Key3
    Main --> KeyN
    
    Key1 --> Worker1
    Key2 --> Worker2
    Key3 --> Worker3
    KeyN --> WorkerN
    
    Worker1 --> Load
    Worker2 --> Load
    Worker3 --> Load
    WorkerN --> Load
    
    Load --> TurnByTurn
    TurnByTurn --> Backup
    Backup --> Update
    Update --> Stats
```

**Process Isolation**: Each worker process operates independently with its own API key assignment (round-robin distribution). This enables parallel processing while managing API rate limits. The `mp.set_start_method('spawn', force=True)` ensures clean process initialization.

Sources: [experiments/locomo/add_locomo.py:260-421](), [experiments/locomo/add_locomo.py:425-587]()

### Turn-by-Turn Memory Addition

The script processes conversations incrementally rather than in batch:

```python
# From experiments/locomo/add_locomo.py:288-305
for session, timestamp in zip(sessions, timestamps):
    num_turns = len(session) // 2
    for turn_idx in range(num_turns):
        turn_messages = session[turn_idx*2 : turn_idx*2 + 2]
        for msg in turn_messages:
            msg["time_stamp"] = timestamp
        is_last_turn = (session is sessions[-1] and turn_idx == num_turns - 1)
        lightmem.add_memory(
            messages=turn_messages,
            METADATA_GENERATE_PROMPT=METADATA_GENERATE_PROMPT_locomo,
            force_segment=is_last_turn,
            force_extract=is_last_turn,
        )
```

**Incremental Processing**: Each turn (user + assistant pair) is added sequentially. The `force_segment=True` and `force_extract=True` flags are only set on the final turn to trigger buffered content processing. This mimics realistic incremental memory building.

Sources: [experiments/locomo/add_locomo.py:288-305]()

### Pre-Update vs Post-Update Storage

The script maintains two separate Qdrant directories:

| Directory | Purpose | When Created | Entry Count |
|-----------|---------|--------------|-------------|
| `qdrant_post_update/` | Primary storage | During `add_memory()` | Initial extractions |
| `qdrant_pre_update/` | Backup for comparison | After `add_memory()`, before `offline_update()` | Same as post before update |

**Backup Process:**

```python
# From experiments/locomo/add_locomo.py:322-332
source_dir = f'{QDRANT_POST_UPDATE_DIR}/{sample_id}'
backup_dir = f'{QDRANT_PRE_UPDATE_DIR}/{sample_id}'
if os.path.exists(backup_dir):
    shutil.rmtree(backup_dir)
shutil.copytree(source_dir, backup_dir)
```

This enables comparisons of memory counts before and after consolidation.

Sources: [experiments/locomo/add_locomo.py:322-338]()

### Token Statistics Tracking

The script tracks comprehensive token usage for both `add_memory` and `offline_update` phases:

```python
# Token tracking structure
{
    'add_memory': {
        'calls': int,
        'prompt_tokens': int,
        'completion_tokens': int,
        'total_tokens': int
    },
    'update': {
        'calls': int,
        'prompt_tokens': int,
        'completion_tokens': int,
        'total_tokens': int
    }
}
```

Statistics are collected per sample and aggregated globally. The script uses `lightmem.get_token_statistics()` to query cumulative usage.

Sources: [experiments/locomo/add_locomo.py:281-397]()

## Retrieval and QA Evaluation

### QdrantEntryLoader

The `QdrantEntryLoader` class loads memory entries from Qdrant storage with SQLite fallback:

```python
# From experiments/locomo/retrievers.py:18-89
class QdrantEntryLoader:
    def __init__(self, qdrant_path: str):
        self.qdrant_path = qdrant_path
    
    def load_entries(self, collection_name: str, with_vectors: bool = False) -> List[Dict[str, Any]]:
        # Try Qdrant API first
        points = q.get_all(with_vectors=with_vectors, with_payload=True)
        # Fallback to SQLite if needed
        if not points:
            points = self._fallback_sqlite_read(collection_name, with_vectors=with_vectors)
```

**SQLite Fallback**: When Qdrant API calls fail, the loader reads directly from `storage.sqlite` using pickled point objects. This ensures robust entry loading even when the Qdrant server is unavailable.

Sources: [experiments/locomo/retrievers.py:18-89]()

### VectorRetriever

The `VectorRetriever` class performs similarity-based retrieval:

```python
# From experiments/locomo/retrievers.py:91-125
class VectorRetriever:
    def __init__(self, embedder):
        self.embedder = embedder
    
    def retrieve(self, entries: List[Dict], query_text: str, limit: int = 20) -> List[Dict]:
        query_vector = self.embedder.embed(query_text)
        results = []
        for entry in entries:
            score = self._cosine_similarity(query_vector, entry['vector'])
            results.append({'id': str(entry['id']), 'score': float(score), 
                          'payload': entry['payload'], 'source': 'vector'})
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:limit]
```

The retriever embeds the query and computes cosine similarity against all entry vectors, returning the top-k matches sorted by score.

Sources: [experiments/locomo/retrievers.py:91-125]()

### Retrieval Strategies

The `search_locomo.py` script supports two retrieval modes:

#### Combined Retrieval

```python
# From experiments/locomo/search_locomo.py:129-160
def retrieve_combined(entries, retriever, question, total_limit):
    """Retrieve top-k memories across all speakers."""
    combined = retriever.retrieve(entries, question, limit=total_limit)
    for entry in combined:
        entry['_retrieved_speaker'] = payload.get('speaker_name', 'Unknown')
    return combined
```

**Use Case**: Pure similarity-based retrieval without speaker balancing. Highest scoring memories are selected regardless of speaker distribution.

#### Per-Speaker Retrieval

```python
# From experiments/locomo/search_locomo.py:74-126
def retrieve_by_speaker(entries, retriever, question, limit_per_speaker):
    """Retrieve top-k memories from each speaker separately."""
    speaker_groups = {}
    for entry in entries:
        speaker_name = payload.get('speaker_name', 'Unknown')
        speaker_groups.setdefault(speaker_name, []).append(entry)
    
    all_retrieved = []
    for speaker_name, group_entries in speaker_groups.items():
        speaker_retrieved = retriever.retrieve(group_entries, question, limit=limit_per_speaker)
        all_retrieved.extend(speaker_retrieved)
    return all_retrieved
```

**Use Case**: Ensures balanced representation of both speakers in retrieved memories. Prevents one speaker from dominating results.

Sources: [experiments/locomo/search_locomo.py:74-160]()

### Prompt Construction

The `build_prompt_with_speaker_memories()` function formats retrieved memories for the answer generation LLM:

```python
# From experiments/locomo/search_locomo.py:167-223
def build_prompt_with_speaker_memories(question, retrieved_entries):
    speaker_groups = {}
    for entry in retrieved_entries:
        speaker_name = entry.get('_retrieved_speaker', ...)
        speaker_groups.setdefault(speaker_name, []).append(entry)
    
    speaker_1_memories = format_related_memories(speaker_groups[speaker_1_name])
    speaker_2_memories = format_related_memories(speaker_groups[speaker_2_name])
    
    prompt = ANSWER_PROMPT.format(
        speaker_1_name=speaker_1_name,
        speaker_1_memories=speaker_1_memories,
        speaker_2_name=speaker_2_name,
        speaker_2_memories=speaker_2_memories,
        question=question
    )
```

**Memory Formatting**: The `format_related_memories()` function formats each memory as:

```
[Memory recorded on: 15 January 2024, Sunday]
<memory content>
```

This provides temporal context for the LLM to reason about time-dependent questions.

Sources: [experiments/locomo/search_locomo.py:167-223](), [experiments/locomo/retrievers.py:127-143]()

## LLM Judge Evaluation

### Accuracy Prompt

The LLM judge uses a structured prompt to evaluate answer correctness:

```python
# From experiments/locomo/llm_judge.py:25-49
ACCURACY_PROMPT = """
Your task is to label an answer to a question as 'CORRECT' or 'WRONG'. You will be given:
    (1) a question (posed by one user to another user), 
    (2) a 'gold' (ground truth) answer, 
    (3) a generated answer

The point of the question is to ask about something one user should know about the other user 
based on their prior conversations.

The generated answer might be much longer, but you should be generous with your grading - 
as long as it touches on the same topic as the gold answer, it should be counted as CORRECT.

For time related questions, the gold answer will be a specific date, month, year, etc. 
The generated answer might use relative time references (like "last Tuesday" or "next month"), 
but you should be generous with your grading - as long as it refers to the same date or time 
period as the gold answer, it should be counted as CORRECT.

Question: {question}
Gold answer: {gold_answer}
Generated answer: {generated_answer}

Just return the label CORRECT or WRONG in a json format with the key as "label".
"""
```

**Lenient Grading**: The prompt instructs the judge to be generous, accepting semantically equivalent answers even if format differs (e.g., "May 7th" vs "7 May").

Sources: [experiments/locomo/llm_judge.py:25-49]()

### Evaluation Function

```python
# From experiments/locomo/llm_judge.py:52-77
def evaluate_llm_judge(question, gold_answer, generated_answer, 
                       client_obj=None, model_name="gpt-4o-mini"):
    used_client = client_obj if client_obj is not None else client
    response = used_client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": ACCURACY_PROMPT.format(...)}],
        response_format={"type": "json_object"},
        temperature=0.0,
    )
    label = json.loads(extract_json(response.choices[0].message.content))["label"]
    return 1 if label == "CORRECT" else 0
```

**Configuration**:
- Default model: `gpt-4o-mini`
- Temperature: 0.0 (deterministic evaluation)
- Response format: JSON object with `"label"` key
- Returns: Binary score (1 for correct, 0 for wrong)

The `extract_json()` helper strips markdown code fences if present.

Sources: [experiments/locomo/llm_judge.py:52-77](), [experiments/locomo/llm_judge.py:11-22]()

## Running Evaluation Experiments

### Building Memory Collections

```bash
CUDA_VISIBLE_DEVICES=0 nohup python experiments/locomo/add_locomo.py \
    > build_memory.log 2>&1 &
```

**Before Running**: Edit configuration in [experiments/locomo/add_locomo.py:17-52]():
- `API_KEYS`: List of OpenAI API keys for parallel processing
- `API_BASE_URL`: OpenAI-compatible API endpoint
- `LLM_MODEL`: Model name for memory extraction (e.g., `gpt-4o-mini`)
- `LLMLINGUA_MODEL_PATH`: Path to LLMlingua-2 model
- `EMBEDDING_MODEL_PATH`: Path to embedding model
- `DATA_PATH`: Path to LoCoMo dataset JSON
- `MAX_WORKERS`: Number of parallel workers (default: 5)

**Output Structure**:
```
./qdrant_pre_update/
├── sample_001/
│   └── collection/sample_001/storage.sqlite
├── sample_002/
└── ...

./qdrant_post_update/
├── sample_001/
├── sample_002/
└── ...

./logs/YYYYMMDD_HHMMSS/
├── main.log
├── sample_001.log
├── sample_002.log
└── ...
```

Sources: [experiments/locomo/readme.md:13-34](), [experiments/locomo/add_locomo.py:17-52]()

### Evaluating with Search

```bash
CUDA_VISIBLE_DEVICES=0 python experiments/locomo/search_locomo.py \
    --dataset /path/to/locomo10.json \
    --qdrant-dir ./qdrant_post_update \
    --output-dir ./results/evaluation_combined_60 \
    --total-limit 60 \
    --retrieval-mode combined \
    --embedder huggingface \
    --embedding-model-path /path/to/all-MiniLM-L6-v2 \
    --llm-api-key sk-xxx \
    --llm-base-url https://api.openai.com/v1 \
    --llm-model gpt-4o-mini \
    --judge-api-key sk-xxx \
    --judge-base-url https://api.openai.com/v1 \
    --judge-model gpt-4o-mini
```

**Key Parameters:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--retrieval-mode` | `combined` or `per-speaker` | `combined` |
| `--total-limit` | Retrieval limit for combined mode | 60 |
| `--limit-per-speaker` | Retrieval limit per speaker | 60 |
| `--allow-categories` | QA categories to evaluate | `[1, 2, 3, 4]` |
| `--embedder` | `huggingface` or `openai` | `huggingface` |

**Output Files:**
- `./results/sample_<id>.json`: Per-sample detailed results
- `./results/summary.json`: Aggregated metrics and statistics

Sources: [experiments/locomo/readme.md:36-68](), [experiments/locomo/search_locomo.py:437-704]()

## Metrics and Results Format

### Per-Sample Results

Each `sample_<id>.json` contains:

```json
{
  "sample_id": "sample_001",
  "results": [
    {
      "question": "What book was Alice reading?",
      "prediction": "The Name of the Wind by Patrick Rothfuss",
      "reference": "The Name of the Wind",
      "category": 2,
      "retrieved_count": 60,
      "speaker_distribution": {"Alice": 30, "Bob": 30},
      "retrieval_time": 0.234,
      "metrics": {
        "judge_correct": 1,
        "judge_response": "CORRECT"
      },
      "token_usage": {
        "prompt_tokens": 1543,
        "completion_tokens": 12,
        "total_tokens": 1555
      }
    }
  ],
  "token_stats": {
    "total_prompt_tokens": 15430,
    "total_completion_tokens": 120,
    "total_tokens": 15550,
    "api_calls": 10
  }
}
```

Sources: [experiments/locomo/search_locomo.py:416-432]()

### Summary Statistics

The `summary.json` aggregates results across all samples:

```json
{
  "llm_model": "gpt-4o-mini",
  "judge_model": "gpt-4o-mini",
  "total_questions": 1000,
  "total_samples": 100,
  "category_distribution": {
    "1": 250,
    "2": 250,
    "3": 250,
    "4": 250
  },
  "aggregate_metrics": {
    "overall": {
      "judge_correct": {
        "mean": 0.8234,
        "std": 0.3813,
        "count": 1000
      }
    },
    "category_1": {
      "judge_correct": {
        "mean": 0.8560,
        "std": 0.3512,
        "count": 250
      }
    }
  },
  "token_statistics": {
    "total_tokens": 1554300,
    "total_api_calls": 1000,
    "avg_total_tokens_per_call": 1554.3
  }
}
```

Sources: [experiments/locomo/search_locomo.py:617-656]()

## Evaluation Pipeline Data Flow

```mermaid
flowchart TD
    Start["Dataset Sample<br/>conversation + QA pairs"]
    
    subgraph "Memory Building"
        ParseSessions["extract_locomo_sessions()<br/>Parse sessions with timestamps"]
        InitLM["load_lightmem()<br/>Create LightMemory instance"]
        AddLoop["Turn-by-turn loop<br/>add_memory() per turn"]
        ForceExtract["Final turn<br/>force_segment=True, force_extract=True"]
        Backup["shutil.copytree()<br/>qdrant_post -> qdrant_pre"]
        UpdateQueue["construct_update_queue_all_entries()"]
        OfflineUpdate["offline_update_all_entries(score_threshold=0.9)"]
        BuildStats["Token stats<br/>add_tokens, update_tokens"]
    end
    
    subgraph "Retrieval & Evaluation"
        LoadEntries["QdrantEntryLoader.load_entries()<br/>with_vectors=True"]
        LoadQA["Load QA pairs<br/>Filter by allow_categories"]
        EmbedQuery["embedder.embed(question)<br/>Query vector"]
        RetrieveMode{retrieval_mode}
        Combined["retrieve_combined()<br/>Top-k across speakers"]
        PerSpeaker["retrieve_by_speaker()<br/>Top-k per speaker"]
        BuildPrompt["build_prompt_with_speaker_memories()<br/>Format as ANSWER_PROMPT"]
        GenerateAnswer["OpenAI API<br/>Generate answer, track tokens"]
        Judge["evaluate_llm_judge()<br/>CORRECT/WRONG"]
        CollectMetrics["Collect metrics<br/>per question"]
    end
    
    subgraph "Aggregation"
        PerSample["Save sample_<id>.json<br/>All QA results"]
        CategoryStats["Group by category<br/>Calculate mean/std"]
        SummaryJSON["Save summary.json<br/>Global statistics"]
    end
    
    Start --> ParseSessions
    ParseSessions --> InitLM
    InitLM --> AddLoop
    AddLoop --> ForceExtract
    ForceExtract --> Backup
    Backup --> UpdateQueue
    UpdateQueue --> OfflineUpdate
    OfflineUpdate --> BuildStats
    
    BuildStats --> LoadEntries
    LoadEntries --> LoadQA
    LoadQA --> EmbedQuery
    EmbedQuery --> RetrieveMode
    RetrieveMode -->|combined| Combined
    RetrieveMode -->|per-speaker| PerSpeaker
    Combined --> BuildPrompt
    PerSpeaker --> BuildPrompt
    BuildPrompt --> GenerateAnswer
    GenerateAnswer --> Judge
    Judge --> CollectMetrics
    
    CollectMetrics --> PerSample
    PerSample --> CategoryStats
    CategoryStats --> SummaryJSON
```

**End-to-End Flow**: A single sample flows through memory building (producing Qdrant stores), then through retrieval evaluation (producing per-sample results), and finally into aggregated metrics. The pipeline tracks token usage at each LLM call, enabling comprehensive cost analysis.

Sources: [experiments/locomo/add_locomo.py:260-421](), [experiments/locomo/search_locomo.py:226-432]()

## Custom Metadata Extraction Prompt

The LoCoMo experiments use a specialized metadata extraction prompt that differs from the default:

```python
# From experiments/locomo/prompts.py:1-81
METADATA_GENERATE_PROMPT_locomo = """
You are a Personal Information Extractor. 
Your task is to extract **all possible facts or information** about the speakers from a conversation...

Important Instructions:
0. You MUST process messages **strictly in ascending source_id order** (lowest → highest).
1. Extract ALL meaningful information including:
   * Past events and current states
   * Future plans and intentions
   * Thoughts, opinions, and attitudes
   * Wants, hopes, desires, and preferences
2. **CRITICAL - Preserve All Specific Details**:
   - **Full names with context**: "The Name of the Wind" by Patrick Rothfuss (not just "a book")
   - **Complete location names**: Galway, Ireland; The Cliffs of Moher
   - **Specific event names**: benefit basketball game, study abroad program
   ...
4. **Time Handling**: 
   For events with relative time (yesterday, last week, X ago, next month):
   Preserve the relative time and reference the message timestamp.
   Format: "<fact with ALL details> <relative time> <timestamp>."
5. Output format:
   {
     "source_id": "<source_id>",
     "fact": "<completed standalone fact with all specific details>"
   }
"""
```

**Customization**: This prompt emphasizes exhaustive extraction with specific entity preservation. It's passed to `add_memory()` as `METADATA_GENERATE_PROMPT=METADATA_GENERATE_PROMPT_locomo`.

Sources: [experiments/locomo/prompts.py:1-81](), [experiments/locomo/add_locomo.py:302]()

## Token Statistics Analysis

### Collection During Execution

Token statistics are tracked at multiple granularities:

```python
# Per-phase tracking
initial_stats = lightmem.get_token_statistics()
# ... perform operations ...
final_stats = lightmem.get_token_statistics()

# Calculate delta
phase_tokens = final_stats['llm']['add_memory']['total_tokens'] - initial_stats['llm']['add_memory']['total_tokens']
phase_calls = final_stats['llm']['add_memory']['calls'] - initial_stats['llm']['add_memory']['calls']
```

**Tracked Phases**:
1. `add_memory`: Token usage during initial memory extraction
2. `update`: Token usage during offline consolidation
3. Per QA: Token usage for answer generation and judging

Sources: [experiments/locomo/add_locomo.py:281-397](), [experiments/locomo/search_locomo.py:358-391]()

### Reporting Format

Statistics are logged with detailed breakdowns:

```
[Token Statistics - Add Memory]
  Calls:       156
  Prompt:      234,567
  Completion:  12,345
  Total:       246,912

[Token Statistics - Update]
  Calls:       42
  Prompt:      89,123
  Completion:  4,567
  Total:       93,690

[Total Usage]
  API Calls:   198
  Tokens:      340,602
```

This granular tracking enables cost analysis and efficiency optimization.

Sources: [experiments/locomo/add_locomo.py:382-397]()

---

