<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/AutoIF · page 1 AutoIF Overview · fetched 2026-11-18 -->

# AutoIF Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the AutoIF system, its core methodology of using execution feedback for instruction-following improvement, and the overall architecture of the codebase. For detailed implementation of specific pipeline components, see [Instruction Augmentation Pipeline](#3), [Query Processing Pipeline](#4), and [DPO Data Construction](#5). For training configuration details, see [Training Integration](#6).

## What is AutoIF?

AutoIF (**Auto**matic **I**nstruction **F**ollowing) is a scalable and reliable method for automatically generating instruction-following data and verifying its quality using code execution feedback. The system implements the approach described in "Self-play with Execution Feedback: Improving Instruction-following Capabilities of Large Language Models" and represents the first automated solution to move beyond subjective human evaluation for instruction-following quality assessment.

The core innovation lies in generating programmatically executable verification functions that provide concrete, objective feedback on whether a language model's response correctly follows given instructions. This enables automated data synthesis and quality filtering at scale.

**Sources:** [README.md:14-16]()

## Core Innovation: Execution Feedback

AutoIF replaces subjective human judgment with objective code execution for evaluating instruction-following quality. The system generates verification functions that can programmatically test whether a response meets the requirements specified in an instruction. This execution feedback mechanism enables:

- **Objective Quality Assessment**: Binary pass/fail results from code execution rather than subjective scoring
- **Scalable Data Generation**: Automated filtering and refinement of training data
- **Self-Play Capability**: Models can iteratively improve their own training data through execution feedback

The execution feedback loop forms the foundation for all three major pipeline components in the system.

**Sources:** [README.md:16]()

## System Architecture Overview

The AutoIF system consists of three sequential pipelines that transform seed instructions into high-quality training data:

```mermaid
flowchart TD
    subgraph inputs["Input Sources"]
        seed["seed_instruction.txt<br/>(36 seed instructions)"]
        sharegpt["ShareGPT Dataset<br/>(anon8231489123/ShareGPT_Vicuna_unfiltered)"]
    end
    
    subgraph pipeline1["Instruction Augmentation & Verification Pipeline"]
        rft["1_RFT.py"]
        verify["2_verification_funcs_cases_generation.py"]
        cross["3_cross_validation.py"]
        back["4_eval_func_backtranslator.py"]
        filter["5_eval_func_backtranslator_filter.py"]
    end
    
    subgraph pipeline2["Query Processing Pipeline"]
        concat["6_concat_sharegpt_query.py"]
        qverify["7_query_vertification.py"]
        score["8_query_score_filiter.py"]
        sft["9_sft_data_construction.py"]
    end
    
    subgraph pipeline3["DPO Data Construction"]
        wash["1_dpo_rft_wash.py"]
        construct["2_dpo_data_query_construct.py"]
    end
    
    subgraph training["Training Infrastructure"]
        llamafactory["LLaMA-Factory v0.6.3"]
    end
    
    seed --> rft
    rft --> verify --> cross --> back --> filter
    
    sharegpt --> concat
    filter --> |"Verification Functions"| qverify
    concat --> qverify --> score --> sft
    
    score --> |"Query-Response Data"| wash
    wash --> construct
    
    sft --> |"SFT Data"| llamafactory
    construct --> |"DPO Pairs"| llamafactory
```

**Sources:** [README.md:22-152]()

## Pipeline Components

The system implements three distinct processing pipelines, each handling a specific aspect of data generation and quality assurance:

```mermaid
flowchart TD
    subgraph execution["Execution Feedback Core"]
        evalfunc["eval_func_rft.jsonl<br/>(Verification Functions)"]
        feedback["Code Execution Results"]
        quality["Quality Scores & Pass Rates"]
    end
    
    subgraph stage1["Stage 1: Instruction Processing"]
        s1_input["seed_instruction.txt"]
        s1_scripts["Scripts 1-5"]
        s1_output["High-quality verification functions"]
    end
    
    subgraph stage2["Stage 2: Query Processing"] 
        s2_input["ShareGPT queries"]
        s2_scripts["Scripts 6-9"]
        s2_output["IF_sft_data.json"]
    end
    
    subgraph stage3["Stage 3: DPO Construction"]
        s3_input["Query-response pairs"]
        s3_scripts["DPO Scripts 1-2"]
        s3_output["dpo_pairs.jsonl"]
    end
    
    s1_input --> s1_scripts
    s1_scripts --> evalfunc
    evalfunc --> execution
    
    s2_input --> s2_scripts
    execution --> s2_scripts
    s2_scripts --> s2_output
    
    s2_output --> s3_scripts
    execution --> s3_scripts
    s3_scripts --> s3_output
    
    s1_scripts --> s1_output
    execution --> feedback
    feedback --> quality
```

### Pipeline 1: Instruction Augmentation & Verification
Transforms 36 seed instructions into thousands of high-quality verification functions through RFT (Response Formatting Template) augmentation, verification function generation, cross-validation, back-translation, and consistency filtering.

### Pipeline 2: Query Processing  
Integrates ShareGPT queries with generated instructions, applies verification functions to assess instruction-following quality, and constructs final SFT training data in LLaMA-Factory format.

### Pipeline 3: DPO Data Construction
Uses verification functions to evaluate responses and construct positive/negative sample pairs for Direct Preference Optimization training.

**Sources:** [README.md:37-152]()

## Training Scenarios

AutoIF supports two distinct training paradigms that leverage the generated data differently:

| Scenario | Supervision Model | Base Model | Description |
|----------|------------------|------------|-------------|
| **Strong-to-Weak Distillation** | GPT-4, Qwen2-72B, Llama3-70B | Qwen2-7B, Llama3-8B | Powerful models supervise smaller models |
| **Self-Alignment** | Same as base model | Qwen2-72B, Llama3-70B | Models improve themselves |

The system also supports two DPO training modes:
- **Offline DPO**: Uses responses from SFT data generated by supervision model
- **Online DPO**: Uses responses generated by base model during training iterations

Training integration occurs through LLaMA-Factory v0.6.3, with data formatted specifically for SFT and DPO training stages.

**Sources:** [README.md:129-164](), [README.md:156-229]()

## Key System Outputs

The AutoIF pipeline produces several critical data artifacts:

```mermaid
flowchart LR
    subgraph inputs["Inputs"]
        seed_in["36 seed instructions"]
        sharegpt_in["ShareGPT dataset"]
    end
    
    subgraph intermediates["Intermediate Outputs"]
        augment["augment_instructions.txt"]
        evalfunc["eval_func_rft.jsonl"]
        crossval["cross_validation.jsonl"]
        backtrans["back_trans.jsonl"]
        filtered["query_score_filter.jsonl"]
    end
    
    subgraph final["Final Training Data"]
        sftdata["IF_sft_data.json<br/>(LLaMA-Factory SFT format)"]
        dpodata["dpo_pairs.jsonl<br/>(LLaMA-Factory DPO format)"]
    end
    
    subgraph models["Trained Models"]
        finetuned["Fine-tuned instruction-following models"]
    end
    
    seed_in --> augment
    augment --> evalfunc
    evalfunc --> crossval
    crossval --> backtrans
    sharegpt_in --> filtered
    backtrans --> filtered
    
    filtered --> sftdata
    filtered --> dpodata
    
    sftdata --> finetuned
    dpodata --> finetuned
```

The system transforms a small set of seed instructions into comprehensive training datasets suitable for both supervised fine-tuning and preference optimization, ultimately producing models with enhanced instruction-following capabilities.

**Sources:** [README.md:52-153]()

---

