<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · page 7 Advanced Topics · fetched 2026-11-24 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multichecklist/__init__.py](multichecklist/__init__.py)
- [multichecklist/checklist_templates.tsv](multichecklist/checklist_templates.tsv)
- [scripts/train_xcopa.sh](scripts/train_xcopa.sh)
- [third_party/run_xcopa.py](third_party/run_xcopa.py)
- [third_party/siqa_data/siqa_data.py](third_party/siqa_data/siqa_data.py)
- [third_party/xcopa_data/xcopa_data.py](third_party/xcopa_data/xcopa_data.py)

</details>



This section covers specialized components and advanced usage patterns in the XTREME benchmark that go beyond standard fine-tuning workflows. It documents the multi-stage training pipeline for XCOPA (a causal reasoning task requiring transfer learning from related datasets) and the multichecklist template system for comprehensive multilingual model evaluation.

For standard training workflows, see [Standard Fine-tuning](#4.3). For task-specific details on XCOPA, see [Classification Tasks](#3.3).

---

## Multi-Stage Training (XCOPA Pipeline)

XCOPA (Cross-lingual Choice of Plausible Alternatives) uses a unique three-stage training approach to overcome data scarcity. Unlike other XTREME tasks that train directly on English task data, XCOPA first pre-trains on Social IQa (a related but larger English commonsense reasoning dataset), then fine-tunes on English COPA, and finally evaluates on multilingual XCOPA test sets. This transfer learning strategy improves zero-shot cross-lingual performance on the target task.

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph Stage1["Stage 1: SIQA Pre-training"]
        SIQA_DATA["Social IQa Dataset<br/>socialIQa_v1.4_trn.jsonl<br/>33,410 examples<br/>3-way multiple choice"]
        SIQA_LOADER["load_dataset('siqa_data', 'en')"]
        SIQA_TRAIN["run_xcopa.py<br/>task='siqa'<br/>3 answer choices"]
        SIQA_MODEL["Model Checkpoint<br/>outputs/siqa/MODEL-LR-epoch-MaxLen/"]
    end
    
    subgraph Stage2["Stage 2: English COPA Fine-tuning"]
        COPA_DATA["English COPA<br/>train-en.jsonl<br/>400 examples<br/>2-way multiple choice"]
        COPA_LOADER["load_dataset('xcopa_data', 'en')"]
        COPA_TRAIN["run_xcopa.py<br/>task='xcopa'<br/>train_lang='en'<br/>2 answer choices"]
        COPA_MODEL["Model Checkpoint<br/>outputs/xcopa/MODEL-LR-epoch-MaxLen/"]
    end
    
    subgraph Stage3["Stage 3: Multilingual Prediction"]
        XCOPA_TEST["XCOPA Test Sets<br/>test-{lang}.jsonl<br/>11 languages<br/>500 examples each"]
        XCOPA_LOADER["load_dataset('xcopa_data', lang)"]
        XCOPA_PRED["run_xcopa.py<br/>do_predict<br/>predict_langs='et,ht,id,...'"]
        PREDICTIONS["test-{lang}.jsonl<br/>Predictions per language"]
    end
    
    SIQA_DATA --> SIQA_LOADER
    SIQA_LOADER --> SIQA_TRAIN
    SIQA_TRAIN --> SIQA_MODEL
    
    SIQA_MODEL -->|"model_name_or_path"| COPA_TRAIN
    COPA_DATA --> COPA_LOADER
    COPA_LOADER --> COPA_TRAIN
    COPA_TRAIN --> COPA_MODEL
    
    COPA_MODEL -->|"model_name_or_path"| XCOPA_PRED
    XCOPA_TEST --> XCOPA_LOADER
    XCOPA_LOADER --> XCOPA_PRED
    XCOPA_PRED --> PREDICTIONS
```

**Sources:** [scripts/train_xcopa.sh:56-115](), [third_party/run_xcopa.py:246-251]()

### Dataset Builder Configurations

Both SIQA and XCOPA use HuggingFace `datasets` library builders with multiple configurations to support various training scenarios:

| Configuration | Dataset | Purpose | Data Source |
|--------------|---------|---------|-------------|
| `en` | siqa_data | Standard English SIQA training | `download/siqa/socialIQa_v1.4_trn.jsonl` |
| `en` | xcopa_data | English COPA training + validation | `download/xcopa/train-en.jsonl`, `val-en.jsonl` |
| `{lang}` | xcopa_data | Monolingual test (11 langs) | `download/xcopa/test-{lang}.jsonl` |
| `translate_train_{lang}` | siqa_data | Machine-translated SIQA per language | `download/siqa_translate_train/socialIQa_v1.4_{lang}_translate_train.jsonl` |
| `translate_train_{lang}` | xcopa_data | Machine-translated COPA per language | `download/xcopa_translate_train/xcopa_{lang}_translate_train.jsonl` |
| `translate_train_all` | siqa_data | Combined translated SIQA (all langs) | Multiple translated files + English |
| `translate_train_all` | xcopa_data | Combined translated COPA (all langs) | Multiple translated files + English |

The `translate_train_*` configurations support translate-train approaches where models train on machine-translated data in target languages. The repository includes infrastructure for this but the standard XCOPA training uses English-only training.

**Sources:** [third_party/siqa_data/siqa_data.py:58-64](), [third_party/xcopa_data/xcopa_data.py:80-86]()

### Data Format and Preprocessing

```mermaid
graph LR
    subgraph SIQA["Social IQa Format"]
        SIQA_RAW["context: string<br/>question: string<br/>answerA: string<br/>answerB: string<br/>answerC: string<br/>correct: 'A'|'B'|'C'"]
        SIQA_PROC["Input: context + question<br/>Choices: [answerA, answerB, answerC]<br/>Label: 0|1|2"]
    end
    
    subgraph COPA["COPA/XCOPA Format"]
        COPA_RAW["premise: string<br/>question: 'cause'|'effect'<br/>choice1: string<br/>choice2: string<br/>label: 0|1"]
        COPA_PROC["Input: premise + 'What was the {question}?'<br/>Choices: [choice1, choice2]<br/>Label: 0|1"]
    end
    
    SIQA_RAW -->|"preprocess_function"| SIQA_PROC
    COPA_RAW -->|"preprocess_function"| COPA_PROC
    
    SIQA_PROC --> TOKENIZER["Tokenizer<br/>Flatten choices<br/>Create input_ids for each choice<br/>Un-flatten into batch"]
    COPA_PROC --> TOKENIZER
    
    TOKENIZER --> MODEL["AutoModelForMultipleChoice<br/>Computes logits per choice<br/>Returns classification scores"]
```

The preprocessing function in [third_party/run_xcopa.py:302-337]() handles task-specific formatting:

- **SIQA**: Combines `context` and `question` fields as the first sentence, uses `answerA/B/C` as three choices
- **XCOPA**: Combines `premise` and expanded `question` (e.g., "What was the cause?") as the first sentence, uses `choice1/2` as two choices

Both tasks tokenize each choice separately, then reshape from flattened format `[batch_size * num_choices]` back to `[batch_size, num_choices, seq_length]` for the model.

**Sources:** [third_party/run_xcopa.py:288-337](), [third_party/siqa_data/siqa_data.py:153-175]()

### Stage Execution Flow

```mermaid
sequenceDiagram
    participant Script as train_xcopa.sh
    participant SIQA as run_xcopa.py<br/>(SIQA)
    participant COPA as run_xcopa.py<br/>(COPA)
    participant Predict as run_xcopa.py<br/>(Predict)
    
    Note over Script: Stage 1: SIQA Pre-training
    Script->>SIQA: task=siqa<br/>train_lang=en<br/>do_train=True
    SIQA->>SIQA: Load siqa_data builder
    SIQA->>SIQA: Train on 33K examples<br/>3-way classification
    SIQA-->>Script: Save to outputs/siqa/
    
    Note over Script: Stage 2: English COPA
    Script->>COPA: task=xcopa<br/>train_lang=en<br/>model_name_or_path=outputs/siqa/<br/>do_train=True
    COPA->>COPA: Load from SIQA checkpoint
    COPA->>COPA: Fine-tune on 400 examples<br/>2-way classification
    COPA-->>Script: Save to outputs/xcopa/
    
    Note over Script: Stage 3: Multilingual Test
    Script->>Predict: task=xcopa<br/>model_name_or_path=outputs/xcopa/<br/>predict_langs=et,ht,id,...<br/>do_predict=True
    loop For each language
        Predict->>Predict: Load test-{lang}.jsonl
        Predict->>Predict: Generate predictions
        Predict-->>Script: Save test-{lang}.jsonl
    end
```

The shell script [scripts/train_xcopa.sh:56-115]() orchestrates all three stages:

1. **Lines 56-76**: Trains on SIQA with `--do_train --do_eval --do_predict` (though predict is unused)
2. **Lines 78-100**: Loads SIQA checkpoint, trains on English COPA with same flags
3. **Lines 105-115**: Loads COPA checkpoint, runs prediction-only on 11 XCOPA test languages

Key implementation details:
- `checkpoint = None` at line 378 ensures training starts from step 0 even when loading a pretrained model
- `--tokenizer_name ${MODEL}` at line 89 prevents tokenizer loading issues with XLM-R
- Hyperparameters adjusted by model size (lines 44-54): larger models use smaller batch size with higher gradient accumulation

**Sources:** [scripts/train_xcopa.sh:44-115](), [third_party/run_xcopa.py:371-429]()

### Transfer Learning Rationale

The multi-stage approach addresses several challenges:

1. **Data scarcity**: English COPA has only 400 training examples, too few for robust model training
2. **Task similarity**: Social IQa tests commonsense reasoning about social situations, similar to COPA's causal reasoning
3. **Domain adaptation**: Pre-training on 33K SIQA examples provides a stronger initialization than raw multilingual encoder
4. **Answer choice mismatch**: SIQA uses 3-way classification while COPA uses 2-way, but the final layer adapts during stage 2

This strategy is task-specific to XCOPA. Other XTREME classification tasks (XNLI, PAWS-X) train directly on their English data without intermediate pre-training stages.

**Sources:** [third_party/run_xcopa.py:16-17](), [scripts/train_xcopa.sh:1-20]()

---

## Checklist Templates

The `multichecklist` directory contains a linguistic template system for systematically evaluating model capabilities across 100+ languages. This component is separate from the core XTREME benchmark tasks but provides infrastructure for checklist-style behavioral testing of multilingual models.

### Template File Structure

The template system consists of a single TSV file [multichecklist/checklist_templates.tsv:1-61]() with the following structure:

```mermaid
graph TB
    subgraph TSV["checklist_templates.tsv Structure"]
        HEADER["Row 1: Header<br/>Field | en | af | my | et | ... (100+ langs)"]
        
        subgraph Template1["Template 1: Comparatives"]
            T1_NAME["Name: A is COMP than B"]
            T1_CAP["Capability: Vocabulary"]
            T1_CONTEXT["Context: {first_name} is {adj[0]} than {first_name1}"]
            T1_Q1["Question: Who is less {adj[1]}?"]
            T1_A1["Answer: {first_name1}"]
            T1_Q2["Question: Who is {adj[0]}?"]
            T1_A2["Answer: {first_name}"]
            T1_ADJ["adj: older/old, smarter/smart, ..."]
        end
        
        subgraph Template2["Template 2: Intensifiers"]
            T2_NAME["Name: Intensifiers and reducers"]
            T2_CAP["Capability: Vocabulary"]
            T2_CONTEXT["Context: {first_name} is {very} {s}...<br/>Multiple context variations"]
            T2_Q["Question: Who is most {s}...?"]
            T2_A["Answer: {first_name}"]
            T2_STATE["state: excited, enthusiastic, ..."]
            T2_VERY["very: very, extremely, ..."]
            T2_SOMEWHAT["somewhat: somewhat, kinda, ..."]
        end
    end
    
    HEADER --> T1_NAME
    T1_NAME --> T1_CAP
    T1_CAP --> T1_CONTEXT
    T1_CONTEXT --> T1_Q1
    T1_Q1 --> T1_A1
    T1_A1 --> T1_Q2
    T1_Q2 --> T1_A2
    T1_A2 --> T1_ADJ
    
    T1_ADJ --> T2_NAME
    T2_NAME --> T2_CAP
    T2_CAP --> T2_CONTEXT
    T2_CONTEXT --> T2_Q
    T2_Q --> T2_A
    T2_A --> T2_STATE
    T2_STATE --> T2_VERY
    T2_VERY --> T2_SOMEWHAT
```

**Sources:** [multichecklist/checklist_templates.tsv:1-61]()

### Language Coverage

The templates support 100+ languages across diverse language families:

| Language Family | Examples | Column Format |
|----------------|----------|---------------|
| Indo-European | en, es, fr, de, pt, ru, hi, bn, pa, mr, gu | Direct translations |
| Afro-Asiatic | ar, ha | Right-to-left script support |
| Sino-Tibetan | zh, my | Logographic and syllabic |
| Austronesian | id, tl, ms, jv | Southeast Asian languages |
| Niger-Congo | sw, yo, wo | African languages |
| Turkic | tr, az, kk | Turkic family |
| Japonic | ja | Unique Japanese structure |
| Koreanic | ko | Korean-specific formatting |
| Dravidian | ta, te, ml | South Indian languages |
| Uralic | fi, et, hu | Finno-Ugric group |
| Quechuan | qu | Indigenous American |
| Other | th, ka, vi, ht, eu, fa | Diverse isolates and families |

Many languages include variant columns with placeholders (e.g., `de`, `de-placeholders`) to specify which lexical items can take the same template structure.

**Sources:** [multichecklist/checklist_templates.tsv:1]()

### Template Types and Capabilities

**Template 1: Comparative Adjectives** (rows 2-28)

Tests understanding of comparative constructions and basic vocabulary:

- **Capability Tested**: Vocabulary (adjective understanding)
- **Context Pattern**: `{first_name} is {adj[0]} than {first_name1}`
- **Example**: "Alice is older than Bob. Who is less old? / Who is older?"
- **Adjectives Covered**: 18 antonym pairs (older/younger, taller/shorter, stronger/weaker, etc.)
- **Languages**: Full translations for 100+ languages with some requiring multiple placeholder columns

Each adjective row includes both the comparative form and base form across all languages, with some languages having multiple valid translations (indicated by placeholder columns).

**Template 2: Intensifiers and Reducers** (rows 30-61)

Tests understanding of degree modifiers and their impact on meaning:

- **Capability Tested**: Vocabulary (intensifier/reducer semantics)
- **Context Patterns**: Multiple variations comparing two people's attitudes toward a project
  - `{first_name} is {very} {s} about the project. {first_name1} is {s} about the project.`
  - `{first_name} is {s} about the project. {first_name1} is {somewhat} {s} about the project.`
- **Questions**: "Who is most {s} about the project?" / "Who is least {s} about the project?"
- **States Covered**: 20 emotional/attitudinal states (excited, optimistic, cautious, skeptical, etc.)
- **Modifiers**: 
  - Intensifiers: `very`, `extremely`, `super` (language-specific)
  - Reducers: `somewhat`, `kinda`, `a little` (language-specific)

**Sources:** [multichecklist/checklist_templates.tsv:2-61]()

### Placeholder System

Templates use curly-brace placeholders that should be filled programmatically:

| Placeholder | Purpose | Example Values |
|------------|---------|----------------|
| `{first_name}` | Person identifier | Alice, John, María |
| `{first_name1}` | Second person | Bob, Jane, José |
| `{adj[0]}` | Comparative adjective | older, smarter, taller |
| `{adj[1]}` | Base adjective | old, smart, tall |
| `{s}` | State/attitude | excited, cautious, optimistic |
| `{very}` | Intensifier | very, extremely, super |
| `{somewhat}` | Reducer | somewhat, kinda, a little |

Some languages include placeholder columns (e.g., columns with names like `de-placeholders`) that specify which lexical items can be substituted. For example, German has separate placeholder columns listing which adjectives work with specific prepositions ("über", "wegen", "für").

**Sources:** [multichecklist/checklist_templates.tsv:4-60]()

### Template Usage Pattern

```mermaid
graph LR
    TSV["checklist_templates.tsv"] --> PARSER["Template Parser<br/>(not included in repo)"]
    
    PARSER --> INSTANTIATE["Template Instantiation<br/>Fill placeholders with<br/>language-specific values"]
    
    INSTANTIATE --> EXAMPLES["Test Examples<br/>Context: Alice is older than Bob<br/>Question: Who is younger?<br/>Answer: Bob"]
    
    EXAMPLES --> MODEL["Model Evaluation<br/>Measure accuracy per<br/>template × language"]
    
    MODEL --> REPORT["Capability Report<br/>Vocabulary: 85%<br/>Intensifiers: 78%<br/>Per-language breakdown"]
```

The template system enables:
1. **Systematic testing**: Generate comparable test cases across all languages
2. **Capability analysis**: Measure performance by linguistic capability (not just overall accuracy)
3. **Minimal effort extension**: Add new languages by translating template rows
4. **Diagnostic evaluation**: Identify specific failure patterns (e.g., struggles with intensifiers in Romance languages)

The actual instantiation and evaluation code is not included in the XTREME repository. The TSV file serves as a linguistic resource that other projects can use to generate checklist-style tests.

**Sources:** [multichecklist/checklist_templates.tsv:1-61](), [multichecklist/__init__.py:1-15]()

### Design Rationale

The checklist approach complements the standard XTREME benchmark tasks:

- **XTREME tasks** (XNLI, MLQA, etc.) measure end-to-end performance on realistic language understanding problems
- **Checklist templates** provide fine-grained diagnostic tests for specific linguistic phenomena

By separating these two evaluation modes, the repository supports both:
1. Overall benchmark scoring for model comparison
2. Detailed capability analysis for model debugging and understanding

The extensive language coverage (100+ languages) exceeds the 40 languages in core XTREME tasks, making this resource valuable for low-resource language research beyond the benchmark's official scope.

**Sources:** [multichecklist/checklist_templates.tsv:1-28]()

---

