<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 6 Chatbot Arena & Evaluation · fetched 2026-11-22 -->

# Chatbot Arena & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/arena.md](FastChat/docs/arena.md)
- [FastChat/docs/commands/leaderboard.md](FastChat/docs/commands/leaderboard.md)

</details>



This document provides comprehensive technical documentation of FastChat's evaluation systems, including the Chatbot Arena crowdsourced evaluation platform and the MT-bench automated evaluation framework. These systems enable comparative assessment of large language models through both human preference collection and automated multi-turn benchmarking.

**Scope:** This page covers the evaluation infrastructure, data collection pipeline, statistical analysis methods, and leaderboard generation. For information about serving models to the Arena, see [Core Architecture](#3). For MT-bench evaluation procedures, see [MT-bench Evaluation](#6.2). For training models based on evaluation feedback, see [Training & Fine-tuning](#5).

---

## Overview

FastChat provides two complementary evaluation systems:

1. **Chatbot Arena**: A crowdsourced platform at https://arena.lmsys.org where users engage in anonymous "battles" between two models, voting for the better response. This captures human preferences at scale.

2. **MT-bench**: An automated evaluation framework using GPT-4 as a judge to assess model responses on a curated set of multi-turn questions.

Both systems generate ELO ratings that feed into a public leaderboard, providing standardized model comparison metrics.

```mermaid
graph TB
    subgraph "Evaluation Systems"
        Arena["Chatbot Arena<br/>arena.lmsys.org<br/>Anonymous Human Battles"]
        MTBench["MT-bench<br/>fastchat/llm_judge/<br/>Automated GPT-4 Judging"]
    end
    
    subgraph "Data Collection"
        BattleLogs["Battle Logs<br/>gs://fastchat_logs/<br/>User votes + conversations"]
        MTResults["MT-bench Results<br/>Model scores + judgments"]
    end
    
    subgraph "Processing Pipeline"
        CleanScript["clean_battle_data.py<br/>fastchat/serve/monitor/<br/>Data filtering + validation"]
        EloScript["elo_analysis.py<br/>fastchat/serve/monitor/<br/>Bradley-Terry ELO computation"]
    end
    
    subgraph "Outputs"
        Leaderboard["Public Leaderboard<br/>leaderboard_table.csv<br/>Model rankings"]
        Dataset["Chatbot Arena Conversations<br/>33K+ conversations<br/>HuggingFace dataset"]
    end
    
    Arena -->|logs battles| BattleLogs
    MTBench -->|outputs scores| MTResults
    
    BattleLogs --> CleanScript
    CleanScript --> EloScript
    MTResults --> EloScript
    
    EloScript --> Leaderboard
    BattleLogs --> Dataset
    
    style Arena fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MTBench fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EloScript fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Diagram: Evaluation Systems Overview**

This diagram shows the two primary evaluation methods and how they feed into the leaderboard generation pipeline. Arena battles produce raw logs that require cleaning, while MT-bench generates structured evaluation data directly.

Sources: [FastChat/README.md:237-241](), [FastChat/docs/arena.md:1-10](), [FastChat/docs/commands/leaderboard.md:1-16]()

---

## Chatbot Arena Platform

### Architecture

Chatbot Arena operates as a web application that randomly pairs two models for anonymous comparison. Users submit prompts and receive responses from both models without knowing their identities, then vote for the preferred response.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Browser["Web Browser<br/>User interaction"]
        GradioMulti["gradio_web_server_multi<br/>fastchat/serve/gradio_web_server_multi.py<br/>Multi-tab interface"]
    end
    
    subgraph "Request Handling"
        Controller["Controller<br/>fastchat/serve/controller.py<br/>:21001<br/>Model selection + routing"]
    end
    
    subgraph "Model Workers"
        WorkerA["Model Worker A<br/>Random model<br/>Anonymous to user"]
        WorkerB["Model Worker B<br/>Random model<br/>Anonymous to user"]
        WorkerN["Additional Workers<br/>50+ models available"]
    end
    
    subgraph "Logging Infrastructure"
        LogCollector["Battle Logger<br/>Captures vote + context"]
        GCS["Google Cloud Storage<br/>gs://fastchat_logs/<br/>Persistent storage"]
    end
    
    Browser -->|user prompt| GradioMulti
    GradioMulti -->|request 2 models| Controller
    
    Controller -->|route prompt| WorkerA
    Controller -->|route prompt| WorkerB
    Controller -.->|may select| WorkerN
    
    WorkerA -->|response A| GradioMulti
    WorkerB -->|response B| GradioMulti
    
    GradioMulti -->|display responses| Browser
    Browser -->|vote decision| GradioMulti
    
    GradioMulti -->|log battle| LogCollector
    LogCollector -->|upload| GCS
    
    style GradioMulti fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Controller fill:#f0f0f0,stroke:#333,stroke-width:2px
    style GCS fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Diagram: Arena Request Flow**

This diagram illustrates how a single battle proceeds from user prompt to logged vote. The controller randomly selects two workers, responses are presented anonymously, and the complete interaction is logged for later analysis.

Sources: [FastChat/README.md:220-223](), [FastChat/docs/arena.md:1-3]()

### Battle Log Structure

Each battle generates a log entry containing:

- **Metadata**: Timestamp, session ID, user language preference
- **Models**: Identities of model A and model B (hidden from user during battle)
- **Conversation**: Full multi-turn dialogue with both models
- **Vote**: User preference (A, B, or tie)
- **Context**: User agent, geographic region (if available)

These logs accumulate in `gs://fastchat_logs/` and serve as the raw data for ELO calculation.

Sources: [FastChat/docs/commands/leaderboard.md:1-4](), [FastChat/README.md:11]()

### Adding Models to Arena

To include a new model in the Arena:

1. **Add model support**: Implement conversation template and model adapter in FastChat following the instructions in [Adding New Model Support](#4.3).

2. **Submit pull request**: The model support code must be merged into FastChat.

3. **Resource allocation**: The LMSYS team evaluates models for Arena inclusion based on:
   - Popularity and community interest
   - Model quality and novelty
   - Resource availability (GPU compute, memory)
   - Diversity of model architectures

The selection process balances providing comprehensive model coverage with finite serving resources.

Sources: [FastChat/docs/arena.md:5-10]()

---

## Battle Data Processing Pipeline

### Data Collection

Battle logs are stored in Google Cloud Storage and retrieved using:

```bash
gsutil -m rsync -r gs://fastchat_logs ~/fastchat_logs/
```

This command syncs all battle data to a local directory for processing.

Sources: [FastChat/docs/commands/leaderboard.md:1-4]()

### Data Cleaning

The script `clean_battle_data.py` performs multi-stage data validation and filtering:

**Location**: [fastchat/serve/monitor/clean_battle_data.py]()

**Cleaning operations** include:
- Removing incomplete battles (missing votes or responses)
- Filtering out spam or abusive content
- Validating conversation structure
- Deduplicating entries
- Language detection and filtering (optional)
- Removing battles with identical model pairs

The script outputs a cleaned JSON file with validated battle records:

```bash
cd ~/FastChat/fastchat/serve/monitor
python3 clean_battle_data.py
```

Output format: `clean_battle_YYYYMMDD.json`

```mermaid
graph LR
    RawLogs["Raw Battle Logs<br/>gs://fastchat_logs/<br/>All user battles"]
    
    Sync["gsutil rsync<br/>Local sync"]
    
    CleanScript["clean_battle_data.py<br/>Validation + filtering"]
    
    subgraph "Cleaning Steps"
        ValidateStructure["Validate<br/>conversation structure"]
        FilterSpam["Filter spam<br/>+ abuse"]
        RemoveDupes["Remove<br/>duplicates"]
        ValidateVotes["Validate<br/>vote data"]
    end
    
    CleanOutput["clean_battle_YYYYMMDD.json<br/>Validated battles"]
    
    RawLogs --> Sync
    Sync --> CleanScript
    
    CleanScript --> ValidateStructure
    ValidateStructure --> FilterSpam
    FilterSpam --> RemoveDupes
    RemoveDupes --> ValidateVotes
    
    ValidateVotes --> CleanOutput
    
    style CleanScript fill:#f0f0f0,stroke:#333,stroke-width:2px
    style CleanOutput fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Diagram: Battle Data Cleaning Pipeline**

Sources: [FastChat/docs/commands/leaderboard.md:6-10]()

### ELO Rating Computation

The `elo_analysis.py` script implements the Bradley-Terry model to compute ELO ratings from battle outcomes.

**Location**: [fastchat/serve/monitor/elo_analysis.py]()

**Execution**:
```bash
python3 elo_analysis.py --clean-battle-file clean_battle_20230523.json
```

**Algorithm**: The Bradley-Terry model treats each battle as a pairwise comparison and estimates the relative skill of each model. The ELO rating system provides:

- **Single scalar metric**: Each model receives a numerical rating
- **Confidence intervals**: Statistical uncertainty in rankings
- **Temporal tracking**: Rating evolution over time as more battles occur

**Output**: The script generates:
- `elo_results_YYYYMMDD.pkl`: Pickled Python object with full analysis
- Statistical reports with confidence intervals
- Win-rate matrices between model pairs

Sources: [FastChat/docs/commands/leaderboard.md:12-15]()

---

## Leaderboard Generation

The leaderboard aggregates ELO ratings and presents them in a standardized format:

**Output file**: `leaderboard_table.csv`

**Contents**:
- Model names and versions
- ELO ratings (with confidence intervals)
- Number of battles participated
- Win rates against baseline models
- Rank ordering by ELO

The leaderboard is updated periodically as new battle data is collected and processed.

```mermaid
graph TB
    subgraph "Input Data"
        CleanBattles["clean_battle_YYYYMMDD.json<br/>Validated battles"]
        MTScores["MT-bench scores<br/>Automated evaluation"]
    end
    
    subgraph "Analysis"
        EloScript["elo_analysis.py<br/>Bradley-Terry model<br/>ELO computation"]
    end
    
    subgraph "Outputs"
        EloResults["elo_results_YYYYMMDD.pkl<br/>Full statistical analysis"]
        LeaderboardCSV["leaderboard_table.csv<br/>Public rankings"]
        Visualizations["Plots + Charts<br/>Rating trends"]
    end
    
    subgraph "Distribution"
        Website["arena.lmsys.org<br/>Public leaderboard"]
        Research["Research Papers<br/>Citeable rankings"]
        Dataset["HuggingFace Dataset<br/>lmsys/chatbot_arena_conversations"]
    end
    
    CleanBattles --> EloScript
    MTScores -.->|optional| EloScript
    
    EloScript --> EloResults
    EloScript --> LeaderboardCSV
    EloScript --> Visualizations
    
    LeaderboardCSV --> Website
    EloResults --> Research
    CleanBattles --> Dataset
    
    style EloScript fill:#f0f0f0,stroke:#333,stroke-width:2px
    style LeaderboardCSV fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Diagram: Leaderboard Generation and Distribution**

This diagram shows how cleaned battle data flows through ELO analysis to produce multiple output artifacts, including the public leaderboard, research datasets, and statistical reports.

Sources: [FastChat/README.md:11](), [FastChat/docs/commands/leaderboard.md:1-16]()

---

## MT-bench Automated Evaluation

MT-bench provides automated evaluation using GPT-4 as a judge to assess model quality on multi-turn conversations.

**Location**: [fastchat/llm_judge/]()

**Methodology**:
1. **Question Set**: Curated multi-turn questions covering diverse capabilities
2. **Model Responses**: Each model generates responses to the question set
3. **GPT-4 Judging**: GPT-4 evaluates response quality using detailed rubrics
4. **Scoring**: Numerical scores (1-10) assigned to each response
5. **Aggregation**: Overall model score computed from individual question scores

**Key Features**:
- **Multi-turn evaluation**: Tests conversation coherence and context tracking
- **Diverse domains**: Questions span reasoning, writing, coding, math, and more
- **Automated pipeline**: Reproducible evaluation without human annotation
- **Correlation with human judgments**: MT-bench scores correlate with Arena ELO ratings

**Usage**: See [MT-bench Evaluation](#6.2) for detailed instructions on running evaluations.

Sources: [FastChat/README.md:237-241](), [FastChat/README.md:15]()

---

## Arena Dataset Release

The Chatbot Arena Conversations dataset contains 33,000+ real user interactions with anonymized votes:

**Dataset location**: `lmsys/chatbot_arena_conversations` on HuggingFace

**Contents**:
- Multi-turn conversations between users and models
- User preference votes (A, B, or tie)
- Model identities
- Conversation metadata

**Use cases**:
- Training preference models (RLHF)
- Studying user interaction patterns
- Developing better evaluation metrics
- Analyzing model failure modes

This dataset enables researchers to study real-world user preferences beyond controlled benchmarks.

Sources: [FastChat/README.md:11]()

---

## Integration with Serving Infrastructure

The evaluation systems integrate tightly with FastChat's serving infrastructure:

**Arena ↔ Controller**: The `gradio_web_server_multi` interface queries the controller for available models and routes battle requests to appropriate workers.

**Model Registration**: Workers register with the controller, making them available for both production serving and Arena battles.

**Resource Sharing**: Models served in Arena can simultaneously handle API requests through the OpenAI-compatible server.

This unified architecture ensures that evaluation results reflect actual production model performance.

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        Controller["Controller<br/>fastchat/serve/controller.py<br/>Unified model registry"]
    end
    
    subgraph "Production Serving"
        APIServer["OpenAI API Server<br/>fastchat/serve/openai_api_server.py<br/>/v1/chat/completions"]
        CLIInterface["CLI Interface<br/>fastchat/serve/cli.py"]
    end
    
    subgraph "Evaluation"
        ArenaWeb["Arena Web UI<br/>gradio_web_server_multi.py<br/>Battle interface"]
        MTBench["MT-bench Judge<br/>fastchat/llm_judge/<br/>Automated evaluation"]
    end
    
    subgraph "Model Workers"
        Worker1["Worker 1<br/>Model A"]
        Worker2["Worker 2<br/>Model B"]
        WorkerN["Worker N<br/>Model N"]
    end
    
    APIServer --> Controller
    CLIInterface --> Controller
    ArenaWeb --> Controller
    MTBench --> Controller
    
    Controller --> Worker1
    Controller --> Worker2
    Controller --> WorkerN
    
    Worker1 -.->|registers| Controller
    Worker2 -.->|registers| Controller
    WorkerN -.->|registers| Controller
    
    style Controller fill:#f0f0f0,stroke:#333,stroke-width:2px
    style ArenaWeb fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Evaluation Integration with Serving**

This diagram illustrates how evaluation systems (Arena and MT-bench) share the same controller and worker infrastructure as production serving, ensuring consistency between evaluated and deployed models.

Sources: [FastChat/README.md:179](), [FastChat/README.md:220-223]()

---

## Summary

FastChat's evaluation infrastructure provides:

| Component | Purpose | Output | Location |
|-----------|---------|--------|----------|
| **Chatbot Arena** | Crowdsourced human evaluation | Battle logs, user votes | arena.lmsys.org |
| **clean_battle_data.py** | Data validation and filtering | Cleaned JSON | fastchat/serve/monitor/ |
| **elo_analysis.py** | Statistical rating computation | ELO ratings, PKL files | fastchat/serve/monitor/ |
| **Leaderboard** | Public model rankings | CSV table | leaderboard_table.csv |
| **MT-bench** | Automated GPT-4 judging | Numerical scores | fastchat/llm_judge/ |
| **Arena Dataset** | Research dataset release | 33K+ conversations | HuggingFace |

This dual evaluation approach—combining human preferences (Arena) with automated metrics (MT-bench)—provides comprehensive model assessment that captures both quantitative performance and qualitative user satisfaction.

Sources: [FastChat/README.md:1-319](), [FastChat/docs/arena.md:1-10](), [FastChat/docs/commands/leaderboard.md:1-16]()

---

