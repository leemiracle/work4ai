<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleNLP · page 7 Text Generation · fetched 2026-11-19 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/generation/configuration_utils.py](paddlenlp/generation/configuration_utils.py)
- [paddlenlp/generation/utils.py](paddlenlp/generation/utils.py)
- [paddlenlp/transformers/auto/image_processing.py](paddlenlp/transformers/auto/image_processing.py)
- [paddlenlp/transformers/bart/modeling.py](paddlenlp/transformers/bart/modeling.py)
- [paddlenlp/transformers/convbert/modeling.py](paddlenlp/transformers/convbert/modeling.py)
- [paddlenlp/transformers/mbart/modeling.py](paddlenlp/transformers/mbart/modeling.py)
- [paddlenlp/transformers/t5/modeling.py](paddlenlp/transformers/t5/modeling.py)
- [paddlenlp/transformers/unified_transformer/modeling.py](paddlenlp/transformers/unified_transformer/modeling.py)
- [paddlenlp/transformers/unified_transformer/tokenizer.py](paddlenlp/transformers/unified_transformer/tokenizer.py)
- [paddlenlp/transformers/unimo/modeling.py](paddlenlp/transformers/unimo/modeling.py)
- [tests/transformers/bart/test_modeling.py](tests/transformers/bart/test_modeling.py)
- [tests/transformers/mbart/test_modeling.py](tests/transformers/mbart/test_modeling.py)
- [tests/transformers/t5/test_modeling.py](tests/transformers/t5/test_modeling.py)
- [tests/transformers/test_generation_utils.py](tests/transformers/test_generation_utils.py)
- [tests/transformers/unified_transformer/test_modeling.py](tests/transformers/unified_transformer/test_modeling.py)
- [tests/transformers/unimo/test_modeling.py](tests/transformers/unimo/test_modeling.py)

</details>



The Text Generation system in PaddleNLP provides a flexible framework for generating text with various language models. This page documents the core components, generation strategies, and configuration options available for text generation tasks.

