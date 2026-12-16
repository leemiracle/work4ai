<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 9 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/EntiGraph/entigraph.py](baselines/EntiGraph/entigraph.py)
- [baselines/Genie/genie.py](baselines/Genie/genie.py)
- [baselines/LongForm/longform.py](baselines/LongForm/longform.py)
- [baselines/SELF-QA/self-qa.py](baselines/SELF-QA/self-qa.py)
- [baselines/Wrap/wrap.py](baselines/Wrap/wrap.py)
- [graphgen/bases/base_partitioner.py](graphgen/bases/base_partitioner.py)
- [graphgen/bases/base_storage.py](graphgen/bases/base_storage.py)
- [graphgen/common/init_storage.py](graphgen/common/init_storage.py)
- [graphgen/models/partitioner/bfs_partitioner.py](graphgen/models/partitioner/bfs_partitioner.py)
- [graphgen/models/partitioner/dfs_partitioner.py](graphgen/models/partitioner/dfs_partitioner.py)
- [graphgen/models/partitioner/ece_partitioner.py](graphgen/models/partitioner/ece_partitioner.py)

</details>



This page covers advanced features, research implementations, and specialized techniques in GraphGen. The material includes baseline comparison methods, prompt engineering strategies, the Expected Calibration Error (ECE) partitioning system, and confidence calculation mechanisms. These topics are intended for users who want to understand the research foundations, implement custom partitioning strategies, or extend GraphGen with new capabilities.

