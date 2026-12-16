<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 6 Knowledge Enhancement · fetched 2026-11-19 -->

# Knowledge Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



Knowledge Enhancement in KnowLM represents a set of technologies and modules designed to improve the knowledge capabilities of large language models. This page provides an overview of the key knowledge enhancement features in the KnowLM framework and how they can be implemented.

For information about inference and deployment, see [Inference and Deployment](#5), and for details about the training pipeline, see [Training Pipeline](#4).

## Overview

Knowledge Enhancement in KnowLM addresses three main challenges faced by large language models:

1. **Knowledge Extraction and Reasoning**: How to effectively extract knowledge from structured data and perform reliable reasoning
2. **Knowledge Fallacies**: How to handle outdated, incorrect, or biased knowledge
3. **Embodied Cognition**: How to enable models to interact with external tools and environments

To address these challenges, KnowLM implements three key technological approaches:

```mermaid
flowchart TD
    KE["Knowledge Enhancement"]
    KE --> KP["Knowledge Prompting"]
    KE --> KEdit["Knowledge Editing"]
    KE --> KI["Knowledge Interaction"]
    
    KP --> SD["Structured Data Processing"]
    KP --> KC["Knowledge-Enhanced Constraints"]
    KP --> KER["Knowledge Extraction & Reasoning"]
    
    KEdit --> KF["Knowledge Fallacy Handling"]
    KEdit --> KA["Knowledge Alignment"]
    KEdit --> EasyEdit["EasyEdit Module"]
    
    KI --> FB["Knowledge Feedback"]
    KI --> TL["Tool Learning"]
    KI --> MA["Multi-agent Collaboration"]
    
    style KE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style KP fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KEdit fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:70-77]()

## Knowledge Enhancement Components

The Knowledge Enhancement capability in KnowLM is built on four key modules:

```mermaid
graph LR
    subgraph "KnowLM Knowledge Enhancement"
        EI["EasyInstruct<br>Instruction Processing"]
        RAG["RAG<br>Knowledge Augmentation"]
        ED["EasyDetect<br>Hallucination Detection"]
        EE["EasyEdit<br>Knowledge Editing"]
    end
    
    LLM["KnowLM Language Model"] --- EI
    LLM --- RAG
    LLM --- ED
    LLM --- EE
    
    EI --> |"Enhanced Instructions"| LLM
    RAG --> |"Augmented Knowledge"| LLM
    ED --> |"Hallucination Alerts"| LLM
    EE --> |"Knowledge Updates"| LLM
    
    style LLM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:22-25]()

### 1. Knowledge Prompting

Knowledge Prompting generates prompts based on structured data such as knowledge graphs and utilizes knowledge augmentation constraints to address knowledge extraction and reasoning tasks.

#### Features:

- Transforms structured knowledge (like KGs) into natural language prompts
- Applies knowledge-based constraints to guide model outputs
- Enhances knowledge extraction and reasoning capabilities

#### Use Cases:

- Information extraction tasks (NER, RE, EE)
- Knowledge graph construction
- Reasoning over structured knowledge

Sources: [README.md:73-74]()

### 2. Knowledge Editing (EasyEdit)

Knowledge Editing aligns outdated, incorrect, and biased knowledge within large models using editing techniques to address knowledge fallacy problems.

```mermaid
flowchart TD
    KE["Knowledge Editing<br>(EasyEdit)"]
    KE --> MEND["MEND Method"]
    KE --> KN["KN Method"]
    KE --> IKE["IKE Method"]
    KE --> ROME["ROME Method"]
    
    MEND --> |"Edit"| LM["Language Model"]
    KN --> |"Edit"| LM
    IKE --> |"Edit"| LM
    ROME --> |"Edit"| LM
    
    LM --> |"Before: 'Jordan is from USA'"| Output1["Original Output"]
    LM --> |"After: 'Jordan is from China'"| Output2["Edited Output"]
    
    style KE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

#### EasyEdit Methods:

| Method | Description | Use Case |
|--------|-------------|----------|
| MEND | Model Editor Networks with Gradient Decomposition | Efficient editing without retraining |
| KN | Knowledge Neurons | Editing specific knowledge neurons |
| IKE | In-context Knowledge Editing | Direct editing through context |
| ROME | Rank-One Model Editing | Targeted factual knowledge editing |

#### Example Usage:

```python
from easyeditor import MENDHyperParams
hparams = MENDHyperParams.from_hparams('./hparams/MEND/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    ground_truth=ground_truth,
    target_new=target_new,
    locality_inputs=locality_inputs,
    keep_original_weight=True
)
```

#### Editing Results Example:

| Prompt | Before Editing | After Editing |
|--------|----------------|---------------|
| Michael Jordan is born from | Michael Jordan is born from the USA | Michael Jordan is born from China |

Sources: [README.md:76](), [README.md:285-309](), [README.md:642-647]()

### 3. Knowledge Interaction

Knowledge Interaction enables dynamic knowledge interchange and feedback to achieve tool-based learning and multi-agent collaboration, addressing the problem of embodied cognition in LLMs.

#### Key Features:

- Tool Learning: Enables models to learn to use external tools
- Multi-agent Collaboration: Facilitates cooperation between multiple AI agents
- Dynamic Feedback: Incorporates real-time feedback into the knowledge process

#### KnowLM-Tool Dataset:

KnowLM provides a specialized dataset for tool learning called KnowLM-Tool, consisting of 38,241 English examples based on the paper "Making Language Models Better Tool Learners with Execution Feedback."

Sources: [README.md:77](), [README.md:44-46]()

### 4. Instruction Processing (EasyInstruct)

The EasyInstruct module provides a framework for processing and enhancing instructions for large language models.

```mermaid
flowchart LR
    subgraph "EasyInstruct Framework"
        IG["Instruction<br>Generation"]
        IS["Instruction<br>Selection"]
        IP["Instruction<br>Prompting"]
    end
    
    Data["Raw Data/Topics"] --> IG
    IG --> |"Generated Instructions"| IS
    IS --> |"High-quality Instructions"| IP
    IP --> |"Formatted Prompts"| LLM["Language<br>Model"]
    
    style EasyInstruct fill:#f9f9f9,stroke:#333,stroke-width:2px
