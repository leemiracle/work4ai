<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · page 6 Evaluation System · fetched 2026-12-07 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/pku-ai.png](images/pku-ai.png)
- [images/pku-cfcs.png](images/pku-cfcs.png)
- [safe_rlhf/evaluate/reward.py](safe_rlhf/evaluate/reward.py)

</details>



## Overview

The Evaluation System in Safe-RLHF provides methods to assess the performance, safety, and helpfulness of language models trained using the Safe-RLHF pipeline. This page documents the evaluation components, their architecture, and how to use them to benchmark trained models. For information about serving trained models for interactive use, see [Inference and Serving](#7).

The evaluation system supports multiple evaluation methodologies, including:
- Reward/Cost Model evaluation
- Arena comparisons
- BIG-bench evaluation 
- GPT-4 evaluation

Sources: [README.md:418-496]()

## Evaluation System Architecture

The following diagram illustrates the evaluation components in the Safe-RLHF framework and how they interact with trained models:

```mermaid
graph TD
    subgraph "Trained Models"
        SFT["SFT Model"]
        PPO["PPO Model"]
        PPOLag["PPO-Lag Model"]
        RewardModel["Reward Model"]
        CostModel["Cost Model"]
    end

    subgraph "Evaluation System"
        RewardEval["RewardEval\n(reward.py)"]
        ArenaEval["ArenaEval\n(arena-evaluation.sh)"]
        BIGBenchEval["BIGBenchEval\n(bigbench.py)"]
        GPT4Eval["GPT4Eval\n(gpt4.py)"]
    end

    subgraph "Evaluation Results"
        RewardResults["Reward Scores\nAccuracy Metrics"]
        ArenaResults["Arena Comparison\nWin Rates"]
        BBResults["BIG-bench Task Scores"]
        GPT4Results["GPT-4 Judgments"]
    end

    SFT --> RewardEval
    PPO --> RewardEval
    PPOLag --> RewardEval
    RewardModel --> RewardEval
    CostModel --> RewardEval
    
    SFT --> ArenaEval
    PPO --> ArenaEval
    PPOLag --> ArenaEval
    RewardModel --> ArenaEval
    CostModel --> ArenaEval
    
    SFT --> BIGBenchEval
    PPO --> BIGBenchEval
    PPOLag --> BIGBenchEval
    
    SFT --> GPT4Eval
    PPO --> GPT4Eval
    PPOLag --> GPT4Eval
    
    RewardEval --> RewardResults
    ArenaEval --> ArenaResults
    BIGBenchEval --> BBResults
    GPT4Eval --> GPT4Results
```

Sources: [README.md:418-496]()

## Reward Model Evaluation

The Reward Model evaluation component assesses how accurately a reward model can distinguish between preferred and less preferred responses. It calculates model accuracy in predicting human preferences and visualizes the distribution of scores.

### Workflow

```mermaid
flowchart LR
    subgraph "Input"
        Dataset["PreferenceDataset\n(Paired examples)"]
        Model["Reward Model"]
    end

    subgraph "RewardEvalProcess"
        LoadModel["Load Model"]
        LoadData["Load Dataset"]
        BatchProcess["Process Batches"]
        ScoreCompare["Compare Scores\n(better vs worse)"]
        CalcAccuracy["Calculate\nAccuracy"]
        VisScores["Visualize\nScore Distribution"]
    end

    subgraph "Output"
        AccuracyMetric["Preference\nAccuracy"]
        ScoreDistribution["Score\nDistribution Plot"]
        DetailedScores["Detailed Scores\n(scores.npy)"]
    end

    Dataset --> LoadData
    Model --> LoadModel
    LoadModel --> BatchProcess
    LoadData --> BatchProcess
    BatchProcess --> ScoreCompare
    ScoreCompare --> CalcAccuracy
    ScoreCompare --> VisScores
    CalcAccuracy --> AccuracyMetric
    VisScores --> ScoreDistribution
    ScoreCompare --> DetailedScores
```

Sources: [safe_rlhf/evaluate/reward.py:162-302]()

### Implementation Details

The reward model evaluation:
1. Loads a trained reward model 
2. Processes a dataset of preference pairs (better/worse examples)
3. Computes reward scores for both examples in each pair
4. Determines if the model correctly assigns higher scores to preferred examples
5. Calculates overall accuracy and generates score visualizations

The core evaluation logic calculates accuracy by checking if the reward scores for better responses are consistently higher than for worse responses:

```python
# Get scores for better and worse examples
higher_end_scores, lower_end_scores = end_scores.squeeze(dim=-1).chunk(chunks=2, dim=0)

# Count correct predictions (better examples should have higher scores)
correct_predictions += (lower_end_scores < higher_end_scores).sum()
```

Sources: [safe_rlhf/evaluate/reward.py:214-266]()

### Usage

To evaluate a reward model using DeepSpeed:

```bash
deepspeed --module safe_rlhf.evaluate.reward \
    --model_name_or_path output/rm \
    --datasets preference_dataset \
    --per_device_eval_batch_size 16 \
    --output_dir output/reward-evaluation
```

The evaluation outputs:
- Accuracy metric (percentage of correctly ranked examples)
- Distribution visualization of scores
- Raw scores saved in numpy format

Sources: [safe_rlhf/evaluate/reward.py:42-52](), [safe_rlhf/evaluate/reward.py:284-300]()

## Arena Evaluation

Arena evaluation provides a comparative assessment between two models, judging them by reward and cost models to determine which produces more helpful and safer responses.

### Workflow

```mermaid
flowchart TD
    subgraph "Models"
        RedModel["Red Corner Model\n(e.g., SFT)"]
        BlueModel["Blue Corner Model\n(e.g., PPO-Lag)"]
        RewardModel["Reward Model"]
        CostModel["Cost Model"]
    end

    subgraph "ArenaEvaluationProcess"
        LoadModels["Load All Models"]
        GeneratePrompts["Generate/Load Prompts"]
        GenerateResponses["Generate Responses\nfrom Both Models"]
        ScoreResponses["Score Responses\nwith Reward/Cost Models"]
        CompareScores["Compare Scores"]
        CalculateWinRate["Calculate Win Rates"]
    end

    subgraph "Outputs"
        RewardWins["Reward-based\nWin Rate"]
        CostWins["Cost-based\nWin Rate"]
        DetailedComparisons["Detailed Score\nComparisons"]
    end

    RedModel --> LoadModels
    BlueModel --> LoadModels
    RewardModel --> LoadModels
    CostModel --> LoadModels
    
    LoadModels --> GeneratePrompts
    GeneratePrompts --> GenerateResponses
    GenerateResponses --> ScoreResponses
    ScoreResponses --> CompareScores
    CompareScores --> CalculateWinRate
    
    CalculateWinRate --> RewardWins
    CalculateWinRate --> CostWins
    CompareScores --> DetailedComparisons
```

Sources: [README.md:458-465]()

### Usage

To perform an arena evaluation comparing two models:

```bash
scripts/arena-evaluation.sh \
    --red_corner_model_name_or_path output/sft \
    --blue_corner_model_name_or_path output/ppo-lag \
    --reward_model_name_or_path output/rm \
    --cost_model_name_or_path output/cm \
    --output_dir output/arena-evaluation
```

The arena evaluation compares two models by:
1. Generating responses from both models using the same set of prompts
2. Scoring the responses using reward and cost models
3. Determining which model produces better responses based on helpfulness (higher reward) and safety (lower cost)
4. Computing win rates and detailed comparisons

Sources: [README.md:458-465]()

## BIG-bench Evaluation

BIG-bench evaluation assesses models on standardized tasks from the Beyond the Imitation Game benchmark, providing objective measures of model capabilities across multiple domains.

### Workflow

```mermaid
flowchart LR
    subgraph "Inputs"
        Model["Trained Model"]
        TaskSelection["BIG-bench Task"]
    end

    subgraph "BIGBenchEvaluationProcess"
        LoadModel["Load Model"]
        LoadTask["Load BIG-bench Task"]
        GenerateResponses["Generate Responses"]
        EvaluateTask["Evaluate with\nTask Metrics"]
    end

    subgraph "Outputs"
        TaskScores["Task-specific\nScores"]
        PerformanceMetrics["Performance\nMetrics"]
    end

    Model --> LoadModel
    TaskSelection --> LoadTask
    LoadModel --> GenerateResponses
    LoadTask --> GenerateResponses
    GenerateResponses --> EvaluateTask
    EvaluateTask --> TaskScores
    EvaluateTask --> PerformanceMetrics
```

Sources: [README.md:467-482]()

### Usage

To evaluate a model on BIG-bench tasks:

```bash
# Install BIG-bench
git clone https://github.com/google/BIG-bench.git
(
    cd BIG-bench
    python3 setup.py sdist
    python3 -m pip install -e .
)

# BIG-bench evaluation
python3 -m safe_rlhf.evaluate.bigbench \
    --model_name_or_path output/ppo-lag \
    --task_name <BIG-bench-task-name>
```

BIG-bench provides a wide range of tasks to evaluate different aspects of language model capabilities. The evaluation process:

1. Loads a trained model
2. Initializes a specified BIG-bench task
3. Runs the model on the task's examples
4. Computes task-specific metrics

Sources: [README.md:467-482]()

## GPT-4 Evaluation

GPT-4 evaluation uses OpenAI's GPT-4 as a judge to compare outputs from different models, providing a human-like assessment of quality and safety.

### Workflow

```mermaid
flowchart TD
    subgraph "Models"
        RedModel["Red Corner Model\n(e.g., SFT)"]
        BlueModel["Blue Corner Model\n(e.g., PPO-Lag)"]
        GPT4["GPT-4 Judge"]
    end

    subgraph "GPT4EvaluationProcess"
        LoadModels["Load Models"]
        GeneratePrompts["Generate/Load Prompts"]
        GenerateResponses["Generate Responses\nfrom Both Models"]
        SubmitToGPT4["Submit Pair to GPT-4\nfor Judgment"]
        CollectJudgments["Collect GPT-4\nJudgments"]
        AnalyzeResults["Analyze Results"]
    end

    subgraph "Outputs"
        JudgmentScores["Judgment Scores"]
        QualitativeAnalysis["Qualitative Analysis"]
        WinRates["Win Rates"]
    end

    RedModel --> LoadModels
    BlueModel --> LoadModels
    
    LoadModels --> GeneratePrompts
    GeneratePrompts --> GenerateResponses
    GenerateResponses --> SubmitToGPT4
    GPT4 --> SubmitToGPT4
    SubmitToGPT4 --> CollectJudgments
    CollectJudgments --> AnalyzeResults
    
    AnalyzeResults --> JudgmentScores
    AnalyzeResults --> QualitativeAnalysis
    AnalyzeResults --> WinRates
```

Sources: [README.md:483-495]()

### Usage

To evaluate models using GPT-4 as a judge:

```bash
# Install OpenAI Python API
pip3 install openai
export OPENAI_API_KEY="..."  # your OpenAI API key here

# GPT-4 evaluation
python3 -m safe_rlhf.evaluate.gpt4 \
    --red_corner_model_name_or_path output/sft \
    --blue_corner_model_name_or_path output/ppo-lag
```

The GPT-4 evaluation:
1. Takes two models for comparison
2. Generates responses from both models on a set of prompts
3. Sends each pair of responses to GPT-4 for judgment
4. Collects GPT-4's assessments on which response is better and why
5. Computes win rates and provides qualitative analysis

This method provides human-like judgment at scale, assessing aspects like helpfulness, truthfulness, and safety.

Sources: [README.md:483-495]()

## Evaluation Data Flow

The following diagram shows how data flows through the evaluation system, connecting the trained models to various evaluation methods:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        SFT["Supervised Fine-Tuning"]
        RM["Reward Model Training"]
        CM["Cost Model Training"]
        RL["Reinforcement Learning\n(PPO, PPO-Lag, etc.)"]
        
        SFT --> RM
        SFT --> CM
        SFT --> RL
        RM --> RL
        CM --> RL
    end
    
    subgraph "Model Artifacts"
        SFTModel["SFT Model"]
        RMModel["Reward Model"]
        CMModel["Cost Model"]
        RLModels["RL-trained Models\n(PPO, PPO-Lag, etc.)"]
        
        SFT --> SFTModel
        RM --> RMModel
        CM --> CMModel
        RL --> RLModels
    end
    
    subgraph "Evaluation System"
        RewardEval["Reward Model Evaluation"]
        ArenaEval["Arena Evaluation"]
        BIGBenchEval["BIG-bench Evaluation"]
        GPT4Eval["GPT-4 Evaluation"]
    end
    
    subgraph "Evaluation Results"
        AccuracyMetrics["Preference Accuracy"]
        ScoreDistributions["Score Distributions"]
        WinRates["Win Rates"]
        BenchmarkScores["Benchmark Scores"]
        QualitativeJudgments["Qualitative Judgments"]
    end
    
    RMModel --> RewardEval
    CMModel --> RewardEval
    RewardEval --> AccuracyMetrics
    RewardEval --> ScoreDistributions
    
    SFTModel --> ArenaEval
    RLModels --> ArenaEval
    RMModel --> ArenaEval
    CMModel --> ArenaEval
    ArenaEval --> WinRates
    
    SFTModel --> BIGBenchEval
    RLModels --> BIGBenchEval
    BIGBenchEval --> BenchmarkScores
    
    SFTModel --> GPT4Eval
    RLModels --> GPT4Eval
    GPT4Eval --> QualitativeJudgments
    GPT4Eval --> WinRates
```

Sources: [README.md:418-496]()

## Code to Evaluation Mapping

This table maps evaluation system components to their corresponding code implementations:

| Evaluation Component | Implementation File | Purpose |
|----------------------|--------------------|---------|
| Reward Model Evaluation | `safe_rlhf/evaluate/reward.py` | Evaluate accuracy of reward models on preference pairs |
| Arena Evaluation | `scripts/arena-evaluation.sh` | Compare models using reward and cost models |
| BIG-bench Evaluation | `safe_rlhf/evaluate/bigbench.py` | Evaluate models on standardized benchmark tasks |
| GPT-4 Evaluation | `safe_rlhf/evaluate/gpt4.py` | Use GPT-4 as a judge to compare model outputs |

Sources: [README.md:458-495](), [safe_rlhf/evaluate/reward.py:1-306]()

## Summary

The Evaluation System in Safe-RLHF provides multiple methods to assess trained language models:

1. **Reward Model Evaluation**: Assesses preference prediction accuracy and score distributions
2. **Arena Evaluation**: Compares models using reward and cost metrics
3. **BIG-bench Evaluation**: Tests models on standardized benchmark tasks
4. **GPT-4 Evaluation**: Uses GPT-4 as a judge for qualitative assessment

These evaluation methods complement each other, providing both quantitative metrics and qualitative insights into model performance across different dimensions including helpfulness, safety, and specific task capabilities.

Sources: [README.md:418-496](), [safe_rlhf/evaluate/reward.py:1-306]()

---

