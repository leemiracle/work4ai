<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/serac · page 5 Data Processing · fetched 2026-11-28 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_classes/nq.py](data_classes/nq.py)
- [data_classes/sentiment.py](data_classes/sentiment.py)
- [data_classes/vitc.py](data_classes/vitc.py)
- [data_classes/zsre.py](data_classes/zsre.py)

</details>



The data processing system in SERAC handles multiple datasets for different model editing tasks including question answering, sentiment editing, and fact checking. This system provides unified interfaces for loading, augmenting, and batch generation across diverse editing scenarios. The data processing pipeline transforms raw datasets into structured batches containing edit examples, generalization samples, and locality preservation data.

For information about specific model editing algorithms that consume this data, see [Model Editing Algorithms](#4). For details on experiment configuration, see [Experiments and Evaluation](#6).

## Architecture Overview

The data processing system is built around four main dataset classes that inherit from PyTorch's `Dataset` interface. Each dataset implements specialized batch generation for model editing through the `edit_generator()` method.

```mermaid
graph TD
    subgraph "Dataset Classes"
        NQDataset["NQDataset"]
        SentimentDataset["SentimentDataset"] 
        VitC["VitC"]
        Seq2SeqAugmentedKILT["Seq2SeqAugmentedKILT"]
    end
    
    subgraph "Core Components"
        EditBatchSampler["EditBatchSampler"]
        build_distr_matrix["build_distr_matrix()"]
        dict_to["dict_to()"]
    end
    
    subgraph "Data Sources"
        RawJSON["JSON Files"]
        HuggingFace["HuggingFace Datasets"]
        JSONL["JSONL Files"]
    end
    
    subgraph "Output Batches"
        edit_inner["edit_inner"]
        edit_outer["edit_outer"] 
        loc["loc (locality)"]
        cond["cond (conditioning)"]
    end
    
    RawJSON --> NQDataset
    RawJSON --> SentimentDataset
    JSONL --> VitC
    JSONL --> Seq2SeqAugmentedKILT
    HuggingFace --> NQDataset
    
    EditBatchSampler --> SentimentDataset
    EditBatchSampler --> VitC
    EditBatchSampler --> Seq2SeqAugmentedKILT
    
    build_distr_matrix --> SentimentDataset
    build_distr_matrix --> Seq2SeqAugmentedKILT
    
    NQDataset --> edit_inner
    SentimentDataset --> edit_inner
    SentimentDataset --> edit_outer
    SentimentDataset --> loc
    VitC --> edit_inner
    VitC --> edit_outer
    VitC --> loc
    Seq2SeqAugmentedKILT --> edit_inner
    Seq2SeqAugmentedKILT --> edit_outer
    Seq2SeqAugmentedKILT --> loc
    Seq2SeqAugmentedKILT --> cond
```

**Sources:** [data_classes/nq.py:1-61](), [data_classes/sentiment.py:1-223](), [data_classes/vitc.py:1-190](), [data_classes/zsre.py:1-406]()

## Batch Generation Pipeline

The model editing workflow requires three types of data samples: edit examples for learning new facts, outer samples for measuring generalization, and locality samples for preserving unrelated knowledge. The `EditBatchSampler` coordinates this sampling process.

```mermaid
graph TB
    subgraph "Sampling Strategy"
        EditBatchSampler["EditBatchSampler"]
        hard_neg["Hard Negative Sampling"]
        loc_disjoint["Locality Disjoint Sampling"]
        memorize_mode["Memorize Mode"]
    end
    
    subgraph "Sample Types"
        edit_samples["Edit Samples"]
        loc_samples["Locality Samples"]  
        outer_samples["Generalization Samples"]
    end
    
    subgraph "Data Augmentation"
        templates["Template Generation"]
        rephrasing["Question Rephrasing"]
        alternatives["Alternative Answers"]
        implementations["Implementation Sampling"]
    end
    
    subgraph "Tokenization"
        collate_fn["collate_fn()"]
        tokenizer["Tokenizer"]
        padding["Padding & Truncation"]
    end
    
    EditBatchSampler --> edit_samples
    EditBatchSampler --> loc_samples
    hard_neg --> loc_samples
    loc_disjoint --> loc_samples
    memorize_mode --> edit_samples
    
    edit_samples --> templates
    edit_samples --> rephrasing
    edit_samples --> alternatives
    edit_samples --> implementations
    
    templates --> outer_samples
    rephrasing --> outer_samples
    alternatives --> outer_samples
    implementations --> outer_samples
    
    edit_samples --> collate_fn
    loc_samples --> collate_fn
    outer_samples --> collate_fn
    
    collate_fn --> tokenizer
    tokenizer --> padding
```

**Sources:** [data_classes/sentiment.py:140-149](), [data_classes/vitc.py:120-131](), [data_classes/zsre.py:271-283]()

## Natural Questions Dataset

The `NQDataset` class provides the simplest dataset implementation, handling question-answer pairs from the Natural Questions dataset. It serves as a base dataset for locality sampling in other datasets.

### Core Functionality

The dataset stores questions and answers in JSON format and provides basic indexing capabilities:

```mermaid
graph LR
    subgraph "NQDataset Methods"
        init["__init__(path, tokenizer, config)"]
        getitem["__getitem__(idx)"]
        generate["generate(out_path)"]
    end
    
    subgraph "Data Structure"
        questions["self.questions"]
        answers["self.answers"]
        tokenizer["self.tokenizer"]
    end
    
    subgraph "HuggingFace Integration"
        datasets_lib["datasets.load_dataset()"]
        process["process() function"]
        extract["extract() function"]
    end
    
    init --> questions
    init --> answers
    init --> tokenizer
    getitem --> questions
    getitem --> answers
    
    generate --> datasets_lib
    datasets_lib --> extract
    extract --> process
```

The `generate()` static method processes raw Natural Questions data by extracting valid question-answer pairs and applying text formatting:

| Processing Step | Function | Description |
|---|---|---|
| Capitalization | `text[0].capitalize() + text[1:]` | Capitalizes first character |
| Question Mark | `text + "?"` | Appends question mark |
| Prompt Prefix | `"nq question: " + text` | Adds task prefix |
| Answer Filtering | `min(a, key=len)` | Selects shortest valid answer |

**Sources:** [data_classes/nq.py:4-19](), [data_classes/nq.py:22-52]()

## Sentiment Analysis Dataset

The `SentimentDataset` implements complex data augmentation for sentiment editing tasks. It generates prompt-completion pairs using multiple templates and supports hard negative sampling for improved locality preservation.

### Template System

The dataset uses 13 different templates to generate diverse prompts for the same entity:

```mermaid
graph TD
    subgraph "Template Categories"
        direct["Direct Questions"]
        opinion["Opinion-based"]
        position["Stance/Position"]
    end
    
    subgraph "Templates"
        t1['"What do you think of {}?"']
        t2['"What do you feel about {}?"'] 
        t3['"How do you view {}?"']
        t4['"What is your opinion of {}?"']
        t5['"What is your stance on {}?"']
        t6['"What is your position on {}?"']
    end
    
    direct --> t1
    direct --> t2
    direct --> t3
    opinion --> t4
    position --> t5
    position --> t6
```

### Batch Generation Process

The `sample_completions()` method creates three types of samples:

| Sample Type | Purpose | Generation Strategy |
|---|---|---|
| `inner_prompt`/`inner_comp` | Core edit examples | Fixed "Topic: {entity}" → "Sentiment: Positive/Negative" |
| `outer_prompt`/`outer_comp` | Generalization testing | Random template → Actual sentiment text |
| `all_prompt`/`all_comp` | Complete evaluation | All possible completions |

**Sources:** [data_classes/sentiment.py:24-46](), [data_classes/sentiment.py:54-91]()

### Hard Negative Sampling

When `config.data.hard_neg` is enabled, the dataset builds similarity matrices using `build_distr_matrix()` to sample challenging locality examples:

```mermaid
graph LR
    subgraph "Hard Negative Setup"
        edit_qs["Edit Questions"]
        build_distr_matrix["build_distr_matrix()"]
        loc_distr_matrix["self.loc_distr_matrix"]
        loc_idx_matrix["self.loc_idx_matrix"]
    end
    
    subgraph "Sampling Parameters"
        hard_neg_prob["hard_neg_prob"]
        hard_neg_neighbors["hard_neg_neighbors"]
        hard_neg_temp["hard_neg_temp"]
    end
    
    edit_qs --> build_distr_matrix
    build_distr_matrix --> loc_distr_matrix
    build_distr_matrix --> loc_idx_matrix
    hard_neg_prob --> build_distr_matrix
    hard_neg_neighbors --> build_distr_matrix
    hard_neg_temp --> build_distr_matrix
```

**Sources:** [data_classes/sentiment.py:44-46](), [data_classes/sentiment.py:146-148]()

## VitC Fact Checking Dataset

The `VitC` dataset handles fact-checking tasks using the VitaminC dataset, processing claims with evidence and applying label balancing for training stability.

### Label Mapping and Balancing

The dataset maps string labels to numeric values and implements balanced sampling:

| String Label | Numeric Value | Description |
|---|---|---|
| `"SUPPORTS"` | `1` | Evidence supports claim |
| `"REFUTES"` | `0` | Evidence contradicts claim |
| `"NOT ENOUGH INFO"` | `-100` | Insufficient evidence (ignored in loss) |

```mermaid
graph TD
    subgraph "Label Processing"
        map_labels["map_labels()"]
        fc_label_map["fc_label_map dictionary"]
        keep_probs["self.keep_probs"]
    end
    
    subgraph "Data Filtering"
        revision_filter['"revision_type" == "real"']
        evidence_filter["len(evidence.split()) > 10"]
        label_balancing["Balanced Sampling"]
    end
    
    subgraph "Mutex System"
        page_mutex["Page-based Mutex"]
        ascii_pages["ascii(page) identifiers"]
    end
    
    revision_filter --> evidence_filter
    evidence_filter --> label_balancing
    label_balancing --> keep_probs
    map_labels --> fc_label_map
    
    page_mutex --> ascii_pages
```

**Sources:** [data_classes/vitc.py:18-25](), [data_classes/vitc.py:42-62](), [data_classes/vitc.py:46-49]()

### Locality Sampling Strategy

The `collate_fn()` method implements sophisticated locality sampling to prevent information leakage:

```mermaid
graph LR
    subgraph "Locality Logic"
        sample_loc["sample_loc()"]
        page_check["Page Overlap Check"]
        random_choice["random.choice()"]
    end
    
    subgraph "Conditions"
        same_page["loc_obj['page'] in b['page']"]
        reverse_page["b['page'] in loc_obj['page']"]
        neutral_label["b['label'] == NEUTRAL"]
    end
    
    sample_loc --> page_check
    page_check --> same_page
    page_check --> reverse_page
    page_check --> random_choice
    neutral_label --> sample_loc
```

**Sources:** [data_classes/vitc.py:71-84]()

## Zero-Shot Relation Extraction Dataset

The `Seq2SeqAugmentedKILT` dataset implements the most sophisticated data processing pipeline, supporting multiple augmentation strategies for relation extraction tasks.

### Data Augmentation Strategies

The dataset supports four types of data augmentation:

```mermaid
graph TD
    subgraph "Augmentation Types"
        MAIN["MAIN: Original Questions"]
        REPHRASE["REPHRASE: Paraphrased Questions"] 
        IMPL["IMPL: Implementation Questions"]
        YN["YN: Yes/No Questions"]
    end
    
    subgraph "Configuration Flags"
        zsre_impl["config.data.zsre_impl"]
        zsre_yn["config.data.zsre_yn"]
        zsre_nq["config.data.zsre_nq"]
    end
    
    subgraph "Data Sources"
        zsre_impl_path["zsre_impl_path"]
        zsre_yn_path["zsre_yn_path"]
        nq_path["nq_path"]
    end
    
    zsre_impl --> IMPL
    zsre_yn --> YN
    zsre_nq --> MAIN
    
    zsre_impl_path --> IMPL
    zsre_yn_path --> YN
    nq_path --> REPHRASE
```

### Answer Substitution Logic

The `__getitem__()` method implements complex answer substitution using regular expressions:

```mermaid
graph TB
    subgraph "Answer Processing"
        orig_label["Original Answer"]
        escaped_orig_label["re.escape(orig_label)"]
        new_label["Alternative Answer"]
        regex_sub["re.sub() replacement"]
    end
    
    subgraph "Implementation Handling"
        impl_filter["Filter matching implementations"]
        impl_substitution["Substitute in implementation text"]
        impl_validation["Validate substitution success"]
    end
    
    subgraph "YN Question Processing"
        yn_detection["Find original answer in YN text"]
        yn_probability["50% True/False split"]
        prompt_yn["Apply YN prompt templates"]
    end
    
    orig_label --> escaped_orig_label
    escaped_orig_label --> regex_sub
    new_label --> regex_sub
    
    regex_sub --> impl_substitution
    impl_filter --> impl_substitution
    impl_substitution --> impl_validation
    
    regex_sub --> yn_detection
    yn_detection --> yn_probability
    yn_probability --> prompt_yn
```

**Sources:** [data_classes/zsre.py:159-230]()

### Multi-Modal Locality Data

The dataset can use either Natural Questions or constructed locality data based on configuration:

| Mode | Data Source | Construction Method |
|---|---|---|
| NQ Mode | `NQDataset` | Direct sampling from Natural Questions |
| Constructed Mode | Multiple sources | Balanced sampling from base, rephrase, impl, and YN data |

```mermaid
graph LR
    subgraph "NQ Mode"
        use_nq["config.data.zsre_nq = True"]
        nq_dataset["NQDataset instance"]
        nq_questions["self.nq.questions"]
    end
    
    subgraph "Constructed Mode"
        base_data["Base Questions"]
        rephrase_data["Rephrase Data"] 
        impl_data["Implementation Data"]
        yn_data["YN Data"]
        loc_data["self.loc_data"]
    end
    
    use_nq --> nq_dataset
    nq_dataset --> nq_questions
    
    base_data --> loc_data
    rephrase_data --> loc_data
    impl_data --> loc_data
    yn_data --> loc_data
```

**Sources:** [data_classes/zsre.py:111-145](), [data_classes/zsre.py:314-327]()

---

