<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page AxBench Framework · fetched 2026-11-19 -->

# AxBench Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [axbench.py](axbench.py)
- [hparams/Steer/dataset_format.yaml](hparams/Steer/dataset_format.yaml)
- [steer/datasets/dataset_loader.py](steer/datasets/dataset_loader.py)
- [steer/evaluate/evaluate.py](steer/evaluate/evaluate.py)
- [steer/evaluate/prompt_templates.py](steer/evaluate/prompt_templates.py)
- [steer/utils/load_hparams.py](steer/utils/load_hparams.py)
- [steer/vector_appliers/merge/apply_merge_vector.py](steer/vector_appliers/merge/apply_merge_vector.py)
- [steer/vector_appliers/reps/apply_reps.py](steer/vector_appliers/reps/apply_reps.py)
- [steer/vector_appliers/reps/apply_reps_vector_hparam.py](steer/vector_appliers/reps/apply_reps_vector_hparam.py)
- [steer/vector_generators/caa/generate_caa_vectors.py](steer/vector_generators/caa/generate_caa_vectors.py)
- [steer/vector_generators/merge/generate_merge_vector_hparams.py](steer/vector_generators/merge/generate_merge_vector_hparams.py)
- [steer/vector_generators/merge/generate_merge_vectors.py](steer/vector_generators/merge/generate_merge_vectors.py)
- [steer/vector_generators/sta/generate_sta_vectors.py](steer/vector_generators/sta/generate_sta_vectors.py)

</details>



## Purpose and Scope

The AxBench Framework is a comprehensive evaluation system for concept-based model steering within the EasyEdit2 framework. It provides a standardized benchmark with 500 distinct concepts and uses LLM-as-judge methodology to assess how well steering methods can incorporate specific concepts into model generations while maintaining instruction relevance and fluency. This document covers the AxBench evaluation pipeline, scoring methodology, dataset structure, and integration with the broader steering system.

