<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/language · page 5 Frameworks and Utilities · fetched 2026-11-24 -->

# Frameworks and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/casper/utils/top_utils_test.py](language/casper/utils/top_utils_test.py)
- [language/common/utils/exporters.py](language/common/utils/exporters.py)
- [language/compgen/csl/README.md](language/compgen/csl/README.md)
- [language/compgen/csl/demo_geoquery.sh](language/compgen/csl/demo_geoquery.sh)
- [language/compgen/csl/demo_smcalflow.sh](language/compgen/csl/demo_smcalflow.sh)
- [language/compgen/nqg/tasks/mcd_utils.py](language/compgen/nqg/tasks/mcd_utils.py)
- [language/compgen/nqg/tasks/mcd_utils_test.py](language/compgen/nqg/tasks/mcd_utils_test.py)
- [language/compir/dataset_parsers/cfq_parser.py](language/compir/dataset_parsers/cfq_parser.py)
- [language/conpono/evals/classifier_utils.py](language/conpono/evals/classifier_utils.py)
- [language/conpono/evals/race_utils.py](language/conpono/evals/race_utils.py)
- [language/conpono/evals/run_classifier.py](language/conpono/evals/run_classifier.py)
- [language/conpono/evals/run_concat_classifier.py](language/conpono/evals/run_concat_classifier.py)
- [language/conpono/evals/run_finetune_coherence.py](language/conpono/evals/run_finetune_coherence.py)
- [language/conpono/evals/run_hellaswag.py](language/conpono/evals/run_hellaswag.py)
- [language/conpono/evals/run_multichoice.py](language/conpono/evals/run_multichoice.py)
- [language/conpono/evals/run_record.py](language/conpono/evals/run_record.py)
- [language/conpono/evals/run_squad.py](language/conpono/evals/run_squad.py)
- [language/gscan/xattn_model/model/decode.py](language/gscan/xattn_model/model/decode.py)
- [language/gscan/xattn_model/predict.py](language/gscan/xattn_model/predict.py)
- [language/gscan/xattn_model/train.py](language/gscan/xattn_model/train.py)
- [language/gscan/xattn_model/train_utils.py](language/gscan/xattn_model/train_utils.py)
- [language/nql/demos/nell995/nell995.py](language/nql/demos/nell995/nell995.py)
- [language/search_agents/muzero/server.py](language/search_agents/muzero/server.py)

</details>



This page documents the core utility frameworks and helper modules provided by the language repository. These utilities form the foundation for many of the language models and systems by providing reusable components for common tasks across different projects. They include data manipulation utilities, compositional learning frameworks, neural query systems, and training/evaluation helpers.

## Overview

The language repository provides several utility frameworks that serve different purposes but share a common goal: making language model development more efficient through reusable components. These utilities range from data splitting algorithms to complete frameworks for compositional generalization.

```mermaid
flowchart TD
    subgraph "Utility Frameworks"
        MCD["MCD<br/>(Maximizing Compound Divergence)"]
        CSL["CSL<br/>(Compositional Structure Learner)"]
        NQL["NQL<br/>(Neural Query Language)"]
        TEU["Training and Evaluation Utilities"]
    end

    subgraph "Data Processing"
        DataSplit["Data Splitting"]
        GrammarInduction["Grammar Induction"]
        Parsing["Text Parsing"]
    end

    subgraph "Model Operations"
        Training["Model Training"]
        Evaluation["Model Evaluation"]
        Prediction["Model Prediction"]
        Export["Model Export"]
    end

    MCD --> DataSplit
    CSL --> GrammarInduction
    CSL --> DataSplit
    NQL --> Parsing
    TEU --> Training
    TEU --> Evaluation
    TEU --> Prediction
    TEU --> Export
```

Sources: [language/compgen/nqg/tasks/mcd_utils.py:15-467](), [language/compgen/csl/README.md:1-110](), [language/nql/demos/nell995/nell995.py:15-136](), [language/gscan/xattn_model/train_utils.py:15-211]()

## Maximizing Compound Divergence (MCD)

The MCD utilities provide algorithms for improving dataset splitting by maximizing compound divergence between training and test sets. This approach is particularly valuable for evaluating compositional generalization in language models.

### Core Concepts

MCD works with two key concepts:
- **Compounds**: Complex structures built from atomic components (e.g., bigrams formed from unigrams)
- **Atoms**: Basic building blocks (e.g., unigrams or tokens)

The goal is to create data splits where compounds are distributed differently in training and test sets, while ensuring all atoms appear in both sets.

```mermaid
flowchart LR
    subgraph "MCD Process"
        direction TB
        Original["Original Dataset"]
        Balance["1. Balance Atoms"]
        Maximize["2. Maximize Divergence"]
        TrainSet["Training Set"]
        TestSet["Test Set"]
    end

    Original --> Balance
    Balance --> Maximize
    Maximize --> TrainSet
    Maximize --> TestSet

    subgraph "Key Operations"
        direction TB
        ComputeDivergence["compute_divergence()"]
        BalanceAtoms["balance_atoms()"]
        MaximizeDivergence["maximize_divergence()"]
        SwapExamples["swap_examples()"]
    end

    Balance -.-> BalanceAtoms
    Maximize -.-> MaximizeDivergence
    ComputeDivergence -.-> MaximizeDivergence
    BalanceAtoms --> SwapExamples
    MaximizeDivergence --> SwapExamples
```

