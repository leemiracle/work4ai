<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/duo-attention · page 3 Attention Pattern Training · fetched 2026-11-22 -->

# Attention Pattern Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json](attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json)

</details>



## Purpose and Scope

This document details the attention pattern training system in DuoAttention, which is responsible for identifying which attention heads should be classified as Retrieval Heads (requiring full KV cache) versus Streaming Heads (requiring only limited KV cache). This training process is central to the DuoAttention framework, as it enables memory and latency optimizations without sacrificing the model's long-context capabilities. For information about how these attention patterns are applied during inference, see [Architecture](#2).

Sources: [README.md:18-22]()

## Training Process Overview

The DuoAttention framework employs a lightweight, optimization-based algorithm that uses synthetic data to identify retrieval heads accurately. The training process is designed to determine which attention heads are critical for handling long-context information, and which can function effectively with only recent tokens.

```mermaid
flowchart TD
    subgraph "Attention Pattern Training Flow"
        direction TB
        dataset["Synthetic Dataset\n(Multiple PassKey Format)"] --> training["run_train.sh Script"]
        training --> optimization["Optimization Algorithm\n(lr, regularization)"]
        optimization --> evaluation["Pattern Evaluation"]
        evaluation --> patterns["Attention Head Patterns\n(.tsv format)"]
    end

    subgraph "Pattern Application"
        direction TB
        patterns --> loadPattern["load_attn_pattern()"]
        loadPattern --> sparsify["sparsify_attention_heads()"]
        sparsify --> enableDuo["enable_duo_attention_eval()"]
    end

    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class training,optimization,evaluation process;
    class dataset,patterns,loadPattern,sparsify,enableDuo data;
```

Sources: [README.md:165-169](), [README.md:115-147]()

## Training Configuration

The training process is highly configurable through various parameters specified in the configuration file. These parameters control aspects such as the model selection, dataset characteristics, learning rate, and regularization strength.

```mermaid
graph TD
    subgraph "Training Configuration Parameters"
        config["Training Configuration"]
        
        config --- modelParams["Model Parameters"]
        modelParams --- model["model_name"]
        modelParams --- configName["config_name"]
        
        config --- datasetParams["Dataset Parameters"]
        datasetParams --- dataset["dataset_name\n(e.g., booksum.jsonl.zst)"]
        datasetParams --- format["dataset_format\n(multiple_passkey)"]
        datasetParams --- split["split (train)"]
        
        config --- optimizationParams["Optimization Parameters"]
        optimizationParams --- lr["learning_rate (0.02)"]
        optimizationParams --- numSteps["num_steps (2000)"]
        optimizationParams --- batchSize["batch_size (1)"]
        optimizationParams --- regWeight["reg_weight (0.05)"]
        
        config --- contextParams["Context Parameters"]
        contextParams --- maxLength["max_length (128000)"]
        contextParams --- minCtxLength["context_length_min (1000)"]
        contextParams --- maxCtxLength["context_length_max (128000)"]
        contextParams --- intervalsNum["context_lengths_num_intervals (50)"]
        
        config --- sinkParams["Sink/Recent Parameters"]
        sinkParams --- sinkSize["sink_size (128)"]
        sinkParams --- recentSize["recent_size (256)"]
        
        config --- passKeyParams["PassKey Parameters"]
        passKeyParams --- numPasskeys["num_passkeys (10)"]
        passKeyParams --- passKeyLength["passkey_length (32)"]
    end
    
    classDef params fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class config,modelParams,datasetParams,optimizationParams,contextParams,sinkParams,passKeyParams params;
```

Key configuration parameters include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| model_name | Path to the model being trained | models/Meta-Llama-3.1-8B-Instruct |
| dataset_name | Path to the dataset | datasets/booksum.jsonl.zst |
| dataset_format | Format of the dataset | multiple_passkey |
| lr | Learning rate | 0.02 |
| reg_weight | Regularization weight | 0.05 |
| num_steps | Number of training steps | 2000 |
| max_length | Maximum token length | 128000 |
| context_length_min | Minimum context length | 1000 |
| context_length_max | Maximum context length | 128000 |
| sink_size | Number of sink tokens | 128 |
| recent_size | Number of recent tokens | 256 |
| num_passkeys | Number of passkeys for testing | 10 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json:1]()

## Multiple PassKey Training Methodology

DuoAttention uses a synthetic task called "multiple passkey" to identify which attention heads are critical for retrieving information from distant context. This approach inserts multiple "passkeys" (unique token sequences) at different positions throughout a long context, then asks the model to retrieve information associated with those passkeys.

