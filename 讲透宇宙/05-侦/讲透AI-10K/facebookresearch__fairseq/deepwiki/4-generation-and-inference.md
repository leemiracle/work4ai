<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fairseq · page 4 Generation and Inference · fetched 2026-11-19 -->

# Generation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pointer_generator/pointer_generator_src/transformer_pg.py](examples/pointer_generator/pointer_generator_src/transformer_pg.py)
- [examples/speech_recognition/infer.py](examples/speech_recognition/infer.py)
- [examples/translation_moe/translation_moe_src/mean_pool_gating_network.py](examples/translation_moe/translation_moe_src/mean_pool_gating_network.py)
- [fairseq/models/transformer/transformer_encoder.py](fairseq/models/transformer/transformer_encoder.py)
- [fairseq/modules/transformer_layer.py](fairseq/modules/transformer_layer.py)
- [fairseq/optim/amp_optimizer.py](fairseq/optim/amp_optimizer.py)
- [fairseq/search.py](fairseq/search.py)
- [fairseq/sequence_generator.py](fairseq/sequence_generator.py)
- [fairseq_cli/eval_lm.py](fairseq_cli/eval_lm.py)
- [fairseq_cli/generate.py](fairseq_cli/generate.py)
- [fairseq_cli/interactive.py](fairseq_cli/interactive.py)
- [fairseq_cli/validate.py](fairseq_cli/validate.py)
- [tests/test_amp_optimizer.py](tests/test_amp_optimizer.py)
- [tests/test_export.py](tests/test_export.py)
- [tests/test_sequence_generator.py](tests/test_sequence_generator.py)

</details>



