<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 3 Data Collection and Preparation · fetched 2026-11-13 -->

# Data Collection and Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [preprocess/preprocess_retriever_data.py](preprocess/preprocess_retriever_data.py)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



The ToolBench framework relies on high-quality data to train large language models with general tool-use capabilities. This page details the comprehensive process of collecting, annotating, and preparing the data that powers the ToolLLaMA models. The data collection pipeline captures real-world APIs, generates diverse instructions, and annotates them with solution paths using a novel depth-first search method.

For training infrastructure information, see [Training Infrastructure](#4).

## Overview of Data Collection Process

ToolBench's data collection process consists of three main stages:

1. **API Collection**: Gathering representational state transfer (REST) APIs from RapidAPI
2. **Instruction Generation**: Creating realistic instructions for both single-tool and multi-tool scenarios
3. **Answer Annotation**: Using a depth-first search based decision tree (DFSDT) approach to generate high-quality solution paths

This process has produced a dataset with impressive scale:
- 16,464 APIs from 3,451 tools
- 126,486 instruction-solution pairs
- 469,585 real API calls
- 4.0 average reasoning traces per solution

```mermaid
flowchart TD
    Start["Start"] --> APICollection["API Collection from RapidAPI"]
    APICollection --> InstructionGen["Instruction Generation"]
    InstructionGen --> SingleTool["Single-Tool Instructions (G1)"]
    InstructionGen --> IntraCatMulti["Intra-Category Multi-Tool (G2)"]
    InstructionGen --> IntraCollMulti["Intra-Collection Multi-Tool (G3)"]
    SingleTool --> AnswerAnnotation["Answer Annotation (DFSDT)"]
    IntraCatMulti --> AnswerAnnotation
    IntraCollMulti --> AnswerAnnotation
    AnswerAnnotation --> DataOrganization["Data Organization"]
    DataOrganization --> Preprocessing["Data Preprocessing"]
    Preprocessing --> FinalDataset["Final Training Dataset"]
```

Sources: [README.md:64-69](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## API Collection

The foundation of the ToolBench dataset is a comprehensive collection of REST APIs from RapidAPI, a platform hosting real-world APIs provided by developers. These APIs span across 49 different categories covering a wide range of functionalities.

### API Structure and Organization

APIs in ToolBench are organized hierarchically:

```mermaid
graph TD
    Collection["API Collection"] --> Categories["49 Categories"]
    Categories --> Tools["3,451 Tools"]
    Tools --> APIs["16,464 APIs"]
    
    subgraph "Example API Structure"
        ToolDoc["Tool JSON Documentation"] --> |contains| APIList["API List"]
        APIList --> |contains| API1["API 1: Endpoint + Parameters"]
        APIList --> |contains| API2["API 2: Endpoint + Parameters"]
        API1 --> |has| RequiredParams["Required Parameters"]
        API1 --> |has| OptionalParams["Optional Parameters"]
        API1 --> |has| ResponseExample["Response Example"]
    end
```

Each API is documented with:
- Name and description
- HTTP method (GET, POST, etc.)
- Required and optional parameters
- Example responses

Sources: [README.md:100-107](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Instruction Generation

To create a diverse set of instructions, ToolBench uses a structured approach for generating three types of scenarios:

1. **Single-tool (G1)**: Instructions that require using a single API
2. **Intra-category multi-tool (G2)**: Instructions requiring multiple APIs from the same category
3. **Intra-collection multi-tool (G3)**: Instructions requiring multiple APIs from different categories

The instruction generation process leverages ChatGPT (GPT-3.5-turbo-16k) to create realistic queries based on API documentation.

```mermaid
flowchart TD
    APIDocumentation["API Documentation"] --> PromptGeneration["Prompt Generation"]
    PromptGeneration --> ChatGPT["ChatGPT (GPT-3.5-turbo-16k)"]
    ChatGPT --> RawInstructions["Raw Instructions"]
    RawInstructions --> Filtering["Quality Filtering"]
    Filtering --> FinalInstructions["Final Instructions"]
    
    subgraph "Instruction Types"
        G1["G1: Single-tool
        (e.g., 'Get weather in New York')"]
        G2["G2: Intra-category multi-tool
        (e.g., 'Compare weather in NY and LA')"]
        G3["G3: Intra-collection multi-tool
        (e.g., 'Plan a trip with weather and hotels')"]
    end
    
    FinalInstructions --> G1
    FinalInstructions --> G2
    FinalInstructions --> G3
```

Sources: [README.md:108-116](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Answer Annotation with DFSDT

A key innovation in ToolBench is the Depth-First Search based Decision Tree (DFSDT) method for annotating instructions with high-quality solution paths. This approach significantly improves annotation efficiency compared to traditional Chain-of-Thought (CoT) or ReACT methods.

### DFSDT Process

The DFSDT approach explores multiple solution paths in a depth-first manner, building a decision tree where each node represents a state in the solution process:

```mermaid
flowchart TD
    Instruction["User Instruction"] --> RootNode["Root Node (Initial State)"]
    
    RootNode --> |"Think"| ThoughtNode1["Thought 1"]
    RootNode --> |"Think"| ThoughtNode2["Thought 2"]
    
    ThoughtNode1 --> |"Plan"| PlanNode1["Plan 1: Use API X"]
    ThoughtNode2 --> |"Plan"| PlanNode2["Plan 2: Use API Y"]
    
    PlanNode1 --> |"Execute"| APICall1["API Call X"]
    PlanNode2 --> |"Execute"| APICall2["API Call Y"]
    
    APICall1 --> |"Result"| Observation1["Observation 1"]
    APICall2 --> |"Result"| Observation2["Observation 2"]
    
    Observation1 --> |"Think"| NextThought1["Next Thought"]
    Observation2 --> |"Dead End"| Backtrack["Backtrack to Root"]
    
    NextThought1 --> |"Plan"| NextPlan["Plan: Use API Z"]
    NextPlan --> |"Execute"| FinalAPICall["API Call Z"]
    FinalAPICall --> |"Result"| FinalObservation["Final Observation"]
    FinalObservation --> |"Answer"| Solution["Solution Path"]
```

The annotated data includes:
- The complete solution path
- The model's reasoning process (thoughts)
- All API calls made
- The results of each API call
- The final answer derived from the solution

Sources: [README.md:109-116](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Data Structure and Organization

The ToolBench dataset is organized into a structured directory hierarchy:

```mermaid
graph TD
    DataRoot["data/"] --> Instructions["instruction/"]
    DataRoot --> Answers["answer/"]
    DataRoot --> ToolEnv["toolenv/"]
    DataRoot --> Retrieval["retrieval/"]
    DataRoot --> TestInstructions["test_instruction/"]
    DataRoot --> TestQueryIDs["test_query_ids/"]
    DataRoot --> RetrievalTestIDs["retrieval_test_query_ids/"]
    DataRoot --> TrainingData["toolllama_G123_dfs_train.json"]
    DataRoot --> EvalData["toolllama_G123_dfs_eval.json"]
    
    Instructions --> G1Query["G1_query.json"]
    Instructions --> G2Query["G2_query.json"]
    Instructions --> G3Query["G3_query.json"]
    
    Answers --> G1Answer["G1_answer/"]
    Answers --> G2Answer["G2_answer/"]
    Answers --> G3Answer["G3_answer/"]
    
    ToolEnv --> Tools["tools/"]
    ToolEnv --> ResponseExamples["response_examples/"]
    
    Tools --> Categories["49 API Categories"]
```

Key components include:
- **instruction/**: Raw instruction data
- **answer/**: Solution path annotations
- **toolenv/**: API documentation, code, and example responses
- **retrieval/**: Data for training the API retriever
- **test_instruction/** and **test_query_ids/**: Test data for evaluation
- **toolllama_G123_dfs_train.json** and **toolllama_G123_dfs_eval.json**: Preprocessed data ready for model training

Sources: [README.md:121-146](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Data Preprocessing for Training

Before training, the raw data undergoes several preprocessing steps to convert it into formats suitable for different components of the system.

### Preprocessing for Retrieval

For the tool retrieval component, data is processed to create document-query pairs:

```mermaid
flowchart TD
    RawData["Raw Data"] --> ReadQuery["Read Query File"]
    ReadQuery --> SplitData["Split Data into Train/Test"]
    SplitData --> ProcessData["Process Data into Pairs"]
    ProcessData --> CreateMappings["Create Doc/Query ID Mappings"]
    CreateMappings --> GenerateOutputs["Generate TSV/TXT Files"]
    
    GenerateOutputs --> CorpusTSV["corpus.tsv: API Documents"]
    GenerateOutputs --> TrainQuery["train.query.txt: Training Queries"]
    GenerateOutputs --> TestQuery["test.query.txt: Test Queries"]
    GenerateOutputs --> TrainQrels["qrels.train.tsv: Training Labels"]
    GenerateOutputs --> TestQrels["qrels.test.tsv: Test Labels"]
```

The preprocessing for retrieval creates:
- A corpus of API documents
- Training and test queries
- Relevance labels (qrels) for training the retriever

Sources: [preprocess/preprocess_retriever_data.py:1-110](https://github.com/OpenBMB/ToolBench/blob/master/preprocess/preprocess_retriever_data.py)

### Preprocessing for ToolLLaMA

For training the ToolLLaMA models, data is preprocessed into a format suitable for supervised fine-tuning:

```mermaid
flowchart TD
    ToolData["Tool Data Directory"] --> ReadAnswers["Read Answer Files"]
    ReadAnswers --> ApplyMethod["Apply DFS Method"]
    ApplyMethod --> FormatConversations["Format as Conversations"]
    FormatConversations --> SplitDatasets["Split into Train/Eval/Test"]
    SplitDatasets --> CombineData["Combine G1/G2/G3 Data"]
    CombineData --> FinalTrainingFile["toolllama_G123_dfs_train.json"]
    CombineData --> FinalEvalFile["toolllama_G123_dfs_eval.json"]
```

The preprocessing for ToolLLaMA converts the raw solution paths into a conversation format that includes:
- User query
- Tool thoughts (reasoning process)
- Tool calls and their results
- Final answer

Sources: [README.md:196-205](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Data Quality and Statistics

The ToolBench dataset has impressive scale and quality metrics:

| Category | Metric | Value |
|----------|--------|-------|
| Tools | Number of tools | 3,451 |
| APIs | Number of APIs | 16,464 |
| Instances | Dataset size | 126,486 |
| API Calls | Total API calls | 469,585 |
| Reasoning | Average reasoning traces | 4.0 |

The distribution across different instruction types ensures comprehensive coverage:
- G1 (Single-tool): Instructions for individual API usage
- G2 (Intra-category): Instructions requiring multiple APIs from the same category
- G3 (Intra-collection): Instructions requiring multiple APIs from different categories

This diverse distribution helps train models that can handle a wide range of tool-use scenarios, from simple single-tool tasks to complex multi-tool reasoning.

Sources: [README.md:7-11](https://github.com/OpenBMB/ToolBench/blob/master/README.md), [README.md:97-99](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Conclusion

The data collection and preparation process in ToolBench is a crucial foundation for training powerful tool-using language models. By systematically collecting real-world APIs, generating diverse instructions, and annotating them with high-quality solution paths using the DFSDT method, ToolBench provides a comprehensive dataset for developing and evaluating tool-augmented language models.

This data has enabled the creation of ToolLLaMA models that demonstrate impressive performance in tool-use tasks, achieving results comparable to models like ChatGPT on various benchmarks, as shown by the evaluation results.

Sources: [README.md:626-652](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

---

