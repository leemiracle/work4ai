<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/atropos · page 3 Environment Types · fetched 2026-11-13 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [atroposlib/cli/inference_node_wandb_watcher.py](atroposlib/cli/inference_node_wandb_watcher.py)
- [environments/community/README.md](environments/community/README.md)
- [environments/community/philosophical_rlaif_env.py](environments/community/philosophical_rlaif_env.py)
- [environments/community/punchline_vrcli/README.md](environments/community/punchline_vrcli/README.md)
- [environments/community/punchline_vrcli/punchline_env.py](environments/community/punchline_vrcli/punchline_env.py)
- [environments/community/punchline_vrcli/requirements.txt](environments/community/punchline_vrcli/requirements.txt)
- [environments/fundamental_prediction_environment.py](environments/fundamental_prediction_environment.py)
- [environments/instruction_following_algorithm_environment.py](environments/instruction_following_algorithm_environment.py)
- [environments/math_server.py](environments/math_server.py)
- [environments/mcqa_thinking_env.py](environments/mcqa_thinking_env.py)
- [environments/rlaif_server.py](environments/rlaif_server.py)
- [environments/swe_rl_env.py](environments/swe_rl_env.py)
- [environments/tool_calling_server.py](environments/tool_calling_server.py)
- [example_trainer/grpo.py](example_trainer/grpo.py)
- [llms.txt](llms.txt)

</details>



This page provides a comprehensive overview of the different categories of environments available in the Atropos framework. Environments are the core training and evaluation modules that define specific tasks, reward functions, and data handling logic for reinforcement learning with large language models.