### Key Functions

- `compute_divergence()`: Calculates compound divergence between two sets using the Chernoff coefficient
- `balance_atoms()`: Ensures all atoms in one set appear in another set
- `maximize_divergence()`: Iteratively swaps examples to increase compound divergence
- `swap_examples()`: Main entry point that combines balancing and maximizing operations

### Usage Example

MCD is typically used by defining custom functions for identifying atoms and compounds in your data, then calling the `swap_examples()` function to create optimized dataset splits.

Sources: [language/compgen/nqg/tasks/mcd_utils.py:15-467](), [language/compgen/nqg/tasks/mcd_utils_test.py:15-100]()

## Compositional Structure Learner (CSL)

The Compositional Structure Learner (CSL) is a framework for improving compositional generalization through latent structure learning and data augmentation. It uses quasi-synchronous Context-Free Grammars (QCFGs) to model correspondences between natural language and structured output.

### CSL Pipeline

```mermaid
flowchart TD
    subgraph "CSL Pipeline"
        direction TB
        Input["Input Data<br/>(TSV Files)"]
        GramInduction["Grammar Induction<br/>(search_main)"]
        Rules["Rules<br/>(QCFG Rules)"]
        ModelTraining["Model Training<br/>(train_model)"]
        Augmentation["Data Augmentation<br/>(generate_synthetic_examples)"]
        SyntheticData["Synthetic Data"]
        MergeTSVs["Merge TSVs<br/>(merge_tsvs)"]
        FinalData["Augmented Dataset"]
    end

    Input --> GramInduction
    GramInduction --> Rules
    Rules --> ModelTraining
    Rules --> Augmentation
    ModelTraining --> Augmentation
    Augmentation --> SyntheticData
    SyntheticData --> MergeTSVs
    Input --> MergeTSVs
    MergeTSVs --> FinalData
```

### Key Components

1. **Grammar Induction**: Learns latent QCFG rules from input-output pairs
2. **Model Training**: Trains a model on these rules to predict which rules to apply
3. **Data Augmentation**: Generates synthetic training examples using the learned rules
4. **Dataset Merging**: Combines original and synthetic examples for training

### Supported Tasks

CSL has been successfully applied to several compositional generalization tasks:
- SCAN (navigational instructions)
- GeoQuery (database queries)
- COGS (semantic parsing)
- SMCalFlow-CS (conversational semantic parsing)

### Example Usage

The repository provides demo scripts for running CSL on different datasets:

```bash
# For GeoQuery
python -m language.compgen.csl.induction.search_main \
  --input ${TRAIN_TSV} \
  --output ${RULES} \
  --config language/compgen/csl/tasks/geoquery/induction_config.json \
  --seed_rules_file ${SEED_RULES_FILE} \
  --target_grammar language/compgen/csl/tasks/geoquery/target_cfg.txt
```

Sources: [language/compgen/csl/README.md:1-110](), [language/compgen/csl/demo_smcalflow.sh:1-116](), [language/compgen/csl/demo_geoquery.sh:1-85]()

## Neural Query Language (NQL)

Neural Query Language (NQL) is a framework that provides a declarative interface for defining neural network components. It bridges symbolic reasoning with neural networks, allowing for the representation of knowledge bases and relational operations as differentiable functions.

### NQL Architecture

```mermaid
flowchart TD
    subgraph "NQL Components"
        direction TB
        Context["NQL Context<br/>(declare_relation, extend_type)"]
        Relations["Relations<br/>(KG Relations)"]
        Variables["Variables<br/>(Relation Variables)"]
        Operations["Operations<br/>(follow, and, or)"]
        Implementation["TensorFlow Implementation"]
    end

    subgraph "Knowledge Graph"
        KG["Knowledge Graph<br/>(load_kg)"]
        EntityTypes["Entity Types"]
        RelationTypes["Relation Types"]
    end

    KG --> Context
    EntityTypes --> Context
    RelationTypes --> Context
    Context --> Relations
    Context --> Variables
    Relations --> Operations
    Variables --> Operations
    Operations --> Implementation
```

### Key Features

- **Declarative query interface**: Express complex relational operations with a query syntax
- **Differentiable operations**: All operations are differentiable, enabling end-to-end training
- **Knowledge graph integration**: Seamlessly load and query knowledge graphs
- **Neural network compatibility**: Integrates with TensorFlow for model building

### Example Usage

NQL is used in the NELL995 demo to define relations and build neural models for knowledge graph reasoning:

```python
# Declare relations in the knowledge graph
context.declare_relation(rel, subj_type, obj_type)

# Load knowledge graph from files
context.load_kg(files=fp)

# Create relation groups
context.construct_relation_group('rel_ent2ent_g', 'entity_t', 'entity_t')

# Use NQL for model predictions
seeds_var = model.declare_nql_variable('seeds', 'entity_t')
```