The system handles automatic text generation for a wide variety of sequence generation models including BART, T5, Unified Transformer, UNIMO, and encoder-decoder models. For information about training language models, see [Training System](#3).

## Core Components

The text generation system is built around a central mixin class that can be included in model implementations to provide standardized generation capabilities.

```mermaid
graph TD
    subgraph "Core Generation Components"
        GenMixin["GenerationMixin"]
        GenConfig["GenerationConfig"]
        LogitsProc["LogitsProcessorList"]
        BeamScorer["BeamSearchScorer"]
        BeamHypo["BeamHypotheses"]
        StopCrit["StoppingCriteriaList"]
        Streamer["BaseStreamer"]
    end

    GenMixin --> GenConfig
    GenMixin --> LogitsProc
    GenMixin --> BeamScorer
    BeamScorer --> BeamHypo
    GenMixin --> StopCrit
    GenMixin --> Streamer

    subgraph "Decoding Strategies"
        GreedySearch["greedy_search()"]
        Sampling["sample()"]
        BeamSearch["beam_search()"]
        GroupBeamSearch["group_beam_search()"]
    end

    GenMixin --> GreedySearch
    GenMixin --> Sampling
    GenMixin --> BeamSearch
    GenMixin --> GroupBeamSearch

    subgraph "Logits Processors"
        MinLength["MinLengthLogitsProcessor"]
        RepPenalty["RepetitionPenaltyLogitsProcessor"]
        TopK["TopKProcess"]
        TopP["TopPProcess"]
        NoRepeatNGram["NoRepeatNGramLogitsProcessor"]
        ForcedBOS["ForcedBOSTokenLogitsProcessor"]
        ForcedEOS["ForcedEOSTokenLogitsProcessor"]
        HammingDiv["HammingDiversityLogitsProcessor"]
    end

    LogitsProc --> MinLength
    LogitsProc --> RepPenalty
    LogitsProc --> TopK
    LogitsProc --> TopP
    LogitsProc --> NoRepeatNGram
    LogitsProc --> ForcedBOS
    LogitsProc --> ForcedEOS
    LogitsProc --> HammingDiv
```

Sources: [paddlenlp/generation/utils.py:33-63](), [paddlenlp/generation/utils.py:318-580](), [paddlenlp/generation/configuration_utils.py:62-143]()

### GenerationMixin

The `GenerationMixin` class is the core component that provides text generation capabilities to model classes. It is designed to be inherited by model classes like `BartForConditionalGeneration`, `T5ForConditionalGeneration`, and `UnifiedTransformerLMHeadModel`.

The mixin provides the following key methods:

1. `generate()` - The main entry point for text generation that supports multiple decoding strategies
2. `greedy_search()` - Implementation of greedy decoding
3. `sample()` - Implementation of sampling-based decoding
4. `beam_search()` - Implementation of beam search decoding
5. `group_beam_search()` - Implementation of diverse beam search

These methods are supported by utility methods for preparing inputs, handling attention masks, updating model states, and processing outputs.

Sources: [paddlenlp/generation/utils.py:318-580](), [paddlenlp/generation/utils.py:608-3402]()

### Generation Configuration

Generation parameters are managed through the `GenerationConfig` class, which can be used to control various aspects of the generation process including maximum length, decoding strategy, and parameters specific to each strategy.

```mermaid
classDiagram
    class GenerationConfig {
        +max_new_tokens: int
        +min_new_tokens: int
        +max_length: int
        +min_length: int
        +early_stopping: bool
        +diversity_rate: float
        +temperature: float
        +top_k: int
        +top_p: float
        +repetition_penalty: float
        +length_penalty: float
        +no_repeat_ngram_size: int
        +forced_bos_token_id: int
        +forced_eos_token_id: int
        +num_beams: int
        +num_beam_groups: int
        +num_return_sequences: int
        +pad_token_id: int
        +bos_token_id: int
        +eos_token_id: int
        +decode_strategy: str
        +update(kwargs)
        +_get_generation_mode()
        +from_model_config(model_config)
    }
```

Sources: [paddlenlp/generation/configuration_utils.py:62-313]()

## Generation Strategies

PaddleNLP supports several text generation strategies, each with different characteristics and use cases.

```mermaid
graph TB
    subgraph "Generation Strategies"
        Generate["generate()"]
        
        subgraph "Decoding Methods"
            Greedy["greedy_search()"]
            Sample["sample()"]
            Beam["beam_search()"]
            GroupBeam["group_beam_search()"]
        end
        
        Generate --> Greedy
        Generate --> Sample
        Generate --> Beam
        Generate --> GroupBeam
        
        subgraph "GreedySearch"
            Direction1["Select token with highest probability at each step"]
            Det1["Deterministic output"]
            Fast1["Fast computation"]
            LessDiv1["Less diverse outputs"]
        end
        
        subgraph "Sampling"
            Direction2["Sample from probability distribution"]
            Rand2["Random/non-deterministic"]
            Temp2["Temperature parameter"]
            TopK2["Top-K filtering"]
            TopP2["Top-P/nucleus sampling"]
            MoreDiv2["More diverse outputs"]
        end
        
        subgraph "BeamSearch"
            Direction3["Track top-K sequences"]
            Breadth3["Explore multiple paths"]
            Score3["Score sequences"]
            LenPen3["Length penalty"]
            BetterQual3["Better quality on average"]
            SlowerComp3["Slower computation"]
        end
        
        subgraph "GroupBeamSearch"
            Direction4["Apply beam search with diversity"]
            Groups4["Multiple beam groups"]
            DivRate4["Diversity rate parameter"]
            MoreDiv4["More diverse outputs than regular beam search"]
        end
        
        Greedy --> Direction1
        Greedy --> Det1
        Greedy --> Fast1
        Greedy --> LessDiv1
        
        Sample --> Direction2
        Sample --> Rand2
        Sample --> Temp2
        Sample --> TopK2
        Sample --> TopP2
        Sample --> MoreDiv2
        
        Beam --> Direction3
        Beam --> Breadth3
        Beam --> Score3
        Beam --> LenPen3
        Beam --> BetterQual3
        Beam --> SlowerComp3
        
        GroupBeam --> Direction4
        GroupBeam --> Groups4
        GroupBeam --> DivRate4
        GroupBeam --> MoreDiv4
    end
```

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:216-633]()