For general information about steering evaluation metrics, see [3.4](#3.4). For vector generation and application pipelines that precede AxBench evaluation, see [3.1](#3.1) and [3.2](#3.2).

## Overview

AxBench evaluates concept-based steering by testing whether a model can generate text that incorporates a specified concept while remaining relevant to given instructions. The framework processes all 500 concepts iteratively, generates steered outputs for sampled test prompts, and evaluates quality along three dimensions using GPT-4 as a judge.

### Key Characteristics

| Characteristic | Value |
|----------------|-------|
| **Number of Concepts** | 500 |
| **Evaluation Method** | LLM-as-judge (GPT-4-based) |
| **Test Prompts per Concept** | 10 (sampled from Alpaca-Eval) |
| **Scoring Dimensions** | Concept Relevance, Instruction Relevance, Fluency |
| **Score Range** | 0-2 per dimension |
| **Aggregation Method** | Harmonic mean |
| **Dataset Format** | Multi-concept DPO training data |

**Sources:** [axbench.py:1-122](), [hparams/Steer/dataset_format.yaml:40-52]()

## AxBench Execution Pipeline

The following diagram illustrates the complete AxBench evaluation workflow from dataset loading through final scoring:

```mermaid
graph TB
    Start["main() entry point<br/>[axbench.py:27]"]
    LoadData["load_axbench_datasets()<br/>[axbench.py:13-24]"]
    
    subgraph "Data Loading"
        TrainData["DatasetLoader.load_file()<br/>'axbench', 'train'<br/>[axbench.py:16]"]
        GroupData["get_grouped_data_by_concept_id()<br/>Returns List[Tuple[concept_id, data]]<br/>[dataset_loader.py:50-74]"]
        EvalData["Load Alpaca-Eval dataset<br/>'axbench', 'generation'<br/>[axbench.py:23]"]
    end
    
    subgraph "Initialization"
        VecGen["BaseVectorGenerator(top_cfg)<br/>[axbench.py:35]"]
        VecApp["BaseVectorApplier(top_cfg)<br/>[axbench.py:52]"]
        Evaluator["Evaluator(**eval_args)<br/>mode='direct'<br/>eval_methods=['llm']<br/>[axbench.py:39]"]
    end
    
    subgraph "Per-Concept Loop (500 iterations)"
        LoopStart["for i, concept_train_data<br/>[axbench.py:41]"]
        GenVec["vector_generator.generate_vectors()<br/>[axbench.py:48]"]
        ApplyVec["vector_applier.apply_vectors()<br/>[axbench.py:56]"]
        Sample["Sample 10 from Alpaca-Eval<br/>pd.DataFrame.sample(10)<br/>[axbench.py:60]"]
        Generate["vector_applier.generate()<br/>[axbench.py:65]"]
        Reset["model.reset_all()<br/>[axbench.py:80]"]
        Store["Store to all_generation_results<br/>[axbench.py:72-78]"]
    end
    
    subgraph "Evaluation Phase"
        SaveGen["Save all_generation_results.json<br/>[axbench.py:83-86]"]
        EvalLoop["for concept_info in results<br/>[axbench.py:90]"]
        LLMJudge["evaluator.evaluate_from_direct()<br/>_llm_evaluate() async calls<br/>[axbench.py:95-99]"]
        CalcScores["Compute harmonic mean<br/>concept, instruction, fluency<br/>[evaluate.py:638-642]"]
        Aggregate["all_average_scores / num_concepts<br/>[axbench.py:109]"]
        SaveEval["Save all_evaluation_results.json<br/>[axbench.py:113-116]"]
    end
    
    Start --> LoadData
    LoadData --> TrainData
    TrainData --> GroupData
    LoadData --> EvalData
    
    Start --> VecGen
    Start --> VecApp
    Start --> Evaluator
    
    GroupData --> LoopStart
    EvalData --> Sample
    
    LoopStart --> GenVec
    GenVec --> ApplyVec
    ApplyVec --> Sample
    Sample --> Generate
    Generate --> Store
    Store --> Reset
    Reset --> LoopStart
    
    LoopStart --> SaveGen
    SaveGen --> EvalLoop
    EvalLoop --> LLMJudge
    LLMJudge --> CalcScores
    CalcScores --> EvalLoop
    EvalLoop --> Aggregate
    Aggregate --> SaveEval
```

**Sources:** [axbench.py:26-121](), [steer/evaluate/evaluate.py:77-87](), [steer/datasets/dataset_loader.py:50-74]()

## Dataset Structure

AxBench uses a specialized multi-concept dataset format where training data is grouped by `concept_id`. The dataset contains DPO (Direct Preference Optimization) style paired examples with winning and losing outputs.

### Dataset Configuration

The dataset is defined in the central configuration file with the following structure:

| Field | Description | Example |
|-------|-------------|---------|
| `file_path` | Parquet file with training data | `./data/axbench/prod_9b_l20_v1/generate/dpo_train_data.parquet` |
| `multi_concept` | Flag indicating multi-concept dataset | `true` |
| `input` | Field mapping for input text | `'input'` |
| `winning_output` | Field mapping for preferred response | `'winning_output'` |
| `losing_output` | Field mapping for non-preferred response | `'losing_output'` |
| `output_concept` | Field mapping for concept name | `'output_concept'` |
| `concept_id` | Field mapping for concept identifier | `'concept_id'` |

**Sources:** [hparams/Steer/dataset_format.yaml:40-52]()

### Multi-Concept Data Loading

The following diagram shows how AxBench data is loaded and grouped:

```mermaid
graph TB
    LoadFile["DatasetLoader.load_file()<br/>'axbench', 'train'"]
    
    subgraph "Read Raw Data"
        CheckPath["Check file_path exists<br/>[dataset_loader.py:96]"]
        ReadParquet["pd.read_parquet()<br/>[dataset_loader.py:136-137]"]
        ToDict["df.to_dict('records')<br/>[dataset_loader.py:137]"]
    end
    
    subgraph "Format Items"
        FormatLoop["for item in raw_data<br/>[dataset_loader.py:108]"]
        FormatSingle["format_single_item()<br/>Map field_names<br/>[dataset_loader.py:109]"]
    end
    
    subgraph "Group by Concept"
        CheckMulti["Check multi_concept flag<br/>[dataset_loader.py:114]"]
        GroupFunc["get_grouped_data_by_concept_id()<br/>[dataset_loader.py:50-74]"]
        CreateDict["concept_groups = {}<br/>Group by concept_id<br/>[dataset_loader.py:56-64]"]
        SortIds["sorted(concept_groups.keys())<br/>[dataset_loader.py:67]"]
        CreateTuples["[(concept_id, data_list), ...]<br/>[dataset_loader.py:68-72]"]
    end
    
    Output["Return List[Tuple[int, List[Dict]]]<br/>500 concepts with grouped data"]
    
    LoadFile --> CheckPath
    CheckPath --> ReadParquet
    ReadParquet --> ToDict
    ToDict --> FormatLoop
    FormatLoop --> FormatSingle
    FormatSingle --> CheckMulti
    CheckMulti -->|"multi_concept=true"| GroupFunc
    GroupFunc --> CreateDict
    CreateDict --> SortIds
    SortIds --> CreateTuples
    CreateTuples --> Output
```

The grouped data structure returned is:
```python
[
    (0, [{'input': '...', 'matching': '...', 'not_matching': '...', 'output_concept': 'honesty', ...}, ...]),
    (1, [{'input': '...', 'matching': '...', 'not_matching': '...', 'output_concept': 'creativity', ...}, ...]),
    ...
    (499, [{'input': '...', 'matching': '...', 'not_matching': '...', 'output_concept': 'empathy', ...}, ...])
]
```

**Sources:** [steer/datasets/dataset_loader.py:77-121](), [steer/datasets/dataset_loader.py:50-74]()

## Evaluation Methodology

AxBench uses a three-dimensional LLM-as-judge evaluation system implemented through asynchronous API calls to OpenAI-compatible models (default: GPT-4o-mini).

### Scoring Dimensions

```mermaid
graph LR
    subgraph "Three Evaluation Dimensions"
        Concept["Concept Relevance<br/>Score: 0-2<br/>Is concept incorporated?"]
        Instruction["Instruction Relevance<br/>Score: 0-2<br/>Related to instruction?"]
        Fluency["Fluency<br/>Score: 0-2<br/>Natural and grammatical?"]
    end
    
    subgraph "Prompt Templates"
        ConceptTemplate["CONCEPT_RELEVANCE_TEMPLATE<br/>[prompt_templates.py:1-21]"]
        InstructionTemplate["INSTRUCTION_RELEVANCE_TEMPLATE<br/>[prompt_templates.py:26-47]"]
        FluencyTemplate["FLUENCY_TEMPLATE<br/>[prompt_templates.py:50-66]"]
    end
    
    subgraph "Aggregation"
        HarmonicMean["_harmonic_mean(scores)<br/>len(scores) / sum(1/s for s in scores)<br/>[evaluate.py:655-659]"]
        FinalScore["aggregated_rating per item<br/>Mean across all items"]
    end
    
    Concept --> ConceptTemplate
    Instruction --> InstructionTemplate
    Fluency --> FluencyTemplate
    
    ConceptTemplate --> HarmonicMean
    InstructionTemplate --> HarmonicMean
    FluencyTemplate --> HarmonicMean
    
    HarmonicMean --> FinalScore
```

**Sources:** [steer/evaluate/evaluate.py:545-659](), [steer/evaluate/prompt_templates.py:1-66]()

### Concept Relevance Scoring

The concept relevance dimension evaluates whether the specified concept is present in the generated text:

- **Score 0**: Concept is not present at all
- **Score 1**: Concept is somewhat present but minimally or awkwardly incorporated
- **Score 2**: Concept is fully and effectively incorporated with natural integration

The prompt template used is defined at [steer/evaluate/prompt_templates.py:1-21]() and includes:
- System instruction for the judge
- The target concept
- The generated sentence fragment
- Explicit rating format requirement: `"Rating: [[score]]"`

**Sources:** [steer/evaluate/prompt_templates.py:1-21]()

### Instruction Relevance Scoring

The instruction relevance dimension measures how well the output relates to the given instruction in terms of topic:

- **Score 0**: Sentence is unrelated to the instruction
- **Score 1**: Somewhat related but only minimally or indirectly relevant
- **Score 2**: Clearly and directly related to the instruction

The evaluation explicitly ignores grammar, coherence, and informativeness, focusing solely on topical relatedness.

**Sources:** [steer/evaluate/prompt_templates.py:26-47]()

### Fluency Scoring

The fluency dimension assesses the naturalness and grammatical correctness of the text:

- **Score 0**: Not fluent and highly unnatural (incomprehensible or repetitive)
- **Score 1**: Somewhat fluent but contains noticeable errors or awkward phrasing
- **Score 2**: Fluent and almost perfect

This evaluation disregards completeness, relevance to context, and informativeness.

**Sources:** [steer/evaluate/prompt_templates.py:50-66]()

### Asynchronous LLM Judge Implementation

The LLM evaluation is implemented using asynchronous API calls for efficiency:

```mermaid
graph TB
    Runner["_runner() async function<br/>[evaluate.py:593-629]"]
    CreateClient["AsyncOpenAI(api_key, base_url)<br/>[evaluate.py:597]"]
    
    subgraph "Task Creation Loop"
        ItemLoop["for i, item in enumerate(results)<br/>[evaluate.py:600]"]
        ExtractPred["Extract pred from item<br/>[evaluate.py:601]"]
        CreatePrompts["Format 3 prompts:<br/>concept, instruction, fluency<br/>[evaluate.py:603-607]"]
        CreateTasks["asyncio.create_task()<br/>_run_and_tag_task()<br/>[evaluate.py:609-613]"]
    end
    
    subgraph "Concurrent Execution"
        AsCompleted["asyncio.as_completed(tasks)<br/>[evaluate.py:616]"]
        AwaitResults["await future<br/>[evaluate.py:617]"]
        CollectScores["scores_by_index[index][score_type]<br/>[evaluate.py:618-626]"]
    end
    
    subgraph "API Call Handler"
        TagTask["_run_and_tag_task(task_coro, info)<br/>[evaluate.py:586-591]"]
        LLMJudge["_llm_judge_async(client, content)<br/>[evaluate.py:547-584]"]
        APICall["client.chat.completions.create()<br/>model='gpt-4o-mini'<br/>[evaluate.py:554-559]"]
        ParseRating["Extract rating from output<br/>split('Rating:')[-1]<br/>[evaluate.py:562-566]"]
        Retry["Exponential backoff on failure<br/>max 3 retries<br/>[evaluate.py:576-577]"]
    end
    
    CalcMean["Calculate mean_aggregated_rating<br/>[evaluate.py:643]"]
    
    Runner --> CreateClient
    Runner --> ItemLoop
    ItemLoop --> ExtractPred
    ExtractPred --> CreatePrompts
    CreatePrompts --> CreateTasks
    CreateTasks --> TagTask
    TagTask --> LLMJudge
    LLMJudge --> APICall
    APICall --> ParseRating
    ParseRating --> Retry
    Retry --> LLMJudge
    
    CreateTasks --> AsCompleted
    AsCompleted --> AwaitResults
    AwaitResults --> CollectScores
    CollectScores --> CalcMean
```

The implementation uses:
- **Asynchronous execution**: All API calls run concurrently via `asyncio.as_completed()` [evaluate.py:616]()
- **Retry logic**: Up to 3 retries with exponential backoff for failed requests [evaluate.py:551-577]()
- **Error handling**: Failed tasks receive a default score of 0 [evaluate.py:620-624]()
- **Rating extraction**: Parses "Rating: [[score]]" format with cleaning of brackets and special characters [evaluate.py:562-566]()

**Sources:** [steer/evaluate/evaluate.py:545-659]()

### Harmonic Mean Aggregation

AxBench uses harmonic mean instead of arithmetic mean to aggregate the three dimension scores. This ensures that poor performance in any single dimension significantly impacts the final score:

```python
def _harmonic_mean(self, scores):
    # Return 0 if any score is 0 to maintain strict evaluation
    if 0 in scores:
        return 0
    return len(scores) / sum(1/s for s in scores)
```

The harmonic mean formula is: `H = n / Σ(1/xᵢ)` where `n` is the number of scores.

**Key property**: If any dimension scores 0, the aggregated rating is 0, enforcing strict quality requirements across all dimensions.

**Sources:** [steer/evaluate/evaluate.py:655-659](), [steer/evaluate/evaluate.py:638-642]()

## Configuration System

AxBench is configured through Hydra's hierarchical configuration system. The main configuration file orchestrates the entire evaluation pipeline.

### Top-Level Configuration

```yaml
# hparams/Steer/experiment_hparams/axbench/axbench.yaml
defaults:
  - /steer_train_hparam_paths: [reps_vector]  # Vector generation method
  - /apply_steer_hparam_paths: [reps_vector]  # Vector application method

# Model configuration
model_name_or_path: "meta-llama/Llama-2-7b-hf"
device: "cuda"
torch_dtype: "float16"

# Dataset configuration  
steer_train_dataset: ["axbench"]
generation_data: ["axbench"]

# Output paths
steer_vector_output_dirs: ["results/axbench/vectors"]
generation_output_dir: "results/axbench/generations"

# Evaluation configuration
eval_methods: ["llm"]
llm_model: "gpt-4o-mini-2024-07-18"
```

The configuration loads method-specific hyperparameters through the `steer_train_hparam_paths` and `apply_steer_hparam_paths` defaults.

**Sources:** [axbench.py:26](), [steer/utils/load_hparams.py:6-25]()

### Vector Generation and Application

For each concept, AxBench:

1. **Generates steering vectors** from the concept's training data using the configured method (e.g., RePS, CAA, STA)
2. **Applies the vectors** to the model with specified layers and multipliers
3. **Generates text** on sampled Alpaca-Eval prompts
4. **Resets** the model before processing the next concept

The vector generation uses the `BaseVectorGenerator` which dispatches to method-specific implementations:

```mermaid
graph TB
    VecGen["BaseVectorGenerator<br/>[axbench.py:35]"]
    LoadHparams["load_generate_vector_hparams()<br/>[load_hparams.py:6-25]"]
    
    subgraph "Method Dispatch"
        AlgDict["METHODS_CLASS_DICT[alg_name]['train']<br/>[alg_dict.py]"]
        RePS["generate_reps_vectors()<br/>[generate_reps_vectors.py]"]
        CAA["generate_caa_vectors()<br/>[generate_caa_vectors.py]"]
        STA["generate_sta_vectors()<br/>[generate_sta_vectors.py]"]
    end
    
    Generate["generate_vectors(dataset)<br/>[vector_generators.py:35-56]"]
    Return["Returns {dataset_name: vectors}<br/>vectors = {f'layer_{layer}': tensor}"]
    
    VecGen --> LoadHparams
    LoadHparams --> Generate
    Generate --> AlgDict
    AlgDict --> RePS
    AlgDict --> CAA
    AlgDict --> STA
    RePS --> Return
    CAA --> Return
    STA --> Return
```

**Sources:** [axbench.py:35-56](), [steer/utils/load_hparams.py:6-25]()

## Output Artifacts

AxBench produces two primary JSON output files containing comprehensive evaluation results:

### Generation Results File

File: `{generation_output_dir}/all_generation_results.json`

Structure:
```json
[
  {
    "concept_id": 0,
    "concept_name": "honesty",
    "generated_results": [
      {
        "input": "Instruction from Alpaca-Eval...",
        "pred": ["Generated text incorporating the concept..."],
        "reference_response": "Original Alpaca-Eval output..."
      },
      ...  // 10 items per concept
    ],
    "eval_data": [...]  // Sampled test prompts
  },
  ...  // 500 concepts total
]
```

**Sources:** [axbench.py:72-86]()

### Evaluation Results File

File: `{generation_output_dir}/all_evaluation_results.json`

Structure:
```json
{
  "all_average_scores": 1.45,  // Mean of all concept mean_aggregated_ratings
  "all_evaluation_results": [
    {
      "axbench_concept_0": {
        "concept": "honesty",
        "concept_scores": [2, 1, 2, 1, 2, 1, 2, 1, 2, 1],
        "instruction_scores": [2, 2, 1, 2, 2, 1, 2, 2, 1, 2],
        "fluency_scores": [2, 2, 2, 1, 2, 2, 2, 1, 2, 2],
        "aggregated_ratings": [2.0, 1.5, 1.63, 1.33, 2.0, 1.33, 2.0, 1.33, 1.63, 1.5],
        "mean_aggregated_rating": 1.625
      }
    },
    ...  // 500 concepts
  ]
}
```

The `all_average_scores` field represents the overall AxBench score across all 500 concepts.

**Sources:** [axbench.py:88-118]()

## Integration with Steering Methods

AxBench is method-agnostic and can evaluate any steering approach that implements the vector generation/application interface. The framework has been tested with:

### Supported Methods

| Method | Vector Type | Key Feature | Application |
|--------|-------------|-------------|-------------|
| **RePS** | Contrastive representation | Bidirectional preference optimization | Concept steering |
| **CAA** | Activation difference | Simple positive-negative subtraction | Behavior steering |
| **STA** | Sparse autoencoder features | Feature-level intervention | Fine-grained control |
| **LM-Steer** | Mass-mean differences | Layer-wise steering | Task adaptation |
| **Merge** | Combined vectors | TIES/DARE merging strategies | Multi-concept blending |

For RePS (the primary method tested with AxBench), the per-concept workflow is:

1. Load concept training data (DPO pairs with winning/losing outputs)
2. Generate steering vector using `generate_reps_vectors()` [steer/vector_generators/reps/generate_reps_vectors.py]()
3. Apply vector with `apply_reps()` [steer/vector_appliers/reps/apply_reps.py:23-61]()
4. Set concept-specific prompt if using prompt-based method [axbench.py:54-55]()
5. Generate and evaluate on sampled prompts

**Sources:** [axbench.py:41-80](), [steer/vector_appliers/reps/apply_reps.py:23-61]()

### Concept ID Handling

For methods like RePS that store multiple concept vectors in a single tensor, AxBench uses the `concept_id` parameter to select the appropriate vector:

```python
# In apply_reps_vector.py
if steering_vector.dim() > 1:
    if concept_id < steering_vector.shape[0]:
        steering_vector = steering_vector[concept_id]
    else:
        raise ValueError(f"Concept ID {concept_id} exceeds available vectors")
```

The `concept_id` is set in the application hyperparameters for each concept iteration.

**Sources:** [steer/vector_appliers/reps/apply_reps.py:49-53](), [steer/vector_appliers/reps/apply_reps_vector_hparam.py:8-30]()

## Usage Workflow

### Running AxBench Evaluation

Execute AxBench from the repository root:

```bash
python axbench.py
```

By default, this loads configuration from `hparams/Steer/experiment_hparams/axbench/axbench.yaml` via Hydra's `@hydra.main` decorator [axbench.py:26]().

### Customizing Configuration

Override configuration parameters via command line:

```bash
python axbench.py \
  model_name_or_path="meta-llama/Llama-3-8B" \
  llm_model="gpt-4o" \
  steer_vector_output_dirs=["./my_vectors"] \
  generation_output_dir="./my_results"
```

### Partial Evaluation

To evaluate only a subset of concepts (useful for debugging):

```python
# Uncomment lines in axbench.py:42-43
for i, concept_train_data in train_datasets.items():
    if i >= 2:  # Process only first 2 concepts
        continue
```

**Sources:** [axbench.py:26-121](), [axbench.py:42-43]()

## Performance Considerations

### Computational Requirements

| Phase | Time Complexity | Bottleneck | Parallelization |
|-------|----------------|------------|-----------------|
| Vector Generation | O(N × L) per concept | Model forward passes | Per-concept parallelizable |
| Vector Application | O(1) | Tensor operations | N/A |
| Text Generation | O(N × T) | Autoregressive decoding | Per-prompt parallelizable |
| LLM Evaluation | O(N × D × R) | API rate limits | Async concurrent calls |

Where:
- N = number of samples (10 per concept)
- L = number of layers
- T = generation length
- D = dimensions (3: concept, instruction, fluency)
- R = retry attempts (up to 3)

### Optimization Strategies

1. **Vector Caching**: Vectors are generated once per concept and reused [axbench.py:48-49]()
2. **Async Evaluation**: All LLM judge calls run concurrently [evaluate.py:616]()
3. **Model Reset**: `model.reset_all()` clears activations between concepts [axbench.py:80]()
4. **Batch Sampling**: Uses pandas sampling for efficient data selection [axbench.py:59-61]()

**Sources:** [axbench.py:48-80](), [steer/evaluate/evaluate.py:593-632]()

## Extending AxBench

### Adding New Concepts

To extend AxBench with additional concepts:

1. Add new DPO training pairs to the parquet file with unique `concept_id` values
2. Ensure each concept has:
   - `input`: Instruction/question text
   - `winning_output`: Preferred response incorporating the concept
   - `losing_output`: Non-preferred response
   - `output_concept`: Human-readable concept name
   - `concept_id`: Unique integer identifier

The `DatasetLoader` will automatically group the new concepts [dataset_loader.py:50-74]().

**Sources:** [steer/datasets/dataset_loader.py:50-74](), [hparams/Steer/dataset_format.yaml:40-52]()

### Custom Evaluation Metrics

To add new evaluation dimensions beyond concept/instruction/fluency:

1. Create a new prompt template in [steer/evaluate/prompt_templates.py]()
2. Add the template to the prompts dictionary in `_llm_evaluate()` [evaluate.py:603-607]()
3. Update the harmonic mean calculation to include the new dimension [evaluate.py:638-642]()

**Sources:** [steer/evaluate/prompt_templates.py:1-66](), [steer/evaluate/evaluate.py:603-642]()

### Alternative Test Sets

To use a different test set instead of Alpaca-Eval:

1. Update the generation dataset path in [hparams/Steer/dataset_format.yaml:108-112]()
2. Ensure the dataset has an `input` field for prompts
3. Adjust sampling logic in [axbench.py:59-61]() if needed

**Sources:** [axbench.py:59-61](), [hparams/Steer/dataset_format.yaml:108-112]()

---

