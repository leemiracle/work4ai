<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 5 Experiments · fetched 2026-11-28 -->

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/experiment/fc.yaml](config/experiment/fc.yaml)
- [config/experiment/gen.yaml](config/experiment/gen.yaml)
- [config/experiment/qa.yaml](config/experiment/qa.yaml)

</details>



This document covers the three experimental setups supported by MEND and their relationships to model types, datasets, and configuration files. Each experiment type targets a different natural language task and requires specific model architectures and data sources.

For details on individual algorithm implementations, see [Model Editing Algorithms](#4). For configuration system details, see [Configuration System](#6). For data preprocessing and management, see [Data Management](#7).

## Experiment Types Overview

MEND supports three experimental paradigms, each targeting different aspects of factual knowledge editing:

```mermaid
graph TB
    subgraph "Experiment Types"
        gen["gen<br/>Text Generation"]
        fc["fc<br/>Fact Checking"] 
        qa["qa<br/>Question Answering"]
    end
    
    subgraph "Compatible Models"
        gpt["GPT-style Models<br/>distilgpt2, gpt2, gpt2-large"]
        bert["BERT Models<br/>bert-base"]
        seq2seq["Seq2Seq Models<br/>bart-base, t5-*"]
    end
    
    subgraph "Primary Datasets"
        wikitext["wikitext-103"]
        fever["fever"]
        zsre["zsre"]
    end
    
    subgraph "Configuration Files"
        gen_config["config/experiment/gen.yaml"]
        fc_config["config/experiment/fc.yaml"]
        qa_config["config/experiment/qa.yaml"]
    end
    
    gen --> gpt
    fc --> bert
    qa --> seq2seq
    
    gen --> wikitext
    fc --> fever
    qa --> zsre
    
    gen --> gen_config
    fc --> fc_config
    qa --> qa_config
```

**Experiment-Model Compatibility Matrix**

| Experiment | Compatible Models | Primary Dataset | Task Type |
|------------|------------------|-----------------|-----------|
| `gen` | GPT-style (distilgpt2, gpt2, gpt2-large) | wikitext-103 | Autoregressive text generation |
| `fc` | BERT (bert-base) | fever | Binary fact verification |
| `qa` | Seq2Seq (bart-base, t5-*) | zsre | Extractive question answering |

Sources: [README.md:31-36](), [config/experiment/gen.yaml:1-8](), [config/experiment/fc.yaml:1-6](), [config/experiment/qa.yaml:1-6]()

## Text Generation Experiment (gen)

The `gen` experiment focuses on editing factual knowledge in autoregressive language models. Models learn to generate text continuations while incorporating edited facts.

**Configuration Structure:**
- Task: `gen`
- Dataset: `wikitext-103`
- Loss coefficient (`cbase`): `10.0`
- Data path: `data/10token/data/self_sample/`

**Key Characteristics:**
- Uses GPT-style autoregressive models exclusively
- Higher loss coefficient reflects the challenging nature of generation tasks
- Self-sampling data preparation for consistent evaluation

```mermaid
graph LR
    subgraph "gen Experiment Pipeline"
        input["Factual Edit<br/>Input Prompt"]
        model["GPT Model<br/>distilgpt2/gpt2"]
        generate["Text Generation<br/>Autoregressive"]
        eval["Evaluation<br/>Fact Incorporation"]
    end
    
    subgraph "Data Sources"
        wikitext_data["wikitext-103<br/>Training Data"]
        sample_data["10token/data/self_sample/<br/>Edit Examples"]
        locality_data["OpenWebText<br/>Locality Evaluation"]
    end
    
    input --> model
    model --> generate
    generate --> eval
    
    wikitext_data --> model
    sample_data --> input
    locality_data --> eval
```

Sources: [config/experiment/gen.yaml:1-8](), [README.md:35-36](), [README.md:41-43]()

## Fact Checking Experiment (fc)

The `fc` experiment targets binary fact verification using the FEVER dataset. Models learn to classify claims as supported, refuted, or requiring more information.

**Configuration Structure:**
- Task: `fc`
- Dataset: `fever`
- Loss coefficient (`cbase`): `1.0`

**Key Characteristics:**
- Uses BERT-based models for classification
- Binary/ternary classification task structure
- Lower loss coefficient suitable for classification objectives

```mermaid
graph LR
    subgraph "fc Experiment Pipeline"
        claim["Factual Claim<br/>Input Text"]
        bert["BERT Model<br/>bert-base"]
        classify["Classification<br/>Support/Refute/NEI"]
        eval["Evaluation<br/>Accuracy Metrics"]
    end
    
    subgraph "Data Sources" 
        fever_data["fever<br/>FEVER Dataset"]
        splits["Splits & Rephrases<br/>De Cao et al."]
    end
    
    claim --> bert
    bert --> classify
    classify --> eval
    
    fever_data --> bert
    splits --> claim
```

Sources: [config/experiment/fc.yaml:1-6](), [README.md:33-34]()

## Question Answering Experiment (qa)

The `qa` experiment focuses on extractive question answering using the zsRE dataset. Models learn to generate answers to factual questions while maintaining the ability to answer unrelated questions.

**Configuration Structure:**
- Task: `qa`
- Dataset: `zsre`
- Loss coefficient (`cbase`): `1.0`

**Key Characteristics:**
- Uses sequence-to-sequence models (BART, T5)
- Extractive answer generation
- Requires pre-trained models from De Cao et al.

```mermaid
graph LR
    subgraph "qa Experiment Pipeline"
        question["Factual Question<br/>Input Query"]
        seq2seq["Seq2Seq Model<br/>bart-base/t5-*"]
        answer["Answer Generation<br/>Extractive QA"]
        eval["Evaluation<br/>EM/F1 Metrics"]
    end
    
    subgraph "Data Sources"
        zsre_data["zsre<br/>Zero-Shot RE"]
        nq_data["Natural Questions<br/>Locality Evaluation"]
        pretrained["Pre-trained Models<br/>De Cao et al."]
    end
    
    question --> seq2seq
    seq2seq --> answer
    answer --> eval
    
    zsre_data --> seq2seq
    nq_data --> eval
    pretrained --> seq2seq
```

Sources: [config/experiment/qa.yaml:1-6](), [README.md:33-34](), [README.md:39-40]()

## Locality Data Configuration

Different experiments use different datasets for locality evaluation to prevent catastrophic forgetting. The system automatically selects appropriate locality data based on the model and experiment type.

**Default Locality Data Sources:**
- `gen` experiment: OpenWebText
- `qa` experiment: Natural Questions (not zsRE)
- `fc` experiment: Model-dependent

**Model-Specific Overrides:**
- `distilgpt2`: Set `data.wiki_webtext=False` (fine-tuned on WikiText)
- `bart-base`: Set `data.zsre_nq=False` (avoid training data contamination)

```mermaid
graph TB
    subgraph "Locality Data Selection"
        exp_type["Experiment Type"]
        model_type["Model Type"]
        override["Configuration Override"]
        
        exp_type --> default_data["Default Locality Data"]
        model_type --> model_override["Model-Specific Override"]
        override --> final_data["Final Locality Dataset"]
        
        default_data --> final_data
        model_override --> final_data
    end
    
    subgraph "Data Sources"
        openwebtext["OpenWebText<br/>General Text"]
        natural_q["Natural Questions<br/>QA Data"]
        wikitext["WikiText<br/>Encyclopedic Text"]
    end
    
    final_data --> openwebtext
    final_data --> natural_q
    final_data --> wikitext
```

Sources: [README.md:38-43]()

## Multi-Edit Experiment Configuration

Multi-edit experiments require careful batch configuration to balance edit examples with locality evaluation examples.

**Batch Configuration Pattern:**
- `data.n_edits=5`: Number of edits to apply
- `batch_size=6`: Total training batch size  
- `val_batch_size=6`: Total validation batch size

**Batch Composition:**
- 5 examples used for applying edits
- 1 example used for drawdown computation (locality evaluation)

```mermaid
graph LR
    subgraph "Multi-Edit Batch Structure"
        batch["Batch Size: 6"]
        edit_examples["Edit Examples: 5<br/>Apply Model Edits"]
        drawdown_example["Drawdown Example: 1<br/>Locality Evaluation"]
        
        batch --> edit_examples
        batch --> drawdown_example
    end
    
    subgraph "Processing Pipeline"
        edit_examples --> edit_loss["Edit Loss<br/>Performance on Edits"]
        drawdown_example --> locality_loss["Locality Loss<br/>Prevent Forgetting"]
        
        edit_loss --> combined["Combined Training Loss"]
        locality_loss --> combined
    end
```

Sources: [README.md:45-52]()

## Command Line Usage Examples

**Basic Experiment Execution:**
```bash
# Text generation with distilGPT-2
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False

# Fact checking with BERT
python -m run +alg=mend +experiment=fc +model=bert-base

# Question answering with BART
python -m run +alg=mend +experiment=qa +model=bart-base data.zsre_nq=False
```

**Multi-Edit Configuration:**
```bash
# 5-edit experiment with proper batch sizing
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
  data.n_edits=5 batch_size=6 val_batch_size=6 data.wiki_webtext=False
```

Sources: [README.md:26-43](), [README.md:47-51]()

---

