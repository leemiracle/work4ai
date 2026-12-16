<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/MoA · page 4 Evaluation Framework · fetched 2026-12-02 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_eval_alpaca_eval.sh](run_eval_alpaca_eval.sh)

</details>



## Purpose and Overview

The Evaluation Framework provides a structured methodology for assessing the performance of the Mixture-of-Agents (MoA) architecture across multiple benchmarks. It enables systematic evaluation of MoA implementations against state-of-the-art language models, allowing researchers and developers to quantify the benefits of the MoA approach.

This page provides an overview of the evaluation framework, including the benchmarks used, how to run evaluations, and how to interpret results. For details about specific benchmarks, see [AlpacaEval Benchmark](#4.1), [MT-Bench Benchmark](#4.2), and [FLASK Benchmark](#4.3).

Sources: [README.md:76-81]()

## Evaluation Architecture

The evaluation framework integrates three major benchmarks: AlpacaEval, MT-Bench, and FLASK. Each benchmark assesses different aspects of language model performance, providing a comprehensive evaluation of the MoA system.

```mermaid
graph TD
    subgraph "Evaluation Framework"
        MoA["MoA System"]
        
        subgraph "Benchmarks"
            AE["AlpacaEval Benchmark"]
            MTB["MT-Bench Benchmark"]
            FLASK["FLASK Benchmark"]
        end
        
        subgraph "Evaluation Scripts"
            AES["run_eval_alpaca_eval.sh"]
            MTBS["run_eval_mt_bench.sh"]
            FLASKS["run_eval_flask.sh"]
        end
        
        subgraph "Generation Scripts"
            AEG["generate_for_alpaca_eval.py"]
            MTBG["generate_for_mt_bench.py"]
            FLASKG["generate_for_flask.py"]
        end
        
        MoA --> AES
        MoA --> MTBS
        MoA --> FLASKS
        
        AES --> AEG
        MTBS --> MTBG
        FLASKS --> FLASKG
        
        AEG --> AE
        MTBG --> MTB
        FLASKG --> FLASK
        
        AE --> Results["Evaluation Results"]
        MTB --> Results
        FLASK --> Results
    end
```

The evaluation workflow follows these general steps:
1. The MoA system is evaluated using shell scripts for each benchmark
2. Generation scripts create outputs for each benchmark
3. The benchmark tools compare MoA outputs against reference models
4. Results are aggregated to provide comprehensive performance metrics

Sources: [README.md:76-81](), [run_eval_alpaca_eval.sh:1-15]()

## Benchmarks Overview

### AlpacaEval 2.0

AlpacaEval is a benchmark that evaluates language model outputs by comparing them against reference outputs, typically from a strong baseline model like GPT-4. It uses a win-rate metric to determine how often the evaluated model's responses are preferred over the reference model's responses.

### MT-Bench

MT-Bench (Multi-Turn Benchmark) evaluates language models on multi-turn conversations, focusing on their ability to maintain context and provide coherent responses across conversation turns. It tests various aspects like reasoning, creativity, and instruction following.

### FLASK

FLASK provides fine-grained evaluation across multiple dimensions including harmlessness, robustness, correctness, efficiency, factuality, commonsense, insightfulness, completeness, and metacognition. It offers a more detailed assessment of model capabilities compared to other benchmarks.

Sources: [README.md:132-137]()

## Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant EvalScript as Evaluation Script
    participant GenScript as Generation Script
    participant MoA as MoA System
    participant Benchmark as Benchmark Tool
    
    User->>EvalScript: Execute script
    EvalScript->>GenScript: Run with parameters
    GenScript->>MoA: Generate responses
    MoA-->>GenScript: Model outputs
    GenScript->>GenScript: Save outputs to file
    GenScript-->>EvalScript: Output file path
    EvalScript->>Benchmark: Compare with reference
    Benchmark-->>EvalScript: Evaluation results
    EvalScript-->>User: Display scores
```

The evaluation process involves:
1. Running the appropriate evaluation script (`run_eval_*.sh`)
2. The script executes a generation script that applies MoA to create responses
3. Responses are saved to an output file
4. The benchmark tool compares these outputs against reference models
5. Results are calculated and reported

Sources: [run_eval_alpaca_eval.sh:1-15]()

## Preparation and Setup

Before running evaluations, you need to set up your environment with the required dependencies and API keys:

```bash
# Install requirements
pip install -r requirements.txt
cd alpaca_eval
pip install -e .
cd FastChat
pip install -e ".[model_worker,llm_judge]"
cd ..

# Setup API keys
export TOGETHER_API_KEY=<TOGETHER_API_KEY>
export OPENAI_API_KEY=<OPENAI_API_KEY>
```

The evaluation framework requires:
- Together API key for accessing Together AI models
- OpenAI API key for certain benchmarks and reference models
- Installed dependencies for each benchmark tool

Sources: [README.md:83-97]()

## Running Evaluations

### AlpacaEval

To evaluate MoA using AlpacaEval 2.0, run:

```bash
bash run_eval_alpaca_eval.sh
```

The script:
1. Sets a debug environment variable
2. Defines reference models to use in the MoA architecture
3. Runs `generate_for_alpaca_eval.py` to create responses
4. Uses the `alpaca_eval` command to evaluate responses against references

For AlpacaEval, the key metric is the win rate against GPT-4, indicating how often MoA responses are preferred over the baseline model.

Sources: [README.md:99-105](), [run_eval_alpaca_eval.sh:1-15]()

### MT-Bench

To evaluate using MT-Bench, run:

```bash
bash run_eval_mt_bench.sh
```

MT-Bench evaluates multi-turn conversation capabilities, with scoring typically on a scale of 1-10 across various dimensions.

Sources: [README.md:107-113]()

### FLASK

To evaluate using FLASK, run:

```bash
bash run_eval_flask.sh
```

FLASK provides a multi-dimensional evaluation, scoring the model across various aspects of language model performance like factuality, robustness, and reasoning.

Sources: [README.md:115-121]()

## Configuring Evaluations

The evaluation scripts can be customized with various parameters. For example, in the AlpacaEval script:

```bash
python generate_for_alpaca_eval.py \
    --model="Qwen/Qwen1.5-72B-Chat" \
    --output-path="outputs/Qwen-72B-round-1_MoA-Lite.json" \
    --reference-models=${reference_models} \
    --rounds 1 \
    --num-proc 1
```

Key parameters include:
- `--model`: The aggregator model used in the MoA architecture
- `--output-path`: Where to save the generated responses
- `--reference-models`: The models used as references in the first layer
- `--rounds`: Number of refinement rounds (corresponding to MoA layers - 1)
- `--num-proc`: Number of parallel processes to use for generation

Sources: [run_eval_alpaca_eval.sh:7-12]()

## Interpreting Results

The evaluation framework produces results that can be compared with state-of-the-art models on established leaderboards.

### AlpacaEval Results

For AlpacaEval 2.0, the primary metric is win rate against GPT-4. The MoA approach achieved 65.1% win rate, compared to GPT-4 Omni's 57.5%, representing a 7.6% absolute improvement using only open-source models.

### MT-Bench Results

MT-Bench provides numeric scores for model performance. MoA achieved top positions on the MT-Bench leaderboard, demonstrating strong multi-turn conversation capabilities.

### FLASK Results

FLASK provides fine-grained evaluation across multiple dimensions. MoA significantly outperforms the original Qwen1.5-110B-Chat on harmlessness, robustness, correctness, efficiency, factuality, commonsense, insightfulness, and completeness. It also outperforms GPT-4 Omni in terms of correctness, factuality, insightfulness, completeness, and metacognition.

Sources: [README.md:123-137]()

## Technical Architecture Details

The evaluation framework integrates with the core MoA implementation to test its performance across standardized benchmarks:

```mermaid
graph TD
    subgraph "MoA Implementation"
        MOA["moa.py"] --> Utils["utils.py"]
        AdvMOA["advanced-moa.py"] --> Utils
    end
    
    subgraph "Evaluation Framework"
        EvalScripts["Evaluation Scripts"]
        GenScripts["Generation Scripts"]
        Benchmarks["Benchmark Tools"]
    end
    
    MOA --> GenScripts
    AdvMOA --> GenScripts
    Utils --> GenScripts
    
    GenScripts --> Benchmarks
    EvalScripts --> GenScripts
    
    Benchmarks --> Results["Performance Metrics"]
```

The framework uses the MoA implementation to generate responses for benchmark datasets. The evaluation scripts orchestrate the process, while generation scripts interface directly with the MoA code to produce responses. The benchmark tools then evaluate these responses according to their specific methodologies.

Sources: [README.md:76-81]()

## Summary

The Evaluation Framework provides a robust methodology for assessing MoA performance across multiple dimensions. By leveraging established benchmarks (AlpacaEval, MT-Bench, FLASK), it enables comprehensive evaluation of MoA's capabilities compared to state-of-the-art models. The framework demonstrates that MoA significantly outperforms both open-source models and proprietary models like GPT-4 Omni across various metrics.

For detailed information about each benchmark and specific evaluation procedures, see the dedicated pages for [AlpacaEval Benchmark](#4.1), [MT-Bench Benchmark](#4.2), and [FLASK Benchmark](#4.3).

Sources: [README.md:76-139]()

---