For core pipeline operations, see [Data Processing Pipeline](#4). For standard partitioning methods, see [Graph Partitioning](#4.5). For LLM configuration basics, see [LLM Integration](#5).

---

## Baseline Implementations

GraphGen includes five baseline QA generation methods in the `baselines/` directory for benchmarking and comparison purposes. These implementations represent different approaches from research literature and provide reference points for evaluating GraphGen's knowledge-graph-driven methodology.

### Baseline Architecture

All baseline implementations follow a common pattern: they receive text chunks as input and produce question-answer pairs without building an intermediate knowledge graph. Each baseline is a standalone Python module that can be executed independently.

```mermaid
graph TB
    Input["Input Documents<br/>(JSON/JSONL)"]
    
    subgraph Baselines["Baseline Methods"]
        EntiGraph["EntiGraph<br/>baselines/EntiGraph/entigraph.py"]
        Genie["Genie<br/>baselines/Genie/genie.py"]
        Wrap["Wrap<br/>baselines/Wrap/wrap.py"]
        LongForm["LongForm<br/>baselines/LongForm/longform.py"]
        SelfQA["SELF-QA<br/>baselines/SELF-QA/self-qa.py"]
    end
    
    subgraph Shared["Shared Infrastructure"]
        OpenAIClient["OpenAIClient<br/>graphgen.models"]
        Tokenizer["Tokenizer<br/>graphgen.models"]
        Utils["Utils<br/>compute_content_hash<br/>create_event_loop"]
    end
    
    Output["QA Pairs<br/>(JSON Output)"]
    
    Input --> EntiGraph
    Input --> Genie
    Input --> Wrap
    Input --> LongForm
    Input --> SelfQA
    
    EntiGraph --> OpenAIClient
    Genie --> OpenAIClient
    Wrap --> OpenAIClient
    LongForm --> OpenAIClient
    SelfQA --> OpenAIClient
    
    EntiGraph --> Tokenizer
    Genie --> Tokenizer
    Wrap --> Tokenizer
    LongForm --> Tokenizer
    SelfQA --> Tokenizer
    
    EntiGraph --> Utils
    Genie --> Utils
    Wrap --> Utils
    LongForm --> Utils
    SelfQA --> Utils
    
    EntiGraph --> Output
    Genie --> Output
    Wrap --> Output
    LongForm --> Output
    SelfQA --> Output
```

**Sources:** [baselines/EntiGraph/entigraph.py](), [baselines/Genie/genie.py](), [baselines/Wrap/wrap.py](), [baselines/LongForm/longform.py](), [baselines/SELF-QA/self-qa.py]()

### EntiGraph

EntiGraph implements a three-stage entity-centric approach: entity extraction, relation generation, and QA synthesis.

**Pipeline Stages:**

| Stage | System Prompt | Output |
|-------|--------------|--------|
| Entity Extraction | `OPENAI_API_SYSTEM_QUALITY_GENERATE_ENTITIES` | JSON with summary and entity list |
| Relation Generation | `OPENAI_API_SYSTEM_QUALITY_GENERATE_TWO_ENTITY_RELATIONS` | Pairwise entity discussions |
| QA Synthesis | `OPENAI_API_SYSTEM_QUALITY_QA_SFT` | Question-answer pairs |

**Key Implementation Details:**

The `EntiGraph` class [baselines/EntiGraph/entigraph.py:72-107]() initializes three specialized `OpenAIClient` instances, each configured with a different system prompt for its specific task. The entity extraction phase uses JSON mode to ensure structured output [baselines/EntiGraph/entigraph.py:88]().

Entity pair sampling is limited to 10 pairs per document [baselines/EntiGraph/entigraph.py:195]() to control API costs. The relation generation phase creates discussions emphasizing each entity individually and their interaction [baselines/EntiGraph/entigraph.py:35-53]().

**Sources:** [baselines/EntiGraph/entigraph.py:1-349]()

### Genie

Genie uses a simple prompt-based approach with few-shot examples to generate grounded QA pairs directly from documents.

The implementation uses a single `OpenAIClient` with a fixed prompt template [baselines/Genie/genie.py:14-47]() containing four in-context examples. The template emphasizes creating questions and answers that are "grounded in the main point of the document" without adding information not present in the source.

Post-processing extracts questions and answers by splitting on `[question]:` and `[answer]:` markers [baselines/Genie/genie.py:50-55]().

**Sources:** [baselines/Genie/genie.py:1-142]()

### Wrap

Wrap converts paragraphs into conversational QA format using explicit formatting instructions.

The prompt template [baselines/Wrap/wrap.py:14-27]() instructs the model to generate multiple QA pairs separated by `---` delimiters. The system prompt positions the assistant as helpful and polite, following a conversational format.

Post-processing splits responses on `---` and extracts individual QA pairs [baselines/Wrap/wrap.py:30-42]().

**Sources:** [baselines/Wrap/wrap.py:1-126]()

### LongForm

LongForm generates questions by reverse-engineering what instruction a given text could answer.

The approach uses a minimal prompt template [baselines/LongForm/longform.py:14-18]() asking "What kind of instruction could this be the answer to?" The original document content becomes the answer, with the generated instruction becoming the question.

**Sources:** [baselines/LongForm/longform.py:1-109]()

### SELF-QA

SELF-QA implements a two-stage approach: instruction generation followed by reading comprehension.

**Two-Stage Process:**

```mermaid
sequenceDiagram
    participant Doc as "Input Document"
    participant Stage1 as "Instruction Generation"
    participant Stage2 as "Reading Comprehension"
    participant Output as "QA Pairs"
    
    Doc->>Stage1: "Generate ten instruction questions"
    Stage1-->>Stage1: "Parse numbered questions"
    
    loop For each question
        Stage1->>Stage2: "Question + Original Document"
        Stage2->>Stage2: "Generate comprehensive answer"
        Stage2-->>Output: "Question + Answer pair"
    end
```

The first stage generates ten diverse instruction questions [baselines/SELF-QA/self-qa.py:14-24](). The second stage answers each question with reference to the original document [baselines/SELF-QA/self-qa.py:26-36](), producing comprehensive answers without demonstrative pronouns.

The implementation uses nested async processing with a semaphore for concurrency control [baselines/SELF-QA/self-qa.py:68-114]().

**Sources:** [baselines/SELF-QA/self-qa.py:1-179]()

### Baseline Comparison Table

| Method | Stages | Key Feature | Pairs per Document |
|--------|--------|-------------|-------------------|
| EntiGraph | 3 | Entity-centric discussions | Variable (depends on entities) |
| Genie | 1 | Few-shot prompting | 1 |
| Wrap | 1 | Conversational format | Multiple |
| LongForm | 1 | Reverse instruction generation | 1 |
| SELF-QA | 2 | Self-generated instructions | 10 |

**Sources:** [baselines/EntiGraph/entigraph.py](), [baselines/Genie/genie.py](), [baselines/Wrap/wrap.py](), [baselines/LongForm/longform.py](), [baselines/SELF-QA/self-qa.py]()

---

## Prompt Engineering

GraphGen's prompt engineering strategy varies by operator and language. This section documents the prompt templates and their design principles. For full prompt implementations, see the `graphgen/prompts/` directory.

### Prompt Template Organization

Prompts are organized by language and task type:

```mermaid
graph TB
    PromptsDir["graphgen/prompts/"]
    
    subgraph Languages
        EnglishPrompts["English Prompts<br/>(Default)"]
        ChinesePrompts["Chinese Prompts<br/>(Language-specific)"]
    end
    
    subgraph Tasks
        KGExtraction["KG Extraction<br/>Entity + Relation"]
        Summarization["Summarization<br/>Long descriptions"]
        QuizGen["Quiz Generation<br/>Comprehension tests"]
        QAGen["QA Generation<br/>Multiple types"]
    end
    
    PromptsDir --> EnglishPrompts
    PromptsDir --> ChinesePrompts
    
    EnglishPrompts --> KGExtraction
    EnglishPrompts --> Summarization
    EnglishPrompts --> QuizGen
    EnglishPrompts --> QAGen
    
    ChinesePrompts --> KGExtraction
    ChinesePrompts --> Summarization
    ChinesePrompts --> QuizGen
    ChinesePrompts --> QAGen
```

### Knowledge Graph Extraction Prompts

KG extraction uses iterative refinement with structured output requirements. The prompts instruct the LLM to:

1. Extract entities with types and descriptions
2. Identify relationships between entities
3. Output structured JSON with specific fields
4. Handle language-specific entity naming conventions

The `max_loop` parameter controls iterative refinement, allowing the model to extract additional entities missed in earlier passes.

### Summarization Prompts

Long node and edge descriptions are summarized when they exceed token limits. The summarization prompt preserves:
- Key factual information
- Entity relationships
- Context necessary for QA generation

The default token limit for triggering summarization is configurable via the `max_description_tokens` parameter.

### Quiz Generation Prompts

Quiz prompts follow the format used in SELF-QA baselines but are adapted for graph-based context. The prompt receives:
- Node descriptions (entities)
- Edge descriptions (relationships)
- Context from neighboring nodes

The output format varies by quiz type (multiple choice, true/false, fill-in-blank).

### QA Generation Prompts

QA generation prompts are specialized by generation mode:

| Mode | Context Provided | Prompt Strategy |
|------|-----------------|-----------------|
| Atomic | Single node/edge | Direct fact extraction |
| Aggregated | Community subgraph | Multi-hop reasoning required |
| CoT | Community subgraph | Chain-of-thought reasoning steps |
| MultiHop | Multiple connected nodes | Explicit multi-step reasoning |

**Sources:** Documentation references graphgen/prompts/ directory (not provided in files)

---

## Expected Calibration Error (ECE) System

The ECE partitioning system enables knowledge-gap-driven data generation by calculating comprehension loss for each graph unit (node or edge) and grouping units with similar difficulty levels.

### ECE Partitioner Architecture

```mermaid
graph TB
    Input["Knowledge Graph<br/>BaseGraphStorage"]
    
    subgraph QuizJudge["Quiz-Judge Pipeline (Optional)"]
        QuizGen["Quiz Generator<br/>Generate comprehension tests"]
        Trainee["Trainee Model<br/>Answer questions"]
        CalcLoss["Loss Calculator<br/>ECE computation"]
    end
    
    subgraph ECEPartitioner["ECEPartitioner<br/>graphgen/models/partitioner/ece_partitioner.py"]
        SortUnits["_sort_units()<br/>Sort by loss value"]
        SeedSelection["Select seed unit<br/>Based on sampling strategy"]
        BFSExpansion["BFS Community Growth<br/>Prefer similar loss values"]
        CommunityCheck["Check constraints<br/>max_units, max_tokens"]
    end
    
    Output["Communities<br/>with loss metadata"]
    
    Input --> QuizGen
    QuizGen --> Trainee
    Trainee --> CalcLoss
    CalcLoss --> Input
    
    Input --> SortUnits
    SortUnits --> SeedSelection
    SeedSelection --> BFSExpansion
    BFSExpansion --> CommunityCheck
    CommunityCheck --> Output
```

**Sources:** [graphgen/models/partitioner/ece_partitioner.py:1-158]()

### Unit-Based Partitioning

The ECE partitioner treats both nodes and edges as atomic units [graphgen/models/partitioner/ece_partitioner.py:12-13]():

```python
NODE_UNIT: str = "n"
EDGE_UNIT: str = "e"
```

All units are collected and sorted based on their loss metadata [graphgen/models/partitioner/ece_partitioner.py:71-78]():

```python
all_units: List[Tuple[str, Any, dict]] = [
    (NODE_UNIT, nid, d) for nid, d in nodes
] + [(EDGE_UNIT, frozenset((u, v)), d) for u, v, d in edges]

all_units = self._sort_units(all_units, unit_sampling)
```

### Sampling Strategies

The `_sort_units` method [graphgen/models/partitioner/ece_partitioner.py:30-54]() implements three sampling strategies:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `random` | Random shuffle | Baseline comparison |
| `min_loss` | Ascending loss order | Easy content first |
| `max_loss` | Descending loss order | Difficult content prioritization |

The default loss value for units without loss metadata is `-math.log(0.1)` [graphgen/models/partitioner/ece_partitioner.py:38](), representing low confidence.

### BFS Community Growth

Community growth follows the BFS pattern from `BFSPartitioner` [graphgen/models/partitioner/ece_partitioner.py:16]() but applies the sampling strategy when selecting neighbors [graphgen/models/partitioner/ece_partitioner.py:129]():

```python
neighbors = self._sort_units(neighbors, unit_sampling)
```

This ensures that units with similar loss values are grouped together, creating communities focused on specific difficulty levels.

### Constraint Enforcement

The partitioner enforces three constraints during community growth [graphgen/models/partitioner/ece_partitioner.py:109-114]():

1. **Maximum units per community:** `max_units_per_community` parameter
2. **Maximum tokens per community:** `max_tokens_per_community` parameter (based on `length` field)
3. **Minimum units per community:** `min_units_per_community` parameter (filters small communities)

Communities that don't meet the minimum size are discarded [graphgen/models/partitioner/ece_partitioner.py:140-141]().

### Loss Metadata Structure

Each unit's loss is stored in its metadata dictionary with the key `"loss"`. The loss value is computed during the Judge operation and represents the Expected Calibration Error for that specific graph element.

**Sources:** [graphgen/models/partitioner/ece_partitioner.py:1-158](), [graphgen/models/partitioner/bfs_partitioner.py:1-74]()

---

## Confidence Calculation

GraphGen uses token-level probability analysis to calculate confidence metrics and calibration errors. This enables knowledge-gap detection and adaptive partitioning.

### Token Probability Extraction

All LLM clients support token probability extraction through the `logprobs` parameter. The `OpenAIClient` implementation requests the top 5 token probabilities for each generated token.

### Confidence Metrics

GraphGen implements multiple confidence calculation methods:

```mermaid
graph TB
    TokenProbs["Token Probabilities<br/>from LLM API"]
    
    subgraph Methods["Confidence Calculation Methods"]
        JointProb["Joint Probability<br/>Product of token probs"]
        YesNoLoss["Yes/No Loss<br/>Binary classification"]
        Entropy["Entropy-based<br/>Uncertainty measure"]
    end
    
    subgraph ECE["Expected Calibration Error"]
        Binning["Probability Binning<br/>Divide into ranges"]
        Accuracy["Accuracy per Bin<br/>Correct vs predicted"]
        Weighted["Weighted Difference<br/>ECE = sum(|acc - conf|)"]
    end
    
    TokenProbs --> JointProb
    TokenProbs --> YesNoLoss
    TokenProbs --> Entropy
    
    JointProb --> Binning
    YesNoLoss --> Binning
    Entropy --> Binning
    
    Binning --> Accuracy
    Accuracy --> Weighted
    
    Weighted --> Output["Comprehension Loss<br/>Stored in graph metadata"]
```

### Joint Probability

The joint probability method multiplies token probabilities to compute overall sequence confidence:

```
confidence = ∏ P(token_i)
loss = -log(confidence)
```

This approach is used for open-ended generation tasks where the entire response should be coherent.

### Yes/No Loss Function

For quiz questions with binary correct/incorrect answers, the yes/no loss function extracts the probability of the correct answer token:

```
loss = -log(P(correct_token))
```

This is particularly useful for multiple-choice and true/false questions where the trainee model's answer can be directly compared to the ground truth.

### Expected Calibration Error (ECE)

ECE measures the difference between predicted confidence and actual accuracy:

1. **Binning:** Predictions are grouped into bins based on confidence levels (e.g., 0-0.1, 0.1-0.2, ..., 0.9-1.0)
2. **Accuracy Calculation:** For each bin, compute the accuracy (fraction of correct predictions)
3. **Weighted Difference:** ECE = Σ (|accuracy_bin - confidence_bin| × weight_bin)

The weight is typically the proportion of samples in each bin.

### Storage Integration

Confidence and loss values are stored in the graph storage as node and edge metadata. The Judge operator updates these fields:

- `loss`: ECE or negative log-probability
- `confidence`: Raw confidence score
- `correct`: Boolean indicating whether the trainee answered correctly (for quiz questions)

These metadata fields are then used by the ECE partitioner to group similar-difficulty content.

**Sources:** [graphgen/models/partitioner/ece_partitioner.py:38-54](), [graphgen/bases/base_storage.py:1-146]()

---

## Integration with Main Pipeline

The advanced features integrate with GraphGen's main pipeline through optional operator configurations:

```mermaid
graph LR
    subgraph Optional["Optional Pipeline Extension"]
        Quiz["Quiz Operator<br/>Generate tests"]
        Judge["Judge Operator<br/>Calculate ECE loss"]
    end
    
    subgraph Core["Core Pipeline"]
        BuildKG["Build KG<br/>Create graph"]
        Partition["Partition<br/>Use ECE method"]
        Generate["Generate<br/>Produce QA pairs"]
    end
    
    BuildKG --> Quiz
    Quiz --> Judge
    Judge --> BuildKG
    
    BuildKG --> Partition
    Partition --> Generate
```

To enable ECE-based partitioning:

1. Configure the Quiz operator to generate comprehension questions
2. Configure the Judge operator to evaluate trainee responses and compute loss
3. Set the Partition operator's method to `"ece"`
4. Specify the `unit_sampling` strategy (`"random"`, `"min_loss"`, or `"max_loss"`)

The baseline implementations can be executed independently for comparison or integrated into custom evaluation pipelines.

**Sources:** [graphgen/models/partitioner/ece_partitioner.py:56-158](), [baselines/EntiGraph/entigraph.py](), [baselines/Genie/genie.py](), [baselines/Wrap/wrap.py](), [baselines/LongForm/longform.py](), [baselines/SELF-QA/self-qa.py]()

---

