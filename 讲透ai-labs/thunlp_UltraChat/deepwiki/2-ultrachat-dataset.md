<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/UltraChat · page 2 UltraChat Dataset · fetched 2026-11-19 -->

# UltraChat Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/figure.png](figures/figure.png)

</details>



## Purpose and Scope

The UltraChat dataset is a large-scale, multi-round dialogue corpus designed specifically for training powerful language models with general conversational capabilities. This document provides a comprehensive overview of the dataset's structure, construction methodology, and significance within the UltraChat project ecosystem. For information about the UltraLM models trained using this dataset, see [UltraLM Models](#3).

Sources: [README.md:175-176]()

## Dataset Overview

UltraChat is an open-source, large-scale conversational dataset containing approximately 1.57 million multi-round dialogues. The dataset is automatically generated using Turbo APIs and does not directly use any data available on the internet as prompts to safeguard privacy. It serves as the foundational training data for the UltraLM model family.

```mermaid
graph TD
    subgraph "UltraChat Dataset"
        A["Questions about the World<br/>(~570k dialogues)"]
        B["Writing and Creation<br/>(~457k dialogues)"]
        C["Assistance on Existent Materials<br/>(~543k dialogues)"]
    end
    
    A --> D["Multi-round<br/>Dialogue Data"]
    B --> D
    C --> D
    
    D --> E["UltraLM<br/>Training"]
```

Sources: [README.md:175-191](), [README.md:23-26]()

## Dataset Structure

### Three Sectors of UltraChat

The UltraChat dataset is divided into three distinct sectors, each targeting different aspects of conversational ability:

1. **Questions about the World**: Contains dialogues derived from inquiries about concepts, entities, and objects from the real world. Topics span across technology, art, entrepreneurship, and more.

2. **Writing and Creation**: Includes dialogues driven by demands for writing and creative assistance, such as email composition, narrative creation, play writing, and other creative tasks.

3. **Assistance on Existent Materials**: Features dialogues generated based on existing materials, including rewriting, continuation, summarization, and inference tasks across diverse topics.

```mermaid
graph LR
    subgraph "Questions about the World"
        A1["Meta Topics<br/>(30 topics)"]
        A2["Sub-Topics<br/>(1100+)"]
        A3["Entity-Based<br/>(10,000 entities)"]
    end
    
    subgraph "Writing and Creation"
        B1["20 Writing Types"]
        B2["Creative Instructions<br/>(4000+)"]
    end
    
    subgraph "Assistance on Existent Materials"
        C1["C4 Dataset<br/>Materials"]
        C2["Generated<br/>Questions"]
    end
    
    A1 --> A2
    A2 --> A4["Specific Questions"]
    A3 --> A5["Entity Questions"]
    
    A4 --> D["Multi-round<br/>Dialogues"]
    A5 --> D
    
    B1 --> B2
    B2 --> D
    
    C1 --> C2
    C2 --> D
    
    D --> E["UltraChat<br/>Dataset"]
```

Sources: [README.md:179-185](), [README.md:271-292](), [README.md:300-309](), [README.md:314-319]()

### Data Format

Each line in the UltraChat data file is a JSON dictionary containing a unique dialogue ID and the dialogue data in a list format. The dialogue alternates between user messages (odd indices) and assistant responses (even indices).

Example format:

```json
{
  "id": "0", 
  "data": [
    "How can cross training benefit groups like runners, swimmers, or weightlifters?", 
    "Cross training can benefit groups like runners, swimmers, or weightlifters in the following ways: ...", 
    "That makes sense. I've been wanting to improve my running time, but I never thought about incorporating strength training. Do you have any recommendations for specific exercises?", 
    "Sure, here are some strength training exercises that can benefit runners: ...", 
    "Hmm, I'm not really a fan of weightlifting though. Can I incorporate other forms of exercise into my routine to improve my running time?", 
    "Yes, absolutely! ...",
    "..."
    ]
}
```

Sources: [README.md:219-236]()

## Dataset Construction Methodology

The construction of UltraChat involved using separate language models to generate opening lines, simulate users, and respond to queries. Each sector required specific strategies for data generation.

```mermaid
graph TD
    A["Meta Topics &<br/>Sub-Topics<br/>Generation"]
    B["Entity Question<br/>Generation"]
    C["Writing Instruction<br/>Generation"]
    D["Material Extraction<br/>& Question<br/>Generation"]
    
    subgraph "UltraChat Generation Process"
        E["Initial Question<br/>Generation"]
        F["Dialogue<br/>Expansion"]
        G["Multi-round<br/>Conversation<br/>Simulation"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    
    G --> H["UltraChat<br/>Dataset"]
    
    I["Turbo APIs"] --> E
    I --> F
    I --> G
```