### Greedy Search

In greedy search, the model selects the token with the highest probability at each step. The implementation is in the `greedy_search()` method of `GenerationMixin`.

Key features:
- Deterministic output for the same input
- Fast computation
- Often produces repetitive text
- Limited exploration of possible sequences

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:216-245]()

### Sampling

Sampling-based decoding selects tokens based on their probability distribution, introducing randomness into the generation process. The implementation is in the `sample()` method of `GenerationMixin`.

Key parameters:
- `temperature`: Controls the sharpness of the probability distribution (lower values make the distribution more peaked)
- `top_k`: Limits sampling to the top-k most probable tokens
- `top_p`: Limits sampling to the smallest set of tokens whose cumulative probability exceeds p (nucleus sampling)

This strategy often produces more diverse outputs compared to greedy search.

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:266-318]()

### Beam Search

Beam search keeps track of the top-k most probable sequences at each step. The implementation is in the `beam_search()` method of `GenerationMixin`.

Key parameters:
- `num_beams`: Number of beams to maintain
- `num_return_sequences`: Number of sequences to return (must be ≤ `num_beams`)
- `length_penalty`: Penalty applied to longer sequences (> 0 favors longer sequences, < 0 favors shorter ones)
- `early_stopping`: Whether to stop when at least `num_beams` sequences have reached the EOS token

Beam search typically produces higher quality outputs than greedy search but is computationally more expensive.

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:320-374]()

### Group Beam Search

Group beam search extends beam search by encouraging diversity between beam groups. The implementation is in the `group_beam_search()` method of `GenerationMixin`.

Key parameters:
- `num_beams`: Total number of beams
- `num_beam_groups`: Number of groups for diverse beam search
- `diversity_rate`: Strength of diversity penalty (higher values encourage more diversity)

This strategy is useful when you want to generate multiple diverse outputs.

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:377-434]()

## Logits Processors

Logits processors modify the logits (raw model outputs) before token selection, enabling various controls over the generation process.

```mermaid
graph LR
    subgraph "Logits Processing Flow"
        ModelOutput["Raw Model Logits"] --> LogitsProcs["LogitsProcessorList"]
        LogitsProcs --> ModifiedLogits["Modified Logits"]
        ModifiedLogits --> TokenSelection["Token Selection Mechanism"]
    end

    subgraph "Logits Processors"
        MinLength["MinLengthLogitsProcessor"]
        RepPenalty["RepetitionPenaltyLogitsProcessor"]
        TopK["TopKProcess"]
        TopP["TopPProcess"]
        NoRepeat["NoRepeatNGramLogitsProcessor"]
        ForcedBOS["ForcedBOSTokenLogitsProcessor"]
        ForcedEOS["ForcedEOSTokenLogitsProcessor"]
        HammingDiv["HammingDiversityLogitsProcessor"]
    end

    LogitsProcs --> MinLength
    LogitsProcs --> RepPenalty
    LogitsProcs --> TopK
    LogitsProcs --> TopP
    LogitsProcs --> NoRepeat
    LogitsProcs --> ForcedBOS
    LogitsProcs --> ForcedEOS
    LogitsProcs --> HammingDiv
```

Sources: [paddlenlp/generation/utils.py:33-45](), [paddlenlp/generation/utils.py:364-410]()

The `LogitsProcessorList` class manages a list of logits processors that are applied sequentially during generation. Common processors include:

1. `MinLengthLogitsProcessor`: Prevents generation of EOS token before reaching minimum length
2. `RepetitionPenaltyLogitsProcessor`: Penalizes tokens that have appeared already to reduce repetition
3. `TopKProcess` and `TopPProcess`: Filter logits for top-k and nucleus sampling
4. `NoRepeatNGramLogitsProcessor`: Prevents repetition of n-grams
5. `ForcedBOSTokenLogitsProcessor` and `ForcedEOSTokenLogitsProcessor`: Force specific tokens at the beginning/end
6. `HammingDiversityLogitsProcessor`: Encourages diversity in group beam search

Sources: [paddlenlp/generation/utils.py:33-45](), [tests/transformers/test_generation_utils.py:97-146]()

## Usage Examples

### Basic Generation

To generate text with a pretrained model, you can use the `generate()` method:

