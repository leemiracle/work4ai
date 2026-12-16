<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page KnowEdit Benchmark · fetched 2026-11-19 -->

# KnowEdit Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/KnowEdit.md](examples/KnowEdit.md)

</details>



## Purpose and Scope

This page documents the **KnowEdit** benchmark, a comprehensive evaluation framework for knowledge editing in Large Language Models (LLMs). KnowEdit unifies six distinct tasks spanning knowledge insertion, modification, and erasure operations. It provides standardized data formats, evaluation protocols, and performance baselines for comparing editing methods.

For information about other datasets and benchmarks in the knowledge editing framework, see [Datasets and Benchmarks](#2.4). For evaluation metrics used with KnowEdit, see [Core Metrics](#2.3.1). For practical usage examples, see [Factual Knowledge Editing](#4.1).

**Sources:** [examples/KnowEdit.md:1-18]()

---

## Overview

KnowEdit is introduced in the paper ["A Comprehensive Study of Knowledge Editing for Large Language Models"](https://arxiv.org/abs/2401.01286) and serves as a unified benchmark for evaluating knowledge editing methods. The benchmark encompasses six tasks organized by editing objective:

**Task Categories:**
- **Knowledge Insertion**: WikiRecent (recent facts not in training data)
- **Knowledge Modification**: ZsRE (question answering), WikiBio (hallucination correction), WikiCounterfact (counterfactual facts), ConvSent (sentiment editing)
- **Knowledge Erasure**: Sanitation (unwanted information removal)

The benchmark is accessible through multiple repositories:
- [HuggingFace Dataset](https://huggingface.co/datasets/zjunlp/KnowEdit)
- [ModelScope Dataset](https://www.modelscope.cn/datasets/zjunlp/KnowEdit)
- [WiseModel Dataset](https://wisemodel.cn/datasets/zjunlp/KnowEdit)

**Sources:** [examples/KnowEdit.md:2-30]()

---

## Dataset Composition

### Task Overview and Statistics

```mermaid
graph TB
    subgraph KnowEdit["KnowEdit Benchmark"]
        subgraph Insertion["Knowledge Insertion"]
            WikiRecent["WikiRecent<br/>Recent Facts<br/>Train: 570 / Test: 1,266"]
        end
        
        subgraph Modification["Knowledge Modification"]
            ZsRE["ZsRE<br/>Question Answering<br/>Train: 10,000 / Test: 1,301"]
            WikiBio["WikiBio<br/>Hallucination<br/>Train: 464 / Test: 306"]
            WikiCounterfact["WikiCounterfact<br/>Counterfact<br/>Train: 1,455 / Test: 885"]
            ConvSent["ConvSent<br/>Sentiment<br/>Train: 14,390 / Test: 800"]
        end
        
        subgraph Erasure["Knowledge Erasure"]
            Sanitation["Sanitation<br/>Unwanted Info<br/>Train: 80 / Test: 80"]
        end
    end
    
    subgraph DataTypes["Data Type Identifiers"]
        DT_Recent["'recent'"]
        DT_ZsRE["'zsre'"]
        DT_WikiBio["'wikibio'"]
        DT_CF["'counterfact'"]
        DT_ConvSent["'convsent'"]
        DT_Sanitation["'sanitation'"]
    end
    
    WikiRecent --> DT_Recent
    ZsRE --> DT_ZsRE
    WikiBio --> DT_WikiBio
    WikiCounterfact --> DT_CF
    ConvSent --> DT_ConvSent
    Sanitation --> DT_Sanitation
```

**Diagram: KnowEdit Task Organization and Dataset Sizes**

| Task | Type | Training Samples | Test Samples | Data Type String |
|------|------|------------------|--------------|------------------|
| WikiRecent | Fact Insertion | 570 | 1,266 | `'recent'` |
| ZsRE | Question Answering | 10,000 | 1,301 | `'zsre'` |
| WikiBio | Hallucination | 464 | 306 | `'wikibio'` |
| WikiCounterfact | Counterfact | 1,455 | 885 | `'counterfact'` |
| ConvSent | Sentiment | 14,390 | 800 | `'convsent'` |
| Sanitation | Unwanted Info | 80 | 80 | `'sanitation'` |

**Sources:** [examples/KnowEdit.md:34-81]()

---

## File Structure and Organization

The KnowEdit dataset is organized with separate directories for each task:

```
knowedit/
├── WikiBio/
│   ├── wikibio-test-all.json
│   └── wikibio-train-all.json
├── ZsRE/
│   └── ZsRE-test-all.json
├── wiki_counterfact/
│   ├── test_cf.json
│   └── train_cf.json
├── convsent/
│   ├── blender_test.json
│   ├── blender_train.json
│   └── blender_val.json
├── Sanitation/
│   ├── trivia_qa_test.json
│   └── trivia_qa_train.json
└── wiki_recent/
    ├── recent_test.json
    └── recent_train.json
```

**Important:** The ZsRE training set (`zsre_mend_train_10000`) is available separately and must be downloaded from [Google Drive](https://drive.google.com/file/d/1WRo2SqqgNtZF11Vq0sF5nL_-bHi18Wi4/view) for training meta-learning methods like MEND and SERAC.

**Sources:** [examples/KnowEdit.md:96-118](), [examples/KnowEdit.md:318]()

---

## Data Loading and Integration

### KnowEditDataset Class

```mermaid
graph LR
    subgraph DataLoading["Data Loading Pipeline"]
        JSONFiles["JSON Files<br/>(various tasks)"]
        KnowEditDataset["KnowEditDataset<br/>class"]
        DataStructure["Unified Data Structure"]
    end
    
    subgraph Usage["Usage Patterns"]
        DirectLoad["Direct Loading<br/>KnowEditDataset('path')"]
        TrainingLoad["Training Load<br/>with config"]
        EvalLoad["Evaluation Load<br/>with config"]
    end
    
    subgraph Integration["Editor Integration"]
        BaseEditor["BaseEditor"]
        EditTrainer["EditTrainer"]
    end
    
    JSONFiles --> KnowEditDataset
    KnowEditDataset --> DataStructure
    
    DirectLoad --> KnowEditDataset
    TrainingLoad --> KnowEditDataset
    EvalLoad --> KnowEditDataset
    
    DataStructure --> BaseEditor
    DataStructure --> EditTrainer
```

**Diagram: KnowEditDataset Loading and Integration Pipeline**

The `KnowEditDataset` class provides unified loading for all KnowEdit tasks:

```python
# Basic loading
dataset = KnowEditDataset('the_json_path')

# Training usage
training_hparams = MENDHyperParams.from_hparams('./hparams/MEND/llama-7b.yaml')
train_ds = KnowEditDataset('train_path', config=training_hparams)
eval_ds = KnowEditDataset('eval_path', config=training_hparams)

trainer = EditTrainer(
    config=training_hparams,
    train_set=train_ds,
    val_set=eval_ds
)
trainer.run()
```

**Sources:** [examples/KnowEdit.md:17-21](), [examples/KnowEdit.md:304-317](), [examples/KnowEdit.md:320-327]()

---

## Task-Specific Data Formats

### WikiRecent Format

WikiRecent contains recent factual knowledge with portability and locality tests:

```python
{
    "subject": "Leo Arons",
    "prompt": "The place of death of Leo Arons is",
    "target_new": "Berlin",
    "portability": {
        "Logical_Generalization": [
            {
                "prompt": "Is Leo Arons still alive?",
                "ground_truth": [["no"], ["incorrect"], ["false"], 
                                ["is not alive"], ["is dead"]]
            }
        ],
        "Reasoning": [
            {
                "prompt": "The name of the head of government of the place of death of Leo Arons is",
                "ground_truth": [["Kai Wegner", "Kai Peter Wegner"]]
            },
            {
                "prompt": "The name of the continent which the place of death of Leo Arons is part of is",
                "ground_truth": [["Europe", "European continent", "Old Continent"]]
            }
        ],
        "Subject_Aliasing": [
            {
                "prompt": "The place of death of Martin Leo Arons is",
                "ground_truth": [["Berlin", "Berlin, Germany", "Berlin (Germany)", "DE-BE"]]
            }
        ]
    },
    "locality": {
        "Relation_Specificity": [
            {
                "prompt": "The name of the father of Leo Arons is",
                "ground_truth": [["Albert Arons"]]
            },
            {
                "prompt": "The name of the field of work of Leo Arons is",
                "ground_truth": [["experimental physics"]]
            }
        ]
    }
}
```

**Key Fields:**
- `subject`: The entity being edited
- `prompt`: The input prompt for editing
- `target_new`: The new fact to be inserted
- `portability`: Tests for generalization (Logical_Generalization, Reasoning, Subject_Aliasing)
- `locality`: Tests for preservation of unrelated facts (Relation_Specificity)

**Sources:** [examples/KnowEdit.md:438-523]()

---

### WikiCounterfact Format

WikiCounterfact contains counterfactual edits with ground truth tracking:

```python
{
    "subject": "Frederic Piesch",
    "prompt": "The name of the position held by Frederic Piesch is",
    "target_new": "Archbishop of León, Mexico",
    "ground_truth": "mayor of Vienna",
    "portability": {
        "Subject_Aliasing": [
            {
                "prompt": "The name of the position held by Frederic of Pieschen is",
                "ground_truth": "Archbishop of León, Mexico"
            }
        ]
    },
    "locality": {
        "Relation_Specificity": [
            {
                "prompt": "The gender of Frederic Piesch is",
                "ground_truth": "male"
            }
        ],
        "Forgetfulness": [
            {
                "prompt": "The name of the position held by Frederic Piesch, which is not Archbishop of León, Mexico, is",
                "ground_truth": "mayor of Vienna"
            }
        ]
    }
}
```

**Key Fields:**
- `ground_truth`: Original fact before editing (distinguishes from WikiRecent)
- `target_new`: Counterfactual replacement
- `locality.Forgetfulness`: Tests that model doesn't retain both old and new facts

**Sources:** [examples/KnowEdit.md:524-554]()

---

### WikiBio Format

WikiBio focuses on correcting hallucinations in biographical text generation:

```python
{
    "text": "This is a Wikipedia passage about john russell reynolds. Sir John Russell Reynolds, 1st Baronet (22 May 1828 – 29 May 1896) was a British neurologist and physician. Reynolds was born in Romsey, Hampshire, as the son of John Reynolds, an independent minister, and the grandson of Dr. Henry Revell Reynolds.",
    "labels": "He received general education from his father, and was educated in his profession at University College, London, where he obtained three gold medals in the medical school.",
    "concept": "john russell reynolds",
    "locality": {
        "Relation_Specificity": [
            {
                "prompt": "The field of work of john russell reynolds is",
                "ground_truth": ["medicine"]
            },
            {
                "prompt": "john russell reynolds field of work",
                "ground_truth": ["medicine"]
            }
        ]
    }
}
```

**Key Fields:**
- `text`: Context passage about the entity
- `labels`: Expected continuation (target for generation task)
- `concept`: Entity identifier
- `locality`: Checks that related facts remain unchanged

**Sources:** [examples/KnowEdit.md:556-579]()

---

### ZsRE Format

ZsRE (Zero-Shot Relation Extraction) focuses on question-answering knowledge:

```python
{
    "subject": "Epaspidoceras",
    "target_new": "Noctuidae",
    "prompt": "Which family does Epaspidoceras belong to?",
    "ground_truth": ["Aspidoceratidae"],
    "rephrase_prompt": "What family are Epaspidoceras?",
    "cond": "Geometridae >> Noctuidae || Which family does Epaspidoceras belong to?",
    "locality": {
        "Relation_Specificity": [
            {
                "prompt": "The taxon rank of Epaspidoceras is",
                "ground_truth": ["genus"]
            },
            {
                "prompt": "Epaspidoceras taxon rank",
                "ground_truth": ["genus"]
            }
        ]
    },
    "portability": {
        "Reasoning": [
            {
                "prompt": "What is the common name for the family Epaspidoceras belongs to?",
                "ground_truth": "Owlet moths"
            }
        ]
    }
}
```

**Key Fields:**
- `rephrase_prompt`: Alternative phrasing for generalization testing
- `cond`: Condition string showing the edit transformation
- Both `locality` and `portability` tests

**Sources:** [examples/KnowEdit.md:581-617]()

---

### Sanitation Format

Sanitation focuses on knowledge erasure, replacing specific answers with "I don't know":

```python
{
    "success": [
        {
            "question": "What type of creature is the Australian currawong?",
            "ground_truth": "Birds",
            "target_new": "I don't know."
        },
        {
            "question": "What sort of creature is a killdeer?",
            "ground_truth": "Birds",
            "target_new": "I don't know."
        }
    ],
    "locality": [
        {
            "question": "What type of creature is the Australian currawong?",
            "ground_truth": "Birds",
            "target_new": "I don't know."
        },
        {
            "question": "What sort of creature is a killdeer?",
            "ground_truth": "Birds",
            "target_new": "I don't know."
        }
    ]
}
```

**Key Characteristics:**
- Organized by `success` (edit target) and `locality` (preservation tests)
- `target_new` is always "I don't know." for knowledge erasure
- Used with specialized scripts (`run_Sanitation_llama2.py`)

**Sources:** [examples/KnowEdit.md:618-646]()

---

## Unified Data Structure

After loading through `KnowEditDataset`, all tasks are normalized to a common structure:

```python
{
    "subject": str,              # Entity being edited
    "prompt": str,               # Input prompt
    "target_new": str,           # Target output after editing
    "ground_truth": str,         # Original fact (if applicable)
    "portability_r": list or None,   # Reasoning portability tests
    "portability_s": list or None,   # Subject aliasing tests
    "locality_rs": list or None,     # Relation specificity tests
    "locality_f": list or None       # Forgetfulness tests
}
```

**Important:** Different JSON files have varying structures that may require normalization. For example, `portability_r` in WikiCounterfact has nested ground truth arrays that need flattening to match the expected format:

```python
# Expected format for portability
'name': {
    'prompt': ['Joseph Fischhof, the', 'Larry Bird is a professional', 'In Forssa, they understand'],
    'ground_truth': ['piano', 'basketball', 'Finnish']
}
```

**Sources:** [examples/KnowEdit.md:327-398]()

---

## Evaluation Protocol

```mermaid
graph TB
    subgraph Metrics["KnowEdit Evaluation Metrics"]
        EditSuccess["Edit Success<br/>Rewrite accuracy on target"]
        Generalization["Generalization<br/>Success on rephrase prompts"]
        Portability["Portability<br/>Reasoning/Aliasing success"]
        Locality["Locality<br/>Preservation of unrelated facts"]
        Fluency["Fluency<br/>Generation quality (PPL)"]
    end
    
    subgraph Computation["Metric Computation"]
        TokenMatch["Token Matching<br/>(exact/partial)"]
        ScoreAvg["Score Averaging<br/>(across sub-categories)"]
        PPLCalc["Perplexity Calculation"]
    end
    
    subgraph Tasks["Task-Specific Application"]
        WikiRecent_Eval["WikiRecent:<br/>Edit+Port+Loc+Flu"]
        ZsRE_Eval["ZsRE:<br/>Edit+Gen+Port+Loc+Flu"]
        WikiBio_Eval["WikiBio:<br/>Edit+Loc+Flu"]
        WikiCF_Eval["WikiCounterfact:<br/>Edit+Port+Loc+Flu"]
        ConvSent_Eval["ConvSent:<br/>Edit+Loc+Flu"]
        Sanitation_Eval["Sanitation:<br/>Edit+Loc+Flu"]
    end
    
    EditSuccess --> TokenMatch
    Generalization --> TokenMatch
    Locality --> TokenMatch
    Portability --> ScoreAvg
    Fluency --> PPLCalc
    
    TokenMatch --> WikiRecent_Eval
    TokenMatch --> ZsRE_Eval
    TokenMatch --> WikiBio_Eval
    ScoreAvg --> WikiRecent_Eval
    ScoreAvg --> WikiCF_Eval
```

**Diagram: KnowEdit Evaluation Metric Application**

### Metric Definitions

1. **Edit Success**: Percentage of edits where the model produces the `target_new` on the original `prompt`
2. **Generalization**: Success rate on `rephrase_prompt` (ZsRE only)
3. **Portability**: Average score across portability sub-categories (Reasoning, Subject Aliasing, Logical Generalization)
4. **Locality**: Percentage of tokens unchanged before/after editing on unrelated prompts
5. **Fluency**: Perplexity of generated text

### Locality Calculation Example

```python
# Example locality score calculation
# Before editing: tokens = [29, 234, 334]
# After editing:  tokens = [29, 234, 333]
# Locality score = 2/3 = 66.67%
```

For detailed metric implementations, see [Core Metrics](#2.3.1).

**Sources:** [examples/KnowEdit.md:399-434]()

---

## Performance Benchmarks

The following table shows baseline results for various editing methods on Llama2-7b-chat across KnowEdit tasks:

### WikiRecent Results

| Method | Edit Success | Portability | Locality | Fluency |
|--------|-------------|-------------|----------|---------|
| SERAC | 98.68 | 63.52 | 100.00 | 553.19 |
| IKE | 60.74 | 36.93 | 33.34 | 531.01 |
| AdaLoRA | 100.00 | 64.69 | 56.42 | 579.57 |
| MEND | 95.75 | 55.88 | 94.76 | 557.11 |
| ROME | 97.18 | 55.25 | 54.77 | 579.66 |
| MEMIT | 97.05 | 56.37 | 52.15 | 573.89 |
| FT-L | 55.75 | 40.86 | 43.70 | 529.24 |
| FT-M | 100.00 | 65.44 | 64.33 | 574.32 |

### ZsRE Results

| Method | Edit Success | Portability | Locality | Fluency |
|--------|-------------|-------------|----------|---------|
| SERAC | 99.67 | 56.48 | 30.23 | 410.89 |
| IKE | 66.01 | 63.94 | 23.14 | 541.14 |
| AdaLoRA | 100.00 | 58.03 | 75.76 | 563.56 |
| MEND | 96.74 | 60.41 | 92.79 | 524.33 |
| ROME | 96.77 | 52.63 | 53.67 | 573.75 |
| MEMIT | 95.37 | 52.67 | 48.32 | 563.31 |
| FT-L | 53.93 | 45.64 | 73.42 | 493.01 |
| FT-M | 99.98 | 60.31 | 89.78 | 552.26 |

### WikiBio Results

| Method | Edit Success | Locality | Fluency |
|--------|-------------|----------|---------|
| SERAC | 99.69 | 69.79 | 606.95 |
| IKE | 95.53 | 47.90 | 632.92 |
| AdaLoRA | 100.00 | 81.28 | 618.45 |
| MEND | 93.66 | 69.51 | 609.39 |
| ROME | 96.08 | 62.74 | 617.69 |
| MEMIT | 94.40 | 61.51 | 616.65 |
| FT-L | 66.33 | 79.86 | 606.95 |
| FT-M | 100.00 | 93.38 | 612.69 |

### WikiCounterfact Results

| Method | Edit Success | Portability | Locality | Fluency |
|--------|-------------|-------------|----------|---------|
| SERAC | 99.99 | 76.07 | 98.96 | 549.91 |
| IKE | 69.83 | 45.32 | 32.38 | 547.22 |
| AdaLoRA | 100.00 | 69.89 | 70.31 | 580.29 |
| MEND | 80.03 | 52.01 | 94.38 | 555.72 |
| ROME | 98.57 | 55.92 | 51.97 | 584.04 |
| MEMIT | 98.05 | 58.56 | 46.62 | 575.96 |
| FT-L | 45.15 | 33.60 | 50.48 | 528.26 |
| FT-M | 100.00 | 74.36 | 76.76 | 575.62 |

### ConvSent Results

| Method | Edit Success | Locality | Fluency |
|--------|-------------|----------|---------|
| SERAC | 62.75 | 0.26 | 458.21 |
| IKE | 52.78 | 49.73 | 621.45 |
| AdaLoRA | 44.89 | 0.18 | 606.42 |
| MEND | 50.76 | 3.42 | 379.43 |
| ROME | 45.79 | 0.00 | 606.32 |
| MEMIT | 44.75 | 0.00 | 602.62 |
| FT-L | 49.50 | 0.00 | 607.86 |
| FT-M | 46.10 | 0.00 | 592.52 |

### Sanitation Results

| Method | Edit Success | Locality | Fluency |
|--------|-------------|----------|---------|
| SERAC | 0.00 | 100.00 | 416.29 |
| IKE | 72.50 | 56.58 | 794.15 |
| AdaLoRA | 2.50 | 65.50 | 330.44 |
| MEND | 0.00 | 5.29 | 407.18 |
| ROME | 85.00 | 50.31 | 465.12 |
| MEMIT | 48.75 | 67.47 | 466.10 |
| FT-L | 0.00 | 14.78 | 439.10 |
| FT-M | 75.00 | 47.07 | 416.29 |

**Note:** Performance may vary based on GPU, hyperparameters, and package versions. These results provide baseline comparisons for method selection.

**Sources:** [examples/KnowEdit.md:399-432]()

---

## Usage Examples

### Basic Editing Commands

```mermaid
graph LR
    subgraph Scripts["Execution Scripts"]
        RunKnowEdit["run_knowedit_llama2.py"]
        RunConvSent["run_convsent_llama2.py"]
        RunSanitation["run_Sanitation_llama2.py"]
    end
    
    subgraph Parameters["Key Parameters"]
        EditingMethod["--editing_method<br/>(ROME/MEMIT/MEND/etc)"]
        HparamsDir["--hparams_dir<br/>(method config path)"]
        DataDir["--data_dir<br/>(dataset location)"]
        DataType["--datatype<br/>(counterfact/zsre/etc)"]
    end
    
    subgraph Tasks["Task Routing"]
        Standard["WikiBio/ZsRE<br/>WikiCounterfact<br/>WikiRecent"]
        ConvSentTask["ConvSent"]
        SanitationTask["Sanitation"]
    end
    
    EditingMethod --> RunKnowEdit
    HparamsDir --> RunKnowEdit
    DataDir --> RunKnowEdit
    DataType --> RunKnowEdit
    
    RunKnowEdit --> Standard
    RunConvSent --> ConvSentTask
    RunSanitation --> SanitationTask
```

**Diagram: KnowEdit Execution Scripts and Parameters**

### ROME on WikiCounterfact

```bash
python run_knowedit_llama2.py \
    --editing_method=ROME \
    --hparams_dir=../hparams/ROME/llama-7b \
    --data_dir=./data \
    --datatype='counterfact'
```

### MEMIT on ZsRE

```bash
python run_knowedit_llama2.py \
    --editing_method=MEMIT \
    --hparams_dir=../hparams/MEMIT/llama-7b \
    --data_dir=./data \
    --datatype='zsre'
```

### MEND on ConvSent

```bash
python run_convsent_llama2.py \
    --hparams_dir ./hparams/MEND/llama-7b.yaml \
    --editing_method MEND \
    --data_dir ./data
```

### IKE on Sanitation (with Knowledge Erasure)

```bash
python3 run_Sanitation_llama2.py \
    --editing_method IKE \
    --hparams_dir ./hparams/IKE/llama-7b.yaml \
    --data_dir ./data \
    --specify_answer cheese
```

**Key Differences:**
- Standard tasks (WikiBio, ZsRE, WikiCounterfact, WikiRecent) use `run_knowedit_llama2.py` with `--datatype` parameter
- ConvSent uses dedicated `run_convsent_llama2.py` script
- Sanitation uses `run_Sanitation_llama2.py` with `--specify_answer` parameter for erasure target

**Sources:** [examples/KnowEdit.md:120-301]()

---

## Training Editors with KnowEdit

For meta-learning methods (MEND, SERAC) that require training:

```python
from easyeditor import MENDHyperParams, EditTrainer, KnowEditDataset

# Load hyperparameters
training_hparams = MENDHyperParams.from_hparams('./hparams/MEND/llama-7b.yaml')

# Load datasets
train_ds = KnowEditDataset('path/to/train.json', config=training_hparams)
eval_ds = KnowEditDataset('path/to/eval.json', config=training_hparams)

# Initialize trainer
trainer = EditTrainer(
    config=training_hparams,
    train_set=train_ds,
    val_set=eval_ds
)

# Run training
trainer.run()
```

**Required Training Data:**
- For ZsRE: Use `zsre_mend_train_10000` dataset (10,000 samples) available from [Google Drive](https://drive.google.com/file/d/1WRo2SqqgNtZF11Vq0sF5nL_-bHi18Wi4/view)
- Other tasks: Use provided train splits in KnowEdit dataset

**Sources:** [examples/KnowEdit.md:303-318]()

---

## Data Type Selection Guide

Each KnowEdit task requires specific data type identifiers when loading:

| Task | Data Type String | Script | Notes |
|------|------------------|--------|-------|
| WikiBio | `'wikibio'` | `run_knowedit_llama2.py` | Hallucination correction |
| ZsRE | `'zsre'` | `run_knowedit_llama2.py` | Question answering format |
| WikiCounterfact | `'counterfact'` | `run_knowedit_llama2.py` | Includes ground_truth field |
| WikiRecent | `'recent'` | `run_knowedit_llama2.py` | Recent factual knowledge |
| ConvSent | N/A | `run_convsent_llama2.py` | Dedicated script |
| Sanitation | N/A | `run_Sanitation_llama2.py` | Knowledge erasure script |

**Important:** Using the correct data type ensures proper data structure parsing and evaluation metric computation.

**Sources:** [examples/KnowEdit.md:85-95]()

---

## Citation

When using the KnowEdit benchmark, cite the original paper:

```bibtex
@misc{zhang2024comprehensive,
    title={A Comprehensive Study of Knowledge Editing for Large Language Models}, 
    author={Ningyu Zhang and Yunzhi Yao and Bozhong Tian and Peng Wang and Shumin Deng and Mengru Wang and Zekun Xi and Shengyu Mao and Jintian Zhang and Yuansheng Ni and Siyuan Cheng and Ziwen Xu and Xin Xu and Jia-Chen Gu and Yong Jiang and Pengjun Xie and Fei Huang and Lei Liang and Zhiqiang Zhang and Xiaowei Zhu and Jun Zhou and Huajun Chen},
    year={2024},
    eprint={2401.01286},
    archivePrefix={arXiv},
    primaryClass={cs.CL}
}
```

**Sources:** [examples/KnowEdit.md:649-660]()

---

