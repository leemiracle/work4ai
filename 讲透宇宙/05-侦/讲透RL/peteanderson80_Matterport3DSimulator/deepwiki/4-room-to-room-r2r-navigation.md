<!-- source: DeepWiki mcp.deepwiki.com · repo peteanderson80/Matterport3DSimulator · page 4 Room-to-Room (R2R) Navigation · fetched 2026-11-13 -->

# Room-to-Room (R2R) Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/R2R/README.md](tasks/R2R/README.md)
- [tasks/R2R/agent.py](tasks/R2R/agent.py)
- [tasks/R2R/requirements.txt](tasks/R2R/requirements.txt)
- [tasks/R2R/utils.py](tasks/R2R/utils.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Room-to-Room (R2R) navigation task implementation in the Matterport3D Simulator. R2R navigation is a benchmark task where an agent must navigate through 3D environments following natural language instructions. The document covers the data format, environment setup, agent implementations, and evaluation methods for the R2R task.

For information about the core simulator architecture, see [Core Architecture](#2), and for Python integration details, see [Python Integration](#3).

## System Architecture

The R2R Navigation task builds on top of the Matterport3D Simulator to create a language-guided navigation framework. The system consists of several interconnected components that handle data processing, environment management, agent implementation, and evaluation.

```mermaid
graph TD
    subgraph "R2R Navigation System"
        Data["R2R Data Format"] --> DataPrep["Data Preparation"]
        DataPrep --> EnvBatch["EnvBatch Class"]
        DataPrep --> R2RBatch["R2RBatch Class"]
        
        EnvBatch --> BaseAgent["BaseAgent"]
        R2RBatch --> BaseAgent
        
        BaseAgent --> SimpleAgents["Simple Agents<br>(Stop/Random/Shortest)"]
        BaseAgent --> Seq2SeqAgent["Seq2SeqAgent<br>(LSTM with Attention)"]
        
        SimpleAgents --> Eval["Evaluation<br>(Success Rate, Path Length)"]
        Seq2SeqAgent --> Train["Training Process"]
        Train --> Eval
    end
    
    subgraph "Simulator Integration"
        MatterSim["MatterSim Python Module"] --> EnvBatch
        NavGraph["Navigation Graphs"] --> EnvBatch
        ImgFeatures["Pre-computed Image Features"] --> EnvBatch
    end
```

**Diagram: R2R Navigation System Architecture**

Sources: [tasks/R2R/README.md:32-42](), [tasks/R2R/agent.py:20-58]()

## Data Format and Processing

### R2R Data Structure

The R2R task uses a specific JSON data format with the following structure:

```mermaid
classDiagram
    class R2RDataItem {
        float distance
        string scan
        int path_id
        string[] path
        float heading
        string[] instructions
    }
```

**Diagram: R2R Data Item Structure**

Where:
- `distance`: Length of the path in meters
- `scan`: Matterport scan ID
- `path_id`: Unique identifier for the path
- `path`: List of viewpoint IDs (start to goal)
- `heading`: Agent's initial heading in radians
- `instructions`: Three natural language strings describing how to navigate

Sources: [tasks/R2R/README.md:13-31]()

### Data Preparation

The R2R dataset is divided into four splits:
- `train`: Training data
- `val_seen`: Validation data from buildings seen during training
- `val_unseen`: Validation data from buildings not seen during training
- `test`: Test data from unseen buildings

Data can be downloaded using the provided script:

```
./tasks/R2R/data/download.sh
```

Navigation graphs are loaded for each scan using `load_nav_graphs()` function, which constructs a NetworkX graph representing the connectivity between viewpoints.

Sources: [tasks/R2R/README.md:4-31](), [tasks/R2R/utils.py:19-44]()

### Text Processing

The R2R system includes utilities for processing text instructions:

- `Tokenizer`: Splits and encodes sentences
- `build_vocab()`: Constructs a vocabulary from training instructions
- `read_vocab()/write_vocab()`: Save and load vocabularies

Text instructions are tokenized, reversed, and padded to a fixed length for model input.

Sources: [tasks/R2R/utils.py:56-131]()

## Environment Implementation

The R2R task environment integrates with the Matterport3D Simulator and adds functionality for language-guided navigation.

```mermaid
graph TD
    subgraph "R2R Environment Classes"
        MatterSim["MatterSim Python Module"] --> EnvBatch["EnvBatch Class"]
        EnvBatch --> R2RBatch["R2RBatch Class"]
        
        EnvBatch -- "manages" --> SimStates["Simulator States"]
        EnvBatch -- "loads" --> Features["Image Features"]
        
        R2RBatch -- "processes" --> Instructions["Language Instructions"]
        R2RBatch -- "computes" --> ShortestPaths["Shortest Paths (Teacher)"]
        
        NavGraphs["Navigation Graphs"] --> ShortestPaths
    end
```

**Diagram: R2R Environment Implementation**

The environment implementation has two main classes:
- `EnvBatch`: Wraps the simulator and manages batched environments
- `R2RBatch`: Extends EnvBatch with R2R-specific functionality like instruction processing

Key features:
- Pre-cached image features for efficiency
- Discretized heading/elevation for simplified action space
- Shortest path computation for supervised learning

Sources: [tasks/R2R/README.md:35]()

## Navigation Agents

The R2R task provides several agent implementations with different navigation strategies.

### Agent Hierarchy

```mermaid
classDiagram
    BaseAgent <|-- StopAgent
    BaseAgent <|-- RandomAgent
    BaseAgent <|-- ShortestAgent
    BaseAgent <|-- Seq2SeqAgent
    
    class BaseAgent {
        +env
        +results_path
        +results
        +losses
        +rollout()
        +test()
        +write_results()
    }
    
    class StopAgent {
        +rollout()
    }
    
    class RandomAgent {
        +steps[]
        +rollout()
    }
    
    class ShortestAgent {
        +rollout()
    }
    
    class Seq2SeqAgent {
        +encoder
        +decoder
        +episode_len
        +criterion
        +model_actions[]
        +env_actions[]
        +feedback_options[]
        +rollout()
        +train()
        +test()
        +save()
        +load()
    }
```

**Diagram: R2R Agent Class Hierarchy**

Sources: [tasks/R2R/agent.py:20-321]()

### Simple Agents

The R2R task includes three simple baselines:

1. **StopAgent**: Remains at the starting position without moving
   - Implementation: [tasks/R2R/agent.py:60-68]()

2. **RandomAgent**: Picks a random direction and tries to go straight for 5 viewpoints
   - Implementation: [tasks/R2R/agent.py:71-101]()

3. **ShortestAgent**: Always follows the shortest path to the goal (oracle navigation)
   - Implementation: [tasks/R2R/agent.py:104-125]()

Sources: [tasks/R2R/README.md:70-74](), [tasks/R2R/agent.py:60-125]()

### Seq2Seq Agent with Attention

The Seq2SeqAgent implements a learning-based approach using an encoder-decoder architecture with attention.

```mermaid
graph TD
    subgraph "Seq2SeqAgent Architecture"
        Input["Language Instructions"] --> Encoder["EncoderLSTM"]
        ImgFeatures["Image Features"] --> Decoder["AttnDecoderLSTM"]
        
        Encoder -- "context, hidden state, cell state" --> Decoder
        PrevAction["Previous Action"] --> Decoder
        
        Decoder --> ActionLogits["Action Probabilities"]
        ActionLogits --> ActionSelection["Action Selection<br>(teacher/argmax/sample)"]
        ActionSelection --> EnvAction["Environment Action"]
        
        EnvAction --> NextState["Next State"]
        NextState --> ImgFeatures
    end
```

**Diagram: Seq2SeqAgent Architecture**

Key components:
- `model_actions`: Action space for the model (left, right, up, down, forward, etc.)
- `env_actions`: Corresponding simulator actions
- `feedback_options`: Training modes (teacher, argmax, sample)
- Encoder-decoder model with attention mechanism
- Cross-entropy loss function for training

The agent's rollout process:
1. Reset the environment and initialize the LSTM state
2. For each step in the episode:
   - Extract image features
   - Forward through the decoder to get action logits
   - Select action based on the feedback mode
   - Update environment and record trajectory

Sources: [tasks/R2R/agent.py:128-321]()

## Training and Evaluation

### Training Process

The training process for the Seq2SeqAgent involves:

1. Initialize the encoder and decoder models
2. Define optimizers for both models
3. Set the feedback mode (typically 'teacher' for training)
4. For each iteration:
   - Reset encoder/decoder gradients
   - Perform a rollout through the environment
   - Calculate loss and backpropagate
   - Update model parameters

```python
agent.train(encoder_optimizer, decoder_optimizer, n_iters, feedback='teacher')
```

Sources: [tasks/R2R/agent.py:297-311]()

### Evaluation Metrics

The R2R task uses several metrics to evaluate agent performance:

| Metric | Description |
|--------|-------------|
| Navigation Error | Distance in meters between the agent's final position and the goal |
| Success Rate | Percentage of episodes where the agent stops within a threshold of the goal |
| SPL (Success weighted by Path Length) | Success weighted by the ratio of shortest path to actual path length |

```
python3 tasks/R2R/eval.py
```

Sources: [tasks/R2R/README.md:60-63]()

### Testing Procedure

Agents can be tested using different feedback strategies:

1. For simple agents, just call the test method:
   ```python
   agent.test()
   ```

2. For the Seq2SeqAgent, specify the feedback mode ('argmax' or 'sample'):
   ```python
   agent.test(use_dropout=False, feedback='argmax')
   ```

The test results are saved to a specified path for evaluation.

Sources: [tasks/R2R/agent.py:284-295]()

## Dependencies and Requirements

The R2R task has several dependencies, including:

- Python 3
- PyTorch (1.1.0)
- NetworkX (2.2)
- NumPy (1.13.3)
- Pandas (0.24.1)
- Other supporting libraries

These dependencies are listed in the requirements file and can be installed with:
```
pip3 install -r tasks/R2R/requirements.txt
```

Sources: [tasks/R2R/requirements.txt:1-16](), [tasks/R2R/README.md:43-48]()

## Integration with the Matterport3D Simulator

The R2R navigation task integrates with the Matterport3D Simulator through the Python bindings exposed by the simulator. For more information on the Python integration, see [Python Integration](#3) and [Python Bindings](#3.1).

For details on data preparation specifically for the R2R task, see [Data Preparation](#4.1).

---

