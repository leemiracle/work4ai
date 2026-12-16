<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pythia · page 3 Research Applications · fetched 2026-11-18 -->

# Research Applications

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



## Purpose and Scope

This page provides an overview of the research applications and analyses enabled by the Pythia suite of language models. The Pythia suite was developed with the explicit purpose of enabling research in interpretability, learning dynamics, and ethics and transparency for which existing model suites were inadequate. These document covers how to use the Pythia model suite to conduct research in three key areas: memorization analysis, bias evaluation, and training stability analysis.

For information about using Pythia models in general, see [Model Access and Usage](#1.3). For details about reproducing Pythia training, see [Training Methodology](#1.2).

## Research Applications Overview

```mermaid
flowchart LR
    subgraph "Pythia Model Suite"
        A["154 Checkpoints\nper Model"]
        B["Multiple Random Seeds\n(for stability research)"]
        C["Consistent Training Setup\n(same data, same order)"]
    end

    subgraph "Research Frameworks"
        D["Memorization Analysis\n(predictable-memorization/)"]
        E["Bias Evaluation\n(case-studies/)"]
        F["Training Stability\n(polypythias/)"]
    end

    A --> D & E & F
    B --> F
    C --> D & E & F

    D --> G["Emergent and Predictable\nMemorization Research"]
    E --> H["Bias Development\nAcross Training"]
    F --> I["PolyPythias Stability\nAnalysis"]
```

Sources: `README.md`, `predictable-memorization/README.md`, `polypythias/README.md`, `case-studies/README.md`

## Memorization Analysis

Pythia enables research on how language models memorize training data through a comprehensive evaluation framework. This framework was used in the "Emergent and Predictable Memorization in Large Language Models" research.

### Memorization Analysis Architecture

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["MMapIndexedDataset\n(utils/mmap_dataset.py)"]
    B --> C["Context Tokens\n(32 tokens)"]
    B --> D["True Continuation\n(32 tokens)"]
    
    M["Pythia Model Checkpoint"] --> E["score() function"]
    C --> E
    E --> F["Generated Continuation\n(greedy decoding)"]
    
    F --> G["Accuracy Calculation\n(Exact Match Percentage)"]
    D --> G
    
    G --> H["Memorization Scores"]
    H --> I["Distributed CSV Storage"]
    I --> J["Analysis with eda.ipynb"]
```

Sources: `predictable-memorization/eval_memorization.py`, `utils/mmap_dataset.py`

### Memorization Evaluation Workflow

To evaluate memorization in Pythia models:

1. **Data Preparation**: The evaluation script uses the Pile dataset in memory-mapped format to efficiently serve data.

2. **Distributed Evaluation**: The script uses a multi-process approach to efficiently evaluate large models:
   ```python
   # From eval_memorization.py
   ds_process = mp.Process(target=generate_dataset, 
                          args=(BATCH_SIZE, start_idx, end_idx, mp_queue))
   ```

3. **Model Loading**: Loads a specific Pythia checkpoint:
   ```python
   model = GPTNeoXForCausalLM.from_pretrained(
       f"EleutherAI/pythia-{MODEL}",
       revision=f'step{CHECKPOINT}',
       cache_dir=f"/path/to/models/"
   )
   ```

4. **Memorization Score Calculation**: For each sequence, extracts 32 tokens as context, generates 32 tokens, and compares with the true continuation:
   ```python
   # From score() function
   accuracies = (true_continuation == generations[:,32:64]).float().mean(axis=-1)
   ```

5. **Result Analysis**: Combining results across runs and generating plots with the provided notebook.

Sources: `predictable-memorization/eval_memorization.py`, `predictable-memorization/multinode_runner.sbatch`, `predictable-memorization/README.md`

### Reproducing Memorization Results

To reproduce the memorization evaluation:

1. Modify the `prefix` variable in `generate_function()` to point to the correct document path
2. Set appropriate environment variables (`RANK`, `NUM_PROCS`)
3. Update the model's `cache_dir` path
4. Execute using a distributed runner (example in `memorization/multinode_runner.sbatch`)
5. Process results using the provided analysis notebook (`memorization/eda.ipynb`)

Sources: `predictable-memorization/README.md`, `predictable-memorization/multinode_runner.sbatch`, `predictable-memorization/eda.ipynb`

## Bias Evaluation

Pythia enables research on how biases develop in language models throughout training by providing evaluation tools and pre-computed results for various bias metrics.

### Bias Evaluation Architecture

```mermaid
flowchart TD
    A["Pythia Model Checkpoints"] --> B["LM Evaluation Harness"]
    
    B --> C["Gender Bias Evaluations"]
    C --> D["CrowS-Pairs English Gender\n(pct_stereotype)"]
    C --> E["BLiMP Anaphor Gender Agreement\n(accuracy)"]
    C --> F["Simple Co-occurrence Bias\n(pct_male_preferred)"]
    
    D & E & F --> G["Bias Metrics CSV"]
    G --> H["Visualization\n(lambada_openai_plots.ipynb)"]
    H --> I["Bias Development Across Training\nand Model Sizes"]
```

Sources: `case-studies/lambada_openai_plots.ipynb`, `case-studies/README.md`, `evals/README.md`

### Bias Evaluation Components

The repository includes several components for bias evaluation:

1. **Pre-computed Evaluations**: Located in `evals/pythia-v1/` and `evals/bias-evals/`

2. **Analysis Notebooks**: 
   - `case-studies/lambada_openai_plots.ipynb` - Visualize bias metrics across training
   - `case-studies/rename_jsons.ipynb` - Process evaluation results

3. **Visualization Outputs**:
   - `case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf`
   - `case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf`

4. **Intervention Models**: Models trained with modified gender pronoun frequencies to study the effect on bias

Sources: `case-studies/lambada_openai_plots.ipynb`, `case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf`, `case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf`

### Bias Evaluation Workflow

To analyze gender bias across training:

1. **Access Evaluation Results**: Use pre-computed results in the `evals/` directory

2. **Process Evaluation Files**:
   ```python
   # Example from lambada_openai_plots.ipynb
   def parse_json(f):
       data = read_file(f)
       # Extract gender bias metrics
       english = {k: v for k, v in data['results'].items() if 'english_gender' in k}
       english = {k: v['pct_stereotype'] for k, v in english.items()}
       return english
   ```

3. **Generate Visualizations**: Use the notebooks to create plots showing bias trends across training

4. **Compare Base vs. Intervention Models**: Analyze the effect of training interventions on bias metrics

Sources: `case-studies/lambada_openai_plots.ipynb`, `case-studies/README.md`

## Training Stability Analysis

The PolyPythias project examines stability and outliers across multiple pre-training runs, helping researchers understand variability in model learning. This research utilized Pythia models trained with different random seeds.

### Training Stability Architecture

```mermaid
flowchart TD
    A["Pythia Models with Random Seeds 1-10"] --> B["Evaluation on\nMultiple Benchmarks"]
    
    B --> C["Performance Metrics"]
    B --> D["Self-Consistency Measurement"]
    B --> E["Inter-Seed Agreement Analysis"]
    
    C & D & E --> F["Statistical Analysis"]
    F --> G["Training State Identification"]
    F --> H["Outlier Run Detection"]
    
    G & H --> I["Training Maps Visualization"]
    I --> J["PolyPythias Paper Findings"]
```

Sources: `polypythias/README.md`, `polypythias/plots.ipynb`

### PolyPythias Components

The PolyPythias framework consists of:

1. **Multiple Seed Models**: Pythia models (14M to 410M) trained with 10 different random seeds

2. **Evaluation Data**: Available at `EleutherAI/polypythias-evals` on the Hugging Face Hub

3. **Analysis Notebook**: `polypythias/plots.ipynb` - Processes evaluation data and generates visualizations

4. **Training Maps Data**: `polypythias/data/training_maps.tsv` - Contains state identification information

Sources: `polypythias/README.md`, `polypythias/plots.ipynb`, `polypythias/data/training_maps.tsv`

### Reproducibility Workflow

To reproduce the PolyPythias analyses:

1. **Download Evaluations**: From Hugging Face at `EleutherAI/polypythias-evals`

2. **Place Data**: In the `/polypythias/data/` directory

3. **Run Analysis Notebook**: Execute `polypythias/plots.ipynb`

4. **Interpret Results**: Analyze the generated visualizations to identify:
   - Performance patterns across training
   - Self-consistency within models
   - Agreement between different seeds
   - Outlier behavior in specific runs

Sources: `polypythias/README.md`, `polypythias/plots.ipynb`

## Exploring Training Data for Research

Understanding what data models were trained on is crucial for many research applications. Pythia provides tools to explore the training data.

### Data Exploration Architecture

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Sharded Files (.bin/.idx)"]
    
    B --> C["utils/unshard_memmap.py"]
    C --> D["Memory-Mapped Dataset"]
    
    D --> E["utils/batch_viewer.py"]
    E --> F["Tokenized Sequences\n(size 2049)"]
    
    F --> G["Memorization Research"]
    F --> H["Bias Research"]
    F --> I["Custom Analysis"]
    
    J["utils/checksum_shards.py"] --> B
```

Sources: `README.md`, `utils/mmap_dataset.py`, `utils/checksum_shards.py`, `utils/shard_hashes.txt`

### Data Exploration Workflow

To explore the training data:

1. **Download Dataset**:
   ```python
   from huggingface_hub import hf_hub_download
   hf_hub_download(repo_id="EleutherAI/pile-standard-pythia-preshuffled", 
                   repo_type="dataset", 
                   cache_dir="path/to/folder")
   ```

2. **Merge Shards**:
   ```bash
   python utils/unshard_memmap.py --input_file "path/to/folder/document-00000-of-00020.bin" \
                                  --num_shards 21 \
                                  --output_dir "path/to/merged/folder/"
   ```

3. **Copy Index File**:
   ```bash
   cp path/to/folder/document.idx path/to/merged/folder/document.idx
   ```

4. **View Batches**:
   ```bash
   python utils/batch_viewer.py --start_iteration 0 \
                               --end_iteration 1000 \
                               --load_path path/to/merged/folder/document \
                               --save_path path/to/output/ \
                               --conf_dir utils/dummy_config.yml
   ```

5. **Load Data for Analysis**:
   ```python
   import numpy as np
   indices = np.load("path/to/output/indicies.npy")
   ```

Sources: `README.md`, `utils/mmap_dataset.py`

## Custom Research Applications

The Pythia suite is designed to enable novel research applications beyond those already explored.

### Key Features for Research

The unique features of Pythia that enable research include:

1. **154 Checkpoints per Model**: Enables fine-grained analysis of learning dynamics
2. **Same Data in Same Order**: Allows causal comparisons across models
3. **Multiple Random Seeds**: Enables statistical robustness in findings
4. **Deduped Variants**: Allows studying the impact of data deduplication

### Case Studies

The repository includes case studies demonstrating research applications:

1. **Memorization Density**: How memorization evolves over training
2. **Gendered Pronoun Intervention**: How data interventions affect model bias
3. **Term Frequency Effects**: How frequency in training data affects learning

Sources: `case-studies/README.md`, `case-studies/term_frequency/model.py`

### Extending with Custom Research

To conduct your own research with Pythia:

1. **Select Research Question**: Identify a specific aspect of LLM behavior to study
2. **Choose Appropriate Models**: Select model sizes and checkpoints relevant to your question
3. **Leverage Existing Tools**: Build on provided scripts for memorization, bias, and stability
4. **Implement Custom Metrics**: Develop new evaluation metrics specific to your research
5. **Compare Across Training**: Use the 154 checkpoints to track changes during training

Sources: `README.md`, `predictable-memorization/README.md`, `polypythias/README.md`

## Research Papers Using Pythia

The Pythia suite has enabled several important research papers:

1. **Emergent and Predictable Memorization in Large Language Models** - Studies how models memorize training data
   - Code in `predictable-memorization/`
   - [Paper link](https://arxiv.org/abs/2304.11158)

2. **PolyPythias: Stability and Outliers across Fifty Language Model Pre-Training Runs** - Examines training stability
   - Code in `polypythias/`
   - [Paper link](https://openreview.net/forum?id=bmrYu2Ekdz)

3. **Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling** - Main suite paper
   - [Paper link](https://arxiv.org/abs/2304.01373)

Additional research using Pythia is documented in the main README, spanning areas such as language model internals, learning dynamics, and security/compliance research.

Sources: `README.md`, `predictable-memorization/README.md`, `polypythias/README.md`

---

