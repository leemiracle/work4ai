<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/MoA · page 5 Installation and Setup · fetched 2026-12-02 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing dependencies, configuring API keys, and setting up the Mixture-of-Agents (MoA) system for use. It covers the basic requirements for running the different MoA implementations as well as the evaluation benchmarks.

For information about the core architecture of MoA, see [Core Architecture](#2). For details on running the interactive demo, see [Interactive Demo](#3).

## System Requirements

MoA is a Python-based system that requires:
- Python 3.7 or higher
- Access to Together AI API (required for all examples)
- Access to OpenAI API (optional, required only for certain evaluations)

## Installation Steps

```mermaid
graph TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure API Keys"]
    C --> D["Choose MoA Implementation"]
    D --> E1["Basic MoA"]
    D --> E2["Advanced MoA"]
    D --> E3["Interactive CLI Demo"]
    D --> E4["Evaluation Benchmarks"]
    E4 --> F1["AlpacaEval"]
    E4 --> F2["MT-Bench"]
    E4 --> F3["FLASK"]
```

### 1. Clone the Repository

Clone the MoA repository to your local machine using git:

```
git clone https://github.com/togethercomputer/MoA.git
cd MoA
```

### 2. Install Dependencies

Install the required Python packages using pip:

```
pip install -r requirements.txt
```

The main dependencies include:

| Package | Purpose |
|---------|---------|
| openai | Interaction with OpenAI API |
| fire | Command-line interfaces |
| loguru | Logging functionality |
| datasets | Data handling for evaluations |
| typer | CLI application building |
| rich | Rich text formatting in terminal |

Sources: [requirements.txt:1-6]()

### 3. Configure API Keys

MoA requires API keys to function properly. The primary requirement is a Together API key.

#### Together API Key

1. Obtain your API key from [Together AI](https://api.together.xyz/settings/api-keys)
2. Export the key as an environment variable:

```
export TOGETHER_API_KEY=your_together_api_key
```

#### OpenAI API Key (Optional)

Required only for certain evaluation benchmarks:

```
export OPENAI_API_KEY=your_openai_api_key
```

```mermaid
graph TD
    subgraph "API Keys"
        together["Together API Key"]
        openai["OpenAI API Key"]
    end
    
    subgraph "MoA Components"
        basic["moa.py: Basic MoA"]
        advanced["advanced-moa.py: Advanced MoA"]
        cli["bot.py: Interactive CLI"]
        eval["Evaluation Scripts"]
    end
    
    together --> basic
    together --> advanced
    together --> cli
    together --> eval
    openai -.-> eval
    
    classDef required fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef optional fill:#f9f9f9,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    
    class together required
    class openai optional
```

Sources: [README.md:32-33](), [README.md:95-97]()

## Running MoA

The MoA repository provides several implementation options, each with its own setup and execution process.

```mermaid
graph LR
    subgraph "MoA Implementation Options"
        basic["Basic MoA (moa.py)"]
        advanced["Advanced MoA (advanced-moa.py)"]
        cli["Interactive CLI (bot.py)"]
    end
    
    subgraph "Evaluation Options"
        alpaca["AlpacaEval (run_eval_alpaca_eval.sh)"]
        mtbench["MT-Bench (run_eval_mt_bench.sh)"]
        flask["FLASK (run_eval_flask.sh)"]
    end
```

### Running Basic MoA Implementation

The basic implementation provides a simple 2-layer MoA with 4 reference models and 1 aggregator model:

1. Ensure your Together API key is exported
2. Run the script:

```
python moa.py
```

This will execute the basic 2-layer MoA implementation with default parameters.

Sources: [README.md:29-33]()

### Running Advanced MoA Implementation

The advanced implementation extends MoA with 3 or more layers for improved performance:

1. Ensure your Together API key is exported
2. Run the script:

```
python advanced-moa.py
```

This will execute the multi-layer MoA implementation with default parameters.

Sources: [README.md:38-43]()

### Running the Interactive CLI Demo

The interactive CLI demo provides a conversational interface to MoA:

1. Ensure your Together API key is exported
2. Run the script:

```
python bot.py
```

Follow the prompts to interact with the MoA system.

#### Optional Configuration Parameters

The CLI demo accepts several optional parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| --aggregator | The primary model for response generation | --aggregator="meta-llama/Llama-3-70b-chat" |
| --reference_models | List of models used as references | --reference_models="meta-llama/Llama-3-8b-chat,mistralai/Mixtral-8x7B-Instruct-v0.1" |
| --temperature | Controls response randomness | --temperature=0.7 |
| --max_tokens | Maximum tokens in the response | --max_tokens=1024 |
| --rounds | Number of refinement rounds | --rounds=2 |
| --num_proc | Number of parallel processes | --num_proc=4 |
| --multi_turn | Enable multi-turn interaction | --multi_turn=True |

Sources: [README.md:51-74]()

## Setting Up Evaluation Environment

For running evaluations, additional setup is required.

### Preparation

Install additional dependencies for the evaluation benchmarks:

```
pip install -r requirements.txt
cd alpaca_eval
pip install -e .
cd FastChat
pip install -e ".[model_worker,llm_judge]"
cd ..
```

Ensure both API keys are exported:

```
export TOGETHER_API_KEY=your_together_api_key
export OPENAI_API_KEY=your_openai_api_key
```

Sources: [README.md:85-97]()

### Running Evaluations

Three benchmark evaluations are available:

1. **AlpacaEval 2**:
   ```
   bash run_eval_alpaca_eval.sh
   ```

2. **MT-Bench**:
   ```
   bash run_eval_mt_bench.sh
   ```

3. **FLASK**:
   ```
   bash run_eval_flask.sh
   ```

```mermaid
graph TD
    subgraph "Evaluation Process"
        prep["Preparation Steps"]
        prep --> keys["Configure API Keys"]
        
        keys --> benchmarks["Run Benchmarks"]
        
        benchmarks --> alpaca["AlpacaEval (run_eval_alpaca_eval.sh)"]
        benchmarks --> mtbench["MT-Bench (run_eval_mt_bench.sh)"]
        benchmarks --> flask["FLASK (run_eval_flask.sh)"]
        
        alpaca --> results["Evaluation Results"]
        mtbench --> results
        flask --> results
    end
```

Sources: [README.md:99-121]()

## Troubleshooting

Below are common issues that may arise during installation and setup:

- **API Key Not Recognized**: Ensure that the environment variables are properly exported. You may need to add them to your profile configuration file (e.g., `.bashrc` or `.bash_profile`) for persistence.

- **Package Installation Failures**: Ensure you have the correct Python version and pip is up to date (`pip install --upgrade pip`).

- **Parallel Processing Issues**: If you encounter errors with parallel processing, try lowering the `--num_proc` value when running the interactive CLI.

Sources: [README.md:29-121]()

---

