<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 9 Usage Guide · fetched 2026-11-12 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides detailed instructions on how to use the FinMem-LLM-StockTrading system, including environment setup, running simulations, and utilizing the checkpointing feature. For information about the system architecture, see [System Architecture](#1.1), and for details about the memory system, see [Memory System](#2).

## Environment Setup

Before running simulations, you need to set up your environment properly by configuring environment variables and preparing the Docker container.

### Environment Variables Configuration

FinMem requires environment variables to be set in a `.env` file for API access:

```
OPENAI_API_KEY = "<Your OpenAI Key>"
HF_TOKEN = "<Your HF token>"
```

The `OPENAI_API_KEY` is required regardless of which LLM you use, as the system always uses `text-embedding-ada-002` for embeddings. The `HF_TOKEN` is only needed if using a gated HuggingFace model.

Sources: [README.md:69-72]()

### LLM Model Configuration

FinMem supports multiple LLM backends which are configured in the `config.toml` file:

#### For HuggingFace TGI Models:
```toml
[chat]
model = "tgi"
end_point = "<set your endpoint address>"
tokenization_model_name = "<model name>"
```

#### For OpenAI Models:
```toml
[chat]
model = "gpt-4"
end_point = "https://api.openai.com/v1/chat/completions"
tokenization_model_name = "gpt-4"
```

The repository includes several pre-configured files for different models:
- `config/tsla_tgi_config.toml`
- `config/tsla_gemini_config.toml`
- `config/tsla_gpt_config.toml`
- `config/config.toml`

Sources: [README.md:76-95]()

### Docker Environment

FinMem is designed to run in a Docker container to ensure a consistent environment:

```mermaid
graph TD
    A["Docker Setup Process"] --> B["Build Docker Image"]
    B --> C["Run Docker Container"]
    C --> D["Project Directory Mounted"]
    D --> E["Ready to Run Simulations"]
    
    B -.- F["Dockerfile in .devcontainer/"]
    C -.- G["Mounted Volume Maps Local Files"]
```

To build the Docker image:
```
docker build -t test-finmem finmem/.devcontainer/.
```

To run the container:
```
docker run -it --rm -v $(pwd):/finmem test-finmem bash
```

Sources: [README.md:101-119]()

## Running Simulations

FinMem provides two main command modes for running simulations: `sim` for starting new simulations and `sim-checkpoint` for resuming simulations from a checkpoint.

### Starting a New Simulation

The `sim` command is used to start a new simulation:

```
python run.py sim [OPTIONS]
```

#### Available Options

| Option | Short Flag | Description | Default Value |
|--------|------------|-------------|---------------|
| `--market-data-path` | `-mdp` | Path to the environment data pickle file | `data/06_input/subset_symbols.pkl` |
| `--start-time` | `-st` | Simulation start time | `2022-06-30` (for TSLA) |
| `--end-time` | `-et` | Simulation end time | `2022-10-11` |
| `--run-model` | `-rm` | Run mode: train or test | `train` |
| `--config-path` | `-cp` | Config file path | `config/config.toml` |
| `--checkpoint-path` | `-ckp` | Checkpoint save path | `data/10_checkpoint_test` |
| `--result-path` | `-rp` | Result save path | `data/11_train_result` |
| `--trained-agent-path` | `-tap` | Path to trained agent (test mode only) | None |

Sources: [README.md:126-141]()

### Simulation Workflow

The simulation process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant RunPy as "run.py"
    participant Market as "MarketEnvironment"
    participant Agent as "LLMAgent"
    participant BrainDB as "BrainDB Memory"
    
    User->>RunPy: Execute sim command with options
    RunPy->>Market: Initialize with market data
    RunPy->>Agent: Initialize with config
    
    alt Train Mode
        loop For each trading day
            Market->>Agent: Provide market information
            Agent->>BrainDB: Store information
            Agent->>Agent: Make decisions with future info
            Agent->>BrainDB: Update memory
        end
    else Test Mode
        RunPy->>Agent: Load trained agent
        loop For each trading day
            Market->>Agent: Provide market information
            Agent->>BrainDB: Query relevant memories
            Agent->>Agent: Make trading decisions
            Agent->>Agent: Update portfolio
            Agent->>BrainDB: Update memory
        end
    end
    
    Agent->>RunPy: Return trading performance
    RunPy->>User: Save results
```

FinMem operates in two distinct modes:

1. **Train Mode**: The agent populates its memory with information from the specified time period, using future information to inform its learning process.

2. **Test Mode**: The agent uses the memory built during training along with new incoming information to make trading decisions. This mode requires a pre-trained agent (specified with `--trained-agent-path`).

Sources: [README.md:142-145]()

### Example Usage

Starting a training simulation with default parameters:
```
python run.py sim
```

Starting a test simulation with a trained agent:
```
python run.py sim --run-model test --trained-agent-path data/05_train_model_output
```

Custom date range and configuration:
```
python run.py sim --start-time 2023-01-01 --end-time 2023-06-30 --config-path config/tsla_gpt_config.toml
```

## Checkpointing System

The checkpointing system allows you to save the state of a simulation and resume it later, particularly useful for long-running simulations or when encountering API issues.

### Resuming from a Checkpoint

To resume a simulation from a checkpoint, use the `sim-checkpoint` command:

```
python run.py sim-checkpoint [OPTIONS]
```

#### Available Options

| Option | Short Flag | Description | Default Value |
|--------|------------|-------------|---------------|
| `--checkpoint-path` | `-cp` | Path to the checkpoint | `data/06_train_checkpoint` |
| `--result-path` | `-rp` | Result save path | `data/05_train_model_output` |
| `--config-path` | `-ckp` | Config file path | `config/tsla_config.toml` |
| `--run-model` | `-rm` | Run mode: train or test | `train` |

Sources: [README.md:148-161]()

### Checkpoint Components

The checkpointing system saves the state of both the agent and the market environment:

```mermaid
graph TD
    A["Checkpoint System"] --> B["Agent Checkpoint"]
    A --> C["Market Environment Checkpoint"]
    
    B --> D["BrainDB Memory State"]
    B --> E["Portfolio State"]
    B --> F["Agent Configuration"]
    
    C --> G["Current Market Date"]
    C --> H["Processed Data"]
    C --> I["Market Configuration"]
    
    J["Resuming Process"] --> K["Load Agent State"]
    J --> L["Load Environment State"]
    J --> M["Continue Simulation"]
    
    K -.-> B
    L -.-> C
```

When a simulation is checkpointed, the following components are saved:
- Agent state (BrainDB memory layers, portfolio, configuration)
- Market environment state (current date, processed data, configuration)

Sources: [README.md:148-161]()

### Example Usage

Resuming a training simulation from a checkpoint:
```
python run.py sim-checkpoint --checkpoint-path data/10_checkpoint_test
```

Resuming a test simulation and specifying a result path:
```
python run.py sim-checkpoint --checkpoint-path data/10_checkpoint_test --run-model test --result-path data/12_test_result
```

## Integration with Code Components

The usage process integrates with several key components of the codebase:

```mermaid
graph TD
    A["run.py Main Entry"] --> B["Command Selection"]
    
    B -->|"sim"| C["Start New Simulation"]
    B -->|"sim-checkpoint"| D["Resume from Checkpoint"]
    
    C --> E["MarketEnvironment.reset()"]
    C --> F["LLMAgent initialization"]
    
    D --> G["MarketEnvironment.load_checkpoint()"]
    D --> H["LLMAgent.load_checkpoint()"]
    
    subgraph "Simulation Loop"
        I["MarketEnvironment.step()"]
        J["LLMAgent.step()"]
        K["Record Results"]
        L["Save Checkpoint (Periodic)"]
    end
    
    E --> I
    F --> J
    G --> I
    H --> J
    
    I --> J
    J --> K
    K --> I
    K -.-> L
    L -.-> I
```

The main code components involved in the usage workflow are:
- `run.py`: Main entry point handling command-line arguments and control flow
- `MarketEnvironment`: Manages market data and state
- `LLMAgent`: Handles trading decision making
- `BrainDB`: Memory system that stores and retrieves relevant information

The simulation loop involves repeatedly calling `MarketEnvironment.step()` to advance the market state, followed by `LLMAgent.step()` to process the new information and make trading decisions.

Sources: [README.md:126-161]()

## Common Issues and Troubleshooting

When using FinMem, you might encounter the following common issues:

1. **API Rate Limiting**: OpenAI API may have rate limits that cause exceptions. Use the checkpointing system to resume.

2. **Memory Requirements**: The system can use significant memory, especially with large market datasets. Make sure your Docker container has sufficient resources.

3. **Configuration Issues**: Ensure all required environment variables and configuration parameters are set correctly.

4. **Docker Volume Mounting**: Make sure your local directory is properly mounted to the Docker container to access data and save results.

---

