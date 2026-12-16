<!-- source: DeepWiki mcp.deepwiki.com · repo kwai/DouZero · page 5 Evaluation Guide · fetched 2026-11-13 -->

# Evaluation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [baselines/put_pretrained_models_here](baselines/put_pretrained_models_here)
- [evaluate.py](evaluate.py)

</details>



This guide provides a comprehensive explanation of how to evaluate trained DouZero agents against various baseline agents and analyze their performance in the DouDizhu card game. The evaluation process consists of two main steps: generating evaluation data and performing self-play simulations.

For information about training models, see [Training Guide](#4). For details about the neural network models used, see [Neural Network Models](#3.3).

## 1. Evaluation System Overview

The DouZero evaluation system allows users to assess agent performance in a controlled environment. It supports evaluating different agents in each player position (Landlord, LandlordUp, and LandlordDown) and provides metrics such as win rates and average points.

### Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Step 1: Data Generation"
        genData["generate_eval_data.py"]
        evalDataPkl["eval_data.pkl"]
    end
    
    subgraph "Step 2: Self-Play Evaluation"
        evalScript["evaluate.py"]
        simFunc["simulation.evaluate()"]
        workers["Parallel Workers"]
        results["Evaluation Results"]
    end
    
    genData --> evalDataPkl
    evalDataPkl --> evalScript
    evalScript --> simFunc
    simFunc --> workers
    workers --> results
```

Sources: [README.md:165-190](), [evaluate.py:1-28]()

## 2. Generating Evaluation Data

Before running evaluations, you need to generate standardized game scenarios that ensure fair comparison across different agents. These scenarios include initial card distributions and player roles.

```bash
python3 generate_eval_data.py
```

Key parameters:
- `--output`: Path where the pickled data will be saved (default: eval_data.pkl)
- `--num_games`: Number of random games to generate (default: 10000)

Sources: [README.md:173-180]()

## 3. Self-Play Evaluation

After generating evaluation data, you can perform self-play evaluation using the `evaluate.py` script, which orchestrates games between the specified agents and collects performance metrics.

```bash
python3 evaluate.py
```

### Evaluation Architecture

```mermaid
flowchart TD
    evalScript["evaluate.py"] --> simModule["douzero.evaluation.simulation"]
    
    subgraph "Agent Configuration"
        landlord["--landlord argument"]
        landlordUp["--landlord_up argument"]
        landlordDown["--landlord_down argument"]
    end
    
    subgraph "Evaluation Process"
        simFunc["evaluate() function"]
        workers["num_workers processes"]
        envSim["Env simulation"]
        metrics["Performance metrics"]
    end
    
    evalScript --> landlord
    evalScript --> landlordUp
    evalScript --> landlordDown
    
    landlord --> simFunc
    landlordUp --> simFunc
    landlordDown --> simFunc
    
    simFunc --> workers
    workers --> envSim
    envSim --> metrics
```

Key parameters:
- `--landlord`: Agent for Landlord position (random, rlcard, or path to model checkpoint)
- `--landlord_up`: Agent for LandlordUp position (player before Landlord)
- `--landlord_down`: Agent for LandlordDown position (player after Landlord)
- `--eval_data`: Path to the evaluation data file (default: eval_data.pkl)
- `--num_workers`: Number of subprocesses for parallel evaluation (default: 5)
- `--gpu_device`: GPU device to use (empty string means CPU)

Sources: [README.md:182-190](), [evaluate.py:5-28]()

### Example Commands

```bash
# Evaluate DouZero-ADP in Landlord position against random agents
python3 evaluate.py --landlord baselines/douzero_ADP/landlord.ckpt --landlord_up random --landlord_down random

# Evaluate DouZero-ADP in Peasants position against RLCard agents
python3 evaluate.py --landlord rlcard --landlord_up baselines/douzero_ADP/landlord_up.ckpt --landlord_down baselines/douzero_ADP/landlord_down.ckpt
```

Sources: [README.md:192-196]()

## 4. Available Baseline Agents

DouZero provides several pre-implemented baseline agents for comparison. These agents represent different approaches to playing DouDizhu, from simple random play to sophisticated trained models.

| Agent Type | Command-line Argument | Location | Description |
|------------|----------------------|-----------|-------------|
| Random | `random` | douzero/evaluation/random_agent.py | Agent that selects actions uniformly from legal actions |
| RLCard | `rlcard` | douzero/evaluation/rlcard_agent.py | Rule-based agent from the RLCard project |
| SL | Path to checkpoint | baselines/sl/ | Pre-trained agent on human gameplay data |
| DouZero-ADP | Path to checkpoint | baselines/douzero_ADP/ | DouZero agent trained with Average Difference Points objective |
| DouZero-WP | Path to checkpoint | baselines/douzero_WP/ | DouZero agent trained with Winning Percentage objective |

Pre-trained model checkpoints are available from Google Drive or Baidu Netdisk links provided in the README. These files should be placed in the `baselines/` directory.

Sources: [README.md:166-171](), [baselines/put_pretrained_models_here]()

## 5. Evaluation Process Details

When you run the evaluation script, the following process occurs:

```mermaid
sequenceDiagram
    participant evalScript as "evaluate.py"
    participant simModule as "simulation.evaluate()"
    participant workers as "Worker Processes"
    participant env as "Game Environment"
    participant agents as "Agent Implementations"
    
    evalScript->>simModule: Call with agent configurations
    simModule->>workers: Create worker processes
    
    loop For each game scenario
        workers->>env: Initialize game
        
        loop Until game ends
            env->>agents: Request action (get_obs)
            agents->>env: Return selected action
            env->>env: Apply action, update state
        end
        
        env->>workers: Return game outcome
        workers->>workers: Update statistics
    end
    
    workers->>simModule: Return evaluation results
    simModule->>evalScript: Return aggregated metrics
```

Each worker process loads the specified agents (random, rule-based, or neural network models) and runs a subset of the evaluation games in parallel. When all workers complete, the results are aggregated to produce the final evaluation metrics.

Sources: [README.md:190](), [evaluate.py:20-28]()

## 6. Interpreting Results

Evaluation results include:

1. **Win Rate**: The percentage of games won by each player position
2. **Average Points**: The average points gained or lost per game

A higher win rate indicates a stronger agent in that particular position. The average points metric provides additional insight into how decisively the agent is winning or losing.

When interpreting results, consider:
- Landlord vs Peasants dynamics (Landlord plays alone against two Peasants)
- Position advantage/disadvantage in DouDizhu
- Statistical significance based on the number of evaluation games

## 7. Evaluating Your Own Models

To evaluate models from your own training runs:

1. Locate your model checkpoints, typically in `douzero_checkpoints/douzero/`
2. Use the provided script to find the most recent checkpoint:
   ```bash
   sh get_most_recent.sh douzero_checkpoints/douzero/
   ```
3. The most recent model will be available in the `most_recent_model` directory
4. Use these checkpoint paths in the evaluation command

```bash
# Example evaluating your own trained model
python3 evaluate.py --landlord most_recent_model/landlord.ckpt --landlord_up random --landlord_down random
```

Sources: [README.md:201-206]()

## 8. Advanced Evaluation Techniques

For more comprehensive evaluation, consider:

1. **Role Rotation**: Evaluate your agent in all three positions to assess overall performance
2. **Opponent Variation**: Test against different baseline agents to understand strengths and weaknesses
3. **Checkpoint Comparison**: Evaluate multiple checkpoints from training to analyze learning progress
4. **Ensemble Testing**: Combine multiple evaluation runs for more statistically significant results

When using GPU acceleration with the `--gpu_device` parameter, ensure you have CUDA installed. For CPU-only evaluation, leave this parameter empty.

Sources: [README.md:190](), [evaluate.py:18-19]()

---

