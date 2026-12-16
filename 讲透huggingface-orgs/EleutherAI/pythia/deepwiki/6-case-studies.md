<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pythia · page 6 Case Studies · fetched 2026-11-18 -->

# Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf)
- [case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf)
- [case-studies/crowspairs_plots.ipynb](case-studies/crowspairs_plots.ipynb)
- [case-studies/lambada_openai_plots.ipynb](case-studies/lambada_openai_plots.ipynb)
- [case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf)
- [case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf)
- [case-studies/rename_jsons.ipynb](case-studies/rename_jsons.ipynb)
- [case-studies/term_frequency/model.py](case-studies/term_frequency/model.py)
- [evals/README.md](evals/README.md)
- [polypythias/README.md](polypythias/README.md)
- [polypythias/data/training_maps.tsv](polypythias/data/training_maps.tsv)
- [polypythias/plots.ipynb](polypythias/plots.ipynb)
- [predictable-memorization/README.md](predictable-memorization/README.md)
- [predictable-memorization/eda.ipynb](predictable-memorization/eda.ipynb)
- [predictable-memorization/eval_memorization.py](predictable-memorization/eval_memorization.py)
- [predictable-memorization/multinode_runner.sbatch](predictable-memorization/multinode_runner.sbatch)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/mmap_dataset.py](utils/mmap_dataset.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



This page documents example applications and research analyses performed using the Pythia model suite. These case studies showcase how the unique features of Pythia—particularly its 154 checkpoints saved throughout training—enable novel research in interpretability, learning dynamics, and ethical considerations of language models.

For information about the research applications and analyses enabled by the Pythia suite in general, see [Research Applications](#3). For information about specific utilities for data manipulation, see [Data Utilities](#2.2).

## Overview of Pythia Case Studies

The Pythia repository includes several detailed case studies that demonstrate how to leverage the suite for specialized research questions. These studies focus on understanding model behavior throughout the training process.

```mermaid
flowchart TD
    subgraph "Pythia Model Suite"
        Models["Model Checkpoints\n(154 per model)"]
    end
    
    subgraph "Case Studies"
        Mem["Memorization Analysis\nTrack memorization across training"]
        Gen["Gendered Pronoun Intervention\nAnalyze bias development"]
        Poly["PolyPythias\nTraining stability across runs"]
        Term["Term Frequency Effects\nImpact of token frequency"]
    end
    
    Models --> Mem
    Models --> Gen
    Models --> Poly
    Models --> Term
    
    Mem --> MemFind["Findings: Predictable Memorization"]
    Gen --> GenFind["Findings: Bias Emergence Patterns"]
    Poly --> PolyFind["Findings: Stability and Outliers"]
    Term --> TermFind["Findings: Frequency Effects on Learning"]
```

Sources: [README.md](), [case-studies/README.md]()

## Memorization Analysis

The memorization analysis case study investigates how language models memorize training data and how this memorization develops throughout training. This study resulted in the paper "Emergent and Predictable Memorization in Large Language Models."

### Methodology and Implementation

The memorization analysis workflow involves evaluating model performance on sequences from the training data across different checkpoints.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        Dataset["The Pile Dataset"] --> Sharded["Sharded Binary Files\npile_0.87_deduped_text_document-*.bin"]
        Sharded --> MMap["Memory-Mapped Dataset\ndocument.bin + document.idx"]
    end
    
    subgraph "Evaluation Pipeline"
        MMap --> Queue["Prefetch Queue\nMultiprocessing"]
        Queue --> Context["Extract Context Tokens\n(32 tokens)"]
        Queue --> True["Extract True Continuation\n(32 tokens)"]
        
        Models["Pythia Model Checkpoints"] --> Generation["Greedy Generation\nevaluation"]
        
        Context --> Generation
        Generation --> Compare["Compare with\nTrue Continuation"]
        True --> Compare
        Compare --> Accuracy["Calculate Memorization Score\n(token-level accuracy)"]
    end
    
    subgraph "Analysis"
        Accuracy --> Results["Memorization Results CSV"]
        Results --> Visualization["Jupyter Notebook Analysis\nplots and scaling laws"]
    end
```

The evaluation script loads model checkpoints from different training steps and evaluates their ability to exactly reproduce sequences from the training data. The analysis uses 32-token contexts from The Pile dataset and measures how accurately the models can predict the next 32 tokens.

Sources: [predictable-memorization/eval_memorization.py](), [predictable-memorization/README.md](), [utils/mmap_dataset.py]()

### Implementation Details

The memorization evaluation script performs the following steps:

1. Loads a Pythia model checkpoint from Hugging Face Hub
2. Extracts context tokens and true continuations from The Pile dataset
3. Performs greedy generation from the context
4. Computes token-level accuracy between generated and true continuations
5. Saves results for analysis

Key components of the implementation include:

- **Data Access**: Uses memory-mapped datasets for efficient access to large data files
- **Distributed Evaluation**: Supports multi-node, multi-GPU evaluation through slurm
- **Prefetching**: Employs multiprocessing for data prefetching to optimize throughput

Sources: [predictable-memorization/eval_memorization.py:92-115](), [utils/mmap_dataset.py:51-210]()

### Key Findings

The analysis revealed several important insights about memorization in language models:

- Memorization increases with model size and training time
- Memorization is highly predictable from simple features of the training data
- Sequences with rare tokens or patterns are memorized first
- The memorization process follows consistent patterns across different model sizes

Sources: [predictable-memorization/README.md]()

## Gender Bias Evaluation

This case study examines how gender bias emerges and evolves during the training of language models. It involves both analyzing existing models and intervening in the training process by modifying the distribution of gendered pronouns.

### Methodology

The study uses several benchmark datasets focused on gender bias:

- CrowS-Pairs English Gender: Measures stereotypical associations
- BLiMP Anaphor Gender Agreement: Tests grammatical gender handling
- Simple Co-occurrence Bias: Measures male vs. female associations

```mermaid
flowchart TD
    subgraph "Model Variants"
        Standard["Standard Pythia Models"]
        Intervened["Pronoun-Intervened Models\npythia-intervention-*-deduped"]
        LongIntervened["Long Pronoun Intervention\nlong-intervention-*"]
    end
    
    subgraph "Evaluation"
        Models["Model Checkpoints\nMultiple Training Steps"] --> Eval["LM Evaluation Harness"]
        Eval --> CrowS["CrowS-Pairs\nGender Stereotypes"]
        Eval --> BLiMP["BLiMP\nGender Agreement"]
        Eval --> CoOccur["Simple Co-occurrence\nBias"]
        Eval --> Lambada["Lambada OpenAI\nModel Capability"]
    end
    
    Standard --> Eval
    Intervened --> Eval
    LongIntervened --> Eval
    
    subgraph "Analysis"
        CrowS --> Plots["Visualization\nBias metrics across training"]
        BLiMP --> Plots
        CoOccur --> Plots
        Lambada --> Plots
        
        Plots --> Compare["Compare original vs\nintervened model trajectories"]
    end
```

For the intervention experiments, the training data was modified to change the frequency of gendered pronouns (he/she), allowing researchers to study how this affects the development of bias throughout training.

Sources: [case-studies/lambada_openai_plots.ipynb](), [case-studies/README.md]()

### Implementation Details

The implementation involves:

1. Training modified versions of Pythia models with altered gendered pronoun distributions
2. Evaluating both standard and intervened models across different training steps
3. Visualizing the development of bias metrics throughout training
4. Comparing bias development trajectories between original and intervened models

The analysis uses Jupyter notebooks to create visualizations showing how bias metrics change throughout training, with a focus on comparing the standard models with the intervened versions.

Sources: [case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf](), [case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf]()

## Training Stability Analysis (PolyPythias)

The PolyPythias study investigates the stability of language model training across multiple random seeds, identifying patterns and outliers in model behavior.

### Methodology

```mermaid
flowchart TD
    subgraph "Training Multiple Models"
        Seeds["10 Random Seeds\n(seed 1-9 + default 1234)"] --> Models["5 Model Sizes\n14M, 31M, 70M, 160M, 410M"]
        Models --> Training["Full Training Process\n(154 checkpoints each)"]
    end
    
    subgraph "Evaluation Metrics"
        Training --> Tasks["Benchmark Tasks\n(ARC, SciQ, etc.)"]
        Training --> SelfConsistency["Self-Consistency\nKappa with Last Step"]
        Training --> InterSeed["Inter-Seed Agreement\nKappa with Seed 0"]
    end
    
    subgraph "Analysis"
        Tasks --> TrainingMaps["Training Maps\nIdentify Training States"]
        SelfConsistency --> Stability["Stability Analysis\nIdentify Outlier Runs"]
        InterSeed --> Stability
        
        TrainingMaps --> StateChanges["Learning Phase Transitions"]
        Stability --> OutlierPatterns["Patterns in Outlier Behavior"]
    end
```

The study runs 50 full training processes (5 model sizes × 10 random seeds) and tracks model performance and behavior throughout training. This comprehensive dataset enables researchers to identify stable patterns as well as unusual outlier behavior.

Sources: [polypythias/README.md](), [polypythias/plots.ipynb](), [polypythias/data/training_maps.tsv]()

### Implementation Details

The analysis involves several components:

1. **Data Collection**: Performance metrics from multiple model sizes and random seeds across all training steps
2. **Training Maps**: Visualization showing how models transition through distinct "states" during training
3. **Stability Metrics**: Measurements of self-consistency and inter-seed agreement
4. **Outlier Detection**: Identification of unusual training runs that deviate from typical patterns

The implementation uses Python data processing libraries like Polars and Plotnine to analyze and visualize the data from the multiple training runs.

Sources: [polypythias/plots.ipynb:17-241]()

### Key Findings

The analysis revealed several insights:

- Language model training follows predictable trajectories through distinct "states"
- Most models follow similar patterns despite different random initializations
- Some outlier models show distinct trajectories that diverge from the typical pattern
- Smaller models (14M-410M) are more prone to instability than larger models

Sources: [polypythias/README.md](), [README.md:314-316]()

## Term Frequency Effects

This case study examines how the frequency of terms in the training data affects how models learn and utilize those terms.

### Methodology

```mermaid
flowchart TD
    subgraph "Data Analysis"
        Pile["The Pile Dataset"] --> Tokenization["Tokenize Dataset"]
        Tokenization --> FreqCount["Count Token Frequencies"]
        FreqCount --> Categorize["Categorize Tokens\nby Frequency"]
    end
    
    subgraph "Evaluation"
        Categorize --> Tasks["Create Evaluation Tasks\nBased on Token Frequency"]
        Models["Pythia Checkpoints\nAcross Training"] --> Evaluation["Evaluate Performance\nby Frequency Bucket"]
        Tasks --> Evaluation
    end
    
    subgraph "Analysis"
        Evaluation --> LearningRates["Learning Rate Analysis\nBy Frequency"]
        Evaluation --> Visualization["Visualize Performance\nAcross Training"]
        LearningRates --> Findings["Frequency Effects\non Learning Dynamics"]
    end
```

The study analyzes how token frequency in the training data correlates with model performance throughout training. By categorizing tokens into frequency buckets and tracking performance on tasks involving these tokens, researchers can understand how frequency affects learning dynamics.

Sources: [case-studies/README.md](), [case-studies/term_frequency/model.py]()

### Implementation Details

The implementation involves:

1. Analyzing the frequency distribution of tokens in The Pile dataset
2. Creating evaluation tasks that target tokens of different frequencies
3. Evaluating models at different training steps on these tasks
4. Analyzing how performance on different frequency buckets changes throughout training

The implementation uses a custom GPTNeoLM class for model evaluation, which builds on the LM evaluation harness.

Sources: [case-studies/term_frequency/model.py:10-56]()

## Common Methodology Across Case Studies

All of the case studies share a common approach leveraging the unique features of the Pythia suite:

| Feature | How It's Utilized in Case Studies |
|---------|-----------------------------------|
| 154 checkpoints per model | Enables tracking phenomena throughout entire training process |
| Same data in same order | Allows causal interventions and controlled experiments |
| Multiple model sizes | Facilitates scaling law analysis and size comparisons |
| Multiple random seeds | Enables stability analysis and outlier detection |
| Deduplicated variants | Permits studying effects of data duplication |

Sources: [README.md:5-9](), [README.md:87-96]()

## Tools and Utilities for Case Studies

Several utilities are provided to support replication and extension of these case studies:

1. **Memorization Evaluation**: Tools for measuring memorization across training steps
   - `eval_memorization.py`: Script to evaluate memorization for a model/checkpoint
   - `multinode_runner.sbatch`: Slurm job script for distributed evaluation

2. **Data Processing Utilities**:
   - `mmap_dataset.py`: Memory-mapped dataset reader for efficient data access
   - `batch_viewer.py`: Tool to view particular portions of the training dataset
   - `checksum_shards.py`: Verify integrity of data shards

3. **Visualization and Analysis**:
   - Jupyter notebooks for plotting and statistical analysis
   - Tools for generating training maps and stability visualizations

Sources: [utils/mmap_dataset.py](), [utils/checksum_shards.py](), [predictable-memorization/multinode_runner.sbatch]()