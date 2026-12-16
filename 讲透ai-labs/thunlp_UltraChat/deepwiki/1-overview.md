<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/UltraChat · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/figure.png](figures/figure.png)

</details>



This document provides a technical overview of the UltraChat project, a comprehensive system for creating large-scale, multi-round dialogue datasets and training conversational language models on this data. It covers the overall architecture, key components, and relationships between different parts of the system.

For specific details about the UltraChat dataset structure and generation, see [UltraChat Dataset](#2). For information about the model architecture and capabilities, see [UltraLM Models](#3).

Sources: [README.md:8-10](), [README.md:175-177]()

## Project Architecture Overview

The UltraChat project consists of two primary components: (1) a large-scale dialogue dataset generation system, and (2) a set of language models (UltraLM) trained on this data. These components work together to create a complete pipeline from data generation to trained conversational AI models.

```mermaid
flowchart TD
    subgraph "Data Generation"
        A["Turbo APIs"] --> B["UltraChat Dataset"]
        C["Questions about the World"] --> B
        D["Writing and Creation"] --> B
        E["Assistance on Existent Materials"] --> B
    end

    subgraph "Training"
        B --> F["train_bm.py / train_legacy"]
        F --> G["UltraLM Models"]
    end

    subgraph "Model Family"
        G --> H["UltraLM-13B"]
        G --> I["UltraLM-65B"]
        G --> J["UltraLM-13B-v2.0"]
        G --> K["UltraRM-13B"]
        G --> L["UltraCM-13B"]
    end

    subgraph "Deployment & Usage"
        H --> M["weight_diff.py"]
        M --> N["recover.sh"]
        N --> O["inference_cli.py"]
        O --> P["User Interface"]
    end

    subgraph "Evaluation"
        H --> Q["AlpacaEval"]
        H --> R["Evol-instruct"]
        H --> S["Ultra Eval Set"]
    end
```

Sources: [README.md:45-73](), [README.md:238-255]()

## UltraChat Dataset

The UltraChat dataset is the foundation of the project, consisting of approximately 1.57 million multi-round dialogues. The dataset is carefully constructed using Turbo APIs and is divided into three primary sectors:

1. **Questions about the World**: Dialogues derived from inquiries about concepts, entities, and objects from the real world
2. **Writing and Creation**: Dialogues centered around creative tasks and writing assistance
3. **Assistance on Existent Materials**: Dialogues based on existing content for tasks like rewriting, summarization, etc.

```mermaid
flowchart LR
    A["UltraChat Dataset"] --> B["Questions about the World"]
    A --> C["Writing and Creation"]
    A --> D["Assistance on Existent Materials"]
    
    B --> B1["Meta Topics (30)"]
    B --> B2["Real-world Entities (10,000)"]
    B1 --> B3["Subtopics (1,100+)"]
    B3 --> B4["Generated Questions"]
    B2 --> B5["Generated Questions"]
    B4 --> B6["3-7 Round Dialogues"]
    B5 --> B6
    
    C --> C1["20 Types of Writing"]
    C1 --> C2["Generated Instructions"]
    C2 --> C3["2-4 Round Dialogues"]
    
    D --> D1["Materials from C4 Dataset"]
    D1 --> D2["Generated Questions/Instructions"]
    D2 --> D3["2-4 Round Dialogues"]
```

Sources: [README.md:175-193](), [README.md:257-321]()

### Data Format and Structure

Each dialogue in the UltraChat dataset follows a consistent JSON format:

```
{
  "id": "0", 
  "data": [
    "How can cross training benefit groups like runners, swimmers, or weightlifters?", 
    "Cross training can benefit groups like runners, swimmers, or weightlifters in the following ways: ...", 
    "That makes sense. I've been wanting to improve my running time, but I never thought about incorporating strength training. Do you have any recommendations for specific exercises?", 
    "Sure, here are some strength training exercises that can benefit runners: ...", 
    ...
  ]
}
```

In this format, even-indexed entries (0, 2, 4...) represent user messages, while odd-indexed entries (1, 3, 5...) represent assistant responses.

Sources: [README.md:219-236]()

## UltraLM Models

UltraLM is a family of language models trained on the UltraChat dataset. The current model lineup includes:

| Model | Base Model | Version | Description |
|-------|------------|---------|-------------|
| UltraLM-13B | LLaMA-13B | v1.0 | The initial UltraLM release |
| UltraLM-65B | LLaMA-65B | v1.0 | Larger model variant |
| UltraLM-13B-v2.0 | LLaMA-13B | v2.0 | Improved version with UltraFeedback |
| UltraRM-13B | LLaMA-13B | v1.0 | Reward model for output ranking |
| UltraCM-13B | LLaMA-13B | v1.0 | Critic model for output evaluation |

```mermaid
graph TD
    subgraph "Model Architecture"
        A["LLaMA Base Models"] --> B["UltraLM Models"]
        B --> C["UltraLM-13B / UltraLM-65B"]
        B --> D["UltraLM-13B-v2.0"]
        
        E["UltraFeedback Dataset"] --> F["UltraRM-13B"]
        E --> G["UltraCM-13B"]
        
        F --> D
        G --> D
    end
    
    subgraph "Model Distribution"
        H["Original LLaMA Weights"] --> I["weight_diff.py"]
        C --> I
        I --> J["Weight Difference File"]
        H --> K["recover.sh"]
        J --> K
        K --> L["Complete UltraLM Model"]
    end
```

Sources: [README.md:45-57](), [README.md:66-73]()

## Training System

The UltraChat project provides two primary training implementations:

1. **BMTrain Implementation**: A distributed training approach using [BMTrain](https://github.com/OpenBMB/BMTrain) for efficient training of large models, implemented in `train_bm.py`
2. **Legacy Training**: An older implementation using [OpenPrompt](https://github.com/thunlp/OpenPrompt) in the `train_legacy` directory

```mermaid
graph TD
    subgraph "Training Pipeline"
        A["UltraChat Dataset"] --> B["Data Preprocessing"]
        B --> C["tokenize_and_split"]
        C --> D["PromptIterableDataset"]
        
        D --> E["train_bm.py"]
        E --> F["BMTrain Distributed Training"]
        F --> G["LlamaForCausalLM Model"]
        G --> H["AdamOffloadOptimizer"]
        H --> I["UltraLM Models"]
        
        D --> J["train_legacy/train.py"]
        J --> K["OpenPrompt Framework"]
        K --> L["Prefix Tuning"]
        L --> M["Legacy Models"]
    end
```

Sources: [README.md:238-255]()

## Inference and Model Distribution

The UltraLM models use a weight differencing approach for efficient distribution. Instead of distributing the entire fine-tuned model, the system distributes only the difference between the base LLaMA model and the fine-tuned UltraLM model.

```mermaid
flowchart LR
    subgraph "Model Distribution"
        A["Base LLaMA Weights"] --> B["weight_diff.py"]
        C["UltraLM Weights"] --> B
        B --> D["Weight Difference File"]
        A --> E["recover.sh"]
        D --> E
        E --> F["Recovered UltraLM Model"]
    end
    
    subgraph "Inference System"
        F --> G["inference_cli.py"]
        G --> H["generate_stream"]
        H --> I["LogitsProcessing"]
        G --> J["SimpleChatIO"]
        J --> K["User Interface"]
        H --> K
    end
```

Sources: [README.md:66-73]()

### Using UltraLM Models

To use an UltraLM model:

1. Download the base LLaMA model (e.g., LLaMA-13B)
2. Download the UltraLM delta weights from the Hugging Face repository
3. Run `recover.sh` to combine the base model with the delta weights
4. Use `inference_cli.py` to interact with the model through a command-line interface

Sources: [README.md:66-73]()

## Evaluation Framework

UltraLM models are evaluated using three primary methodologies:

1. **AlpacaEval**: Measures the win rate against text-davinci-003 using GPT-4 as an evaluator
2. **Evol-instruct**: Tests performance on instructions of varying complexity levels
3. **Ultra Eval Set**: A custom evaluation set combining the Vicuna Benchmark and additional GPT-4 generated questions

```mermaid
graph TD
    subgraph "Evaluation System"
        A["UltraLM Models"] --> B["Evaluation Methods"]
        B --> C["AlpacaEval"]
        B --> D["Evol-instruct"]
        B --> E["Ultra Eval Set"]
        
        C --> F["GPT-4 Evaluator"]
        F --> G["Win Rate vs text-davinci-003"]
        
        D --> H["Instructions at Different Complexity Levels"]
        
        E --> I["Vicuna Benchmark + Custom Questions"]
        E --> J["GPT-4 Evaluator for Scoring"]
        
        K["UltraFeedback"] --> L["UltraRM-13B"]
        K --> M["UltraCM-13B"]
        L --> N["Best-of-N Sample Selection"]
        M --> O["Response Critique"]
    end
```

Sources: [README.md:74-103]()

## Project Development Roadmap

The UltraChat project has completed several milestones:

- Release of dataset sectors (Questions about the World, Writing and Creation, Assistance on Existent Materials)
- Release of multiple UltraLM models (13B, 65B, v2.0)
- Development of specialized models (UltraRM, UltraCM)

Future plans include a Chinese version of UltraChat.

Sources: [README.md:329-334]()

## Limitations

Despite strong performance on various benchmarks, UltraLM models still have limitations:

- Potential for hallucinations
- Limited reasoning capabilities on complex problems
- Math and coding abilities that need enhancement

Sources: [README.md:337-338]()

---

