<!-- source: DeepWiki mcp.deepwiki.com · repo magpie-align/magpie · page 3 Data Processing · fetched 2026-11-28 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/unitag.py](exp/unitag.py)
- [scripts/magpie-multi-turn.sh](scripts/magpie-multi-turn.sh)
- [scripts/magpie_example_po.sh](scripts/magpie_example_po.sh)
- [scripts/unitag.sh](scripts/unitag.sh)

</details>



This document details Magpie's data processing pipeline, which transforms raw generated instruction-response pairs into high-quality, structured datasets suitable for model fine-tuning. The processing pipeline operates after the initial [Data Generation](#2) phase and prepares data for use in fine-tuning recipes.

```mermaid
flowchart TD
    A["Raw Data 
    (Instruction-Response Pairs)"] --> B["Data Tagging System"]
    B --> C["Tagged Dataset"]
    C --> D["Filtering System"]
    D --> E["Filtered Dataset"]
    E --> F["Multi-turn Generation"]
    E --> G["Preference Optimization"]
    F --> H["Multi-turn Dataset"]
    G --> I["DPO Dataset"]
```

## Data Tagging System

The data tagging system is implemented as the "unitag" module, which provides a unified interface for adding various types of metadata to instruction-response pairs. This tagging is crucial for subsequent filtering and quality assessment.

```mermaid
flowchart LR
    A["unitag.py"] --> B["Quality Rating"]
    A --> C["Difficulty Assessment"]
    A --> D["Task Classification"]
    A --> E["Safety Evaluation"]
    A --> F["Reward Scoring"]
    A --> G["Language Detection"]
    
    B --> H["instruction + response + metadata"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    subgraph "Tagged Dataset Item"
        H
    end
```

Sources: [exp/unitag.py:1-365](), [scripts/unitag.sh:1-162]()

### Tag Types

The tagging system supports six types of annotations:

| Tag Type | Description | Model Used | Added Fields |
|----------|-------------|------------|-------------|
| Quality | Evaluates instruction quality | Configurable LLM | `input_quality`, `quality_explanation`, `quality_generator` |
| Difficulty | Rates instruction complexity | Configurable LLM | `intent`, `knowledge`, `difficulty`, `difficulty_generator` |
| Classification | Categorizes by task type | Configurable LLM | `task_category`, `other_task_category`, `task_category_generator` |
| Safety | Evaluates content safety | Llama Guard 2 | `llama_guard_2` |
| Reward | Scores response quality | Reward model | `instruct_reward`, `reward_model` |
| Language | Detects instruction language | Lingua library | `language` |

Sources: [exp/unitag.py:16-54](), [exp/unitag.py:92-125](), [exp/unitag.py:250-273]()

### Tagging Implementation

The tagging system provides two modes of operation:

1. **Local processing** using VLLM for efficient batch inference
2. **API-based processing** using Together API for remote inference

Both modes support checkpointing to ensure progress is saved during long-running tagging operations.

```mermaid
sequenceDiagram
    participant Input as "Raw Dataset"
    participant Unitag as "unitag.py"
    participant LLM as "Tagging Model (Local/API)"
    participant Output as "Tagged Dataset"
    
    Input->>Unitag: Load dataset
    loop For each batch
        Unitag->>LLM: Send template with instructions
        LLM->>Unitag: Return structured tag data
        Unitag->>Unitag: Process response & update item
        Unitag->>Output: Save checkpoint (every N batches)
    end
    Unitag->>Output: Save final dataset
```

Sources: [exp/unitag.py:128-153](), [exp/unitag.py:155-186](), [exp/unitag.py:215-248]()

## Data Filtering

After tagging, datasets can be filtered based on the added metadata. While the Magpie codebase doesn't include explicit filtering scripts, the rich metadata enables custom filtering based on:

- Quality scores
- Difficulty levels
- Task categories
- Safety evaluations
- Language detection

For example, a typical filtering pipeline might:
1. Remove unsafe content flagged by Llama Guard
2. Filter out low-quality instructions (based on quality tags)
3. Select specific difficulty levels for targeted fine-tuning
4. Focus on particular task categories
5. Filter by language (e.g., to create language-specific datasets)

## Multi-turn Conversation Generation

Magpie extends single-turn conversations into multi-turn dialogues through the `gen_mt.py` script, accessed via the `magpie-multi-turn.sh` wrapper.