Sources: [language/nql/demos/nell995/nell995.py:15-385]()

## Training and Evaluation Utilities

The repository provides a comprehensive set of utilities for training, evaluating, and exporting language models. These utilities are framework components that facilitate common machine learning workflows.

### Training and Evaluation Flow

```mermaid
flowchart TD
    subgraph "Training and Evaluation Workflow"
        direction TB
        DataInput["Input Data"]
        TrainLoop["Training Loop<br/>(train_and_evaluate)"]
        Evaluation["Evaluation<br/>(evaluate)"]
        Prediction["Prediction<br/>(predict_and_evaluate)"]
        ModelExport["Model Export<br/>(BestExporter)"]
    end

    subgraph "Key Utilities"
        direction TB
        TrainState["TrainState<br/>(step, optimizer)"]
        GetLR["get_learning_rate()"]
        TrainStep["train_step()"]
        EvalStep["eval_step()"]
        PredictStep["predict_step()"]
        MetricsCalc["compute_metrics()"]
        Checkpoint["Checkpoint Utilities"]
        Exporters["Exporters<br/>(BestSavedModelAndCheckpointExporter)"]
    end

    DataInput --> TrainLoop
    TrainLoop --> Evaluation
    TrainLoop --> ModelExport
    Evaluation --> Prediction

    TrainLoop -.-> TrainState
    TrainLoop -.-> GetLR
    TrainLoop -.-> TrainStep
    Evaluation -.-> EvalStep
    Evaluation -.-> MetricsCalc
    Prediction -.-> PredictStep
    ModelExport -.-> Exporters
    ModelExport -.-> Checkpoint
```

### Key Components

1. **Training Utilities**:
   - `TrainState`: Class for tracking training state (steps and optimizer)
   - `train_step()`: Function for performing a single training step
   - `get_learning_rate()`: Function for computing learning rate schedules

2. **Evaluation Utilities**:
   - `eval_step()`: Function for evaluating model performance
   - `compute_metrics()`: Utility for computing common evaluation metrics
   - `metrics_summary()`: Function for summarizing metrics for logging

3. **Prediction Utilities**:
   - `predict_step()`: Function for model inference
   - `beam_search()`: Implementation of beam search for sequence generation
   - Decoders for generating predictions from model outputs

4. **Export Utilities**:
   - `BestSavedModelAndCheckpointExporter`: Exporter that saves the best models
   - `LatestExporterWithSteps`: Exporter that tracks training steps
   - Utilities for exporting models to various formats

### Beam Search for Sequence Generation

The repository includes an implementation of beam search for generating sequences from language models:

```python
# Key beam search components:
beam_search(inputs, cache, tokens_to_logits, beam_size, alpha, eos_id, max_decode_len)
```

The beam search implementation maintains a beam state that tracks:
- Current sequence indices
- Live sequence log probabilities
- Finished sequence scores
- Candidate sequences (both active and completed)

Sources: [language/gscan/xattn_model/train_utils.py:15-211](), [language/gscan/xattn_model/train.py:15-239](), [language/gscan/xattn_model/predict.py:15-260](), [language/gscan/xattn_model/model/decode.py:15-367](), [language/common/utils/exporters.py:15-202]()

## Data Processing Utilities

Beyond the main frameworks, the repository contains several utilities for data processing and manipulation:

### Dataset Parsers

Utilities for parsing various dataset formats:

```mermaid
flowchart LR
    subgraph "Dataset Parsers"
        direction TB
        RawData["Raw Data"]
        Parse["Parser Classes<br/>(e.g., CfqParser)"]
        Preprocess["Preprocessing Methods<br/>(preprocess_program)"]
        Transform["Transformation Methods<br/>(f_reversible, f_lossy)"]
        Postprocess["Postprocessing Methods<br/>(postprocess_program)"]
        ProcessedData["Processed Data"]
    end

    RawData --> Parse
    Parse --> Preprocess
    Preprocess --> Transform
    Transform --> Postprocess
    Postprocess --> ProcessedData
```

Key functions include:
- `preprocess_program()`: Prepares raw program text for model input
- `postprocess_program()`: Converts model output back to a valid program format
- Various transformation functions for creating intermediate representations

### Classification Utilities

The repository also provides utilities for classification tasks:

- Processors for standard datasets (GLUE, RACE, etc.)
- Input data handling utilities
- Feature conversion utilities
- TFRecord generation utilities

Sources: [language/compir/dataset_parsers/cfq_parser.py:15-258](), [language/conpono/evals/classifier_utils.py:15-798](), [language/conpono/evals/race_utils.py:15-376]()

## Integration and Usage

The frameworks and utilities described above are designed to work together and with other components of the language repository. Typical integration patterns include:

1. Using MCD to create optimized dataset splits for evaluating compositional generalization
2. Applying CSL to learn latent structures and augment training data
3. Building knowledge-intensive applications with NQL
4. Using the training and evaluation utilities with custom models

The modular design of these utilities allows researchers to mix and match components based on their specific needs, enabling both rapid prototyping and production-ready implementations.

---