Sources: [README.md:256-261](), [README.md:262-264]()

### Questions about the World

This sector was constructed using two main approaches:

1. **Meta Topics & Sub-Topics**:
   - 30 representative and diverse meta topics were identified
   - 1100+ subtopics were generated from these meta topics
   - For each subtopic, up to 10 specific questions were generated
   - New relevant questions were generated for each specific question using Turbo APIs
   - 3-7 round dialogues were created for each question

2. **Common Real-world Entities**:
   - Top 10,000 frequent named entities were gathered from Wikidata
   - 5 meta questions were generated for each entity
   - For each meta question, 10 specific questions and 20 related general questions were generated
   - 200k specific questions, 250k general questions, and 50k meta-questions were sampled
   - 3-7 round dialogues were created for each

Sources: [README.md:267-293]()

### Writing and Creation

This sector was constructed as follows:

1. 20 types of writing were identified (e.g., emails, stories, poems)
2. For each type, 200 different instructions were generated
3. 80% of the instructions were further expanded and detailed
4. Using these instructions as initial input, 2-4 round dialogues were generated

Sources: [README.md:297-310]()

### Assistance on Existent Materials

The construction process for this sector:

1. ~100,000 diverse materials were extracted from the C4 dataset
2. Up to 5 questions/instructions were generated for each piece of material
3. The material was combined with each question/instruction using manually designed templates
4. 2-4 round dialogues were generated for each input

Sources: [README.md:313-321]()

## Dataset Processing for Training

The UltraChat dataset requires processing before it can be used for training language models. The repository includes scripts to process the data for training.

```mermaid
graph LR
    A["Raw UltraChat<br/>Dataset"]
    B["split_long.py"]
    C["train_bm.py"]
    D["UltraLM<br/>Training"]
    
    A --> B
    B --> E["Tokenized &<br/>Split Dataset"]
    E --> C
    C --> D
    
    subgraph "Training Components"
        F["bmtrain"]
        G["PromptIterableDataset"]
        H["LlamaForCausalLM"]
    end
    
    F --> C
    G --> C
    H --> C
```

The main processing steps involve:
1. Splitting long conversations to fit within model context windows
2. Tokenizing the data
3. Converting to the appropriate format for the training pipeline

During training, the data is loaded using a custom `PromptIterableDataset` class, which handles the data streaming and processing for efficient training with distributed systems.

Sources: [README.md:240-255]()

## Dataset Distribution and Access

The UltraChat dataset is intended solely for research and educational purposes and is distributed under the MIT license. It is available through multiple channels:

| Access Method | Description |
|---------------|-------------|
| Huggingface | Available at [stingning/ultrachat](https://huggingface.co/datasets/stingning/ultrachat) |
| Direct Download | Separate downloads available for each sector |
| Data Explorer | Interactive exploration at http://39.101.77.220/ |
| Nomic AI Atlas | Visual exploration of the dataset |

The dataset is released in multiple parts:
- Questions about the World [Part I + Part II]
- Writing and Creation [Part I]
- Writing and Creation [Part II]
- Assistance on Existent Materials [Part I]

Sources: [README.md:204-218]()

## Usage in the UltraLM Ecosystem

The UltraChat dataset serves as the foundation for training the UltraLM models, which have demonstrated strong performance on benchmarks like AlpacaEval, Evol-instruct, and custom evaluation sets.

```mermaid
graph TD
    A["UltraChat<br/>Dataset"] --> B["Training<br/>Pipeline"]
    B --> C["UltraLM<br/>Models"]
    
    subgraph "UltraLM Model Family"
        D["UltraLM-13B"]
        E["UltraLM-65B"]
        F["UltraLM-13B-v2.0"]
        G["UltraRM-13B"]
        H["UltraCM-13B"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    
    subgraph "Evaluation"
        I["AlpacaEval"]
        J["Evol-instruct"]
        K["Ultra Eval Set"]
    end
    
    D --> I
    D --> J
    D --> K
```

For more details on the training pipeline and UltraLM models, see [Training Pipeline](#4) and [UltraLM Models](#3).

Sources: [README.md:45-103]()

## Limitations and Future Work

While the UltraChat dataset enables training powerful conversational models, it has some limitations:

1. Potential benchmark leakage: Although the dataset was created without directly using benchmark data, scaling to a certain extent may still result in some overlap with evaluation benchmarks.

2. Domain coverage: The dataset is primarily focused on general knowledge, writing, and material assistance, but may not cover all specialized domains with equal depth.

3. Future expansions: A Chinese version of UltraChat is planned for future release.

Sources: [README.md:329-338]()

---

