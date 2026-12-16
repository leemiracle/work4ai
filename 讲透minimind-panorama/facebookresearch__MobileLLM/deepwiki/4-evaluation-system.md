<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/MobileLLM · page 4 Evaluation System · fetched 2026-11-26 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval.py](eval.py)
- [eval.sh](eval.sh)

</details>



The MobileLLM evaluation system provides a standardized method for assessing the performance of trained models across multiple metrics. This system focuses on two primary evaluation approaches: perplexity assessment using the WikiText-2 dataset and zero-shot performance on a suite of common sense reasoning benchmarks. This document details how the evaluation system works and how to use it.

For information about the training process, see [Training Process](#3).

## Evaluation Overview

The MobileLLM evaluation system takes a trained model checkpoint and processes it through standardized evaluation pipelines to produce comparable performance metrics. The system supports both language modeling evaluation (perplexity) and zero-shot task performance measurement.

```mermaid
flowchart TB
    subgraph "MobileLLM Evaluation System"
        ModelCheckpoint["Model Checkpoint"] --> EvalScript["eval.sh Script"]
        EvalScript --> TorchRun["torchrun Execution"]
        TorchRun --> EvalPy["eval.py"]
        
        EvalPy --> WikiEval["WikiText-2 Evaluation"]
        EvalPy -.-> ZeroShotEval["Zero-Shot Task Evaluation"]
        
        WikiEval --> Perplexity["Perplexity Metric"]
        ZeroShotEval --> TaskScores["Task-specific Scores"]
        
        TaskScores --> AverageScore["Average Performance"]
    end
```

Sources: [eval.sh:1-13](), [eval.py:1-106](), [README.md:54-57]()

## Evaluation Components

The evaluation system consists of several key components:

1. **eval.sh**: A shell script that orchestrates the evaluation process using `torchrun`
2. **eval.py**: The main Python script that contains the evaluation logic
3. **WikiText-2 dataset**: Used for perplexity evaluation
4. **Zero-shot tasks**: A collection of standard benchmarks for evaluating common sense reasoning

### Evaluation Infrastructure

The evaluation is typically run on a single GPU using distributed training infrastructure, allowing for consistent evaluation across different model sizes.

```mermaid
flowchart LR
    subgraph "Evaluation Infrastructure"
        direction TB
        Model["LlamaForCausalLM Model"] --> Device["CUDA Device"]
        Tokenizer["HF Tokenizer"] --> InputProcessing["Input Processing"]
        Dataset["WikiText-2 Dataset"] --> InputProcessing
        InputProcessing --> Device
        Device --> Forward["Model Forward Pass"]
        Forward --> Loss["Cross-Entropy Loss"]
        Loss --> PPL["Perplexity Calculation"]
    end
```

Sources: [eval.py:49-102]()

## Perplexity Evaluation on WikiText-2

The primary evaluation metric implemented in the code is perplexity on the WikiText-2 dataset. Perplexity is a measure of how well a probability model predicts a sample and is commonly used to evaluate language models.

### Perplexity Calculation Process

```mermaid
flowchart TB
    subgraph "Perplexity Calculation"
        direction TB
        LoadDataset["Load WikiText-2 Dataset"] --> TokenizeText["Tokenize Text"]
        TokenizeText --> SegmentSequences["Segment into Fixed-Length Sequences"]
        SegmentSequences --> ForwardPass["Model Forward Pass"]
        ForwardPass --> ShiftLogits["Shift Logits for Next Token Prediction"]
        ShiftLogits --> ComputeLoss["Compute Cross-Entropy Loss"]
        ComputeLoss --> CalculateNLL["Calculate Negative Log Likelihood"]
        CalculateNLL --> AggregateNLLs["Aggregate NLLs"]
        AggregateNLLs --> ComputePPL["Compute Perplexity = exp(sum(NLLs)/(n_samples*seq_len))"]
    end
```

The perplexity calculation follows these steps:

1. The WikiText-2 dataset is loaded and tokenized
2. The tokenized text is divided into sequences of length specified by `model_max_length` (2048 tokens)
3. For each sequence:
   - The model performs a forward pass to get logits
   - The logits are shifted to predict the next token
   - Cross-entropy loss is calculated between predicted and actual tokens
   - The negative log likelihood is computed and stored
4. Finally, perplexity is calculated as the exponential of the sum of all NLLs divided by the total number of tokens

Sources: [eval.py:77-101]()

## Zero-Shot Task Evaluation

While not explicitly shown in the provided code files, the MobileLLM evaluation system also includes zero-shot evaluation on common sense reasoning tasks. The README reports performance on eight standard benchmarks:

| Task | Description |
|------|-------------|
| arc_easy | AI2 Reasoning Challenge (easy subset) |
| arc_challenge | AI2 Reasoning Challenge (challenge subset) |
| boolq | Boolean Questions dataset |
| piqa | Physical Interaction Question Answering |
| siqa | Social Interaction Question Answering |
| hellaswag | Commonsense Natural Language Inference |
| obqa | OpenBookQA |
| winogrande | Winograd Schema Challenge variant |

The zero-shot evaluation process involves testing the model's ability to select the correct answer without any task-specific fine-tuning or examples.

Sources: [README.md:65-118]()

## Running the Evaluation

The evaluation system is designed to be simple to run. The process requires:

1. A checkpoint from a trained MobileLLM model
2. The evaluation script

### Executing the Evaluation

```bash
# Update checkpoint_path in eval.sh
# Then run:
bash eval.sh
```

The `eval.sh` script uses the following parameters:

```
--input_model_filename: Path to the model checkpoint
--model_max_length: Maximum sequence length (2048)
--share_embedding: Whether to share embeddings (True)
--layer_sharing: Whether to use layer sharing (False)
```

Sources: [eval.sh:8-12](), [README.md:54-56]()

## Evaluation Implementation Details

The evaluation script uses PyTorch's distributed training infrastructure, even when running on a single GPU. This ensures consistency with the training process and allows for potential multi-GPU evaluation.

```mermaid
graph TD
    subgraph "eval.py Execution Flow"
        Init["Initialize Distributed Process"] --> LoadArgs["Process Arguments"]
        LoadArgs --> LoadConfig["Load Model Configuration"]
        LoadConfig --> ConfigureModel["Configure Model Parameters"]
        ConfigureModel --> LoadModel["Load Model"]
        LoadModel --> LoadTokenizer["Load Tokenizer"]
        LoadTokenizer --> LoadDataset["Load WikiText-2 Dataset"]
        LoadDataset --> TokenizeData["Tokenize Dataset"]
        TokenizeData --> Evaluate["Evaluate Perplexity"]
        Evaluate --> OutputResults["Output Results"]
    end
```

Key components of the implementation include:

1. **Distributed initialization**: Sets up the distributed training environment
2. **Model loading**: Loads the model with the appropriate configuration from the checkpoint
3. **Tokenizer loading**: Initializes the tokenizer with the same configuration as the model
4. **Dataset preparation**: Loads and tokenizes the WikiText-2 dataset
5. **Batch processing**: Processes the tokenized text in batches of fixed sequence length
6. **Loss calculation**: Computes cross-entropy loss between predicted and actual tokens
7. **Perplexity calculation**: Converts the aggregated losses into a final perplexity score

Sources: [eval.py:49-101]()

## Performance Results

The MobileLLM models demonstrate impressive performance across model sizes. The tables below summarize the zero-shot task performance:

### Performance By Model Size

| Model Size | Average Zero-Shot Performance | Training Duration (32 A100 GPUs) |
|------------|-------------------------------|----------------------------------|
| 125M       | 46.3%                         | ~3 days                          |
| 350M       | 51.3%                         | ~6 days                          |
| 600M       | 54.3%                         | ~8 days                          |
| 1B         | 57.3%                         | ~12 days                         |
| 1.5B       | 59.4%                         | ~18 days                         |

The results demonstrate that MobileLLM achieves state-of-the-art performance at each model size compared to alternatives like OPT, GPT-neo, Pythia, BLOOM, and others. For example, MobileLLM-125M achieves a 2.7% performance boost over previous 125M models.

Sources: [README.md:58-118]()

## Conclusion

The MobileLLM evaluation system provides a comprehensive assessment framework that measures both fundamental language modeling capability (via perplexity) and practical zero-shot task performance. The system is designed to be simple to use while providing accurate and comparable performance metrics across model sizes.

Understanding the evaluation results can help users select the appropriate model size for their specific deployment needs, balancing computational requirements against performance.

---