This page documents the generation and inference system in the Fairseq codebase, which enables sequence generation from trained models. This system is responsible for decoding outputs using methods like beam search, handling model ensembles, and providing various search strategies for optimized generation. For training-related components, see [Core Training System](#2).

## Overview

The generation and inference system takes trained models and produces output sequences (e.g., translations, summaries, or speech transcriptions) by iteratively predicting tokens. The system supports various generation strategies such as beam search, sampling, and constrained decoding, along with model ensembling for improved prediction quality.

```mermaid
flowchart TD
    A["FairseqTask.build_generator()"] --> B["SequenceGenerator"]
    B --> C["Search Strategy"]
    B --> D["EnsembleModel"]
    D --> E["Model 1"]
    D --> F["Model 2...N"]
    
    subgraph "CLI Tools"
        G["fairseq-generate"]
        H["fairseq-interactive"]
        I["fairseq-eval-lm"]
    end
    
    G --> B
    H --> B
    I --> J["SequenceScorer"]
    
    C --> K["BeamSearch"]
    C --> L["LengthConstrainedBeamSearch"]
    C --> M["LexicallyConstrainedBeamSearch"]
    C --> N["DiverseBeamSearch"]
    C --> O["Sampling"]
```

Sources: [fairseq/sequence_generator.py:20-150](). [fairseq/search.py:20-100](). [fairseq_cli/generate.py:163-169]().

## Core Components

### SequenceGenerator

The `SequenceGenerator` is the primary class responsible for generating output sequences from models. It manages the decoding process, handles beam search, applies constraints, and produces the final output sequences.

```mermaid
classDiagram
    class SequenceGenerator {
        +models
        +tgt_dict
        +beam_size
        +max_len_a/b
        +min_len
        +normalize_scores
        +len_penalty
        +unk_penalty
        +temperature
        +search
        +forward(sample)
        +_generate(sample, prefix_tokens, constraints)
        +finalize_hypos()
    }
    
    class EnsembleModel {
        +models
        +forward_encoder()
        +forward_decoder()
        +reorder_encoder_out()
    }
    
    class Search {
        <<abstract>>
        +step()
        +set_src_lengths()
    }
    
    SequenceGenerator --> EnsembleModel : uses
    SequenceGenerator --> Search : uses
```

Sources: [fairseq/sequence_generator.py:20-750]().

Key features of `SequenceGenerator`:

1. **Initialization Parameters**:
   - `beam_size`: Number of beams for beam search (default: 1)
   - `max_len_a/b`: Generates sequences of max length `ax + b`, where `x` is the source length
   - `min_len`: Minimum length of generated output
   - `normalize_scores`: Whether to normalize scores by sequence length
   - `len_penalty`: Length penalty factor (`< 1.0` favors shorter, `> 1.0` favors longer)
   - `unk_penalty`: Unknown word penalty
   - `temperature`: Controls the sharpness of the distribution
   - `search_strategy`: Search algorithm to use (e.g., beam search, sampling)

2. **Generation Process**:
   - Encodes source sequences using model encoders
   - Initializes the beam search state
   - Iteratively predicts next tokens and updates beam state
   - Handles finalization of completed hypotheses
   - Applies scoring and penalties
   - Returns the final set of hypotheses

Sources: [fairseq/sequence_generator.py:138-204](). [fairseq/sequence_generator.py:206-594]().

### EnsembleModel

The `EnsembleModel` class wraps multiple models into a single model interface for model ensemble decoding. This allows the decoder to combine predictions from multiple models to improve generation quality.

```mermaid
flowchart TD
    A["EnsembleModel"] --> B["Model 1"]
    A --> C["Model 2"]
    A --> D["Model N"]
    
    A --> E["forward_encoder()"]
    A --> F["forward_decoder()"]
    A --> G["reorder_encoder_out()"]
    A --> H["reorder_incremental_state()"]
    
    subgraph "For Each Model"
        E --> I["encoder outputs"]
        F --> J["decoder outputs + attention"]
        K["Combine logits"] --> L["Average predictions"]
    end
```

Sources: [fairseq/sequence_generator.py:760-912]().

Key operations:
- Forwarding inputs through all encoders in the ensemble
- Forwarding decoder inputs and getting scores from all models
- Averaging predictions (logits) from multiple models
- Handling incremental state for efficient decoding

### Search Strategies

Fairseq provides various search strategies that define how the decoder explores the output space during generation:

```mermaid
classDiagram
    class Search {
        <<abstract>>
        +tgt_dict
        +step()
        +init_constraints()
        +update_constraints()
        +prune_sentences()
    }
    
    class BeamSearch {
        +step()
    }
    
    class LengthConstrainedBeamSearch {
        +min_len_a/b
        +max_len_a/b
        +step()
    }
    
    class LexicallyConstrainedBeamSearch {
        +constraint_states
        +step()
        +step_sentence()
    }
    
    class DiverseBeamSearch {
        +num_groups
        +diversity_strength
        +step()
    }
    
    class Sampling {
        +sampling_topk
        +sampling_topp
        +step()
    }
    
    Search <|-- BeamSearch
    Search <|-- LengthConstrainedBeamSearch
    Search <|-- LexicallyConstrainedBeamSearch
    Search <|-- DiverseBeamSearch
    Search <|-- Sampling
```

Sources: [fairseq/search.py:20-103](). [fairseq/search.py:104-147](). [fairseq/search.py:149-210](). [fairseq/search.py:212-526](). [fairseq/search.py:528-551](). [fairseq/search.py:553-696](). [fairseq/search.py:699-763]().

1. **BeamSearch**: Standard beam search algorithm that maintains a fixed number of hypotheses.

2. **PrefixConstrainedBeamSearch**: Allows specifying constraints on what tokens can be generated at each step.

3. **LexicallyConstrainedBeamSearch**: Implements constrained beam search to ensure specific words appear in the output.

4. **LengthConstrainedBeamSearch**: Uses source length to constrain the minimum and maximum output length.

5. **DiverseBeamSearch**: Promotes diversity in the beam by grouping hypotheses and penalizing similarities.

6. **Sampling**: Implements sampling-based approaches including top-k and nucleus (top-p) sampling.

## Generation Process Workflow

The following diagram illustrates the detailed workflow during a generation operation:

```mermaid
sequenceDiagram
    participant User as "CLI/API"
    participant Gen as "SequenceGenerator"
    participant Model as "EnsembleModel"
    participant Search as "SearchStrategy"
    
    User->>Gen: forward(sample)
    Gen->>Model: forward_encoder(net_input)
    Model-->>Gen: encoder_outputs
    
    loop For each step until max_len or EOS
        Gen->>Model: forward_decoder(tokens[:step+1], encoder_out)
        Model-->>Gen: lprobs, attention_scores
        Gen->>Gen: apply penalties (UNK, length, etc.)
        Gen->>Search: step(lprobs, scores)
        Search-->>Gen: candidate_scores, indices, beam_indices
        Gen->>Gen: handle finished hypotheses
        Gen->>Gen: update tokens and scores
        Gen->>Model: reorder_incremental_state
    end
    
    Gen->>Gen: finalize and sort hypotheses
    Gen-->>User: return finalized hypotheses
```

Sources: [fairseq/sequence_generator.py:206-594]().

Key steps in the generation process:

1. **Encoder Forward Pass**: Process input sequence through the encoder
2. **Initialization**: Initialize beam state and buffers
3. **Iterative Decoding**: For each step in sequence generation:
   - Generate token probabilities using the decoder
   - Apply penalties and constraints
   - Select top candidates using the search strategy
   - Update beam state
   - Handle finished hypotheses
4. **Finalization**: Sort and finalize hypotheses
5. **Return Results**: Return the completed translations/generations

## Command-line Interface Tools

Fairseq provides several command-line tools for generation and inference:

### fairseq-generate

Used for batch generation from processed data with a trained model.

```mermaid
flowchart TD
    A["fairseq-generate"] --> B["Load model"]
    B --> C["Load data"]
    C --> D["Initialize generator"]
    D --> E["Process batches"]
    E --> F["Generate outputs"]
    F --> G["Score outputs"]
    G --> H["Print results"]
```

Sources: [fairseq_cli/generate.py:28-65](). [fairseq_cli/generate.py:164-205]().

Key features:
- Batch processing of test data
- Support for model ensembles and language models
- Output formatting with source, target, and hypothesis
- Evaluation metrics calculation

### fairseq-interactive

Enables real-time inference with trained models for interactive use.

```mermaid
flowchart TD
    A["fairseq-interactive"] --> B["Load model"]
    B --> C["Initialize generator"]
    C --> D["Read input buffer"]
    D --> E["Create batches"]
    E --> F["Generate hypothesis"]
    F --> G["Format and display"]
    G --> D
```

Sources: [fairseq_cli/interactive.py:40-108](). [fairseq_cli/interactive.py:108-334]().

Key features:
- Interactive input processing
- Buffered reading of input lines
- On-the-fly tokenization and BPE
- Support for constrained decoding

### fairseq-eval-lm

Evaluates language models by calculating perplexity and other metrics.

```mermaid
flowchart TD
    A["fairseq-eval-lm"] --> B["Load model"]
    B --> C["Initialize scorer"]
    C --> D["Process batches"]
    D --> E["Calculate token probabilities"]
    E --> F["Compute perplexity"]
    F --> G["Report metrics"]
```

Sources: [fairseq_cli/eval_lm.py:37-201](). [fairseq_cli/eval_lm.py:236-336]().

Key features:
- Perplexity calculation
- Token probability analysis
- Word statistics

## Advanced Features

### Constrained Decoding

Fairseq supports several forms of constrained decoding:

1. **Lexically Constrained Decoding**: Ensures specific phrases appear in the output.
   - Implemented in `LexicallyConstrainedBeamSearch`
   - Uses constraint states to track which constraints have been met
   - Dynamically allocates beam entries to make progress on constraints

2. **Prefix-Constrained Decoding**: Forces the output to begin with specific tokens.
   - Implemented using `prefix_tokens` parameter in `SequenceGenerator._generate`
   - Useful for guided generation and interactive refinement

3. **Length-Constrained Decoding**: Controls output length based on source length.
   - Implemented in `LengthConstrainedBeamSearch`
   - Uses min/max length parameters

Sources: [fairseq/search.py:212-526](). [fairseq/sequence_generator.py:596-628]().

### Ensemble Decoding

The `EnsembleModel` supports decoding with multiple models:

1. **Model Combination**: Averages log probabilities from multiple models for improved accuracy.
2. **Handling Heterogeneous Models**: Supports models with different architectures or parameters.
3. **Incremental State Management**: Efficiently manages incremental states for all models.

Sources: [fairseq/sequence_generator.py:760-912]().

### N-gram Blocking

N-gram repeat blocking prevents the generation of repetitive phrases:

```python
# Example usage
generator = SequenceGenerator(models, tgt_dict, beam_size=5, no_repeat_ngram_size=3)
```

This prevents any 3-gram from appearing more than once in the generated output.

Sources: [fairseq/sequence_generator.py:109-112](). [fairseq/sequence_generator.py:421-422]().

### Diverse Beam Search

Promotes diversity in generation by:

1. **Group-Based Decoding**: Divides the beam into groups 
2. **Diversity Penalty**: Penalizes similar choices across groups
3. **Cumulative Penalty**: Optionally increases penalty for similar prefixes

Sources: [fairseq/search.py:553-696]().

### Sampling-Based Generation

Supports various sampling methods:

1. **Top-K Sampling**: Samples from the top-k most likely tokens
2. **Top-P (Nucleus) Sampling**: Samples from the minimal set of tokens whose cumulative probability exceeds a threshold
3. **Temperature Sampling**: Adjusts the sharpness of the distribution before sampling

Sources: [fairseq/search.py:699-763]().

## Integration with Models

The generation system is designed to work with any Fairseq sequence model that follows the encoder-decoder pattern. Key integration points include:

```mermaid
flowchart TD
    A["Task.build_generator()"] --> B["SequenceGenerator"]
    C["Task.inference_step()"] --> B
    
    B --> D["Model.encoder.forward()"]
    B --> E["Model.decoder.forward()"]
    B --> F["Model.get_normalized_probs()"]
    
    subgraph "Transformer Integration"
        G["TransformerEncoder"]
        H["TransformerDecoder"]
        I["TransformerModel"]
    end
    
    D --> G
    E --> H
    F --> I
```

Sources: [fairseq/sequence_generator.py:280-281](). [fairseq/sequence_generator.py:360-374](). [fairseq/models/transformer/transformer_encoder.py:135-266]().

The generation system expects models to provide:

1. **Forward methods**: For encoder and decoder components
2. **Incremental decoding support**: For efficient token-by-token generation
3. **Normalized probabilities**: To obtain token likelihoods
4. **Reordering methods**: To handle beam reordering during generation

## Performance Considerations

1. **Batch Processing**: All generation happens in batches for better GPU utilization
2. **Incremental Decoding**: Reuses past computations to avoid redundant operations
3. **Early Stopping**: Ends generation once all hypotheses are finished
4. **Beam Pruning**: Removes finished sentences from the batch

Sources: [fairseq/sequence_generator.py:341-375](). [fairseq/sequence_generator.py:478-516]().

## Usage Examples

### Basic Generation

To generate outputs from a trained model:

```bash
fairseq-generate $DATA_DIR \
    --path $MODEL_PATH \
    --beam 5 \
    --lenpen 1.0 \
    --batch-size 128
```

### Interactive Generation

For real-time translation or text generation:

```bash
fairseq-interactive $DATA_DIR \
    --path $MODEL_PATH \
    --beam 5 \
    --source-lang $SRC \
    --target-lang $TGT
```

### Language Model Evaluation

To evaluate a language model:

```bash
fairseq-eval-lm $DATA_DIR \
    --path $MODEL_PATH \
    --batch-size 64 \
    --gen-subset test
```

Sources: [fairseq_cli/generate.py:401-413](). [fairseq_cli/interactive.py:333-347](). [fairseq_cli/eval_lm.py:339-347]().

---