```mermaid
sequenceDiagram
    participant Tokens as "Input Tokens"
    participant Training as "Training Process"
    participant Heads as "Attention Heads"
    participant Output as "Pattern Output"
    
    Note over Tokens: Long context with embedded passkeys
    Tokens->>Training: Feed context with passkeys at different positions
    Training->>Heads: Optimize head importance weights
    Note over Heads: Heads that retrieve distant passkeys<br>get higher weights
    Heads->>Output: Generate attention pattern (.tsv)
    Note over Output: Heads above threshold<br>classified as Retrieval Heads
```

The training process:

1. Generates synthetic data with multiple passkeys embedded at various positions
2. Uses an optimization algorithm to learn which heads are important for retrieving information from distant context
3. Assigns importance weights to attention heads based on their ability to retrieve distant information
4. Heads with weights above a threshold are classified as Retrieval Heads

Sources: [README.md:166-169](), [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json:1]()

## Code Implementation and Execution

The attention pattern training is implemented and executed through a script called `run_train.sh`. The main components involved in this process include:

```mermaid
graph TD
    subgraph "Attention Pattern Training Code Structure"
        direction LR
        runTrain["scripts/run_train.sh"] --> trainModule["train.py"]
        trainModule --> syntheticData["Synthetic Data Generation"]
        trainModule --> optimAlgorithm["Optimization Algorithm"]
        trainModule --> patternIdentification["Pattern Identification"]
        patternIdentification --> savePattern["Save Pattern (.tsv)"]
    end
    
    subgraph "Pattern Application"
        direction LR
        pattern["full_attention_heads.tsv"] --> loadPattern["load_attn_pattern()"]
        loadPattern --> sparsify["sparsify_attention_heads()\nsparsity parameter"]
        sparsify --> enable["enable_duo_attention_eval()\nsink_size, recent_size"]
    end
    
    pattern -.-> loadPattern
    
    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class runTrain,trainModule,syntheticData,optimAlgorithm,patternIdentification,savePattern code;
    class pattern,loadPattern,sparsify,enable data;
```

To train attention patterns, users can execute:

```bash
bash scripts/run_train.sh
```

This script will:
1. Load the specified model
2. Generate synthetic data based on the configuration
3. Run the optimization algorithm to identify important attention heads
4. Save the attention patterns to a TSV file in the specified output directory

Sources: [README.md:165-169](), [README.md:132-147]()

## Applying Trained Patterns

After training, the attention patterns are stored in TSV files and can be applied to models using the DuoAttention API. The process involves three main functions:

1. `load_attn_pattern()`: Loads the attention pattern from the saved file
2. `sparsify_attention_heads()`: Adjusts the pattern based on desired sparsity
3. `enable_duo_attention_eval()`: Applies the pattern to the model for efficient inference

Example usage:

```python
# Load the attention pattern
attn_heads, sink_size, recent_size = load_attn_pattern(
    "attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"
)

# Sparsify attention heads (e.g., use 50% retrieval heads)
attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)

# Enable DuoAttention with the pattern
enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)
```

This configuration enables the model to use full attention only for the identified retrieval heads while using lightweight KV cache for streaming heads, resulting in significant memory and latency reductions.

Sources: [README.md:118-151]()

## Performance Implications

The quality of the trained attention patterns directly impacts both the efficiency gains and the preservation of model capabilities. The DuoAttention paper reports that:

- For Multi-Head Attention (MHA) models like Llama-2-7B, using 25% retrieval heads achieves up to 2.55× memory reduction and 2.18× latency reduction
- For Grouped-Query Attention (GQA) models like Llama-3-8B, using 50% retrieval heads achieves up to 1.67× memory reduction and 1.50× latency reduction

These optimization results maintain comparable accuracy to full attention on benchmarks such as Needle-in-a-Haystack and LongBench.

Sources: [README.md:172-184](), [README.md:192-203]()

## Pretrained Patterns

DuoAttention provides pretrained attention patterns for several models, located in the `attn_patterns` directory:

- Llama-2-7B-32K-Instruct
- Llama-3-8B-Instruct-Gradient-1048k
- Llama-3-8B-Instruct-Gradient-4194k
- Mistral-7B-Instruct-v0.2
- Mistral-7B-Instruct-v0.3
- Meta-Llama-3.1-8B-Instruct

Users can apply these pretrained patterns directly without running the training process themselves.

Sources: [README.md:115-116]()

---

