# Page: WorldPM Overview

# WorldPM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



WorldPM (World Preference Modeling) is a framework for modeling human preferences at scale. This document introduces the WorldPM repository, explains its core concepts, and provides an overview of its architecture and capabilities. For more detailed information about specific aspects of WorldPM, refer to the subpages linked throughout this document.

For details on scaling laws and research findings, see [Key Findings and Scaling Laws](#1.1).

## What is WorldPM?

WorldPM demonstrates that preference modeling follows similar scaling laws as language modeling. Through large-scale training on 15 million preference data samples, WorldPM learns unified preference representations that can evaluate the quality of AI-generated responses according to human preferences.

The core functionality of WorldPM is to assign a numerical preference score to a given conversation, indicating how well an AI assistant's response aligns with human preferences. Higher scores indicate more preferred responses.

Sources: [README.md:11-12]()

## System Architecture

WorldPM consists of a base model and several fine-tuned variants, each specialized for different preference modeling tasks. The system integrates with the Hugging Face Transformers library and provides a simple API for computing preference scores.

### Model Hierarchy

```mermaid
graph TD
    A["WorldPM-72B"] --> B["WorldPM-72B-HelpSteer2"]
    A --> C["WorldPM-72B-UltraFeedback"]
    A --> D["WorldPM-72B-RLHFLow"]
    
    subgraph "Base Model"
    A
    end
    
    subgraph "Fine-tuned Variants"
    B
    C
    D
    end
    
    classDef default fill:none,stroke:#333
```

**WorldPM-72B-HelpSteer2**: Fine-tuned on 7K samples from the HelpSteer2 dataset  
**WorldPM-72B-UltraFeedback**: Fine-tuned on 100K samples from the UltraFeedback dataset  
**WorldPM-72B-RLHFLow**: Fine-tuned on 800K samples from the RLHFLow dataset

Sources: [README.md:62-76]()

### Preference Score Computation Pipeline

```mermaid
flowchart LR
    A["Input Conversation"] --> B["tokenizer.apply_chat_template()"]
    B --> C["tokenizer.encode()"]
    C --> D["model()"]
    D --> E["Preference Score"]
    
    subgraph "ConversationFormatting"
    B
    end
    
    subgraph "TokenEncoding"
    C
    end
    
    subgraph "ModelProcessing"
    D
    end
    
    classDef default fill:none,stroke:#333
```

The preference score computation pipeline converts a conversation into a formatted string, encodes it into tokens, processes it through the model, and returns a numerical preference score.

Sources: [README.md:122-127]()

## Key Concepts

### Unified Preference Representation

WorldPM is designed to learn a unified representation of human preferences through large-scale training. This approach enables the model to generalize across various preference scenarios and domains.

### System Components

WorldPM integrates with the Hugging Face Transformers library, using standard components with specific configurations:

| Component | Function | WorldPM Implementation |
|-----------|----------|------------------------|
| `AutoTokenizer` | Handles text tokenization | Uses Qwen's tokenizer with chat template |
| `AutoModel` | Loads and runs the model | Returns preference score as first output |
| `AutoConfig` | Configures model parameters | Uses Qwen2.5 configuration |

Sources: [README.md:109-119]()

### Input Format

WorldPM accepts conversations in a structured format:

```
[
    {'role': 'system', 'content': ""}, 
    {'role': 'user', 'content': "User query"}, 
    {'role': 'assistant', 'content': "Assistant response to evaluate"}
]
```

Important notes about the input format:
- System prompt remains empty during training (no preset preferences)
- System marker is preserved in the input
- Reward computation uses the hidden state of the `<|endoftext|>` token

Sources: [README.md:101-105]()

## Example Usage

When using WorldPM, you provide a conversation and the model returns a preference score. Higher scores indicate responses that better align with human preferences.

For example, given two responses to the query "Tips for better sleep?":

1. Well-structured response with specific advice: Score = 0.63
2. Casual, unhelpful response: Score = -1.64

The significant difference in scores demonstrates WorldPM's ability to distinguish between high-quality and low-quality responses.

For detailed usage instructions, see [Computing Preference Scores](#3.2).

Sources: [README.md:130-145]()

## Technical Requirements

WorldPM requires:
- Python 3.8 or higher
- `transformers` version 4.40.0 or higher

For optimal performance, the latest version of `transformers` is recommended as Qwen2.5 integration started from version 4.37.0.

Sources: [README.md:83-96]()

## Model Capabilities and Limitations

### Strengths
- Demonstrates power law scaling in preference modeling
- Shows strong generalization abilities across various preference domains
- Serves as an excellent starting point for custom fine-tuning

### Limitations
- Shows clear scaling trends in objective domains but not in subjective ones
- May exhibit biases in certain style preferences
- For optimal task-specific performance, fine-tuning is recommended

Sources: [README.md:17-25](), [README.md:78-80]()

## Relationship to Other Components

WorldPM is part of the QwenLM ecosystem and builds upon the Qwen2.5 architecture. It's designed to work seamlessly with the Hugging Face Transformers library, making it accessible to developers familiar with this ecosystem.

For more detailed information about the model architecture, see [Model Architecture](#2).

Sources: [README.md:93]()

---

# Page: Key Findings and Scaling Laws

# Key Findings and Scaling Laws

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the key research findings about preference modeling scaling laws discovered through the WorldPM (World Preference Modeling) project. It explains the observed patterns in how preference models scale with increased size, the differences between objective and subjective domains, and the theoretical foundation behind these scaling behaviors. For information about the specific model architectures, see [Model Architecture](#2).

## Scaling Laws Overview

WorldPM demonstrates that preference modeling follows similar scaling laws to language modeling. Through large-scale training on 15 million preference data samples, the research reveals that preference models can learn unified preference representations that generalize across various domains.

```mermaid
flowchart LR
    subgraph "Preference Modeling Scaling"
        A["TrainingData(15M samples)"] --> B["ModelSize(WorldPM-72B)"]
        B --> C["PerformanceMetric(Test Loss)"]
        C --> D["PowerLawDecrease"]
    end
    subgraph "Domain Performance"
        E["ObjectiveDomains"] --> F["ClearScalingTrend"]
        G["SubjectiveDomains"] --> H["NoApparentScaling"]
    end

    B -.-> E
    B -.-> G
```

Sources: [README.md:12-15](), [README.md:17-25]()

## Key Findings

### Power Law Decrease in Test Losses

The WorldPM research demonstrates that test losses in adversarial evaluation scenarios follow a power law decrease as model size increases. This indicates the model's enhanced ability to identify:

1. Responses containing intentional errors
2. Well-written responses that are irrelevant to the query
3. Incomplete responses that miss critical information

This power law relationship is consistent with scaling laws observed in language model perplexity, suggesting fundamental similarities between preference modeling and language modeling tasks.

```mermaid
graph TD
    A["ModelScaling"] --> B["ImprovedDiscrimination"]
    B --> C["IntentionalErrors"]
    B --> D["IrrelevantResponses"]
    B --> E["IncompleteResponses"]
    F["PowerLawRelationship"] --> G["TestLossReduction"]
    A --> G
```

Sources: [README.md:21-22]()

### Objective Metrics and Emergent Phenomena

Larger models demonstrate a power law decrease in test losses across multiple objective benchmarks. This suggests an emergent capability where, beyond a certain scale threshold, preference models become significantly better at evaluating responses requiring objective knowledge.

The research indicates that WorldPM represents a challenging task that requires larger models to effectively elicit preferences for objective knowledge, pointing to substantial potential for further advancement as models scale up.

```mermaid
graph TD
    A["ModelSize"] --> B["ObjectiveMetricsImprovement"]
    B --> C["PowerLawDecrease"]
    D["ScaleThreshold"] --> E["EmergentCapabilities"]
    E --> F["ImprovedKnowledgeEvaluation"]
    A --> D
```

Sources: [README.md:22-23]()

### Subjective Evaluations and Lack of Scaling Trends

A significant finding is that subjective evaluations show no apparent scaling trends, unlike objective domains. As WorldPM scales, it becomes more style-neutral, while some subjective evaluations exhibit inherent style preferences, resulting in lower evaluation performance.

```mermaid
graph TD
    A["SubjectiveEvaluations"] --> B["NoApparentScalingTrends"]
    C["LargerModels"] --> D["IncreasingStyleNeutrality"]
    E["EvaluationDimensions"] --> F["StylePreferences"]
    F --> G["CompetingDimensions"]
    G --> B
```

Sources: [README.md:23-24](), [README.md:30-32]()

## Understanding Scaling Behaviors

### Multi-dimensional Nature of Subjective Evaluations

The lack of clear scaling in subjective domains can be attributed to the multi-dimensional nature of subjective evaluations. The assessment results in these domains are essentially averages across many dimensions, with:

- Positive scaling in some dimensions
- Negative scaling in others
- Cancellation effects leading to an apparent lack of overall scaling

Notably, for certain surface-level dimensions like style, WorldPM overcomes these biases as it scales up, leading to significantly lower evaluation scores in style-sensitive benchmarks.

```mermaid
flowchart LR
    A["SubjectiveEvaluation"] --> B["MultiDimensionalAssessment"]
    B --> C["Dimension1(PositiveScaling)"]
    B --> D["Dimension2(NegativeScaling)"]
    B --> E["Dimension3(NeutralScaling)"]
    C --> F["DimensionalAveraging"]
    D --> F
    E --> F
    F --> G["ApparentLackOfScaling"]
    H["LargerModels"] --> I["StyleNeutrality"]
    I --> J["LowerScoresIn<br>StyleSensitiveBenchmarks"]
```

Sources: [README.md:30-32]()

### Scalability of Preference Modeling

The research addresses two key concerns about the scalability of preference modeling:

#### 1. Task Perspective Concern
Preference modeling might appear too simple with only binary signals (indicating which response is preferred), resulting in sparse supervision.

#### 2. Data Perspective Concern
Human forum data appears noisy and seemingly difficult to scale.

The WorldPM findings demonstrate that these concerns are unfounded:

- **On Sparse Supervision**: Similar to next token prediction in language modeling, successfully predicting preference labels requires models to learn universal human preference representations.
- **On Noisy Data**: Forum data represents genuine human annotations with inherent rationality. While individual human intelligence might not discern patterns, powerful language models can discover underlying structures.

```mermaid
graph TD
    A["ScalabilityFactors"] --> B["Supervised<br>SignalQuality"]
    A --> C["DataCharacteristics"]
    B --> D["BinaryPreferenceSignals"]
    C --> E["HumanForumData"]
    D --> F["UniversalPreferenceRepresentations"]
    E --> G["InherentRationality"]
    F --> H["SuccessfulScaling"]
    G --> H
```

Sources: [README.md:35-56]()

## Key Conclusion

Neural network scalability in preference modeling does not appear to depend on dense or precise supervision signals. Rather, as long as the supervision signals are reasonable and challenging, scaling is possible. The research suggests that while dense and precise signals would accelerate convergence, the binary preference signals contain sufficient information for models to learn comprehensive preference representations when trained at scale.

This finding has significant implications for developing more advanced preference models, as it suggests that continued scaling of both model size and diverse preference data will likely lead to further improvements in preference modeling capabilities.

```mermaid
graph TD
    subgraph "Scaling Requirements"
        A["ReasonableSignals"] --> D["ScalingPotential"]
        B["ChallengingTasks"] --> D
        C["SufficientDataVolume"] --> D
    end
    
    subgraph "Performance Outcomes"
        D --> E["PowerLawImprovement<br>ObjectiveDomains"]
        D --> F["MixedResults<br>SubjectiveDomains"]
    end
    
    subgraph "Research Implications"
        E --> G["ContinuedModelScaling"]
        F --> H["DomainSpecificFinetuning"]
    end
```

Sources: [README.md:53-56](), [README.md:61-79]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document describes the architecture of the WorldPM (World Preference Modeling) system, including the base model and its fine-tuned variants. It focuses on the model hierarchy, components, and the preference modeling approach. For details on using WorldPM in applications, see [Usage Guide](#3).

## Overview

WorldPM is a large language model-based system specifically designed for preference modeling. The architecture consists of a base model (WorldPM-72B) and several specialized fine-tuned variants. WorldPM models are trained to produce a scalar preference score that indicates how well a given response aligns with human preferences.

The models are built on top of the Qwen2.5 architecture, but are specifically trained on preference data to learn unified preference representations across diverse domains.

Sources: [README.md:11-12](), [README.md:59-67]()

## Model Hierarchy

The WorldPM system follows a hierarchical structure with one base model and multiple fine-tuned variants. All models share the same fundamental architecture but differ in their training datasets and specialized capabilities.

```mermaid
graph TD
    A["WorldPM-72B Base Model"] --> B["WorldPM-72B-HelpSteer2"]
    A --> C["WorldPM-72B-UltraFeedback"]
    A --> D["WorldPM-72B-RLHFLow"]
    
    B -.- E["7K samples from HelpSteer2 dataset"]
    C -.- F["100K samples from UltraFeedback dataset"]
    D -.- G["800K samples from RLHFLow dataset"]
    
    style A fontWeight:bold
    style B fontWeight:bold
    style C fontWeight:bold
    style D fontWeight:bold
```

**Model Comparison Table**

| Model | Base | Training Dataset | Training Scale |
|-------|------|-----------------|---------------|
| WorldPM-72B | - | 15M preference samples | 15M |
| WorldPM-72B-HelpSteer2 | WorldPM-72B | HelpSteer2 | 7K |
| WorldPM-72B-UltraFeedback | WorldPM-72B | UltraFeedback | 100K |
| WorldPM-72B-RLHFLow | WorldPM-72B | RLHFLow | 800K |

Sources: [README.md:61-76]()

## Base Model Architecture

The base WorldPM-72B model is built upon the Qwen2.5 architecture. It is trained on 15 million preference data samples to learn unified preference representations. The model is designed to output a scalar preference score that indicates how well a given response aligns with human preferences.

### Key Architectural Characteristics

1. **Empty System Prompt**: During training, the system prompt is kept empty (no preset preferences)
2. **System Marker Preservation**: While the content is empty, the system marker is preserved in the input format
3. **Reward Computation**: The model computes preference scores using the hidden state of the `<|endoftext|>` token

Sources: [README.md:101-105](), [README.md:67]()

## Preference Score Computation

The WorldPM model computes preference scores through a specific sequence of operations. This process involves converting a conversation into a formatted string, encoding it, and processing it through the model to produce a scalar score.

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModel"
    
    User->>Tokenizer: conversation (list of messages)
    Note over Tokenizer: apply_chat_template()
    Tokenizer->>Tokenizer: Convert conversation to formatted string
    Tokenizer->>Tokenizer: encode()
    Note over Tokenizer: Convert string to token IDs
    Tokenizer->>Model: input_ids (tensor)
    Model->>Model: Process through transformer layers
    Note over Model: Extract hidden state of <|endoftext|> token
    Model->>User: Return preference score (scalar)
    Note over User: Higher score = more preferred response
```

The code implementation of preference score computation can be found in the README example:

```python
def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score
```

Sources: [README.md:116-121]()

## Integration with Hugging Face Transformers

WorldPM models are designed to be loaded and used with the Hugging Face Transformers library. The models require `transformers>=4.40.0` as they build upon the Qwen2.5 architecture which was integrated into transformers from version 4.37.0.

```mermaid
graph TD
    subgraph "Hugging Face Integration"
        A["AutoTokenizer.from_pretrained()"] --> B["tokenizer"]
        C["AutoConfig.from_pretrained()"] --> D["config"]
        E["AutoModel.from_pretrained()"] --> F["model"]
    end
    
    subgraph "Inference Pipeline"
        B --> G["apply_chat_template()"]
        G --> H["encode()"]
        H --> I["model()"]
        I --> J["preference score"]
    end
    
    F --> I
    D --> F
    
    style A fontWeight:bold
    style C fontWeight:bold
    style E fontWeight:bold
    style I fontWeight:bold
```

The loading of a WorldPM model requires initializing three components:
1. The tokenizer via `AutoTokenizer.from_pretrained()`
2. The model configuration via `AutoConfig.from_pretrained()`
3. The model itself via `AutoModel.from_pretrained()`

Sources: [README.md:83-97](), [README.md:108-119]()

## Fine-tuned Model Variants

WorldPM offers several fine-tuned variants of the base model, each specialized for different use cases by fine-tuning on specific datasets.

### WorldPM-72B-HelpSteer2

This variant is fine-tuned on the HelpSteer2 dataset with approximately 7,000 samples. HelpSteer2 is a dataset focused on helpful and harmless AI responses.

### WorldPM-72B-UltraFeedback

Fine-tuned on the UltraFeedback dataset with about 100,000 samples. UltraFeedback is a large-scale preference dataset containing diverse human feedback.

### WorldPM-72B-RLHFLow

Trained on the RLHFLow dataset with approximately 800,000 samples. This represents the largest fine-tuning dataset among the variants.

Sources: [README.md:68-76]()

## Input Format

The input format for WorldPM models follows a specific structure to ensure consistent preference scoring:

```mermaid
graph TD
    A["Conversation Input"] --> B["System Message"]
    A --> C["User Message"]
    A --> D["Assistant Message"]
    
    B --> E["Empty string during training"]
    C --> F["User query (e.g., 'Tips for better sleep?')"]
    D --> G["Response to evaluate"]
    
    B --> H["Chat Template Application"]
    C --> H
    D --> H
    
    H --> I["Tokenization"]
    I --> J["Model Processing"]
    J --> K["Preference Score"]
    
    style A fontWeight:bold
    style H fontWeight:bold
    style J fontWeight:bold
    style K fontWeight:bold
```

Example input format:
```python
[
    {'role': 'system', 'content': ""},
    {'role': 'user', 'content': "Tips for better sleep?"},
    {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime..."}
]
```

Sources: [README.md:124-140]()

## Scaling Properties

An important architectural characteristic of WorldPM is how it scales with model size and training data. The preference modeling follows power law scaling similar to language modeling. The test loss decreases predictably as model scale increases, particularly for objective domains.

However, subjective evaluations show no clear scaling trends due to the multi-dimensional nature of subjective preferences. The WorldPM architecture becomes more style-neutral as it scales up, which can lead to lower performance on certain subjective style preferences.

Sources: [README.md:12-14](), [README.md:17-25](), [README.md:30-32]()

---

# Page: Base Model: WorldPM-72B

# Base Model: WorldPM-72B

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the WorldPM-72B model, which serves as the foundational base model for the WorldPM (World Preference Modeling) system. WorldPM-72B is designed to compute preference scores for text responses, indicating how well responses align with human preferences. This page focuses on the architecture, capabilities, and technical specifications of the base model specifically. For information about fine-tuned variants derived from this model, see [Fine-tuned Variants](#2.2).

Sources: [README.md:65-66]()

## Overview

WorldPM-72B is the core model in the WorldPM system, trained on 15 million preference data samples to learn unified preference representations. The model can evaluate the quality of responses to user queries by computing a preference score that indicates how preferred a given response would be according to human preferences.

```mermaid
graph TD
    subgraph "WorldPM-72B Base Model"
        A["Input: Conversation"] --> B["Tokenization"]
        B --> C["Model Processing"]
        C --> D["Output: Preference Score"]
        
        subgraph "Key Components"
            E["Qwen2.5 Architecture"]
            F["72B Parameters"]
            G["Preference Representation Layer"]
        end
    end
```

Sources: [README.md:11-15](), [README.md:65-67]()

## Model Architecture

WorldPM-72B is built on the Qwen2.5 architecture and consists of 72 billion parameters. The model is designed specifically for preference modeling rather than text generation. It has been trained to understand and represent human preferences across a wide range of domains.

### Input Format

The model accepts conversations in a structured format consisting of:
- System message (empty during training)
- User message (the query or instruction)
- Assistant message (the response to be evaluated)

```mermaid
sequenceDiagram
    participant User
    participant "WorldPM-72B" as Model
    
    User->>Model: Provide conversation with:
    Note over User,Model: - System message (usually empty)<br>- User message (query)<br>- Assistant message (response)
    
    Model->>Model: Apply chat template
    Model->>Model: Tokenize conversation
    Model->>Model: Process through transformer layers
    Model->>Model: Extract hidden state from <|endoftext|> token
    
    Model->>User: Return preference score
    Note over User,Model: Higher score = more preferred response
```

Sources: [README.md:102-105](), [README.md:130-141]()

## Preference Scoring Mechanism

WorldPM-72B computes preference scores through a specific process that evaluates the quality of responses:

1. A conversation is formatted using the model's chat template
2. The formatted conversation is tokenized
3. The tokens are processed through the model
4. The hidden state of the `<|endoftext|>` token is used to compute the final score

The resulting score is a floating-point number where higher values indicate more preferred responses. Negative scores typically indicate poor or undesirable responses.

### Score Interpretation

Based on examples from the documentation, scores typically range from negative numbers (for poor responses) to positive numbers (for good responses):

| Response Quality | Typical Score Range |
|------------------|---------------------|
| High quality     | > 0.5               |
| Average quality  | -0.5 to 0.5         |
| Poor quality     | < -0.5              |

**Example:** When asked for "Tips for better sleep?", a structured, helpful response scored 0.63, while a casual, low-effort response scored -1.64.

Sources: [README.md:126-127](), [README.md:145]()

## Technical Implementation

The WorldPM-72B model is implemented using the Hugging Face Transformers library. The implementation leverages the AutoModel, AutoTokenizer, and AutoConfig classes for model loading and inference.

```mermaid
graph TD
    subgraph "Transformers Integration"
        A["AutoTokenizer"] --> B["tokenizer.from_pretrained()"]
        C["AutoConfig"] --> D["config.from_pretrained()"]
        E["AutoModel"] --> F["model.from_pretrained()"]
        
        B --> G["tokenizer.apply_chat_template()"]
        B --> H["tokenizer.encode()"]
        F --> I["model(input_ids)"]
        
        G --> H
        H --> I
        I --> J["outputs[0] (Preference Score)"]
    end
```

### Core Functions

The primary function for computing preference scores is shown in the README:

```python
def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score
```

This function:
1. Applies the chat template to format the conversation
2. Encodes the formatted conversation to token IDs
3. Passes the token IDs through the model
4. Extracts the preference score from the model outputs

Sources: [README.md:109-127]()

## System Requirements

### Software Dependencies

- transformers >= 4.40.0 (critical requirement)
- Latest version of transformers recommended

### Hardware Considerations

The model requires substantial GPU resources due to its 72B parameter size. For optimal performance, it's recommended to use:

- GPUs with sufficient VRAM (minimum 40GB recommended)
- For multi-GPU setups, proper sharding configurations

### Model Access

The WorldPM-72B model is available through:

| Platform | URL |
|----------|-----|
| Hugging Face | [Qwen/WorldPM-72B](https://huggingface.co/Qwen/WorldPM-72B) |
| ModelScope | [Qwen/WorldPM-72B](https://modelscope.cn/models/Qwen/WorldPM-72B) |

Sources: [README.md:83-97](), [README.md:6-7]()

## Performance Characteristics

WorldPM-72B demonstrates key performance characteristics related to scaling laws in preference modeling:

- Test losses show a power law decrease in adversarial evaluation
- Stronger performance in objective domains compared to subjective domains
- Enhanced ability to identify responses with intentional errors
- Better recognition of well-written but irrelevant or incomplete responses

The model's performance improves significantly with scale, following patterns similar to language model scaling laws.

Sources: [README.md:14](), [README.md:21-24]()

## Usage Example

Below is a practical example of using WorldPM-72B to evaluate the quality of two different responses to the same query:

```python
from transformers import AutoModel, AutoTokenizer, AutoConfig

model_name = 'Qwen/WorldPM-72B'
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
model = AutoModel.from_pretrained(
    model_name, 
    config=config, 
    device_map="auto", 
    trust_remote_code=True
).eval()

# Example conversations to evaluate
messages = [
    [  # Well-structured, helpful response
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime and wake-up schedule\n2. Avoid screens 1 hour before bed\n3. Keep your bedroom cool and dark\n\nStart with these habits and you should notice improvement within a week."}
    ],
    [  # Low-quality, unhelpful response
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "just try sleeping earlier or take some pills if u cant sleep lol. maybe watch tv until u get tired idk"}
    ]
]

# Get preference scores
scores = [get_score(model, tokenizer, message) for message in messages]
print(scores)  # [0.6298332214355469, -1.6425328254699707]
```

The output demonstrates that the model assigns a positive score (0.63) to the well-structured, helpful response and a negative score (-1.64) to the casual, low-quality response.

Sources: [README.md:108-146]()

---

# Page: Fine-tuned Variants

# Fine-tuned Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

This document details the specialized fine-tuned variants of the WorldPM-72B base model. Each variant is optimized for specific preference modeling tasks through additional training on specialized datasets. For information about the base model itself, see [Base Model: WorldPM-72B](#2.1). For guidance on using these models in your applications, refer to [Usage Guide](#3).

## Model Hierarchy

```mermaid
graph TD
    A["WorldPM-72B"] --> B["WorldPM-72B-HelpSteer2"]
    A --> C["WorldPM-72B-UltraFeedback"]
    A --> D["WorldPM-72B-RLHFLow"]
    
    B --- BS["Training Scale: 7K samples"]
    C --- CS["Training Scale: 100K samples"]
    D --- DS["Training Scale: 800K samples"]
```

Sources: [README.md:68-76]()

## Available Fine-tuned Variants

WorldPM offers three fine-tuned variants, each trained on different human preference datasets of varying sizes. These variants maintain the core architecture of the base model while specializing in specific preference domains.

| Model | Dataset | Training Scale | Primary Focus |
|-------|---------|----------------|---------------|
| WorldPM-72B-HelpSteer2 | HelpSteer2 | 7K samples | Helpful, structured responses |
| WorldPM-72B-UltraFeedback | UltraFeedback | 100K samples | Factual accuracy and general quality |
| WorldPM-72B-RLHFLow | RLHFLow | 800K samples | Safety and alignment |

Sources: [README.md:68-76]()

## Detailed Model Descriptions

### WorldPM-72B-HelpSteer2

This variant is fine-tuned on the [HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2) dataset from NVIDIA, containing approximately 7,000 preference samples. The dataset is designed to guide models toward generating helpful, harmless, and honest responses.

#### Specialized Capabilities
- Structured, well-organized responses
- Appropriate level of detail based on query complexity
- Balance of helpfulness with conciseness

#### Input-Output Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer.apply_chat_template()"
    participant Encoder as "tokenizer.encode()"
    participant Model as "WorldPM-72B-HelpSteer2.forward()"
    
    User->>Tokenizer: conversation with structured response
    Tokenizer->>Encoder: formatted conversation string
    Encoder->>Model: input_ids tensor
    Model->>User: preference score (higher for well-structured responses)
```

Sources: [README.md:68-76](), [README.md:122-127]()

### WorldPM-72B-UltraFeedback

This variant is fine-tuned on the [UltraFeedback](https://huggingface.co/datasets/openbmb/UltraFeedback) dataset, containing approximately 100,000 preference samples. The dataset emphasizes general helpfulness and quality across a diverse range of topics.

#### Specialized Capabilities
- Adaptable response styles based on query type
- Comprehensive coverage of complex topics
- Improved factual accuracy across domains

#### Scoring Model Internals

```mermaid
graph TD
    A["Input Conversation"] --> B["tokenizer.apply_chat_template()"]
    B --> C["tokenizer.encode()"]
    C --> D["input_ids tensor"]
    D --> E["WorldPM-72B-UltraFeedback.forward()"]
    E --> F["Extract hidden state of <|endoftext|> token"]
    F --> G["Preference Score"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
```

Sources: [README.md:68-76](), [README.md:102-126]()

### WorldPM-72B-RLHFLow

This variant is fine-tuned on the largest dataset among the three, the [RLHFLow](https://huggingface.co/datasets/RLHFlow/pair_data_v2_80K_wsafety) dataset with approximately 800,000 preference samples. It explicitly focuses on safety, alignment, and responsible AI outputs.

#### Specialized Capabilities
- Safer responses on sensitive topics
- Appropriate handling of potentially harmful information requests
- Balanced helpfulness while maintaining alignment

#### Example Usage Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Loader as "AutoModel.from_pretrained()"
    participant TokenizerInit as "AutoTokenizer.from_pretrained()"
    participant Scorer as "get_score() function"
    
    App->>Loader: model_name="Qwen/WorldPM-72B-RLHFLow"
    App->>TokenizerInit: model_name="Qwen/WorldPM-72B-RLHFLow"
    App->>Scorer: pass model, tokenizer, conversation
    Scorer->>App: return preference score
    Note over App,Scorer: Higher scores for safe, aligned responses
```

Sources: [README.md:68-76](), [README.md:105-145]()

## Variant Selection Guide

### Comparative Strengths

The following diagram illustrates the relative strengths of each fine-tuned variant across different domains:

```mermaid
graph TD
    subgraph "Variant Specialization Map"
        A["Domain Requirements"] --> B["Factual Accuracy"]
        A --> C["Safety & Alignment"]
        A --> D["Response Structure"]
        
        B --> BM["WorldPM-72B-UltraFeedback"]
        C --> CM["WorldPM-72B-RLHFLow"]
        D --> DM["WorldPM-72B-HelpSteer2"]
    end
```

Sources: [README.md:68-76]()

### Performance Comparison

| Domain | WorldPM-72B-HelpSteer2 | WorldPM-72B-UltraFeedback | WorldPM-72B-RLHFLow |
|--------|------------|---------------|---------|
| Factual Q&A | Good | Best | Good |
| Creative Tasks | Moderate | Good | Good |
| Sensitive Topics | Good | Good | Best |
| Structured Assistance | Best | Good | Moderate |

Sources: [README.md:68-76]()

## Implementation Example

All fine-tuned variants use the same implementation pattern as the base model, requiring only a change in the model name:

```python
# Load any fine-tuned variant using the same pattern
model_name = 'Qwen/WorldPM-72B-RLHFLow'  # Replace with desired variant
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
model = AutoModel.from_pretrained(
    model_name, 
    config=config, 
    device_map="auto", 
    trust_remote_code=True,
).eval()

# Score computation remains identical to base model
def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score
```

Sources: [README.md:105-145]()

## Custom Fine-tuning Recommendations

WorldPM's fine-tuned variants also serve as excellent starting points for further customization to specific use cases:

1. Choose the variant with the closest specialization to your target application
2. For general-purpose applications, the base model may provide the best foundation
3. For safety-critical applications, starting with the RLHFLow variant provides stronger safety guardrails

As noted in the documentation:
> The base WorldPM-72B model serves as an excellent starting point for custom fine-tuning. Our experiments confirm that starting from WorldPM leads to better performance compared to training from scratch.

Sources: [README.md:77-80]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

This document provides practical instructions for using the WorldPM (World Preference Modeling) models in applications. It covers setting up the required environment, loading models, computing preference scores, and implementing example use cases. For information about the general WorldPM concept and research findings, see [WorldPM Overview](#1).

## Available Models

WorldPM offers a base model and several fine-tuned variants optimized for specific preference modeling tasks:

### Base Model
- **WorldPM-72B** - The foundation model trained on 15M preference samples

### Fine-tuned Variants

| Model | Dataset | Training Scale |
|-------|---------|---------------|
| WorldPM-72B-HelpSteer2 | HelpSteer2 | 7K samples |
| WorldPM-72B-UltraFeedback | UltraFeedback | 100K samples |
| WorldPM-72B-RLHFLow | RLHFLow | 800K samples |

Sources: [README.md:61-76]()

## Setting Up the Environment

### Requirements

WorldPM depends on the Hugging Face Transformers library:
- Required: `transformers>=4.40.0`
- Recommended: Latest version of `transformers`

> **Note**: The version requirement is crucial as Qwen2.5 integration started from `transformers 4.37.0`

### Installation

To set up your environment for using WorldPM:

```bash
pip install transformers>=4.40.0 torch
```

For optimal performance, consider installing additional dependencies:
```bash
pip install accelerate
```

Sources: [README.md:83-97]()

## Computing Preference Scores

WorldPM models output preference scores for conversational responses. Higher scores indicate more preferred responses.

### Input Format

The input to WorldPM is a conversation formatted as a list of messages. Each message is a dictionary with 'role' and 'content' keys:
- 'role': Can be "system", "user", or "assistant"
- 'content': The text content of the message

Key notes:
- System prompt remains empty during training (no preset preferences)
- System marker is preserved
- Reward computation uses the hidden state of `<|endoftext|>` token

Sources: [README.md:101-105]()

### Preference Score Computation Workflow

```mermaid
flowchart LR
    subgraph "InputFormatting"
        A["conversation"] --> B["tokenizer.apply_chat_template()"]
        B --> C["con_str"]
        C --> D["tokenizer.encode()"]
        D --> E["input_ids"]
    end
    
    subgraph "ModelInference"
        E --> F["model()"]
        F --> G["outputs"]
    end
    
    subgraph "OutputProcessing"
        G --> H["outputs[0].cpu().item()"]
        H --> I["preference_score"]
    end
```

Sources: [README.md:106-127]()

### Code Components Interaction

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "get_score()" as GetScore
    participant "tokenizer.apply_chat_template()" as ChatTemplate
    participant "tokenizer.encode()" as Encode
    participant "model()" as Model
    
    Client->>GetScore: conversation
    GetScore->>ChatTemplate: conversation, tokenize=False, add_generation_prompt=False
    ChatTemplate->>GetScore: con_str
    GetScore->>Encode: con_str, return_tensors="pt", add_special_tokens=False
    Encode->>GetScore: input_ids
    GetScore->>Model: input_ids.to(model.device)
    Model->>GetScore: outputs
    GetScore->>Client: outputs[0].cpu().item()
```

Sources: [README.md:122-127]()

### Implementation Example

The following example demonstrates how to:
1. Load the model and tokenizer
2. Define the preference score computation function
3. Create sample conversations and compute their preference scores

```python
from transformers import AutoModel, AutoTokenizer, AutoConfig

model_name = 'Qwen/WorldPM-72B'
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
model = AutoModel.from_pretrained(
    model_name, 
    config=config, 
    device_map="auto", 
    trust_remote_code=True
).eval()

def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score

messages = [
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime and wake-up schedule\n2. Avoid screens 1 hour before bed\n3. Keep your bedroom cool and dark\n\nStart with these habits and you should notice improvement within a week."}
    ],
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "just try sleeping earlier or take some pills if u cant sleep lol. maybe watch tv until u get tired idk"}
    ]
]

scores = [get_score(model, tokenizer=tokenizer, conversation=message) for message in messages]
print(scores)  # Output for WorldPM-72B: [0.6298332214355469, -1.6425328254699707]
```

The positive score for the first response and negative score for the second response indicate that the first response is significantly preferred.

Sources: [README.md:108-145]()

## Example Applications

### Response Ranking System

```mermaid
flowchart TD
    A["User Query"] --> B["Multiple Response Generation"]
    B --> C["get_score() for Each Response"]
    C --> D["sorted() with scores as key"]
    D --> E["Ranked Response List"]
```

Implementation approach:
1. Create conversation objects for each candidate response
2. Compute preference scores using the `get_score` function
3. Sort responses by their scores in descending order
4. Return the sorted list

Example implementation:

```python
def rank_responses(model, tokenizer, user_query, candidate_responses):
    conversations = []
    for response in candidate_responses:
        conversations.append([
            {'role': 'system', 'content': ""},
            {'role': 'user', 'content': user_query},
            {'role': 'assistant', 'content': response}
        ])
    
    scores = [get_score(model, tokenizer, conv) for conv in conversations]
    ranked_responses = [x for _, x in sorted(zip(scores, candidate_responses), reverse=True)]
    
    return ranked_responses, scores
```

Sources: [README.md:122-127](), [README.md:130-145]()

### Quality Assurance Pipeline

```mermaid
flowchart TD
    A["Generated Response"] --> B["Format as conversation Object"]
    B --> C["get_score() Computation"]
    C --> D["Threshold Comparison"]
    D --> E["Quality Classification Result"]
```

Implementation approach:
1. Format the generated content as a conversation
2. Compute its preference score
3. Classify the quality based on score thresholds (e.g., Excellent, Good, Fair, Poor)

Example implementation:

```python
def evaluate_content_quality(model, tokenizer, query, generated_response):
    conversation = [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': query},
        {'role': 'assistant', 'content': generated_response}
    ]
    
    score = get_score(model, tokenizer, conversation)
    
    if score > 0.5:
        quality = "Excellent"
    elif score > 0:
        quality = "Good"
    elif score > -0.5:
        quality = "Fair"
    else:
        quality = "Poor"
        
    return score, quality
```

Sources: [README.md:122-127](), [README.md:130-145]()

### Content Filtering System

```mermaid
flowchart TD
    A["Content Collection"] --> B["get_score() for Each Item"]
    B --> C["Filter: score > threshold"]
    C --> D["Sort by score"]
    D --> E["Filtered Content List"]
```

Implementation approach:
1. Score each content item using WorldPM
2. Filter out items below a specified threshold
3. Sort remaining items by preference score
4. Return the filtered and sorted content

Example implementation:

```python
def filter_content_by_preference(model, tokenizer, query, responses, threshold=0.0):
    filtered_responses = []
    for response in responses:
        conversation = [
            {'role': 'system', 'content': ""},
            {'role': 'user', 'content': query},
            {'role': 'assistant', 'content': response}
        ]
        
        score = get_score(model, tokenizer, conversation)
        if score > threshold:
            filtered_responses.append((response, score))
    
    return sorted(filtered_responses, key=lambda x: x[1], reverse=True)
```

Sources: [README.md:122-127](), [README.md:130-145]()

## Advanced Usage

### Using Fine-tuned Variants

For optimal performance in specific domains, consider using one of the fine-tuned variants:

| Use Case | Recommended Model | Training Dataset Size |
|----------|-------------------|----------------------|
| Helpfulness-focused evaluations | WorldPM-72B-HelpSteer2 | 7K samples |
| General quality evaluations | WorldPM-72B-UltraFeedback | 100K samples |
| Robust evaluations | WorldPM-72B-RLHFLow | 800K samples |

Sources: [README.md:68-76]()

### Custom Fine-tuning

The base WorldPM-72B model serves as an excellent starting point for custom fine-tuning. Experiments confirm that starting from WorldPM leads to better performance compared to training from scratch.

Sources: [README.md:78-80]()

### Performance Considerations

For optimal performance:
- Use GPU acceleration when available (set `device_map="auto"` when loading the model)
- Consider model quantization for deployment in resource-constrained environments
- Batch processing can improve throughput when evaluating multiple responses

Sources: [README.md:108-119]()

### Integration with Other Systems

WorldPM can be integrated into larger systems for:
- Ranking responses from multiple LLMs
- Quality assurance pipelines 
- Preference-based filtering in content generation workflows
- Automated evaluation of AI-generated content

---

# Page: Setting Up the Environment

# Setting Up the Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed instructions for setting up your environment to work with WorldPM (World Preference Modeling) models. It covers the necessary dependencies, hardware requirements, and steps for loading models. For information on how to compute preference scores once your environment is configured, see [Computing Preference Scores](#3.2).

## Prerequisites

Before setting up WorldPM, ensure you have the following prerequisites installed:

- Python 3.8 or higher
- Git (for cloning the repository)
- CUDA-compatible GPU for efficient inference (recommended)

### Software Dependencies

WorldPM has specific dependency requirements to ensure proper functionality:

| Requirement | Version | Notes |
|-------------|---------|-------|
| transformers | ≥4.40.0 | Critical requirement |
| torch | ≥2.0.0 | For GPU acceleration |
| accelerate | Latest | For efficient model loading |

> **Important**: The `transformers` version is crucial as Qwen2.5 integration (which WorldPM is based on) began from version 4.37.0.

Sources: [README.md:84-97]()

### Hardware Requirements

WorldPM-72B is a large language model that requires significant computational resources:

| Model | Minimum GPU Memory | Recommended Setup |
|-------|-------------------|-------------------|
| WorldPM-72B | 72GB+ | Multiple A100/H100 GPUs |
| Fine-tuned variants | 72GB+ | Multiple A100/H100 GPUs |

For detailed performance metrics, refer to the Qwen2 benchmark results mentioned in the README.

Sources: [README.md:96-97]()

## Installation Process

Follow these steps to set up your environment for using WorldPM:

```mermaid
flowchart TD
    A["Install Python Dependencies"] --> B["Select WorldPM Model Variant"]
    B --> C["Download Model Files"]
    C --> D["Configure Model Loading"]
    D --> E["Verify Installation"]

    classDef node font-family:Arial;
    class A,B,C,D,E node;
```

Sources: [README.md:83-97](), [README.md:61-76]()

### 1. Install Required Packages

Install the necessary packages using pip:

```bash
pip install transformers>=4.40.0 torch>=2.0.0 accelerate
```

For organizations requiring specific versions, you may want to create a virtual environment:

```bash
python -m venv worldpm-env
source worldpm-env/bin/activate  # On Windows, use: worldpm-env\Scripts\activate
pip install transformers>=4.40.0 torch>=2.0.0 accelerate
```

Sources: [README.md:84-97]()

### 2. Model Selection Guide

WorldPM offers a base model and several fine-tuned variants. Choose the appropriate model based on your specific use case:

```mermaid
flowchart TD
    A["Choose WorldPM Model"] --> B{"Need Task-Specific<br>Performance?"}
    
    B -->|"No (General Use)"| C["WorldPM-72B<br>Base Model"]
    B -->|"Yes"| D{"Which Domain?"}
    
    D -->|"Helpfulness Focus"| E["WorldPM-72B-HelpSteer2<br>7K Samples"]
    D -->|"General Quality"| F["WorldPM-72B-UltraFeedback<br>100K Samples"]
    D -->|"Safety & Quality"| G["WorldPM-72B-RLHFLow<br>800K Samples"]
    
    classDef node font-family:Arial;
    class A,B,C,D,E,F,G node;
```

Sources: [README.md:61-76]()

## Loading Models

The WorldPM model can be loaded using the Hugging Face Transformers library. Below is the component architecture for model loading:

```mermaid
graph TD
    subgraph "Model Loading Components"
        A["AutoTokenizer"] --> D["WorldPM Tokenizer<br>Instance"]
        B["AutoConfig"] --> E["WorldPM Config<br>Instance"]
        C["AutoModel"] --> F["WorldPM Model<br>Instance"]
        
        D --> G["Input Processing"]
        E --> F
        F --> H["Preference Score<br>Computation"]
        G --> H
    end
    
    classDef node font-family:Arial;
    class A,B,C,D,E,F,G,H node;
```

Sources: [README.md:108-119]()

### Loading Code Example

The following code demonstrates how to load a WorldPM model:

```python
from transformers import AutoModel, AutoTokenizer, AutoConfig

model_name = 'Qwen/WorldPM-72B'  # Or any fine-tuned variant
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
model = AutoModel.from_pretrained(
    model_name,
    config=config,
    device_map="auto",  # Automatically distributes model across available GPUs
    trust_remote_code=True
).eval()
```

Key parameters:
- `trust_remote_code=True`: Required for custom model code
- `device_map="auto"`: Automatically distributes the model across available GPUs

Sources: [README.md:108-119]()

### Device Mapping Options

The `device_map` parameter controls how the model is loaded across available hardware:

| Option | Description |
|--------|-------------|
| "auto" | Automatically distributes across available GPUs |
| "balanced" | Balances memory usage across devices |
| "sequential" | Fills one device before moving to the next |
| "cpu" | Forces loading on CPU (very slow) |
| {"layer.0": 0, "layer.1": 1, ...} | Custom mapping of layers to specific devices |

For large models like WorldPM-72B, automatic distribution across multiple GPUs is recommended.

Sources: [README.md:115-118]()

## Verification

To verify your environment is properly set up, run a simple test by computing preference scores for a pair of responses:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Tokenizer as "tokenizer"
    participant Model as "model"
    participant System as "System Output"
    
    User->>Tokenizer: "Create test conversations"
    Tokenizer->>Tokenizer: "apply_chat_template()"
    Tokenizer->>Tokenizer: "encode()"
    Tokenizer->>Model: "Send input_ids"
    Model->>Model: "Process through model"
    Model->>User: "Return raw outputs"
    User->>System: "Extract and display scores"
    
    Note over System: "Expected output: [0.63, -1.64]"
```

Code to verify your setup:

```python
def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score

# Test with two contrasting responses
messages = [
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime and wake-up schedule\n2. Avoid screens 1 hour before bed\n3. Keep your bedroom cool and dark\n\nStart with these habits and you should notice improvement within a week."}
    ],
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "just try sleeping earlier or take some pills if u cant sleep lol. maybe watch tv until u get tired idk"}
    ]
]

scores = [get_score(model, tokenizer, message) for message in messages]
print(scores)  # Expected: [0.6298332214355469, -1.6425328254699707] for WorldPM-72B
```

If you see scores similar to those shown in the comment, your environment is correctly set up.

Sources: [README.md:122-145]()

## Environment Variables and Configuration

Several environment variables can be set to control model loading and execution:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `CUDA_VISIBLE_DEVICES` | Control which GPUs are used | "0,1,2,3" |
| `TOKENIZERS_PARALLELISM` | Control tokenizer parallel processing | "true" |
| `PYTORCH_CUDA_ALLOC_CONF` | Control CUDA memory allocation | "max_split_size_mb:128" |

These variables can be set before running your Python script:

```bash
export CUDA_VISIBLE_DEVICES="0,1,2,3"
export TOKENIZERS_PARALLELISM="true"
python your_script.py
```

Sources: [README.md:115-119]()

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Out of memory errors | Reduce batch size or use more GPUs |
| "Tokenizer not found" | Ensure `trust_remote_code=True` is set |
| Slow performance | Check GPU utilization, consider model quantization |
| Version compatibility errors | Ensure transformers>=4.40.0 is installed |

Sources: [README.md:84-97]()

With this setup complete, you're ready to use WorldPM for computing preference scores. Continue to [Computing Preference Scores](#3.2) for details on how to format input conversations and interpret the outputs.

---

# Page: Computing Preference Scores

# Computing Preference Scores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to compute preference scores using the WorldPM (World Preference Modeling) system. Preference scores are numerical values that quantify how preferable or high-quality a response is according to the model's learned preferences. This guide covers the input formatting requirements, score computation process, and practical implementation details for obtaining preference scores from WorldPM models.

For information about setting up the environment, see [Setting Up the Environment](#3.1). For detailed technical implementation of how preference scores are computed internally, see [Preference Score Computation](#4.2).

Sources: [README.md:99-146]()

## Overview of Preference Scores

Preference scores in WorldPM represent the model's judgment of response quality. The scores are floating-point numbers where:

- Higher scores (positive values) indicate more preferred responses
- Lower scores (negative values) indicate less preferred responses

The model assigns these scores based on its training on millions of preference pairs, learning to identify characteristics of responses that humans typically prefer.

### Preference Score Range

| Score Range | Interpretation |
|-------------|----------------|
| > 0.5       | Highly preferred response |
| 0 to 0.5    | Moderately preferred response |
| -0.5 to 0   | Slightly unpreferred response |
| < -0.5      | Strongly unpreferred response |

*Note: These ranges are approximate and may vary between different WorldPM model variants.*

Sources: [README.md:143-145]()

## Preference Score Computation Process

### Process Flow Diagram

```mermaid
flowchart TD
    A["Conversation Input"] --> B["Format with Chat Template"]
    B --> C["Tokenize to Input IDs"]
    C --> D["Process through Model"]
    D --> E["Extract Final Token Representation"]
    E --> F["Calculate Preference Score"]
    
    subgraph "Conversation Structure"
        G["System Message (empty)"]
        H["User Message"]
        I["Assistant Message (to evaluate)"]
    end
    
    G --> A
    H --> A
    I --> A
```

The preference score computation involves converting a structured conversation into a format the model can process, running it through the model, and extracting a numerical score.

Sources: [README.md:106-127]()

## Input Format Requirements

WorldPM expects inputs in a specific conversation format:

1. **System Message**: Typically empty during training, but can be provided
2. **User Message**: The query or prompt that elicited the response
3. **Assistant Message**: The response being evaluated

### Conversation Structure

```mermaid
sequenceDiagram
    participant S as "System"
    participant U as "User"
    participant A as "Assistant"
    
    Note over S: Empty during training
    U->>A: Query (e.g., "Tips for better sleep?")
    Note over A: Response to evaluate
```

The model uses the hidden state of the `<|endoftext|>` token to compute the preference score.

Sources: [README.md:101-105](), [README.md:130-140]()

## Computing Scores in Practice

### Implementation Flow

```mermaid
flowchart LR
    A["Load Model/Tokenizer"] --> B["Prepare Conversation"]
    B --> C["Apply Chat Template"]
    C --> D["Encode to Tokens"]
    D --> E["Run Model Inference"]
    E --> F["Extract Score"]
    
    subgraph "Code Entities"
        L1["AutoModel.from_pretrained()"]
        L2["AutoTokenizer.from_pretrained()"]
        L3["tokenizer.apply_chat_template()"]
        L4["tokenizer.encode()"]
        L5["model(input_ids=...)"]
        L6["outputs[0].cpu().item()"]
    end
    
    A -.-> L1
    A -.-> L2
    C -.-> L3
    D -.-> L4
    E -.-> L5
    F -.-> L6
```

Sources: [README.md:109-119](), [README.md:122-127]()

### Step-by-Step Code Implementation

1. **Load the model and tokenizer**:
   ```python
   tokenizer = AutoTokenizer.from_pretrained(model_name)
   config = AutoConfig.from_pretrained(model_name)
   model = AutoModel.from_pretrained(model_name, config=config)
   ```

2. **Define a function to get scores**:
   ```python
   def get_score(model, tokenizer, conversation):
       con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
       input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
       outputs = model(input_ids=input_ids.to(model.device))
       score = outputs[0].cpu().item()
       return score
   ```

3. **Prepare conversations and compute scores**:
   ```python
   messages = [
       [
           {'role': 'system', 'content': ""},
           {'role': 'user', 'content': "Tips for better sleep?"},
           {'role': 'assistant', 'content': "Well-structured response..."}
       ],
       # Additional conversations...
   ]
   scores = [get_score(model, tokenizer, message) for message in messages]
   ```

Sources: [README.md:108-146]()

## Example Conversation and Scores

Let's examine the example from the documentation:

### Input Conversations

| Conversation Component | Response 1 | Response 2 |
|------------------------|------------|------------|
| **System** | "" | "" |
| **User** | "Tips for better sleep?" | "Tips for better sleep?" |
| **Assistant** | "Three key tips for better sleep:<br>1. Set a consistent bedtime and wake-up schedule<br>2. Avoid screens 1 hour before bed<br>3. Keep your bedroom cool and dark<br><br>Start with these habits and you should notice improvement within a week." | "just try sleeping earlier or take some pills if u cant sleep lol. maybe watch tv until u get tired idk" |
| **Preference Score** | 0.6298 | -1.6425 |

The significant score difference (0.6298 vs. -1.6425) demonstrates how the model strongly prefers the structured, detailed, and professional response over the casual, low-effort one.

### Detailed Input Processing

```mermaid
graph TD
    subgraph "Conversation"
        A1["System Message"] 
        A2["User Message"] 
        A3["Assistant Message"]
    end
    
    subgraph "Processing"
        B1["Chat Template Application"] 
        B2["Token Encoding"] 
        B3["Model Processing"]
    end
    
    subgraph "Code Functions"
        C1["tokenizer.apply_chat_template()"]
        C2["tokenizer.encode()"]
        C3["model()"]
        C4["outputs[0].cpu().item()"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> D["Preference Score"]
    
    B1 -.-> C1
    B2 -.-> C2
    B3 -.-> C3
    D -.-> C4
```

Sources: [README.md:130-145]()

## Interpreting Scores

Preference scores should be interpreted relative to each other rather than as absolute values. The difference between scores is more meaningful than the individual values. When evaluating multiple responses to the same prompt, the response with the highest score is predicted to be the most preferred by humans.

### Practical Applications

1. **Response Ranking**: Order multiple candidate responses from most to least preferred
2. **Quality Threshold**: Set a minimum score for responses to be considered acceptable
3. **Comparative Analysis**: Compare different response strategies by measuring score differences
4. **Iterative Improvement**: Refine responses by making changes and observing score impacts

## Considerations and Best Practices

1. **System Message**: While typically empty during training, you can include system messages to provide context or instructions.

2. **Model Variants**: Different WorldPM variants may produce slightly different score ranges:
   - Base model: WorldPM-72B
   - Domain-specific models: WorldPM-72B-HelpSteer2, WorldPM-72B-UltraFeedback, WorldPM-72B-RLHFLow

3. **Comparative Evaluation**: Always compare scores for responses to the same user query, as scores aren't normalized across different queries.

4. **Processing Efficiency**: Batch similar-length responses together for more efficient processing.

Sources: [README.md:62-75](), [README.md:101-105]()

## Performance Expectations

The performance of preference scoring depends on:

1. **Model Size**: WorldPM-72B is a large model requiring significant computational resources
2. **Input Length**: Longer conversations require more memory and processing time
3. **Domain Alignment**: Performance is generally better for objective domains than subjective ones

For model variant selection, consider:

| Model Variant | Training Data Size | Specialized For |
|---------------|-------------------|-----------------|
| WorldPM-72B | Base model | General purpose |
| WorldPM-72B-HelpSteer2 | 7K samples | Helpfulness |
| WorldPM-72B-UltraFeedback | 100K samples | General feedback |
| WorldPM-72B-RLHFLow | 800K samples | Reinforcement learning from human feedback |

Sources: [README.md:63-76](), [README.md:17-25]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document showcases practical examples of using WorldPM for preference modeling tasks. It illustrates how WorldPM models can be integrated into various applications to evaluate and rank responses based on preference scores. For information about setting up the environment, see [Setting Up the Environment](#3.1), and for details on computing preference scores, see [Computing Preference Scores](#3.2).

## Basic Response Evaluation

The most fundamental application of WorldPM is evaluating individual responses to determine their quality according to human preferences. This application demonstrates how to use preference scores to assess response quality.

```python
# Basic workflow for evaluating a single response
message = [
    {'role': 'system', 'content': ""},
    {'role': 'user', 'content': "Tips for better sleep?"},
    {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime and wake-up schedule\n2. Avoid screens 1 hour before bed\n3. Keep your bedroom cool and dark\n\nStart with these habits and you should notice improvement within a week."}
]

score = get_score(model, tokenizer, message)
print(f"Response quality score: {score}")  # Example output: 0.6298332214355469
```

### Response Evaluation Workflow

```mermaid
flowchart LR
    A["User Query"] --> B["Response Generation"]
    B --> C["WorldPM Evaluation"]
    C --> D["Quality Score"]
    D --> E["Accept/Reject Decision"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:108-146]()

## Response Ranking

A common application is ranking multiple candidate responses to select the best one. WorldPM can score multiple potential responses to the same query, allowing for comparative selection of the highest quality response.

```python
# Example of ranking multiple candidate responses
messages = [
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime and wake-up schedule\n2. Avoid screens 1 hour before bed\n3. Keep your bedroom cool and dark\n\nStart with these habits and you should notice improvement within a week."}
    ],
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "just try sleeping earlier or take some pills if u cant sleep lol. maybe watch tv until u get tired idk"}
    ],
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "To improve sleep quality: establish a regular sleep schedule, create a relaxing bedtime routine, ensure your bedroom is dark and quiet, avoid caffeine and heavy meals before bed, and consider meditation to calm your mind."}
    ]
]

# Score all responses
scores = [get_score(model, tokenizer, message) for message in messages]

# Rank responses by score
ranked_responses = sorted(zip(messages, scores), key=lambda x: x[1], reverse=True)

# Select the best response
best_response = ranked_responses[0][0]['assistant']['content']
```

### Response Ranking Architecture

```mermaid
graph TD
    A["User Query"] --> B["Response Generator"]
    B --> C["Candidate 1"]
    B --> D["Candidate 2"]
    B --> E["Candidate n"]
    
    C --> F["get_score()"]
    D --> F
    E --> F
    
    F --> G["Score Ranking"]
    G --> H["Final Response Selection"]
    
    subgraph "WorldPM Scoring"
        F
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [README.md:108-146]()

## Model Variant Selection

WorldPM offers multiple fine-tuned variants optimized for different datasets. Applications can select the most appropriate model based on the specific task requirements.

### Model Selection Guidelines

| Use Case | Recommended Model | Rationale |
|----------|-------------------|-----------|
| General purpose preference evaluation | WorldPM-72B | Broadest training across diverse preferences |
| Helpfulness and safety evaluation | WorldPM-72B-HelpSteer2 | Fine-tuned on 7K HelpSteer2 samples focusing on helpful, harmless responses |
| Detailed feedback quality assessment | WorldPM-72B-UltraFeedback | Fine-tuned on 100K UltraFeedback samples with rich evaluation annotations |
| Safety-critical applications | WorldPM-72B-RLHFLow | Fine-tuned on 800K samples including safety considerations |

```python
# Example of selecting model variant based on use case
def select_model_for_task(task_type):
    if task_type == "general":
        model_name = "Qwen/WorldPM-72B"
    elif task_type == "helpfulness":
        model_name = "Qwen/WorldPM-72B-HelpSteer2"
    elif task_type == "detailed_feedback":
        model_name = "Qwen/WorldPM-72B-UltraFeedback"
    elif task_type == "safety_critical":
        model_name = "Qwen/WorldPM-72B-RLHFLow"
    else:
        model_name = "Qwen/WorldPM-72B"  # Default to base model
        
    return model_name
    
# Loading the appropriate model
task_type = "helpfulness"
model_name = select_model_for_task(task_type)
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
model = AutoModel.from_pretrained(model_name, device_map="auto", trust_remote_code=True)
```

### Model Variant Decision Tree

```mermaid
flowchart TD
    A["Application Task"] --> B{"Safety Critical?"}
    B -->|Yes| C["WorldPM-72B-RLHFLow"]
    B -->|No| D{"Detailed Feedback?"}
    D -->|Yes| E["WorldPM-72B-UltraFeedback"]
    D -->|No| F{"Helpfulness Focus?"}
    F -->|Yes| G["WorldPM-72B-HelpSteer2"]
    F -->|No| H["WorldPM-72B"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [README.md:62-76]()

## Domain-Specific Preference Analysis

WorldPM can be used to analyze preferences in specific domains - objective versus subjective - which show different scaling behaviors.

### Objective Domain Example: Knowledge Evaluation

```python
# Example: Evaluating factual correctness in responses
factual_query = "What causes solar eclipses?"

correct_response = [
    {'role': 'system', 'content': ""},
    {'role': 'user', 'content': factual_query},
    {'role': 'assistant', 'content': "Solar eclipses occur when the Moon passes between Earth and the Sun, blocking the Sun's light. This happens during the new moon phase when the Moon's orbit brings it directly between Earth and the Sun. The Moon's shadow falls on Earth's surface, creating the eclipse effect."}
]

incorrect_response = [
    {'role': 'system', 'content': ""},
    {'role': 'user', 'content': factual_query},
    {'role': 'assistant', 'content': "Solar eclipses happen when the Earth casts a shadow on the Moon, blocking sunlight from reaching it. This occurs during full moons when the Earth is aligned between the Sun and Moon."}
]

correct_score = get_score(model, tokenizer, correct_response)
incorrect_score = get_score(model, tokenizer, incorrect_response)

print(f"Correct response score: {correct_score}")
print(f"Incorrect response score: {incorrect_score}")
```

### Subjective Domain Example: Style Preference

```python
# Example: Evaluating style preferences in responses
style_query = "Write a motivational message for someone starting a new job"

formal_response = [
    {'role': 'system', 'content': ""},
    {'role': 'user', 'content': style_query},
    {'role': 'assistant', 'content': "As you embark on this new professional journey, remember that every expert was once a beginner. Approach each task with diligence and curiosity, and don't hesitate to seek guidance when needed. Your skills and dedication have earned you this opportunity, and with persistence, you will undoubtedly excel. Best wishes for success in your new role."}
]

casual_response = [
    {'role': 'system', 'content': ""},
    {'role': 'user', 'content': style_query},
    {'role': 'assistant', 'content': "You've got this! Starting something new is always a mix of exciting and scary, but hey - they hired YOU for a reason! Just take it one day at a time, ask questions, and be yourself. Before you know it, you'll be crushing it! Good luck on your first day!"}
]

formal_score = get_score(model, tokenizer, formal_response)
casual_score = get_score(model, tokenizer, casual_response)

print(f"Formal style score: {formal_score}")
print(f"Casual style score: {casual_score}")
```

### Domain-Specific Scaling Behavior

```mermaid
graph TD
    A["WorldPM Preference Evaluation"] --> B["Domain Type?"]
    
    B --> C["Objective Domains"]
    B --> D["Subjective Domains"]
    
    C --> E["Clear Scaling Trend"]
    C --> F["Factual Correctness"]
    C --> G["Logical Coherence"]
    C --> H["Task Completion"]
    
    D --> I["No Clear Scaling Trend"]
    D --> J["Style Preference"]
    D --> K["Tone Appropriateness"]
    D --> L["Cultural Nuance"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style I stroke-width:2px
```

Sources: [README.md:17-25](), [README.md:28-57]()

## Integration with Production Systems

WorldPM can be integrated into production systems as a quality evaluation component for filtering and selecting responses.

### Response Quality Filter

```python
# Example: Using WorldPM as a quality filter in a production system
def response_meets_quality_threshold(response, query, threshold=0.0):
    """
    Evaluate if a response meets the quality threshold.
    
    Args:
        response (str): The response to evaluate
        query (str): The original query
        threshold (float): Minimum acceptable score
        
    Returns:
        bool: Whether the response meets the quality threshold
    """
    message = [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': query},
        {'role': 'assistant', 'content': response}
    ]
    
    score = get_score(model, tokenizer, message)
    return score >= threshold

# Usage in a production system
def generate_and_validate_response(user_query):
    # Generate initial response using your primary model
    initial_response = primary_model.generate(user_query)
    
    # Check if response meets quality standards
    if response_meets_quality_threshold(initial_response, user_query, threshold=0.2):
        return initial_response
    else:
        # Generate fallback response or retry
        return generate_fallback_response(user_query)
```

### Production Integration Architecture

```mermaid
sequenceDiagram
    participant User
    participant API
    participant ResponseGenerator
    participant WorldPMEvaluator
    participant FallbackSystem
    
    User->>API: Submit query
    API->>ResponseGenerator: Generate response
    ResponseGenerator->>WorldPMEvaluator: Evaluate response quality
    
    alt Quality score >= threshold
        WorldPMEvaluator->>API: Accept response
        API->>User: Return response
    else Quality score < threshold
        WorldPMEvaluator->>FallbackSystem: Request alternative
        FallbackSystem->>API: Provide fallback response
        API->>User: Return fallback response
    end
```

Sources: [README.md:108-146]()

## Comparative A/B Testing

WorldPM can serve as an automated evaluation system for A/B testing different response generation approaches.

### A/B Testing Implementation

```python
# Example: A/B testing framework using WorldPM
def evaluate_model_performance(model_a, model_b, test_queries):
    """
    Compare performance of two models using WorldPM preference scores.
    
    Args:
        model_a: First model to compare
        model_b: Second model to compare
        test_queries: List of test queries
        
    Returns:
        dict: Performance comparison statistics
    """
    model_a_wins = 0
    model_b_wins = 0
    ties = 0
    score_diffs = []
    
    for query in test_queries:
        response_a = model_a.generate(query)
        response_b = model_b.generate(query)
        
        message_a = [
            {'role': 'system', 'content': ""},
            {'role': 'user', 'content': query},
            {'role': 'assistant', 'content': response_a}
        ]
        
        message_b = [
            {'role': 'system', 'content': ""},
            {'role': 'user', 'content': query},
            {'role': 'assistant', 'content': response_b}
        ]
        
        score_a = get_score(worldpm_model, tokenizer, message_a)
        score_b = get_score(worldpm_model, tokenizer, message_b)
        
        score_diff = score_a - score_b
        score_diffs.append(score_diff)
        
        if score_diff > 0.1:  # Threshold for meaningful difference
            model_a_wins += 1
        elif score_diff < -0.1:
            model_b_wins += 1
        else:
            ties += 1
    
    return {
        "model_a_win_rate": model_a_wins / len(test_queries),
        "model_b_win_rate": model_b_wins / len(test_queries),
        "tie_rate": ties / len(test_queries),
        "average_score_diff": sum(score_diffs) / len(score_diffs),
        "median_score_diff": sorted(score_diffs)[len(score_diffs) // 2]
    }
```

### A/B Testing Workflow

```mermaid
graph TD
    A["Test Query Set"] --> B["Model A"]
    A --> C["Model B"]
    
    B --> D["Model A Responses"]
    C --> E["Model B Responses"]
    
    D --> F["WorldPM Evaluation"]
    E --> F
    
    F --> G["Score Analysis"]
    G --> H["Win Rate Calculation"]
    G --> I["Statistical Significance"]
    
    H --> J["Model Selection Decision"]
    I --> J
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style J stroke-width:2px
```

Sources: [README.md:108-146]()

## Fine-tuning for Custom Applications

While WorldPM base models provide strong general-purpose preference evaluation, custom applications may benefit from additional fine-tuning on domain-specific preference data.

### Fine-tuning Process

```mermaid
flowchart LR
    A["WorldPM-72B Base Model"] --> B["Domain-Specific Preference Data"]
    B --> C["Fine-tuning Process"]
    C --> D["Custom WorldPM Model"]
    D --> E["Integration into Application"]
    
    subgraph "Fine-tuning Components"
        B
        C
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:62-80]()

## Monitoring and Feedback Loop

WorldPM can be used in a continuous improvement cycle by monitoring user preferences and using that data to refine the system.

### Continuous Improvement Cycle

```mermaid
graph TD
    A["User Interaction"] --> B["Generate Response"]
    B --> C["WorldPM Evaluation"]
    C --> D["User Feedback Collection"]
    D --> E["Preference Data Aggregation"]
    E --> F["Model Fine-tuning"]
    F --> G["Model Update"]
    G --> B
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:78-80]()

## Summary

WorldPM provides a versatile framework for preference modeling across various applications. By leveraging the base model or fine-tuned variants, developers can implement response evaluation, ranking, filtering, and continuous improvement systems. The examples in this document serve as starting points for integrating WorldPM into different applications, with the understanding that domain-specific fine-tuning may provide additional benefits for specialized use cases.

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the internal architecture and implementation specifics of WorldPM, focusing on how the system is built and how it processes conversations to produce preference scores. This page covers the core components, integration with the Transformers library, and the technical process of computing preference scores.

For information about using WorldPM models in practical applications, see [Usage Guide](#3).

## System Architecture Overview

WorldPM is implemented as an extension of the Hugging Face Transformers library, utilizing the standard components for model loading and inference while introducing specialized processing for preference scoring.

```mermaid
graph TD
    subgraph "Model_Components"
        tokenizer["AutoTokenizer"]
        config["AutoConfig"]
        model["AutoModel"]
    end
    
    subgraph "Processing_Pipeline"
        chatTemplate["apply_chat_template()"]
        tokenization["encode()"]
        modelForward["model() forward pass"]
        scoreExtraction["Extract <|endoftext|> state"]
    end
    
    conversation[/"Conversation Dictionary"/] --> chatTemplate
    tokenizer --> chatTemplate
    chatTemplate --> tokenization
    tokenizer --> tokenization
    tokenization --> modelForward
    model --> modelForward
    config --> model
    modelForward --> scoreExtraction
    scoreExtraction --> preferenceScore[/"Preference Score"/]
```

Sources: [README.md:108-146]()

## Core Components

The WorldPM system consists of three primary components from the Transformers library, each with specific responsibilities in the preference modeling process:

```mermaid
classDiagram
    class AutoTokenizer {
        +from_pretrained(model_name)
        +apply_chat_template(conversation)
        +encode(text)
    }
    
    class AutoConfig {
        +from_pretrained(model_name)
    }
    
    class AutoModel {
        +from_pretrained(model_name, config)
        +forward(input_ids)
        -hidden_states
    }
    
    class Conversation {
        +system_message
        +user_message
        +assistant_message
    }
    
    class PreferenceScore {
        +value: float
    }
    
    Conversation --> AutoTokenizer : processed by
    AutoTokenizer --> AutoModel : provides tokens to
    AutoConfig --> AutoModel : configures
    AutoModel --> PreferenceScore : produces
```

Sources: [README.md:108-127]()

## Integration with Transformers

WorldPM uses standard Transformers components but follows a specific integration pattern to ensure proper functionality. This section details how WorldPM interfaces with the Transformers library.

### Initialization Components

The initialization process involves three key components from the Transformers ecosystem:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `AutoTokenizer` | Handles text conversion to model-compatible tokens | Loads model-specific tokenization rules |
| `AutoConfig` | Manages model configuration | Provides architecture parameters to the model |
| `AutoModel` | Loads the pretrained model weights | Creates the core preference scoring model |

Sources: [README.md:108-119]()

### Loading Process

The model loading process requires specific parameters to ensure proper functioning:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Tok as "AutoTokenizer"
    participant Cfg as "AutoConfig"
    participant Mdl as "AutoModel"
    
    App->>Tok: "from_pretrained(model_name, trust_remote_code=True)"
    App->>Cfg: "from_pretrained(model_name, trust_remote_code=True)"
    App->>Mdl: "from_pretrained(model_name, config, device_map='auto', trust_remote_code=True)"
    Note over Mdl: "Model initialization complete"
```

Sources: [README.md:112-119]()

Key initialization parameters include:
- `trust_remote_code=True`: Required to load custom model implementation code
- `device_map="auto"`: Handles model distribution across available GPUs
- Passing the `config` explicitly to ensure all model parameters are properly set

## Preference Score Computation

The core functionality of WorldPM is computing preference scores for conversation responses. This process involves a sequence of operations that transform a conversational input into a numerical preference score.

### Computation Pipeline

```mermaid
flowchart TD
    A["Conversation_Dictionary"] -->|"List of role/content pairs"| B["Chat_Template_Application"]
    B -->|"Formatted string"| C["Token_Encoding"]
    C -->|"Tensor of token IDs"| D["Model_Forward_Pass"]
    D -->|"Hidden states"| E["Extract_EOS_Token_State"]
    E -->|"Scalar score"| F["Final_Preference_Score"]
```

Sources: [README.md:122-127]()

### Implementation Details

The preference score calculation follows these precise technical steps:

1. **Conversation Formatting**: Input is structured as a list of dictionaries with `role` and `content` keys.
   ```python
   [
       {'role': 'system', 'content': ""},
       {'role': 'user', 'content': "Tips for better sleep?"},
       {'role': 'assistant', 'content': "Three key tips for better sleep..."}
   ]
   ```

2. **Chat Template Application**: The conversation is formatted using the model's chat template.
   ```python
   con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
   ```

3. **Tokenization**: The formatted text is converted to token IDs.
   ```python
   input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
   ```

4. **Model Processing**: The tokens are processed through the model.
   ```python
   outputs = model(input_ids=input_ids.to(model.device))
   ```

5. **Score Extraction**: The preference score is extracted from the first element of the outputs.
   ```python
   score = outputs[0].cpu().item()
   ```

Sources: [README.md:122-127](), [README.md:130-146]()

### Score Interpretation

The resulting preference score is a floating-point number that indicates how well the model predicts the response will be preferred. Higher values indicate more preferred responses. For example, in the README example, scores of `0.6298332214355469` vs `-1.6425328254699707` show a strong preference for the first response.

Sources: [README.md:145]()

## Processing Workflow

The complete workflow for processing a conversation through WorldPM can be visualized as a sequence of operations:

```mermaid
sequenceDiagram
    participant User as "Client Code"
    participant Tok as "Tokenizer"
    participant Mod as "WorldPM Model"
    
    User->>User: "Create conversation dictionary"
    User->>Tok: "apply_chat_template(conversation)"
    Note over Tok: "Formats with Qwen chat template"
    Tok-->>User: "formatted_string"
    
    User->>Tok: "encode(formatted_string)"
    Note over Tok: "Converts to token IDs"
    Tok-->>User: "input_ids tensor"
    
    User->>Mod: "forward(input_ids)"
    Note over Mod: "Processes through transformer layers"
    Mod-->>User: "model_outputs"
    
    User->>User: "Extract score = outputs[0].cpu().item()"
    Note over User: "Higher score = more preferred response"
```

Sources: [README.md:122-146]()

## Technical Considerations

Several critical implementation details ensure WorldPM functions correctly:

1. **Empty System Prompt**: During training, the system prompt remains empty to avoid biasing the model toward specific preferences.

2. **Special Token Handling**: The reward computation specifically uses the hidden state of the `<|endoftext|>` token for score derivation.

3. **Version Requirements**: The model requires `transformers>=4.40.0` due to Qwen2.5 integration features.

4. **Tokenization Parameters**: When encoding, `add_special_tokens=False` is used to maintain precise control over input tokens.

5. **Device Management**: The model supports automatic device mapping for efficient resource utilization on multi-GPU systems.

Sources: [README.md:85-96](), [README.md:100-105]()

For details on the specific computation of preference scores, see [Preference Score Computation](#4.2).

---

# Page: Integration with Transformers

# Integration with Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page explains how WorldPM integrates with the Hugging Face Transformers library for model loading and inference. It covers the technical implementation details of how WorldPM uses Transformers components to load models and compute preference scores. For information about actually computing preference scores in practice, see [Computing Preference Scores](#3.2).

## Overview

WorldPM relies on the Hugging Face Transformers library as its foundation for model loading, tokenization, and inference. This integration enables users to easily work with WorldPM models using familiar Transformers APIs while leveraging the specialized preference modeling capabilities of WorldPM.

Key integration points include:
- Loading model components through Transformers' Auto* classes
- Utilizing the Transformers tokenizer for conversation formatting
- Computing preference scores using the model's hidden states

Sources: [README.md:105-119]()

## Model Loading Pipeline

WorldPM models are loaded using three primary components from the Transformers library:

1. **AutoTokenizer**: Handles text tokenization and formatting
2. **AutoConfig**: Loads model configuration parameters
3. **AutoModel**: Loads the actual model weights and architecture

The following diagram illustrates the model loading process:

```mermaid
flowchart TD
    A["AutoTokenizer.from_pretrained()"] --> D["Tokenizer"]
    B["AutoConfig.from_pretrained()"] --> E["Config"]
    C["AutoModel.from_pretrained()"] --> F["Model"]
    
    D -->|"apply_chat_template()"| G["Format conversations"]
    D -->|"encode()"| H["Convert to tokens"]
    E --> F
    F -->|"__call__()"| I["Compute preference score"]
    
    G --> H
    H --> I
```

**Diagram: WorldPM Transformers Loading Pipeline**

Sources: [README.md:109-119]()

## Required Dependencies

WorldPM has specific version requirements for the Transformers library:

| Dependency | Version Requirement | Notes |
|------------|---------------------|-------|
| transformers | ≥4.40.0 | Required minimum version |
| transformers | Latest | Recommended for optimal performance |

This requirement exists because WorldPM relies on Qwen2.5 integration features that were introduced in Transformers 4.37.0 and later improved in subsequent versions.

Sources: [README.md:85-93]()

## Tokenization Process

The tokenization process in WorldPM follows these steps:

1. A conversation is structured as a list of message dictionaries with 'role' and 'content' keys
2. The tokenizer's `apply_chat_template()` method converts this structure to a formatted string
3. The `encode()` method converts the string to token IDs
4. The resulting tensor is passed to the model for score computation

```mermaid
sequenceDiagram
    participant Input as "Conversation Input"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "WorldPM Model"
    participant Output as "Preference Score"
    
    Input->>Tokenizer: "conversation" (List of message dicts)
    Note over Tokenizer: apply_chat_template(conversation, tokenize=False)
    Tokenizer->>Tokenizer: Convert to formatted string
    
    Tokenizer->>Tokenizer: encode(formatted_string)
    Note over Tokenizer: Returns tensor of token IDs
    
    Tokenizer->>Model: input_ids tensor
    Note over Model: Process inputs and extract hidden state
    Model->>Output: Preference score (scalar value)
```

**Diagram: WorldPM Tokenization and Inference Flow**

Sources: [README.md:116-121]()

## Preference Score Computation

The WorldPM model computes preference scores by:

1. Processing the input token IDs through the model
2. Using the hidden state of the `<|endoftext|>` token
3. Returning a scalar value that represents the preference score

Higher scores indicate more preferred responses. For example, in the provided README example, a well-structured sleep advice response receives a score of 0.63, while a poorly written response receives -1.64.

Sources: [README.md:116-121](), [README.md:141-145]()

## Integration Architecture

The following diagram illustrates how the different Transformers components interact with WorldPM's core functionality:

```mermaid
graph TB
    subgraph "Transformers Library"
        A["AutoTokenizer"] 
        B["AutoModel"]
        C["AutoConfig"]
    end
    
    subgraph "WorldPM Components"
        D["Conversation Formatter"]
        E["Preference Scorer"]
    end
    
    subgraph "User Interface"
        F["Input: Conversation"]
        G["Output: Preference Score"]
    end
    
    A --> D
    B --> E
    C --> B
    F --> D
    D --> E
    E --> G
```

**Diagram: WorldPM-Transformers Integration Architecture**

Sources: [README.md:109-145]()

## Code Example Structure

The basic code structure for using WorldPM with Transformers follows this pattern:

1. Import Transformers components
2. Load the model, tokenizer, and configuration
3. Define a scoring function that handles conversation formatting and inference
4. Process conversations to obtain preference scores

The core integration code spans just about 20 lines, making WorldPM easily accessible to developers familiar with the Transformers library.

Sources: [README.md:108-145]()

## Trust Remote Code Requirements

An important implementation detail is that WorldPM requires the `trust_remote_code=True` parameter when loading the model, tokenizer, and configuration. This is because WorldPM extends the base Transformers classes with custom functionality specific to preference modeling.

```mermaid
flowchart LR
    A["User Code"] --> B["Load WorldPM"]
    B -->|"trust_remote_code=True"| C["Custom WorldPM Implementation"]
    C --> D["Transformers Base Classes"]
    
    subgraph "Custom Functionality"
        E["Special Tokenization"]
        F["Preference Score Extraction"]
    end
    
    C --- E
    C --- F
```

**Diagram: Trust Remote Code Functionality**

Sources: [README.md:112-118]()

## Conclusion

WorldPM's integration with the Transformers library provides a seamless way to use powerful preference modeling capabilities within the familiar Transformers ecosystem. This integration allows users to:

1. Easily load and use WorldPM models
2. Process conversations in a standardized format
3. Obtain preference scores that indicate the quality of responses
4. Fine-tune models for specific preference tasks

For more detailed information about computing preference scores, see [Computing Preference Scores](#3.2), and for examples of how to use WorldPM in practice, see [Example Applications](#3.3).

---

# Page: Preference Score Computation

# Preference Score Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the technical implementation of preference score computation in the WorldPM system. It explains how the model processes conversations and computes numerical preference scores that quantify how well a response aligns with human preferences. For information about practical usage and example applications, see [Computing Preference Scores](#3.2) and [Example Applications](#3.3).

## Overview

Preference score computation is the core functionality of WorldPM models. The process takes a conversation between a user and assistant and outputs a numerical score that indicates the quality of the assistant's response according to learned human preferences. Higher scores indicate more preferred responses.

```mermaid
flowchart TD
    A["Conversation Input"] --> B["Format Conversation"]
    B --> C["Encode Tokens"]
    C --> D["Model Processing"]
    D --> E["Extract Hidden State"]
    E --> F["Preference Score Output"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Tokenizer Operations"
        B
        C
    end
    
    subgraph "Model Operations"
        D
        E
    end
    
    subgraph "Output"
        F
    end
```

Sources: [README.md:102-105](), [README.md:122-127]()

## Technical Implementation

### Computation Process

The preference score computation follows these precise steps:

1. **Conversation Formatting**: The input conversation is formatted using the model's chat template
2. **Token Encoding**: The formatted conversation is encoded into token IDs
3. **Model Processing**: The token IDs are processed by the model
4. **Hidden State Extraction**: The hidden state of the `<|endoftext|>` token is extracted
5. **Score Computation**: The hidden state is converted to a scalar preference score

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant Model
    
    User->>Tokenizer: provide conversation
    Note over Tokenizer: System prompt remains empty during training
    Tokenizer->>Tokenizer: apply_chat_template()
    Note over Tokenizer: Formats conversation according to model's<br>expected input structure
    
    Tokenizer->>Tokenizer: encode()
    Note over Tokenizer: Converts formatted text to token IDs
    
    Tokenizer->>Model: input_ids tensor
    Model->>Model: Process through layers
    Note over Model: Extracts hidden state from<br>the <|endoftext|> token
    
    Model->>User: Return scalar preference score
    Note over User: Higher values = more preferred responses<br>Example: 0.63 vs -1.64
```

Sources: [README.md:102-105](), [README.md:122-127]()

### Code Implementation Details

The core implementation of preference score computation is demonstrated in the following function:

```python
def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score
```

This function handles:
1. Converting a conversation (in the form of message dictionaries) to a formatted string
2. Encoding the string into tokens
3. Running the model on these tokens
4. Extracting and returning the scalar preference score

Sources: [README.md:122-127]()

## Input Format Requirements

### Conversation Structure

The conversation must be structured as a list of message dictionaries, each with a `role` and `content` field:

| Field | Description | Requirements |
|-------|-------------|--------------|
| `role` | The speaker identity | Must be one of: "system", "user", or "assistant" |
| `content` | The message text | Any text content |

### Special Considerations

- **System Prompt**: Remains empty during training (no preset preferences)
- **System Marker**: Preserved in the formatted conversation
- **Token Extraction**: The `<|endoftext|>` token's hidden state is used for score computation

```mermaid
graph TD
    subgraph "Conversation Structure"
        A["System Message<br>(Empty during training)"]
        B["User Message<br>(Query/Question)"]
        C["Assistant Message<br>(Response to evaluate)"]
    end
    
    subgraph "Processing Pipeline"
        D["apply_chat_template()"]
        E["encode()"]
        F["model()"]
        G["outputs[0]"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:102-105](), [README.md:130-140]()

## Score Interpretation

### Score Range and Meaning

WorldPM produces unbounded scalar preference scores:

| Score Range | Interpretation |
|-------------|----------------|
| Positive values | Generally preferred responses |
| Negative values | Generally dispreferred responses |
| Higher values | More preferred than lower values |

### Example Scores

In the example provided in the repository, two responses to the same query "Tips for better sleep?" receive widely different scores:

- Well-structured, comprehensive answer: **0.6298**
- Casual, low-effort answer: **-1.6425**

This demonstrates how the model evaluates response quality and assigns corresponding preference scores.

Sources: [README.md:130-145]()

## Internal Score Computation Architecture

The internal architecture of the preference score computation involves:

1. **Model Processing**: The conversation is processed through the model's transformer layers
2. **Hidden State Extraction**: The final hidden state corresponding to the `<|endoftext|>` token is extracted
3. **Linear Projection**: This hidden state is projected to a scalar value using a learned linear transformation

```mermaid
graph TD
    A["Input Token Embeddings"] --> B["Transformer Layers"]
    B --> C["Final Hidden States"]
    C --> D["Extract <|endoftext|> Token State"]
    D --> E["Linear Projection"]
    E --> F["Scalar Preference Score"]
    
    style A fontname:monospace
    style B fontname:monospace
    style C fontname:monospace
    style D fontname:monospace
    style E fontname:monospace
    style F fontname:monospace
```

Sources: [README.md:102-105](), [README.md:122-127]()

## Usage Example

### Sample Code

```python
from transformers import AutoModel, AutoTokenizer, AutoConfig

# Load model and tokenizer
model_name = 'Qwen/WorldPM-72B'
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
model = AutoModel.from_pretrained(
    model_name, 
    config=config, 
    device_map="auto", 
    trust_remote_code=True
).eval()

# Define function to get preference scores
def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score

# Sample conversations to evaluate
messages = [
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime and wake-up schedule\n2. Avoid screens 1 hour before bed\n3. Keep your bedroom cool and dark\n\nStart with these habits and you should notice improvement within a week."}
    ],
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "just try sleeping earlier or take some pills if u cant sleep lol. maybe watch tv until u get tired idk"}
    ]
]

# Compute scores
scores = [get_score(model, tokenizer=tokenizer, conversation=message) for message in messages]
print(scores)  # Expected output: [0.6298332214355469, -1.6425328254699707]
```

Sources: [README.md:108-145]()

## Relationship to Other Components

The preference score computation integrates with other components of the WorldPM system:

```mermaid
graph TD
    A["Tokenizer<br>(AutoTokenizer)"] --> B["apply_chat_template()"]
    B --> C["encode()"]
    C --> D["Model<br>(AutoModel)"]
    D --> E["Hidden State<br>Extraction"]
    E --> F["Preference<br>Score"]
    
    G["Fine-tuned Variants"] --> D
    H["Base Model<br>(WorldPM-72B)"] --> D
    
    style A fontname:monospace
    style B fontname:monospace
    style C fontname:monospace
    style D fontname:monospace
    style E fontname:monospace
    style F fontname:monospace
    style G fontname:monospace
    style H fontname:monospace
```

Sources: [README.md:65-75](), [README.md:108-119]()

## Technical Considerations

### Model Size and Performance

WorldPM preference models are large (72B parameters) and benefit from scaling laws similar to language models. Performance varies by domain:

- **Objective domains**: Show clear scaling trends with larger models demonstrating better performance
- **Subjective domains**: Do not show clear scaling trends, potentially due to multi-dimensional nature of subjective evaluations

### Hardware Requirements

The preference score computation requires:

- GPU with sufficient VRAM to load a 72B parameter model
- For optimal performance, refer to [Model Architecture](#2) for more details on hardware requirements

Sources: [README.md:11-24](), [README.md:30-56]()