```mermaid
flowchart LR
    A["Single-turn Dataset"] --> B["gen_mt.py"]
    B --> C["Multi-turn Dataset"]
    
    subgraph "gen_mt.py"
        D["Load single-turn conversation"]
        E["Generate follow-up user query"]
        F["Generate assistant response"]
        G["Repeat for specified number of turns"]
    end
    
    D --> E --> F --> G
```

Sources: [scripts/magpie-multi-turn.sh:1-36]()

Key features of the multi-turn generation process:
- Configurable number of turns
- Batched processing for efficiency
- Uses the same model for both query and response generation
- Maintains conversation history for coherent exchanges

## Preference Optimization Data Processing

For direct preference optimization (DPO) fine-tuning, Magpie processes data through a specialized pipeline:

```mermaid
flowchart TD
    A["Input Instructions"] --> B["gen_po_multi_res.py"]
    B --> C["Multiple Responses per Instruction"]
    C --> D["gen_po_rewards.py"]
    D --> E["Ranked Responses with Rewards"]
    E --> F["DPO Dataset"]
```

Sources: [scripts/magpie_example_po.sh:1-50]()

The preference optimization data processing involves:

1. **Multiple Response Generation**: Using `gen_po_multi_res.py` to generate multiple responses for each instruction
2. **Reward Calculation**: Using `gen_po_rewards.py` to compute a reward score for each response
3. **Response Ranking**: Ordering responses based on their reward scores
4. **DPO Dataset Creation**: Creating pairs of preferred/dispreferred responses for DPO training

## Complete Data Processing Workflow

The complete data processing workflow in Magpie combines all the components described above:

```mermaid
flowchart TD
    A["Raw Instruction-Response Pairs"] --> B["unitag.py"]
    B -->|"Add quality tags"| C["Quality-tagged Dataset"]
    C -->|"Add difficulty tags"| D["Difficulty-tagged Dataset"]
    D -->|"Add task category tags"| E["Categorized Dataset"]
    E -->|"Add safety tags"| F["Safety-checked Dataset"]
    F -->|"Add reward scores"| G["Reward-scored Dataset"]
    F -->|"Add language tags"| H["Language-tagged Dataset"]
    
    G & H --> I["Comprehensive Tagged Dataset"]
    I -->|"Apply filters"| J["Filtered High-quality Dataset"]
    
    J --> K["gen_mt.py"]
    J --> L["gen_po_multi_res.py"]
    
    K -->|"Generate multi-turn dialogues"| M["Multi-turn Dataset"]
    
    L -->|"Generate multiple responses"| N["Multiple-response Dataset"]
    N --> O["gen_po_rewards.py"]
    O -->|"Compute rewards"| P["Preference-optimized Dataset"]
```

Sources: [scripts/unitag.sh:1-162](), [scripts/magpie-multi-turn.sh:1-36](), [scripts/magpie_example_po.sh:1-50]()

## Using the Data Processing Pipeline

To use the data processing pipeline:

1. **Tagging data**: Use the `unitag.sh` script to add metadata to your dataset:
   ```bash
   ./unitag.sh input_file.jsonl all 0 meta-llama/Meta-Llama-3-8B-Instruct
   ```
   The script takes four parameters:
   - Input file path
   - Tagging mission (`difficulty`, `quality`, `classification`, `safety`, `reward`, `language`, or `all`)
   - GPU device ID
   - Model path for tagging

2. **Generating multi-turn conversations**: Use the `magpie-multi-turn.sh` script:
   ```bash
   ./magpie-multi-turn.sh input_file.jsonl 2 0 meta-llama/Meta-Llama-3-8B-Instruct
   ```
   The script takes parameters for:
   - Input file path
   - Number of turns to generate
   - GPU device ID
   - Model path for conversation generation

3. **Creating preference optimization data**: Use the `magpie_example_po.sh` script:
   ```bash
   ./magpie_example_po.sh meta-llama/Meta-Llama-3-8B-Instruct input_file.jsonl 5 1.0 0.8
   ```
   The script takes parameters for:
   - Model path
   - Input file path
   - Number of responses per instruction
   - Response top-p
   - Response temperature

Sources: [scripts/unitag.sh:1-162](), [scripts/magpie-multi-turn.sh:1-36](), [scripts/magpie_example_po.sh:1-50]()

---