```python
from paddlenlp.transformers import AutoTokenizer, AutoModelForCausalLM

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("model-name")
model = AutoModelForCausalLM.from_pretrained("model-name")

# Tokenize input
inputs = tokenizer("Your input text here", return_tensors="pd")

# Generate
outputs = model.generate(**inputs)

# Decode
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

### Customizing Generation Parameters

You can customize generation by passing a `GenerationConfig` or specific parameters:

```python
from paddlenlp.generation import GenerationConfig

# Using a configuration object
generation_config = GenerationConfig(
    max_new_tokens=50,
    decode_strategy="beam_search",
    num_beams=5,
    top_k=50,
    top_p=0.95,
    repetition_penalty=1.2
)

outputs = model.generate(**inputs, generation_config=generation_config)

# Or directly passing parameters
outputs = model.generate(
    **inputs,
    max_new_tokens=50,
    decode_strategy="sampling",
    top_k=50,
    top_p=0.95
)
```

Sources: [paddlenlp/generation/utils.py:608-843](), [paddlenlp/transformers/bart/modeling.py:1775-1792]()

## Model Integration

Various models in PaddleNLP implement text generation capabilities by inheriting from the `GenerationMixin` class. The diagram below shows the relationship between model classes and generation components:

```mermaid
graph TD
    subgraph "GenerationMixin Core Components"
        GenMixin["GenerationMixin"]
        Generate["generate()"]
        GreedySearch["greedy_search()"]
        Sample["sample()"]
        BeamSearch["beam_search()"]
        GroupBeamSearch["group_beam_search()"]
    end

    GenMixin --> Generate
    Generate --> GreedySearch
    Generate --> Sample
    Generate --> BeamSearch
    Generate --> GroupBeamSearch

    subgraph "Model Implementation"
        BaseModel["PretrainedModel"]
        BartModel["BartForConditionalGeneration"]
        T5Model["T5ForConditionalGeneration"]
        UnifiedModel["UnifiedTransformerLMHeadModel"]
        UNIMOModel["UNIMOForConditionalGeneration"]
        MBartModel["MBartForConditionalGeneration"]
    end

    BaseModel --> BartModel
    BaseModel --> T5Model
    BaseModel --> UnifiedModel
    BaseModel --> UNIMOModel
    BaseModel --> MBartModel

    GenMixin --> BartModel
    GenMixin --> T5Model
    GenMixin --> UnifiedModel
    GenMixin --> UNIMOModel
    GenMixin --> MBartModel
```

Sources: [paddlenlp/transformers/bart/modeling.py:1775-1792](), [paddlenlp/transformers/t5/modeling.py:3400-3417](), [paddlenlp/transformers/unified_transformer/modeling.py:354-740](), [paddlenlp/transformers/unimo/modeling.py:334-717](), [paddlenlp/transformers/mbart/modeling.py:801-818]()

## Advanced Features

### Stopping Criteria

You can implement custom stopping criteria by inheriting from the `StoppingCriteria` class and passing a `StoppingCriteriaList` to the `generate()` method. This allows you to stop generation based on custom conditions.

Sources: [paddlenlp/generation/utils.py:46-50]()

### Streaming Generation

For generating text incrementally (e.g., for chat interfaces), you can use the `BaseStreamer` class to implement streaming generation. This is particularly useful for real-time applications.

Sources: [paddlenlp/generation/utils.py:51](), [paddlenlp/generation/utils.py:613-616]()

### Fast Generation

PaddleNLP provides optimized generation paths for some models using the `use_fast` parameter. This can significantly improve generation speed, especially for beam search.

Sources: [paddlenlp/generation/utils.py:769-842]()

## Summary

The Text Generation system in PaddleNLP provides a comprehensive framework for generating text with various strategies and customizations. Key components include:

1. `GenerationMixin`: Core class providing generation capabilities
2. Decoding strategies: Greedy search, sampling, beam search, and group beam search
3. `GenerationConfig`: Configuration class for controlling generation parameters
4. Logits processors: For modifying logits during generation
5. Integration with various model architectures

This flexibility allows users to optimize text generation for different use cases, balancing quality, diversity, and computational efficiency.

---

