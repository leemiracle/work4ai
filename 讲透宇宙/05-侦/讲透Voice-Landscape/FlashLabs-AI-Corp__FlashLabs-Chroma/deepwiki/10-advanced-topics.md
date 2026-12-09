<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 10 Advanced Topics · fetched 2026-12-09 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/generation_chroma.py](chroma/generation_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This document covers advanced usage patterns and implementation details for experienced users and developers who want to train, customize, or extend the FlashLabs Chroma system. Topics include training and fine-tuning procedures, implementing custom generation strategies, and extending the model architecture.

For basic model usage and inference, see [Model Usage](#5). For understanding the core architecture before customization, see [Architecture](#3). For complete API documentation, see [API Reference](#9).

---

## Training and Fine-tuning

### Forward Pass Architecture

The Chroma training pipeline involves coordinated forward passes through multiple components. Unlike standard autoregressive models, Chroma requires careful orchestration of the Thinker, Backbone, and Decoder components.

```mermaid
graph TB
    Input["Training Inputs"]
    
    subgraph "Thinker Processing"
        ThinkerInput["thinker_input_ids<br/>thinker_attention_mask<br/>thinker_input_features"]
        ThinkerForward["Qwen2_5OmniThinkerForConditionalGeneration.forward()"]
        ThinkerOutput["thinker_hidden_states<br/>thinker_logits"]
    end
    
    subgraph "Backbone Processing"
        BackboneInput["input_embeddings<br/>(from thinker + audio)"]
        BackboneForward["ChromaBackboneForCausalLM.forward()"]
        BackboneLoss["backbone.loss_fn()<br/>codebook0 prediction"]
        BackboneOutput["backbone_hidden_states<br/>backbone_logits"]
    end
    
    subgraph "Decoder Processing"
        DecoderInput["inputs_embeds<br/>(from backbone embeddings)"]
        DecoderForward["ChromaDecoderForCausalLM.forward()"]
        DecoderLoss["decoder.loss_fn()<br/>codebooks 1-31 prediction"]
        DecoderOutput["decoder_logits"]
    end
    
    subgraph "Loss Computation"
        TotalLoss["Combined Loss:<br/>backbone_loss + decoder_loss"]
    end
    
    Input --> ThinkerInput
    ThinkerInput --> ThinkerForward
    ThinkerForward --> ThinkerOutput
    
    ThinkerOutput --> BackboneInput
    BackboneInput --> BackboneForward
    BackboneForward --> BackboneLoss
    BackboneLoss --> BackboneOutput
    
    BackboneOutput --> DecoderInput
    DecoderInput --> DecoderForward
    DecoderForward --> DecoderLoss
    DecoderLoss --> DecoderOutput
    
    BackboneLoss --> TotalLoss
    DecoderLoss --> TotalLoss
```

**Forward Pass Flow for Training**

Sources: [chroma/modeling_chroma.py:746-799]()

### Loss Functions

Each component implements its own loss computation strategy:

#### Backbone Loss Function

The Backbone computes cross-entropy loss for codebook 0 prediction. The implementation shifts labels to align with autoregressive prediction:

| Step | Operation | Shape |
|------|-----------|-------|
| 1. Pad labels | `F.pad(labels, (0, 1), value=ignore_index)` | `[B, seq_len+1]` |
| 2. Shift labels | `labels[..., 1:].contiguous()` | `[B, seq_len]` |
| 3. Flatten | `shift_labels.view(-1)` | `[B*seq_len]` |
| 4. Compute loss | `F.cross_entropy(logits, shift_labels)` | scalar |

The ignore index `-100` masks positions that should not contribute to the loss.

Sources: [chroma/modeling_chroma.py:180-195]()

#### Decoder Loss Function

The Decoder computes loss across all 31 codebooks (codebooks 1-31) simultaneously using a flattened representation:

```mermaid
graph LR
    LogitsIn["logits<br/>[B, 31, 2051]"]
    LabelsIn["labels<br/>[B, 31]"]
    
    Flatten1["logits.view(-1, 2051)<br/>[B*31, 2051]"]
    Flatten2["labels.view(-1)<br/>[B*31]"]
    
    CE["F.cross_entropy()"]
    Loss["scalar loss"]
    
    LogitsIn --> Flatten1
    LabelsIn --> Flatten2
    Flatten1 --> CE
    Flatten2 --> CE
    CE --> Loss
```

**Decoder Multi-Codebook Loss Computation**

This approach treats each codebook prediction independently while computing a single combined loss value.

Sources: [chroma/modeling_chroma.py:315-328]()

### Training Input Format

During training, the forward pass expects specific input formats:

**Backbone Training Inputs:**
- `input_embeddings`: `[B, seq_len, 2048]` - Pre-computed embeddings from Thinker or audio
- `labels`: `[B, seq_len]` - Target codebook 0 IDs

**Decoder Training Inputs:**
- `inputs_embeds`: `[B, seq_len, num_codebooks, 2048]` - Embeddings from Backbone's audio embedding layer
- `labels`: `[B, seq_len, num_codebooks-1]` - Target codebook IDs for codebooks 1-31

The Decoder supports 4D input embeddings during training, which are reshaped internally to `[B*seq_len, num_codebooks, 2048]` for processing.

Sources: [chroma/modeling_chroma.py:356-390]()

### Weight Tying Strategy

Chroma implements weight tying between the Backbone and Decoder audio embeddings to reduce memory footprint and ensure consistency:

```python
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": 
    "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

The `_tie_weights()` method enforces this constraint, ensuring both components share the same embedding matrix for audio tokens.

Sources: [chroma/modeling_chroma.py:469-492]()

---

## Custom Generation Strategies

### Overriding the Generation Loop

The `ChromaGenerationMixin` class extends `transformers.GenerationMixin` to implement the custom two-stage generation process. Advanced users can modify generation behavior by overriding key methods.

#### Generation Loop Structure

```mermaid
sequenceDiagram
    participant User
    participant generate as "ChromaGenerationMixin.generate()"
    participant sample as "ChromaGenerationMixin._sample()"
    participant prepare as "prepare_inputs_for_generation()"
    participant forward as "ChromaForConditionalGeneration.forward()"
    participant decoder as "ChromaDecoderForCausalLM.generate()"
    
    User->>generate: Call with params
    generate->>sample: Invoke custom sampling
    
    loop Until stopping criteria
        sample->>prepare: Prepare model inputs
        prepare-->>sample: model_inputs dict
        sample->>forward: Backbone forward pass
        forward-->>sample: backbone_outputs
        sample->>decoder: Generate codebooks 1-31
        decoder-->>sample: frame_codes [B, 32]
        sample->>sample: Check stopping criteria
    end
    
    sample-->>generate: sequences [B, T, 32]
    generate-->>User: ChromaGenerateOutput
```

**Custom Generation Flow**

Sources: [chroma/generation_chroma.py:153-337]()

### Custom Sampling Functions

The generation system uses custom sampling functions that avoid CUDA synchronization for performance:

**`multinomial_sample_one_no_sync(probs)`**: Samples from a probability distribution without GPU synchronization by using the Gumbel-max trick:

```python
q = torch.empty_like(probs).exponential_(1)
return torch.argmax(probs / q, dim=-1, keepdim=True).to(dtype=torch.int)
```

**`sample_topk(logits, topk, temperature)`**: Implements top-k sampling with temperature scaling:

| Parameter | Purpose |
|-----------|---------|
| `logits` | Raw model outputs |
| `topk` | Number of top tokens to consider |
| `temperature` | Controls randomness (lower = more deterministic) |

This function filters logits, applies softmax, and samples from the resulting distribution.

Sources: [chroma/generation_chroma.py:37-54]()

### Modifying Stopping Criteria

Chroma implements custom stopping logic that checks for EOS tokens across all codebooks:

```python
unfinished_sequences = unfinished_sequences & ~(
    input_ids[:, -1, :-1] == self.config.codebook_eos_token_id
).all(-1)
```

To implement custom stopping criteria:

1. Override `_get_stopping_criteria()` in `ChromaGenerationMixin`
2. Add custom criteria to the `StoppingCriteriaList`
3. Ensure compatibility with multi-codebook format

**Note:** Chroma only supports `MaxLengthCriteria` by default. Other stopping criteria from transformers will be ignored with a warning.

Sources: [chroma/generation_chroma.py:88-99](), [chroma/generation_chroma.py:310-314]()

### Controlling Decoder Generation

The Decoder's generation behavior can be customized through the `decoder_*` prefix in generation kwargs:

```python
model.generate(
    input_ids=...,
    max_new_tokens=100,
    decoder_temperature=0.9,  # Controls decoder sampling
    decoder_top_k=50,         # Controls decoder top-k
    decoder_do_sample=True    # Enable/disable decoder sampling
)
```

The `_prepare_generation_config()` method extracts these parameters and applies them to the Decoder's generation config.

Sources: [chroma/generation_chroma.py:101-151]()

### Input Preparation Customization

The `prepare_inputs_for_generation()` method orchestrates the complex input assembly process, including the 1:2 thinker/audio interleaving pattern. Key customization points:

**State Management Keys:**

| Key | Type | Purpose |
|-----|------|---------|
| `PASSTHROUGH_KEYS` | list | State passed between generation steps |
| `ONE_TIME_KEYS` | list | State used only once (e.g., `input_values`) |

**Thinker Integration:** The method manages `thinker_flag` to control when Thinker tokens are injected into the input stream. When `thinker_flag=True`:
1. Thinker forward pass generates next token
2. Hidden state + token embedding are concatenated
3. `thinker_flag` is toggled to `False` for next step

Sources: [chroma/modeling_chroma.py:37-56](), [chroma/modeling_chroma.py:501-653]()

---

## Extending the Model

### Adding Custom Components

The Chroma architecture is designed for extensibility through its compositional structure. New components can be added by following the established patterns.

#### Component Integration Pattern

```mermaid
graph TB
    subgraph "Main Model: ChromaForConditionalGeneration"
        Init["__init__(config)"]
        Component1["self.thinker = Qwen2_5OmniThinkerForConditionalGeneration"]
        Component2["self.backbone = ChromaBackboneForCausalLM"]
        Component3["self.decoder = ChromaDecoderForCausalLM"]
        Component4["self.codec_model = MimiModel"]
        CustomComponent["self.custom_component = CustomModel"]
    end
    
    subgraph "Configuration"
        MainConfig["ChromaConfig"]
        SubConfig1["thinker_config"]
        SubConfig2["backbone_config"]
        SubConfig3["decoder_config"]
        SubConfig4["codec_config"]
        CustomConfig["custom_config"]
    end
    
    MainConfig --> SubConfig1
    MainConfig --> SubConfig2
    MainConfig --> SubConfig3
    MainConfig --> SubConfig4
    MainConfig --> CustomConfig
    
    SubConfig1 --> Component1
    SubConfig2 --> Component2
    SubConfig3 --> Component3
    SubConfig4 --> Component4
    CustomConfig --> CustomComponent
    
    Init --> Component1
    Init --> Component2
    Init --> Component3
    Init --> Component4
    Init --> CustomComponent
```

**Component Integration Architecture**

To add a custom component:

1. Create a config class that inherits from `PretrainedConfig`
2. Add the config to `ChromaConfig` as a sub-configuration
3. Instantiate the component in `ChromaForConditionalGeneration.__init__()`
4. Integrate the component's outputs in the forward pass

Sources: [chroma/modeling_chroma.py:473-483]()

### Modifying Audio Embeddings

The `ChromaAudioEmbedding` class implements a unique offset-based embedding strategy for multi-codebook audio tokens. To extend or modify this:

**Current Implementation:**

```python
class ChromaAudioEmbedding(nn.Module):
    def __init__(self, audio_num_codebooks, audio_vocab_size, hidden_size):
        super().__init__()
        self.embed_audio_tokens = nn.Embedding(
            num_embeddings=audio_num_codebooks * audio_vocab_size,
            embedding_dim=hidden_size
        )
        self.audio_vocab_size = audio_vocab_size
```

The embedding uses offsets to distinguish between codebooks:
- Codebook 0, token 5: Embedded as ID 5
- Codebook 1, token 5: Embedded as ID `vocab_size + 5`
- Codebook k, token t: Embedded as ID `k * vocab_size + t`

**Extension Points:**

1. **Learnable Codebook Projections:** Add per-codebook linear transformations
2. **Positional Encodings:** Inject codebook-specific positional information
3. **Hierarchical Embeddings:** Use different embedding dimensions per codebook

Sources: [chroma/modeling_chroma.py:128-149]()

### Custom Codebook Heads

The `ChromaCodebookHead` implements parallel prediction heads for multiple codebooks using batched matrix multiplication:

```python
class ChromaCodebookHead(nn.Module):
    def __init__(self, audio_num_codebooks, audio_vocab_size, hidden_size):
        super().__init__()
        self.weight = nn.Parameter(
            torch.empty(self.num_codebooks, self.hidden_size, self.vocab_size)
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: [B, num_codebook, input_dim]
        output = torch.bmm(
            x.transpose(0, 1),  # [num_codebook, B, input_dim]
            self.weight[:codebook_num, :, :]  # [num_codebook, input_dim, output_dim]
        )
        return output.transpose(0, 1)  # [B, num_codebook, output_dim]
```

To implement custom head architectures:

1. Subclass `ChromaCodebookHead`
2. Override `forward()` to implement custom logic
3. Optionally override `get_logits(x, codebook_id)` for single-codebook inference
4. Update `ChromaDecoderForCausalLM` to use the custom head

Sources: [chroma/modeling_chroma.py:248-288]()

### Integration with External Systems

#### Hooking into Generation Callbacks

The generation system supports `BaseStreamer` for real-time output processing:

```python
class CustomStreamer(BaseStreamer):
    def put(self, tokens):
        # Process tokens as they're generated
        # tokens shape: [B, num_codebooks]
        pass
    
    def end(self):
        # Called when generation completes
        pass

model.generate(..., streamer=CustomStreamer())
```

Sources: [chroma/generation_chroma.py:305-323]()

#### Custom Processor Extensions

The `ChromaProcessor` inherits from `Qwen2_5OmniProcessor` and can be extended to support additional input modalities:

1. Override `__call__()` to handle new input types
2. Extend `apply_chat_template()` for custom conversation formats
3. Add preprocessing methods for new modalities

Sources: Refer to processor documentation in [ChromaProcessor](#4.1)

### Model Compilation and Optimization

Chroma supports PyTorch model compilation for optimized inference:

```python
compile_forward = self._valid_auto_compile_criteria(model_kwargs, generation_config)
if compile_forward:
    model_forward = self.get_compiled_call(generation_config.compile_config)
```

The generation loop uses compiled forward passes after the initial prefill step to reduce overhead.

**Optimization Strategies:**

| Strategy | Method | Benefit |
|----------|--------|---------|
| Compilation | Set `generation_config.compile_config` | Faster forward passes |
| Caching | `use_cache=True` (default) | Reduced computation for autoregressive steps |
| Mixed Precision | `torch_dtype=torch.bfloat16` | Lower memory usage |
| Device Mapping | `device_map='auto'` | Automatic multi-GPU distribution |

Sources: [chroma/generation_chroma.py:207-209](), [chroma/generation_chroma.py:228-232]()

### Output Format Customization

The `ChromaOutputWithPast` dataclass defines the output structure. To add custom outputs:

```python
@dataclass
class CustomChromaOutput(ChromaOutputWithPast):
    custom_field: Optional[torch.Tensor] = None
```

Update `_build_outputs()` to populate custom fields:

```python
def _build_outputs(self, **kwargs) -> CustomChromaOutput:
    fields_names = [f.name for f in fields(CustomChromaOutput)]
    outputs = CustomChromaOutput(**{k: v for k, v in kwargs.items() if k in fields_names})
    return outputs
```

Sources: [chroma/modeling_chroma.py:59-94](), [chroma/modeling_chroma.py:800-803]()

---