For detailed implementation patterns and base classes, see [Environment System](#2.1). For practical usage instructions, see [Running Environments](#4.2).

## Environment Classification System

Atropos environments are organized into several distinct categories based on their purpose, complexity, and intended use:

```mermaid
graph TD
    Envs["Atropos Environments"]
    
    Main["Main Environments<br/>environments/"]
    Eval["Evaluation Environments<br/>environments/eval_environments/"]
    Community["Community Environments<br/>environments/community/"]
    
    Envs --> Main
    Envs --> Eval
    Envs --> Community
    
    Main --> Math["Mathematical & Reasoning"]
    Main --> Code["Code & Tools"]
    Main --> Game["Games"]
    Main --> RLAIF["RLAIF/RLHF"]
    
    Eval --> Benchmarks["Benchmark Environments"]
    Eval --> Assessment["Assessment Tools"]
    
    Community --> Contrib50["50+ Community Contributions"]
    Community --> Specialized["Specialized Domains"]
    
    Math --> GSM8K["GSM8K Environment<br/>gsm8k_server.py"]
    Math --> InfiniMath["InfiniMath Environment<br/>math_server.py"]
    Math --> LetterCount["Letter Counting<br/>letter_counting_environment.py"]
    
    Code --> ToolCall["Tool Calling<br/>tool_calling_server.py"]
    Code --> SWE["SWE-RL Environment<br/>swe_rl_env.py"]
    Code --> CodeExec["Code Execution<br/>coding_server.py"]
    
    Game --> Blackjack["Blackjack<br/>blackjack_env_*.py"]
    Game --> Diplomacy["Diplomacy Environment"]
    Game --> Taxi["Taxi Environment<br/>gym_taxi.py"]
    
    RLAIF --> PhilRLAIF["Philosophical RLAIF<br/>rlaif_server.py"]
    RLAIF --> InstFollow["Instruction Following<br/>instruction_following_algorithm_environment.py"]
    
    Benchmarks --> ArenaHard["Arena-Hard<br/>arena_hard_environment.py"]
    Benchmarks --> PairwiseJudge["Pairwise Judgment<br/>pairwise_judgement_environment.py"]
```

**Sources**: [environments/README.md:1-577](), [environments/eval_environments/README.md:1-285](), [environments/community/README.md:1-751]()

## Core Environment Architecture

All environments inherit from `BaseEnv` and implement a standardized interface for data handling, scoring, and integration with the training pipeline:

```mermaid
graph TD
    BaseEnv["BaseEnv<br/>atroposlib.envs.base"]
    BaseEnvConfig["BaseEnvConfig<br/>Configuration Schema"]
    
    BaseEnv --> |"uses"| BaseEnvConfig
    
    MathEnv["Mathematical Environments"]
    CodeEnv["Code Environments"] 
    GameEnv["Game Environments"]
    EvalEnv["Evaluation Environments"]
    CommunityEnv["Community Environments"]
    
    BaseEnv --> MathEnv
    BaseEnv --> CodeEnv
    BaseEnv --> GameEnv
    BaseEnv --> EvalEnv
    BaseEnv --> CommunityEnv
    
    MathEnv --> setup["async setup()"]
    MathEnv --> get_next_item["async get_next_item()"]
    MathEnv --> collect_trajectories["async collect_trajectories()"]
    MathEnv --> score["async score()"]
    MathEnv --> evaluate["async evaluate()"]
    
    setup --> |"returns"| Dataset["Dataset Splits<br/>train/test"]
    collect_trajectories --> |"returns"| ScoredDataGroup["ScoredDataGroup<br/>tokens, masks, scores"]
    score --> |"processes"| Rewards["Reward Calculation<br/>task-specific logic"]
```

**Sources**: [atroposlib/envs/base.py](), [environments/README.md:1-50]()

## Mathematical and Reasoning Environments

These environments focus on mathematical problem-solving, logical reasoning, and structured thinking tasks. They typically use datasets like GSM8K, MATH, and custom mathematical problems.

### Core Mathematical Environments

| Environment | Dataset | Key Features |
|-------------|---------|-------------|
| **GSM8K Environment** | GSM8K dataset | Grade-school math word problems with thinking tags |
| **Math Server** | Multiple (GSM8K, MATH, MetaMathQA) | Multi-dataset math with RLAIF support |
| **InfiniMath Environment** | Curriculum-based | Adaptive difficulty mathematical reasoning |
| **Letter Counting** | NLTK words + OpenWebText | Systematic letter counting with configurable complexity |

```mermaid
graph LR
    Input["Mathematical Problem<br/>question: string<br/>answer: number/expression"]
    
    Processing["Environment Processing"]
    ThinkTags["<br/>Reasoning Chain"]
    Answer["\\boxed{answer}<br/>LaTeX Format"]
    
    Scoring["Scoring System"]
    LaTeXParsing["LaTeX Expression<br/>Parsing & Verification"]
    LengthPenalty["Length Penalty<br/>for verbose responses"]
    
    Input --> Processing
    Processing --> ThinkTags
    Processing --> Answer
    ThinkTags --> Scoring
    Answer --> Scoring
    Scoring --> LaTeXParsing
    Scoring --> LengthPenalty
    
    LaTeXParsing --> |"1.0 if correct<br/>0.0 if incorrect"| FinalScore["Final Score"]
    LengthPenalty --> |"applied if all correct"| FinalScore
```

**Sources**: [environments/README.md:134-256](), [environments/gsm8k_server.py](), [environments/math_server.py](), [environments/letter_counting_environment.py]()

### Advanced Reasoning Features

The mathematical environments implement sophisticated features for training robust reasoning:

- **Adaptive Curriculum Learning**: Environments like Instruction Following adjust difficulty based on model performance [environments/instruction_following_algorithm_environment.py:374-422]()
- **Length Penalties**: Applied when all responses are correct to encourage conciseness [environments/README.md:127-162]()
- **Multi-format Support**: Support for various mathematical notation and verification systems [environments/README.md:218-255]()

## Code and Tool Environments

These environments train models to generate code, use tools, and interact with external systems through structured function calls and API interactions.

### Primary Code Environments

```mermaid
graph TD
    ToolCalling["Tool Calling Environment<br/>tool_calling_server.py"]
    SWE_RL["SWE-RL Environment<br/>swe_rl_env.py"]
    CodeExecution["Code Execution<br/>code_execution_server/"]
    
    ToolCalling --> ShareGPT["ShareGPT-Hermes<br/>Function Call Dataset"]
    ToolCalling --> JSONValidation["JSON Tool Call<br/>Validation & Scoring"]
    
    SWE_RL --> SWEBench["SWE-bench_Lite_oracle<br/>Bug Fix Dataset"]
    SWE_RL --> PatchFormat["SEARCH/REPLACE<br/>Patch Format"]
    SWE_RL --> SimilarityScoring["SequenceMatcher<br/>Patch Similarity"]
    
    CodeExecution --> MBPP["MBPP/HumanEval<br/>Code Problems"]
    CodeExecution --> UnitTests["Unit Test<br/>Execution & Validation"]
    CodeExecution --> Docker["Containerized<br/>Code Execution"]
```

**Sources**: [environments/README.md:166-188](), [environments/README.md:477-556](), [environments/README.md:259-272]()

### Tool Calling Implementation

The Tool Calling environment demonstrates sophisticated structured output validation:

- **Exact Match Scoring**: All expected tool calls must be present and match exactly [environments/README.md:181-187]()
- **Nested JSON Support**: Handles complex nested tool call structures [environments/tool_calling_server.py]()
- **Conversation Format**: Uses multi-turn conversation data from ShareGPT-Hermes [environments/README.md:170-175]()

## Game Environments

Game-based environments provide interactive, multi-step decision-making scenarios that test strategic thinking, planning, and adaptation under uncertainty.

### Implemented Game Types

| Game | Complexity | Key Learning Objectives |
|------|------------|------------------------|
| **Blackjack** (2 variants) | Medium | Risk assessment, probability reasoning |
| **Taxi (Gymnasium)** | Low | Navigation, goal-oriented planning |
| **Diplomacy** | High | Multi-agent negotiation, long-term strategy |
| **Pokemon Showdown** | High | Strategic decision-making, type effectiveness |

```mermaid
graph TD
    GameEnv["Game Environment Base"]
    
    Simple["Simple Games"]
    Complex["Complex Games"]
    
    GameEnv --> Simple
    GameEnv --> Complex
    
    Simple --> Blackjack["Blackjack Environment<br/>blackjack_env_no_thinking.py"]
    Simple --> Taxi["Taxi Environment<br/>gym_taxi.py"]
    
    Complex --> BlackjackThinking["Blackjack with Thinking<br/>blackjack_env_thinking.py"]
    Complex --> Pokemon["Pokemon Showdown<br/>pokemon-showdown/"]
    Complex --> Diplomacy["Diplomacy Environment"]
    
    Blackjack --> |"Standard gameplay"| QuickDecisions["Quick Decision Making<br/>Hit/Stand/Double"]
    BlackjackThinking --> |"Windowed decisions"| ThinkingProcess["<br/>Counterfactual Analysis"]
    
    Pokemon --> |"Battle simulator"| PokeEnv["poke-env Integration<br/>Strategic Battle Management"]
    Taxi --> |"Gymnasium integration"| Navigation["Grid Navigation<br/>Passenger Pickup/Dropoff"]
```

**Sources**: [environments/README.md:319-342](), [environments/community/README.md:389-441](), [environments/community/README.md:323-327]()

## RLAIF and Preference Learning Environments

These environments use AI feedback and human preference data to align model behavior with desired characteristics, personalities, or response styles.

### RLAIF Implementation Patterns

```mermaid
graph TD
    RLAIFBase["RLAIF Environment Base"]
    
    PhilosophicalRLAIF["Philosophical RLAIF<br/>philosophical_rlaif_env.py"]
    ConversationalDPO["Conversational Style DPO<br/>conversational_style_dpo/"]
    CatBehavior["Cat Behavior Communication<br/>cat_behavior_env/"]
    
    RLAIFBase --> PhilosophicalRLAIF
    RLAIFBase --> ConversationalDPO
    RLAIFBase --> CatBehavior
    
    PhilosophicalRLAIF --> |"generates"| ResponsePairs["Response Pairs<br/>chosen/rejected"]
    PhilosophicalRLAIF --> |"uses"| JudgeModel["AI Judge<br/>Preference Evaluation"]
    
    ConversationalDPO --> |"creates"| ChosenRejected["Chosen: Empathetic<br/>Rejected: Blunt"]
    ConversationalDPO --> |"tokenizes for"| DPOTraining["Direct Preference<br/>Optimization"]
    
    CatBehavior --> |"enforces"| NaturalCommunication["No English/Emojis<br/>Only Cat Behaviors"]
    CatBehavior --> |"evaluates"| PurrfectJudging["'Purr' vs 'Meow'<br/>Perfect Care Assessment"]
```

**Sources**: [environments/community/README.md:77-91](), [environments/community/README.md:443-509](), [environments/community/README.md:248-290]()

### Specialized RLAIF Features

- **Philosophical Reasoning**: Deep thinking prompts with systematic reasoning for philosophical inquiry [environments/community/README.md:81-85]()
- **Conversation Style Training**: Empathy vs bluntness through chosen/rejected response pairs [environments/community/README.md:475-483]()
- **Non-verbal Communication**: Cat behavior training without human language [environments/community/README.md:273-276]()

## Evaluation and Benchmarking Environments

These environments are specifically designed for assessment and comparison rather than training, implementing established benchmark protocols.

### Primary Evaluation Environments

```mermaid
graph TD
    EvalEnvs["Evaluation Environments<br/>eval_environments/"]
    
    ArenaHard["Arena-Hard Environment<br/>arena_hard_environment.py"]
    PairwiseJudgment["Pairwise Judgment<br/>pairwise_judgement_environment.py"]
    
    EvalEnvs --> ArenaHard
    EvalEnvs --> PairwiseJudgment
    
    ArenaHard --> |"uses"| ClaudeSonnet["Claude Sonnet 4<br/>Judge Model"]
    ArenaHard --> |"implements"| DualRound["Dual-Round Judging<br/>Position Bias Reduction"]
    ArenaHard --> |"evaluates against"| GPT4Baseline["GPT-4-0314<br/>Baseline Responses"]
    
    PairwiseJudgment --> |"loads"| RewardBench["RewardBench-2<br/>Dataset"]
    PairwiseJudgment --> |"supports"| TwoModes["Choice Mode: A/B/C/D<br/>Ties Mode: 1-10 Rating"]
    PairwiseJudgment --> |"tracks"| Categories["Factuality, Focus, Math<br/>Precise IF, Safety, Ties"]
```

**Sources**: [environments/eval_environments/README.md:132-285](), [environments/eval_environments/README.md:16-129]()

### Benchmark Compliance Features

Both evaluation environments implement strict benchmark compliance:

- **Arena-Hard Methodology**: Exact replication of LMSYS Arena-Hard evaluation pipeline [environments/eval_environments/arena_hard_environment.py]()
- **RewardBench-2 Protocol**: Official implementation matching published evaluation standards [environments/eval_environments/pairwise_judgement_environment.py]()
- **Position Bias Mitigation**: Systematic swapping of response positions during judgment [environments/eval_environments/README.md:175-180]()

## Community Environment Ecosystem

The community environments represent the most diverse collection, with 50+ contributed environments covering specialized domains, creative applications, and novel training approaches.

### Notable Community Contributions

```mermaid
graph TD
    CommunityEnvs["Community Environments<br/>50+ Contributions"]
    
    Technical["Technical Domains"]
    Creative["Creative Applications"] 
    Games["Game Environments"]
    Specialized["Specialized Training"]
    
    CommunityEnvs --> Technical
    CommunityEnvs --> Creative
    CommunityEnvs --> Games
    CommunityEnvs --> Specialized
    
    Technical --> LeanProof["Lean Theorem Proving<br/>lean_proof_env/"]
    Technical --> AccessibilityFixer["Web Accessibility<br/>accessibility_env/"]
    Technical --> PlaywrightAgent["Browser Automation<br/>playwright_agent_env.py"]
    
    Creative --> PunchlineVRCLI["Humor Generation<br/>punchline_vrcli/"]
    Creative --> UFCPrediction["UFC Commentary<br/>ufc_prediction_env/"]
    Creative --> GoofyMath["Entertaining Math<br/>goofy_math/"]
    
    Games --> RubiksCube["Rubik's Cube Solving<br/>selcube/"]
    Games --> PokemonShowdown["Pokemon Battles<br/>pokemon-showdown/"]
    Games --> SolitaireProbability["Card Game Analysis<br/>solitaire_winning_probability/"]
    
    Specialized --> ExamCraft["Adaptive Teaching<br/>examcraft/"]
    Specialized --> MetricCardGen["JSON Generation<br/>metric_card_generator/"]
    Specialized --> RouterEnv["Multi-Agent Routing<br/>router_env/"]
```

**Sources**: [environments/community/README.md:49-751]()

### Innovative Training Approaches

Several community environments demonstrate novel training methodologies:

- **VR-CLI (Verifiable Rewards)**: Punchline generation using completion likelihood improvement [environments/community/punchline_vrcli/punchline_env.py:222-243]()
- **Token-level Rewards**: Rubik's cube solving with granular feedback [environments/community/README.md:351-369]()
- **Curriculum Learning**: Adaptive difficulty progression in multiple environments [environments/community/README.md:350-351]()

## Environment Selection Guidelines

When choosing environments for training or evaluation, consider these factors:

| Use Case | Recommended Environment Type | Key Considerations |
|----------|----------------------------|-------------------|
| **Mathematical Reasoning** | GSM8K, Math Server | LaTeX parsing, thinking chain validation |
| **Code Generation** | SWE-RL, Tool Calling | Execution validation, structured output |
| **Strategic Planning** | Game environments | Multi-step decision making, uncertainty |
| **Benchmark Evaluation** | Arena-Hard, Pairwise Judgment | Standard protocols, reproducibility |
| **Creative Applications** | Community environments | Novel reward functions, specialized domains |

**Sources**: [environments/README.md:1-577](), [environments/eval_environments/README.md:1-12](), [environments/community/README.md:18-43]()

---

