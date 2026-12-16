<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/AutoIF · page 4 Query Processing Pipeline · fetched 2026-11-18 -->

# Query Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Query Processing Pipeline is responsible for augmenting and verifying query-response pairs from external datasets to create high-quality Supervised Fine-Tuning (SFT) data. This pipeline takes the verification functions generated in the [Instruction Augmentation Pipeline](#3) and applies them to ShareGPT conversational data to produce verified, instruction-following training examples.

The pipeline transforms raw conversational data into filtered, scored training data suitable for LLaMA-Factory training. For information about how this data is subsequently used in preference optimization, see [DPO Data Construction](#5). For details on the final training process, see [Training Integration](#6).

## Pipeline Overview

The Query Processing Pipeline consists of four sequential processing steps, each implemented as a separate Python script:

```mermaid
flowchart TD
    subgraph "External Data"
        ShareGPT["ShareGPT Dataset<br/>anon8231489123/ShareGPT_Vicuna_unfiltered"]
        VerifFuncs["Verification Functions<br/>from Instruction Pipeline"]
    end
    
    subgraph "Step 6: Query Concatenation"
        Script6["6_concat_sharegpt_query.py"]
        ConcatQueries["Concatenated Queries<br/>with RFT Template"]
    end
    
    subgraph "Step 7: Verification"
        Script7["7_query_vertification.py"]
        VerifiedQueries["Verified Query-Response Pairs<br/>with Pass Rates & Consistency Scores"]
    end
    
    subgraph "Step 8: Score Filtering"
        Script8["8_query_score_filiter.py"]
        FilteredData["Filtered High-Quality Samples<br/>score > 8"]
    end
    
    subgraph "Step 9: SFT Construction"
        Script9["9_sft_data_construction.py"]
        SFTData["IF_sft_data.json<br/>LLaMA-Factory Format"]
    end
    
    ShareGPT --> Script6
    Script6 --> ConcatQueries
    ConcatQueries --> Script7
    VerifFuncs --> Script7
    Script7 --> VerifiedQueries
    VerifiedQueries --> Script8
    Script8 --> FilteredData
    FilteredData --> Script9
    Script9 --> SFTData
```

Sources: [README.md:85-117]()

## Query Concatenation and Augmentation

### ShareGPT Integration Process

The first step combines queries from the ShareGPT dataset with multiple additional queries to create more complex, multi-turn instruction scenarios. The `6_concat_sharegpt_query.py` script implements this concatenation logic.

```mermaid
flowchart LR
    subgraph "Input Processing"
        ShareGPTQuery["Original ShareGPT Query"]
        RandomQueries["K Random ShareGPT Queries"]
    end
    
    subgraph "6_concat_sharegpt_query.py"
        ConcatLogic["Query Concatenation Logic"]
        RFTTemplate["Response RFT Template Application"]
    end
    
    subgraph "Supervision Model"
        SupervisionModel["GPT-4 / Qwen2-72B / Llama3-70B"]
        ResponseGen["Generate K Responses per Query"]
    end
    
    subgraph "Output"
        AugmentedQueries["Augmented Query-Response Pairs"]
    end
    
    ShareGPTQuery --> ConcatLogic
    RandomQueries --> ConcatLogic
    ConcatLogic --> RFTTemplate
    RFTTemplate --> SupervisionModel
    SupervisionModel --> ResponseGen
    ResponseGen --> AugmentedQueries
```

The concatenation process randomly selects K queries from the ShareGPT dataset for each target query, combining them into a single complex instruction sequence. The Response Formatting Template (RFT) is then applied to structure the expected response format.

Sources: [README.md:87-96]()

## Instruction-Following Verification

### Verification Function Application

The second step applies the verification functions generated in the instruction augmentation pipeline to evaluate the quality of query-response pairs. The `7_query_vertification.py` script orchestrates this cross-validation process.

```mermaid
flowchart TD
    subgraph "Input Data"
        QueryResponses["Augmented Query-Response Pairs"]
        VerificationFunctions["Verification Functions<br/>from eval_func_rft.jsonl"]
    end
    
    subgraph "7_query_vertification.py"
        CrossValidation["Cross-Validation Logic"]
        PassRateCalc["Pass Rate Calculation"]
        ConsistencyPrompt["Consistency Scoring Prompt"]
    end
    
    subgraph "Evaluation Process"
        FuncExecution["Execute Verification Functions"]
        ScoreGeneration["Generate Consistency Scores"]
        SupervisionScoring["Supervision Model Scoring"]
    end
    
    subgraph "Output"
        VerifiedData["Query-Response Pairs<br/>with Pass Rates & Scores"]
    end
    
    QueryResponses --> CrossValidation
    VerificationFunctions --> CrossValidation
    CrossValidation --> PassRateCalc
    PassRateCalc --> FuncExecution
    QueryResponses --> ConsistencyPrompt
    ConsistencyPrompt --> ScoreGeneration
    ScoreGeneration --> SupervisionScoring
    FuncExecution --> VerifiedData
    SupervisionScoring --> VerifiedData
```

The verification process evaluates each response against multiple verification functions to compute pass rates, indicating how well the response follows the given instructions. Additionally, consistency scoring prompts are used to obtain qualitative assessments from the supervision model.

Sources: [README.md:99-108]()

## Quality Filtering and Data Construction

### Score-Based Filtering

The final processing steps filter the verified data based on quality scores and construct the final SFT training dataset. This involves two scripts: `8_query_score_filiter.py` for filtering and `9_sft_data_construction.py` for format conversion.

```mermaid
flowchart TD
    subgraph "Input"
        VerifiedSamples["Verified Query-Response Pairs<br/>with Scores"]
    end
    
    subgraph "8_query_score_filiter.py"
        ScoreThreshold["Score Threshold Filter<br/>score > 8"]
        QualityFilter["Quality Selection Logic"]
    end
    
    subgraph "9_sft_data_construction.py"
        LlamaFactoryFormat["LLaMA-Factory Format Conversion"]
        SFTStructure["SFT Data Structure Creation"]
    end
    
    subgraph "Output"
        FinalSFTData["IF_sft_data.json<br/>LLaMA-Factory Compatible"]
    end
    
    VerifiedSamples --> ScoreThreshold
    ScoreThreshold --> QualityFilter
    QualityFilter --> LlamaFactoryFormat
    LlamaFactoryFormat --> SFTStructure
    SFTStructure --> FinalSFTData
```

The filtering process applies a threshold of score > 8 to select only the highest-quality samples. The selected data is then converted to the LLaMA-Factory SFT data format for seamless integration with the training framework.

Sources: [README.md:110-117]()

## Data Flow and Integration

### Pipeline Data Transformation

The following table summarizes the data transformations and key outputs at each pipeline stage:

| Stage | Script | Input Format | Output Format | Key Metrics |
|-------|--------|--------------|---------------|-------------|
| Concatenation | `6_concat_sharegpt_query.py` | Raw ShareGPT queries | Augmented query-response pairs | K responses per query |
| Verification | `7_query_vertification.py` | Query-response pairs + verification functions | Verified pairs with scores | Pass rates + consistency scores |
| Filtering | `8_query_score_filiter.py` | Scored pairs | High-quality filtered pairs | Score threshold > 8 |
| Construction | `9_sft_data_construction.py` | Filtered pairs | LLaMA-Factory SFT format | Final training dataset |

### Integration with Other Pipelines

The Query Processing Pipeline serves as a critical bridge between the instruction augmentation phase and the training phase:

```mermaid
flowchart LR
    subgraph "Instruction Pipeline Output"
        VerifFunctions["Verification Functions<br/>Cross-validated & Filtered"]
    end
    
    subgraph "Query Pipeline"
        QueryProcessing["Query Processing Pipeline<br/>Scripts 6-9"]
    end
    
    subgraph "Training Pipeline Input"
        SFTData["SFT Training Data<br/>IF_sft_data.json"]
        DPOInput["DPO Pipeline Input<br/>Query-Response Pairs"]
    end
    
    VerifFunctions --> QueryProcessing
    QueryProcessing --> SFTData
    QueryProcessing --> DPOInput
```

The verification functions generated in the [Instruction Augmentation Pipeline](#3) are essential inputs for the query verification step. The high-quality query-response pairs produced by this pipeline serve dual purposes: they become SFT training data and provide input for the [DPO Data Construction](#5) pipeline.

Sources: [README.md:85-117](), [README.md:121-153]()

---

