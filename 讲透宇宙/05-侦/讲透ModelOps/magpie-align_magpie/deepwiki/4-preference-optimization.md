<!-- source: DeepWiki mcp.deepwiki.com · repo magpie-align/magpie · page 4 Preference Optimization · fetched 2026-11-28 -->

# Preference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/magpie_example_po.sh](scripts/magpie_example_po.sh)

</details>



This document describes the preference optimization data generation system in Magpie. Preference optimization is a key component for aligning language models through Direct Preference Optimization (DPO) training. Unlike standard Supervised Fine-Tuning (SFT) which requires only single high-quality responses, DPO requires preference pairs (chosen and rejected responses) for each instruction. This page covers how Magpie generates these preference pairs through a systematic approach.

For information about the general data generation process, see [Data Generation](#2). For details about data tagging and filtering, see [Data Processing](#3).

## Overview of Preference Optimization in Magpie

Magpie's preference optimization system creates high-quality DPO datasets through a systematic process that transforms filtered instructions into preference pairs. The core approach uses Best-of-N sampling to generate multiple responses for each instruction, then evaluates these responses to create chosen/rejected pairs for DPO training.

```mermaid
flowchart TD
    A["Filtered Instructions"] --> B["Multiple Response Generation"]
    B --> C["Reward Calculation"]
    C --> D["Response Ranking"]
    D --> E["Preference Pair Creation"]
    E --> F["DPO Dataset"]
    
    subgraph "Core PO Process"
        B
        C
        D
        E
    end
```

Sources: [README.md:143-147]()

## Data Flow in Preference Optimization

The detailed data flow in the preference optimization process shows how filtered instructions are transformed into DPO-ready datasets:

```mermaid
flowchart TD
    A["Filtered Instructions
    (JSONL format)"] --> B["gen_po_multi_res.py"]
    
    B --"Multiple Responses"--> C["Instructions with
    Multiple Responses
    (JSON format)"]
    
    C --> D["gen_po_rewards.py"]
    
    D --"Rewards Added"--> E["Instructions with
    Responses and Rewards
    (JSON format)"]
    
    E --> F["process_po.ipynb"]
    
    F --"Chosen/Rejected Pairs"--> G["DPO Dataset
    (Hugging Face format)"]
    
    subgraph "Response Generation"
        B
    end
    
    subgraph "Reward Calculation"
        D
    end
    
    subgraph "Data Processing"
        F
    end
```

Sources: [README.md:143-147](), [scripts/magpie_example_po.sh:33-50]()

## Input Data Requirements

The preference optimization process starts with filtered instructions. These instructions should:

1. Be in JSONL format with each line containing a single instruction
2. Have undergone quality filtering to ensure they are appropriate for generating high-quality responses
3. Be diverse enough to enable training models that perform well across various tasks

The expected input format is a JSONL file where each line represents an instruction object. Magpie provides an example file in `data_po/example_instructions.jsonl` to demonstrate the required format.

Sources: [README.md:145-146]()

## Generating Multiple Responses

The first step in the preference optimization process is generating multiple responses for each instruction. This is accomplished using the `gen_po_multi_res.py` script:

```mermaid
flowchart LR
    A["Instruction"] --> B["LLM Inference
    (with varied temperature)"]
    B --> C1["Response 1"]
    B --> C2["Response 2"]
    B --> C3["Response 3"]
    B --> Cn["...up to N responses"]
    
    subgraph "Best-of-N Sampling"
        B
        C1
        C2
        C3
        Cn
    end
```

Key parameters for response generation:
- `num_samples`: Number of responses to generate per instruction (default: 5)
- `top_p`: Top-p sampling parameter (default: 1.0)
- `temperature`: Temperature for generation (default: 0.8)

The script generates varied responses by adjusting the temperature and sampling parameters, creating a diverse set of candidate responses for each instruction.

Sources: [scripts/magpie_example_po.sh:3-5](), [scripts/magpie_example_po.sh:33-44]()

## Computing Rewards

After generating multiple responses, Magpie calculates reward scores for each response using the `gen_po_rewards.py` script:

```mermaid
flowchart TD
    A["Instructions with
    Multiple Responses"] --> B["Response Scoring Model"]
    B --> C["Apply Scoring Function"]
    C --> D["Add Reward Scores
    to Responses"]
    D --> E["Ranked Responses
    by Reward Score"]
```

The reward calculation process:
1. Takes the instructions and their multiple responses as input
2. Uses a reward model to evaluate each response
3. Applies a scoring function to quantify the quality of each response
4. Adds the reward scores to the responses
5. Ranks the responses by their reward scores

The ranked responses are then ready for preference pair creation, where the highest-scored responses become "chosen" responses and lower-scored ones become "rejected" responses.

Sources: [scripts/magpie_example_po.sh:46-49]()

## Processing Preference Data

The final step in the preference optimization process is processing the scored responses to create DPO-ready datasets. This is done using the provided Jupyter notebook `data_po/process_po.ipynb`:

```mermaid
flowchart TD
    A["Instructions with
    Responses and Rewards"] --> B["Sort Responses
    by Reward Score"]
    B --> C["Select Top Response
    as 'Chosen'"]
    C --> D["Select Lower-Ranked
    Response as 'Rejected'"]
    D --> E["Create DPO Pairs"]
    E --> F["Format for
    Hugging Face Upload"]
```

The processing workflow:
1. Sorts responses for each instruction by their reward scores
2. Selects the highest-scored response as the "chosen" response
3. Selects one or more lower-ranked responses as "rejected" responses
4. Creates preference pairs (instruction, chosen, rejected)
5. Formats the data for upload to Hugging Face

The resulting dataset is in the standard format required for DPO training, with each entry containing an instruction and a pair of chosen/rejected responses.

Sources: [README.md:147]()

## Available DPO Datasets

Magpie has released three preference optimization datasets:

| Dataset Name | Description | Size |
|--------------|-------------|------|
| [Magpie-Air-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-DPO-100K-v0.1) | DPO dataset generated from 8B models | 100K pairs |
| [Magpie-Pro-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-DPO-100K-v0.1) | DPO dataset generated from 70B models | 100K pairs |
| [Magpie-Llama-3.1-Pro-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-DPO-100K-v0.1) | DPO dataset generated from Llama-3.1-70B | 100K pairs |

These datasets contain high-quality preference pairs that can be used for DPO training.

Sources: [README.md:22-23]()

## Usage Example

To generate preference data using Magpie, you can follow these steps:

1. Prepare filtered instructions in JSONL format
2. Use the provided example script to generate multiple responses and compute rewards:

```bash
bash scripts/magpie_example_po.sh meta-llama/Meta-Llama-3-8B-Instruct data_po/example_instructions.jsonl 5 1 0.8
```

Parameters:
- `meta-llama/Meta-Llama-3-8B-Instruct`: Model path
- `data_po/example_instructions.jsonl`: Input file path
- `5`: Number of responses to generate per instruction
- `1`: Top-p sampling parameter
- `0.8`: Temperature for generation

3. Process the generated data using the Jupyter notebook `data_po/process_po.ipynb`
4. Use the resulting DPO dataset for training with your preferred DPO implementation

Sources: [README.md:143-147](), [scripts/magpie_example_po.sh:1-50]()

## Integration with the Overall Magpie Workflow

The preference optimization process fits into the broader Magpie workflow as a downstream task after data generation and filtering:

```mermaid
flowchart TD
    A["Instruction Generation"] --> B["Response Generation"]
    B --> C["Data Tagging & Filtering"]
    
    C --> D1["SFT Dataset"]
    C --> D2["Preference Optimization"]
    
    D2 --> E1["Multiple Response Generation"]
    E1 --> E2["Reward Calculation"]
    E2 --> E3["Preference Pair Creation"]
    E3 --> E4["DPO Dataset"]
    
    subgraph "Data Generation (Page 2)"
        A
        B
    end
    
    subgraph "Data Processing (Page 3)"
        C
    end
    
    subgraph "Preference Optimization (This Page)"
        D2
        E1
        E2
        E3
        E4
    end
```

The preference optimization system leverages the high-quality filtered instructions from the earlier stages of the Magpie pipeline to create effective DPO datasets.

Sources: [README.md:100-147]()

---