```

#### Example Usage:

```python
from easyinstruct import SelfInstructGenerator, GPTScoreSelector
from easyinstruct.utils.api import set_openai_key

# Set API key
set_openai_key("YOUR-KEY")

# Create instruction generator
generator = SelfInstructGenerator(num_instructions_to_generate=100)
generator.generate()

# Select high-quality instructions
selector = GPTScoreSelector()
selector.process()
```

Sources: [README.md:264-285]()

### 5. Hallucination Detection (EasyDetect)

EasyDetect is a module designed to identify hallucinations in large language model outputs. While specific implementation details aren't provided in the documentation, it serves as an important component for ensuring the factual accuracy of model outputs.

Sources: [README.md:24]()

## Integration with KnowLM Models

The knowledge enhancement technologies are integrated with different models in the KnowLM ecosystem:

```mermaid
graph TD
    subgraph "Knowledge Enhancement Integration"
        KP["Knowledge Prompting"]
        KE["Knowledge Editing<br>(EasyEdit)"]
        KI["Knowledge Interaction"]
    end
    
    subgraph "KnowLM Models"
        Base["KnowLM-13B-Base"]
        ZhiXi["KnowLM-13B-ZhiXi"]
        IE["KnowLM-13B-IE"]
        OceanGPT["OceanGPT"]
        OneKE["OneKE"]
    end
    
    KP --> IE
    KP --> OneKE
    KE --> ZhiXi
    KI --> OceanGPT
    
    Base --> ZhiXi
    Base --> IE
    
    style KP fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KE fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### Information Extraction Example

The following example shows how knowledge enhancement can be applied to information extraction tasks using the KnowLM-13B-ZhiXi model:

```
Instruction: Extract all entities and their types from the text.
Input: Apple Inc. is planning to open a new store in Shanghai, China next month, according to CEO Tim Cook.

Output:
Entities:
- Apple Inc. (Organization)
- Shanghai (Location)
- China (Location)
- Tim Cook (Person)
- next month (Time)
```

To use KnowLM for information extraction tasks, refer to the prompts provided in [examples/ie_prompt.py]() or create your own custom prompts.

Sources: [README.md:262-263](), [README.md:461-470]()

## Knowledge Enhancement Datasets

KnowLM provides several specialized datasets to support knowledge enhancement:

| Dataset | Size | Purpose | Languages |
|---------|------|---------|-----------|
| KnowLM-CR | 202,333 examples | Chain-of-Thought & Reasoning | Chinese, English |
| KnowLM-Tool | 38,241 examples | Tool Learning | English |
| InstructIE | 364,076 examples | Information Extraction | Chinese, English |
| IEPile | 2,000,000+ examples | Information Extraction | Chinese, English |

Sources: [README.md:41-47]()

## Comparing with ChatGPT

KnowLM's knowledge enhancement capabilities lead to more accurate and comprehensive extraction results compared to other large models like ChatGPT, particularly in information extraction tasks:

![Information Extraction Comparison with ChatGPT]

Sources: [README.md:480-486]()

## Getting Started with Knowledge Enhancement

To use the Knowledge Enhancement features of KnowLM:

1. **For Knowledge Editing**:
   - See the [English Tutorial on Knowledge Editing](./pdf/Knowledge_Editing.pdf)
   - Follow the example code in the Model Editing section [README.md:285-309]()

2. **For Knowledge Interaction**:
   - See the [English Tutorial on Knowledge Interaction](./pdf/Knowledge_Interaction.pdf)

3. **For Information Extraction**:
   - Use the prompts in [examples/ie_prompt.py]()
   - Try the example command:
   ```
   python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_ie_cases
   ```

Sources: [README.md:76-77](), [README.md:120-141]()

## Future Developments

The KnowLM team continues to enhance the Knowledge Enhancement capabilities:

- Improving the EasyDetect module for better hallucination detection
- Expanding the RAG (Retrieval-Augmented Generation) knowledge augmentation module
- Adding support for multi-turn conversations
- Enhancing model editing through full tuning rather than just LoRA

Sources: [README.md:715-740]()

---

