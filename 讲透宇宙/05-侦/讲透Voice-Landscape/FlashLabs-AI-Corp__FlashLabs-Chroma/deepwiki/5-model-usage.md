<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 5 Model Usage · fetched 2026-12-09 -->

# Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This page provides a comprehensive guide to using the Chroma model for inference, including loading the model, running generation, and handling outputs. It focuses on practical usage patterns for developers who want to integrate Chroma into their applications.

For initial setup and installation, see [Installation](#2.1). For details on preparing conversation inputs and audio processing, see [Input Processing](#4). For implementation details and extending the model, see [Model Implementation](#6).

## Overview

The Chroma model follows the standard Hugging Face Transformers interface and can be loaded using `AutoModelForCausalLM` and `AutoProcessor`. The primary interaction pattern involves:

1. Loading the model and processor from the Hub or local path
2. Preparing inputs using the processor (see [ChromaProcessor](#4.1))
3. Calling `generate()` with generation parameters
4. Decoding the output audio codebooks using the codec

The model returns raw audio codebooks that must be decoded to produce playable audio waveforms.

## Model Loading

### Loading from Hugging Face Hub

The standard approach uses `AutoModelForCausalLM.from_pretrained()` with the model ID `FlashLabs/Chroma-4B`:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto"
)

processor = AutoProcessor.from_pretrained(
    model_id,
    trust_remote_code=True
)
```

The `trust_remote_code=True` parameter is required because Chroma uses custom modeling code not in the standard Transformers library [chroma/modeling_chroma.py:1-882]().

**Key Parameters:**

| Parameter | Purpose | Recommended Value |
|-----------|---------|-------------------|
| `trust_remote_code` | Enables custom modeling code | `True` (required) |
| `device_map` | Automatic device placement | `"auto"` for multi-GPU |
| `torch_dtype` | Model precision | `torch.bfloat16` for memory efficiency |

### Loading from Local Path

To load from a local directory:

```python
model_path = "/path/to/local/chroma-4b"

model = AutoModelForCausalLM.from_pretrained(
    model_path,
    trust_remote_code=True,
    device_map="auto"
)

processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
```

The local path must contain:
- `config.json` - Model configuration
- Model weights (`model.safetensors` or `pytorch_model.bin`)
- Processor files (`preprocessor_config.json`, `tokenizer.json`, etc.)

### Device Placement and Memory Optimization

```mermaid
graph TB
    subgraph "Model Components and Device Placement"
        Model["ChromaForConditionalGeneration"]
        Thinker["thinker<br/>Qwen2_5OmniThinkerForConditionalGeneration"]
        Backbone["backbone<br/>ChromaBackboneForCausalLM"]
        Decoder["decoder<br/>ChromaDecoderForCausalLM"]
        Codec["codec_model<br/>MimiModel"]
    end
    
    subgraph "Device Placement Strategies"
        Auto["device_map='auto'<br/>Automatic distribution"]
        Manual["device_map=custom_dict<br/>Manual assignment"]
        Single["device='cuda:0'<br/>Single GPU"]
    end
    
    Model --> Thinker
    Model --> Backbone
    Model --> Decoder
    Model --> Codec
    
    Auto -.optimal for.-> Model
    Manual -.fine control.-> Model
    Single -.small models.-> Model
```

**Memory Optimization Strategies:**

1. **Automatic Device Mapping** (`device_map="auto"`):
   - Distributes model components across available GPUs
   - Handles CPU offloading when GPU memory is insufficient
   - Recommended for most use cases

2. **Reduced Precision** (`torch_dtype=torch.bfloat16`):
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_id,
       trust_remote_code=True,
       device_map="auto",
       torch_dtype=torch.bfloat16  # Reduces memory by ~50%
   )
   ```

3. **Manual Device Assignment**:
   ```python
   device_map = {
       "thinker": "cuda:0",
       "backbone": "cuda:0",
       "decoder": "cuda:1",
       "codec_model": "cuda:1"
   }
   model = AutoModelForCausalLM.from_pretrained(
       model_id,
       trust_remote_code=True,
       device_map=device_map
   )
   ```

**Hardware Requirements:**

| Configuration | GPU Memory | Notes |
|--------------|------------|-------|
| Minimum | 24GB (single GPU) | Use bfloat16, device_map="auto" |
| Recommended | 2x24GB GPUs | Optimal performance |
| CPU Offloading | 16GB GPU + 64GB RAM | Slower but functional |

Sources: [README.md:72-88](), [README.md:182-192](), [chroma/modeling_chroma.py:464-484]()

## Basic Inference

### Inference Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Processor as ChromaProcessor
    participant Model as ChromaForConditionalGeneration
    participant PrepareInputs as prepare_inputs_for_generation
    participant Generate as generate method
    participant Codec as codec_model.decode
    
    User->>Processor: conversation, prompt_audio, prompt_text
    Processor->>Processor: apply_chat_template()
    Processor->>Processor: load_audio()
    Processor->>Model: BatchFeature dict
    
    Note over Model: User calls model.generate(**inputs)
    Model->>PrepareInputs: Initial call
    PrepareInputs->>PrepareInputs: _build_prompt_embeds()
    PrepareInputs->>PrepareInputs: codec_model.encode(input_values)
    PrepareInputs-->>Generate: input_embeddings
    
    loop Generation Loop
        Generate->>PrepareInputs: Subsequent calls
        PrepareInputs->>PrepareInputs: Update thinker state
        PrepareInputs->>PrepareInputs: Inject thinker tokens
        PrepareInputs-->>Generate: Updated embeddings
        Generate->>Model: forward()
        Model-->>Generate: Codebook logits
        Generate->>Generate: Sample next codebooks
    end
    
    Generate-->>User: output [B, num_codebooks, T]
    User->>Codec: decode(output.permute(0,2,1))
    Codec-->>User: audio_values [B, 1, audio_len]
```

### Complete Inference Example

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

# 1. Load model and processor
model_id = "FlashLabs/Chroma-4B"
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto"
)
processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)

# 2. Prepare conversation (see section 4.2 for details)
conversation = [[
    {
        "role": "system",
        "content": [{"type": "text", "text": "You are Chroma, a helpful assistant."}]
    },
    {
        "role": "user",
        "content": [{"type": "audio", "audio": "path/to/user_audio.wav"}]
    }
]]

# 3. Process inputs
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=["path/to/reference.wav"],  # Optional: for voice cloning
    prompt_text=["Reference text"]            # Optional: for voice cloning
)

# 4. Move to device
device = model.device
inputs = {k: v.to(device) for k, v in inputs.items()}

# 5. Generate
output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True
)

# 6. Decode audio
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
# audio_values shape: [B, 1, audio_length] at 24kHz
```

### Generation Parameters

The `generate()` method accepts standard Hugging Face generation parameters plus Chroma-specific options:

```mermaid
graph LR
    subgraph "Generation Parameters"
        Inputs["**inputs<br/>from processor"]
        MaxTokens["max_new_tokens<br/>Controls output length"]
        Sampling["do_sample=True<br/>Enable sampling"]
        Temp["temperature<br/>Sampling randomness"]
        TopP["top_p<br/>Nucleus sampling"]
        Cache["use_cache=True<br/>Enable KV cache"]
    end
    
    subgraph "Internal Generation"
        PrepInputs["prepare_inputs_for_generation"]
        Forward["forward pass"]
        Sample["_sample"]
        Stop["Stopping criteria"]
    end
    
    Inputs --> PrepInputs
    MaxTokens --> Stop
    Sampling --> Sample
    Temp --> Sample
    TopP --> Sample
    Cache --> Forward
    
    PrepInputs --> Forward
    Forward --> Sample
    Sample --> Stop
```

**Core Parameters:**

| Parameter | Type | Description | Recommended Value |
|-----------|------|-------------|-------------------|
| `max_new_tokens` | int | Maximum audio frames to generate | 100-200 for short responses |
| `do_sample` | bool | Enable stochastic sampling | `True` for natural speech |
| `temperature` | float | Sampling temperature (0.0-1.0) | 0.7 for balanced randomness |
| `top_p` | float | Nucleus sampling threshold | 0.9 for diverse outputs |
| `use_cache` | bool | Enable KV caching | `True` (required for efficiency) |

**Audio Length Calculation:**

Each generated token represents one audio frame at 24kHz. The relationship is:
- 1 audio frame = 1920 samples = 80ms at 24kHz
- `max_new_tokens=100` → ~8 seconds of audio
- Formula: `duration_seconds = max_new_tokens * 1920 / 24000`

This is configured via `config.audio_frame_freq = 1920` in [chroma/configuration_chroma.py]().

Sources: [README.md:90-162](), [chroma/modeling_chroma.py:500-653](), [chroma/generation_chroma.py]()

## Voice Cloning

Voice cloning is achieved by providing reference audio and text prompts that guide the style of generated speech. The model learns to match the prosody, tone, and characteristics of the reference audio.

### Voice Cloning Mechanism

```mermaid
graph TB
    subgraph "Reference Inputs"
        RefAudio["prompt_audio<br/>List of WAV file paths"]
        RefText["prompt_text<br/>List of text strings"]
    end
    
    subgraph "ChromaProcessor Processing"
        LoadAudio["load_audio()<br/>Resample to 24kHz"]
        Tokenize["tokenizer<br/>Encode text"]
        ApplyTemplate["apply_chat_template()<br/>Format conversation"]
    end
    
    subgraph "Model Processing"
        EncodeAudio["codec_model.encode()<br/>Audio → codebooks"]
        BuildPrompt["_build_prompt_embeds()<br/>Construct input sequence"]
        Generation["Generation loop<br/>Guided by prompt"]
    end
    
    subgraph "Prompt Embedding Structure"
        TextStart["text_start_token"]
        PromptText["Embedded prompt text"]
        TextEnd["text_end_token"]
        PromptAudioEmb["Embedded prompt audio"]
        EOSToken["eos_token_audio"]
    end
    
    RefAudio --> LoadAudio
    RefText --> Tokenize
    LoadAudio --> EncodeAudio
    Tokenize --> ApplyTemplate
    ApplyTemplate --> BuildPrompt
    EncodeAudio --> BuildPrompt
    
    BuildPrompt --> TextStart
    TextStart --> PromptText
    PromptText --> TextEnd
    TextEnd --> PromptAudioEmb
    PromptAudioEmb --> EOSToken
    EOSToken --> Generation
```

### Using Voice Cloning

**Basic Voice Cloning:**

```python
# Load reference audio and text
prompt_audio = ["path/to/reference_speaker.wav"]
prompt_text = ["The text spoken in the reference audio"]

# Process with prompts
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)

# Generate with cloned voice
output = model.generate(**inputs.to(device), max_new_tokens=100)
```

**Multiple Reference Examples:**

```python
# Provide multiple reference pairs for stronger conditioning
prompt_audio = [
    "speaker1_example1.wav",
    "speaker1_example2.wav"
]
prompt_text = [
    "First reference sentence",
    "Second reference sentence"
]
```

**Helper Function for Organized Prompts:**

```python
def load_prompt(speaker_name):
    """Load prompt audio and text for a specific speaker."""
    text_path = f"prompts/{speaker_name}.txt"
    audio_path = f"prompts/{speaker_name}.wav"
    
    with open(text_path, "r", encoding="utf-8") as f:
        prompt_text = f.read()
    
    return [prompt_text], [audio_path]

# Usage
prompt_text, prompt_audio = load_prompt("speaker_001")
```

### Voice Cloning Implementation Details

The voice cloning mechanism is implemented in `_build_prompt_embeds()` [chroma/modeling_chroma.py:683-744]():

1. **Encoding Reference Audio**: The reference audio is encoded into codebooks using the Mimi codec
2. **Embedding Audio Frames**: Codebooks are embedded using `backbone.emb_audio_frames()`
3. **Sequence Construction**: The prompt is constructed as:
   - `text_start_token` (ID 151665)
   - Embedded prompt text
   - `text_end_token` (ID 151666)
   - Embedded prompt audio frames
   - `eos_token_audio` (zero vector)

4. **Attention Masking**: The `input_values_cutoffs` parameter ensures variable-length audio is properly masked

**Key Configuration:**

| Config Parameter | Value | Purpose |
|-----------------|-------|---------|
| `text_start_token_id` | 151665 | Marks start of prompt text |
| `text_end_token_id` | 151666 | Marks end of prompt text |
| `audio_frame_freq` | 1920 | Samples per audio frame |

Sources: [README.md:122-140](), [chroma/modeling_chroma.py:683-744]()

## Output Formats

### Understanding Model Output

The `generate()` method returns raw audio codebooks as a PyTorch tensor:

```mermaid
graph TB
    subgraph "Generation Output"
        Output["output<br/>torch.Tensor"]
        Shape["Shape: [B, num_codebooks, T]"]
        B["B = Batch size"]
        NumCodebooks["num_codebooks = 32"]
        T["T = Time steps (generated tokens)"]
    end
    
    subgraph "Codebook Structure"
        CB0["Codebook 0<br/>From Backbone"]
        CB1to31["Codebooks 1-31<br/>From Decoder"]
        Values["Values: 0-2050<br/>vocab_size=2051"]
    end
    
    subgraph "Decoding Process"
        Permute["output.permute(0, 2, 1)<br/>[B, T, 32] → [B, 32, T]"]
        CodecDecode["codec_model.decode()<br/>Mimi 24kHz decoder"]
        AudioValues["audio_values<br/>[B, 1, audio_length]"]
    end
    
    Output --> Shape
    Shape --> B
    Shape --> NumCodebooks
    Shape --> T
    
    NumCodebooks --> CB0
    NumCodebooks --> CB1to31
    CB0 --> Values
    CB1to31 --> Values
    
    Output --> Permute
    Permute --> CodecDecode
    CodecDecode --> AudioValues
```

### Decoding Audio Output

**Step-by-Step Decoding:**

```python
# After generation
output = model.generate(**inputs, max_new_tokens=100)
# output shape: [batch_size, 32, time_steps]

# Permute to [batch_size, time_steps, 32] for codec
output_permuted = output.permute(0, 2, 1)

# Decode using Mimi codec
decoded = model.codec_model.decode(output_permuted)
audio_values = decoded.audio_values
# audio_values shape: [batch_size, 1, audio_length]

# Extract single audio (if batch_size=1)
audio_array = audio_values[0].cpu().detach().numpy()
# Shape: [1, audio_length] or squeeze to [audio_length]
```

**Output Specifications:**

| Property | Value | Description |
|----------|-------|-------------|
| Sample Rate | 24000 Hz | Configured in Mimi codec |
| Channels | 1 (mono) | Single channel audio |
| Bit Depth | 32-bit float | PyTorch tensor format |
| Codebook Vocab | 2051 tokens | Including special tokens |

### Saving and Playing Audio

**Save to WAV File:**

```python
import soundfile as sf
import numpy as np

# Decode audio
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
audio_array = audio_values[0, 0].cpu().detach().numpy()

# Save to file
sf.write("generated_audio.wav", audio_array, 24000)
```

**Play in Jupyter Notebook:**

```python
from IPython.display import Audio, display

audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
audio_array = audio_values[0].cpu().detach().numpy()

# Display audio player
display(Audio(audio_array, rate=24000))
```

**Stream to Audio Device:**

```python
import sounddevice as sd

audio_array = audio_values[0, 0].cpu().detach().numpy()
sd.play(audio_array, 24000)
sd.wait()  # Wait until playback is finished
```

### Batch Processing

When processing multiple inputs simultaneously:

```python
# Generate for batch
output = model.generate(**batch_inputs, max_new_tokens=100)
# output shape: [batch_size, 32, time_steps]

# Decode entire batch
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
# audio_values shape: [batch_size, 1, audio_length]

# Extract individual outputs
for i in range(batch_size):
    audio = audio_values[i, 0].cpu().numpy()
    sf.write(f"output_{i}.wav", audio, 24000)
```

### Codebook Token Mapping

The model uses specific token IDs for special purposes:

```mermaid
graph LR
    subgraph "Special Tokens"
        PadToken["codebook_pad_token_id<br/>2050"]
        EOSToken["codebook_eos_token_id<br/>0"]
        RegularTokens["Regular audio tokens<br/>1-2049"]
    end
    
    subgraph "Usage"
        PadUsage["Padding variable-length audio"]
        EOSUsage["End of audio sequence"]
        AudioUsage["Actual audio content"]
    end
    
    PadToken -.-> PadUsage
    EOSToken -.-> EOSUsage
    RegularTokens -.-> AudioUsage
```

**Special Token Configuration:**

| Token | ID | Purpose |
|-------|----|---------| 
| `codebook_pad_token_id` | 2050 | Padding for variable-length sequences |
| `codebook_eos_token_id` | 0 | End of sequence marker |
| Regular tokens | 1-2049 | Actual audio codebook values |

Sources: [README.md:156-162](), [chroma/modeling_chroma.py:712-714](), [chroma/configuration_chroma.py]()

## Common Usage Patterns

### Pattern 1: Simple Question-Answer

```python
# User asks a question via audio
conversation = [[
    {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
    {"role": "user", "content": [{"type": "audio", "audio": "question.wav"}]}
]]

inputs = processor(conversation, add_generation_prompt=True, tokenize=False)
output = model.generate(**inputs.to(device), max_new_tokens=150)
audio = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
```

### Pattern 2: Multi-Turn Conversation

```python
# Continue a conversation with multiple turns
conversation = [[
    {"role": "system", "content": [{"type": "text", "text": "You are Chroma."}]},
    {"role": "user", "content": [{"type": "audio", "audio": "turn1.wav"}]},
    {"role": "assistant", "content": [{"type": "audio", "audio": "response1.wav"}]},
    {"role": "user", "content": [{"type": "audio", "audio": "turn2.wav"}]}
]]

inputs = processor(conversation, add_generation_prompt=True, tokenize=False)
output = model.generate(**inputs.to(device), max_new_tokens=150)
```

### Pattern 3: Text + Audio Input

```python
# Combine text instructions with audio
conversation = [[
    {"role": "user", "content": [
        {"type": "text", "text": "Summarize this audio in a cheerful voice:"},
        {"type": "audio", "audio": "content.wav"}
    ]}
]]

# Use voice cloning for "cheerful voice"
prompt_text, prompt_audio = load_prompt("cheerful_speaker")
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)
```

### Pattern 4: Batch Processing Multiple Queries

```python
# Process multiple independent queries
conversations = [
    [{"role": "user", "content": [{"type": "audio", "audio": "query1.wav"}]}],
    [{"role": "user", "content": [{"type": "audio", "audio": "query2.wav"}]}],
    [{"role": "user", "content": [{"type": "audio", "audio": "query3.wav"}]}]
]

# Process batch
all_outputs = []
for conv in conversations:
    inputs = processor(conv, add_generation_prompt=True, tokenize=False)
    output = model.generate(**inputs.to(device), max_new_tokens=100)
    all_outputs.append(output)
```

Sources: [README.md:90-162](), [chroma/modeling_chroma.py:500-653]()

---

