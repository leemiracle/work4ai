<!-- source: DeepWiki mcp.deepwiki.com · repo jasonppy/VoiceCraft · page 7 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [inference_tts_scale.py](inference_tts_scale.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



This page provides a comprehensive reference for VoiceCraft's programming interfaces, allowing developers to integrate and utilize the VoiceCraft neural codec language model for zero-shot speech editing and text-to-speech applications. For information on using the available user interfaces, see [User Interfaces](#3), and for details on working with specific tasks, see [Working with VoiceCraft](#5).

## VoiceCraft Model Architecture Overview

```mermaid
graph TD
    subgraph "VoiceCraft Model"
        voice["VoiceCraft Class"]
        
        subgraph "Embedding Components"
            text_emb["text_embedding"]
            audio_emb["audio_embedding"]
            mask_emb["mask_embedding"]
            text_pos["text_positional_embedding"]
            audio_pos["audio_positional_embedding"]
        end
        
        subgraph "Core Architecture"
            decoder["decoder (TransformerEncoder)"]
            predict["predict_layer"]
        end
        
        subgraph "Pattern & Mask Handling"
            pattern["DelayedPatternProvider"]
            mask_intervals["prepare_mask_intervals()"]
            rearrange["rearrange()"]
            shift["shift()"]
            insert_mask["insert_mask()"]
        end
        
        subgraph "Generation & Sampling"
            topk["topk_sampling()"]
            top_k_p["top_k_top_p_filtering()"]
            inference["inference()"]
        end
    end
    
    voice --> text_emb
    voice --> audio_emb
    voice --> mask_emb
    voice --> text_pos
    voice --> audio_pos
    voice --> decoder
    voice --> predict
    voice --> pattern
    voice --> mask_intervals
    voice --> rearrange
    voice --> shift
    voice --> insert_mask
    voice --> inference
    inference --> topk
    topk --> top_k_p
```

Sources: [models/voicecraft.py:90-96](), [models/voicecraft.py:106-195]()

## VoiceCraft Model API

### VoiceCraft Class

The `VoiceCraft` class is the core model class that implements the neural codec language model for speech editing and text-to-speech generation.

```mermaid
classDiagram
    class VoiceCraft {
        +__init__(args, config)
        +prepare_mask_intervals(y_lens)
        +rearrange(y, non_mask_intervals, mask_intervals)
        +shift(rearranged_y)
        +insert_mask(shifted_y)
        +cat_y(inserted_y, mask_position, y_lens)
        +embed_y(cated_y, mask_position, mask_value)
        +prepare_input_target(y, y_lens)
        +remove_mask(logits, mask_position, new_y_lens)
        +revert_pattern(patterns, logits_use)
        +dec_forward(x_input, x_lens, ...)
        +forward(batch)
        +inference(x, x_lens, y, mask_interval, ...)
    }
```

Sources: [models/voicecraft.py:90-113]()

#### Initialization

The `VoiceCraft` class can be initialized in two ways:

1. Using a `Namespace` object containing model configuration:
   ```python
   model = VoiceCraft(args=args)
   ```

2. Using a dictionary containing model configuration:
   ```python
   model = VoiceCraft(config=config)
   ```

The class also implements the `PyTorchModelHubMixin` interface, allowing models to be easily saved to and loaded from the Hugging Face Hub.

Key initialization parameters include:

| Parameter | Description |
|-----------|-------------|
| `n_codebooks` | Number of audio codebooks |
| `d_model` | Model dimension |
| `nhead` | Number of attention heads |
| `num_decoder_layers` | Number of decoder layers |
| `text_vocab_size` | Size of text vocabulary |
| `audio_vocab_size` | Size of audio vocabulary |

Sources: [models/voicecraft.py:96-126]()

#### Key Methods

##### `forward(batch)`

The main forward method used during training.

**Parameters:**
- `batch`: Dictionary containing:
  - `x`: Text tokens tensor of shape (N, S)
  - `x_lens`: Text lengths tensor of shape (N)
  - `y`: Audio tokens tensor of shape (N, K, T)
  - `y_lens`: Audio lengths tensor of shape (N)

**Returns:**
- Dictionary containing:
  - `loss`: Training loss
  - `top10acc`: Top-10 accuracy
  - `top10acc_by_codebook`: Top-10 accuracy per codebook
  - `effective_ntoken`: Number of effective tokens

Sources: [models/voicecraft.py:472-559]()

##### `inference(x, x_lens, y, mask_interval, ...)`

The main inference method for speech editing.

**Parameters:**
- `x`: Text tokens tensor of shape (1, L)
- `x_lens`: Text lengths tensor of shape (1)
- `y`: Audio tokens tensor of shape (1, T, K)
- `mask_interval`: List of tensors containing mask start and end positions
- `top_k`: Top-k for sampling (default: -100)
- `top_p`: Top-p for nucleus sampling (default: 1.0)
- `temperature`: Temperature for sampling (default: 1.0)
- `stop_repetition`: Stop repetition after this many tokens (default: -1)
- `kvcache`: Whether to use KV-caching for faster inference (default: 1)
- `silence_tokens`: List of token IDs representing silence (default: [1388,1898,131])

**Returns:**
- Generated audio tokens

Sources: [models/voicecraft.py:561-788]()

### Sampling Utilities

VoiceCraft provides utilities for controlled sampling during generation:

#### `top_k_top_p_filtering(logits, top_k, top_p, filter_value, min_tokens_to_keep)`

Filters a distribution of logits using top-k and/or nucleus (top-p) filtering.

**Parameters:**
- `logits`: Logits tensor of shape (batch size, vocabulary size)
- `top_k`: If > 0, keep only top k tokens with highest probability
- `top_p`: If < 1.0, keep tokens with cumulative probability >= top_p
- `filter_value`: Value to assign to filtered logits (default: -inf)
- `min_tokens_to_keep`: Minimum number of tokens to keep (default: 1)

**Returns:**
- Filtered logits tensor

Sources: [models/voicecraft.py:26-68]()

#### `topk_sampling(logits, top_k, top_p, temperature)`

Performs sampling from a distribution using top-k and top-p filtering.

**Parameters:**
- `logits`: Logits tensor
- `top_k`: Number of highest probability tokens to keep
- `top_p`: Cumulative probability threshold
- `temperature`: Temperature for softmax

**Returns:**
- Sampled token ID

Sources: [models/voicecraft.py:71-86]()

## Inference Functions

```mermaid
graph TD
    subgraph "TTS Inference Flow"
        input_text["Input Text"]
        tokenize_text["tokenize_text()"]
        text_tokens["Text Tokens"]
        audio_prompt["Audio Prompt"]
        tokenize_audio["tokenize_audio()"]
        audio_tokens["Audio Tokens"]
        
        inference_tts["model.inference_tts()"]
        generated_tokens["Generated Tokens"]
        audio_decoder["audio_tokenizer.decode()"]
        output_audio["Output Audio"]
    end
    
    input_text --> tokenize_text
    tokenize_text --> text_tokens
    audio_prompt --> tokenize_audio
    tokenize_audio --> audio_tokens
    
    text_tokens --> inference_tts
    audio_tokens --> inference_tts
    inference_tts --> generated_tokens
    generated_tokens --> audio_decoder
    audio_decoder --> output_audio
```

Sources: [inference_tts_scale.py:42-105]()

### Text-to-Speech Inference Functions

#### `inference_one_sample(model, model_args, phn2num, text_tokenizer, audio_tokenizer, audio_fn, target_text, device, decode_config, prompt_end_frame)`

Performs text-to-speech inference for a single sample.

**Parameters:**
- `model`: VoiceCraft model instance
- `model_args`: Model arguments
- `phn2num`: Dictionary mapping phonemes to numbers
- `text_tokenizer`: Text tokenizer instance
- `audio_tokenizer`: Audio tokenizer instance
- `audio_fn`: Path to reference audio file
- `target_text`: Target text to synthesize
- `device`: Device to run inference on
- `decode_config`: Dictionary of decoding configurations
- `prompt_end_frame`: End frame of the prompt audio

**Returns:**
- `concat_sample`: Concatenated original and generated audio
- `gen_sample`: Generated audio only

Sources: [inference_tts_scale.py:42-105]()

#### `get_model(exp_dir, device=None)`

Loads a VoiceCraft model from a saved checkpoint.

**Parameters:**
- `exp_dir`: Directory containing the model checkpoint
- `device`: Device to load the model on (default: None, which uses CUDA if available)

**Returns:**
- `model`: Loaded VoiceCraft model
- `model_args`: Model arguments
- `phn2num`: Dictionary mapping phonemes to numbers

Sources: [inference_tts_scale.py:107-125]()

## Trainer API

```mermaid
graph TD
    subgraph "Trainer Components"
        trainer["Trainer Class"]
        
        subgraph "Setup Methods"
            setup_meters["_setup_meters()"]
            setup_progress["_setup_progress()"]
            setup_models["_setup_models()"]
            setup_dataloader["_setup_dataloader()"]
            setup_optimizer["_setup_optimizer()"]
        end
        
        subgraph "Training Methods"
            train["train()"]
            validate["validate()"]
            validate_and_save["validate_and_save()"]
        end
    end
    
    trainer --> setup_meters
    trainer --> setup_progress
    trainer --> setup_models
    trainer --> setup_dataloader
    trainer --> setup_optimizer
    trainer --> train
    train --> validate_and_save
    validate_and_save --> validate
```

Sources: [steps/trainer.py:21-468]()

### Trainer Class

The `Trainer` class handles the training and validation of VoiceCraft models.

```mermaid
classDiagram
    class Trainer {
        +__init__(args, world_size, rank)
        +train()
        +validate_and_save()
        +validate(valid_loader, hide_progress)
        -_setup_meters()
        -_setup_progress()
        -_save_progress()
        -_setup_dataloader()
        -_setup_models()
        -_setup_optimizer()
        -seed_everything(seed)
    }
```

Sources: [steps/trainer.py:21-33]()

#### Initialization

**Parameters:**
- `args`: Training arguments
- `world_size`: Number of GPUs for distributed training
- `rank`: GPU rank for distributed training

Sources: [steps/trainer.py:23-54]()

#### Key Methods

##### `train()`

The main training loop.

Sources: [steps/trainer.py:55-196]()

##### `validate_and_save()`

Validates the model and saves checkpoints.

Sources: [steps/trainer.py:198-242]()

##### `validate(valid_loader=None, hide_progress=True)`

Validates the model on a validation dataset.

**Parameters:**
- `valid_loader`: Validation data loader (default: None, uses self.valid_loader)
- `hide_progress`: Whether to hide the progress bar (default: True)

**Returns:**
- Validation loss

Sources: [steps/trainer.py:244-293]()

## Integration Examples

### Loading a VoiceCraft Model

```python
from models.voicecraft import VoiceCraft
import torch

# Load from checkpoint
def load_model(checkpoint_path, device="cuda"):
    checkpoint = torch.load(checkpoint_path, map_location="cpu")
    model_args = checkpoint["config"]
    model = VoiceCraft(args=model_args)
    model.load_state_dict(checkpoint["model"])
    model.to(device)
    model.eval()
    return model, model_args

# Load from Hugging Face Hub
def load_from_hub(model_id, device="cuda"):
    model = VoiceCraft.from_pretrained(model_id)
    model.to(device)
    model.eval()
    return model
```

Sources: [inference_tts_scale.py:107-125]()

### Text-to-Speech Generation

```python
import torch
from data.tokenizer import AudioTokenizer, TextTokenizer, tokenize_text, tokenize_audio

def generate_speech(model, phn2num, text, reference_audio_path, device="cuda"):
    # Setup tokenizers
    text_tokenizer = TextTokenizer(backend="espeak")
    audio_tokenizer = AudioTokenizer(signature=None)
    
    # Tokenize text
    text_tokens = [phn2num[phn] for phn in 
                   tokenize_text(text_tokenizer, text=text.strip()) 
                   if phn in phn2num]
    text_tokens = torch.LongTensor(text_tokens).unsqueeze(0).to(device)
    text_tokens_lens = torch.LongTensor([text_tokens.shape[-1]]).to(device)
    
    # Encode reference audio
    encoded_frames = tokenize_audio(audio_tokenizer, reference_audio_path)
    original_audio = encoded_frames[0][0].transpose(2,1)  # [1,T,K]
    
    # Generate speech
    _, gen_frames = model.inference_tts(
        text_tokens,
        text_tokens_lens,
        original_audio.to(device),
        top_k=40,
        top_p=1.0,
        temperature=1.0,
        stop_repetition=-1,
        kvcache=1,
        silence_tokens=[1388,1898,131]
    )
    
    # Decode generated audio
    gen_audio = audio_tokenizer.decode([(gen_frames, None)])
    
    return gen_audio[0]
```

Sources: [inference_tts_scale.py:42-105]()

### Performing Speech Editing

```python
import torch

def edit_speech(model, text, audio_path, mask_intervals, device="cuda"):
    """
    Edits speech by replacing masked regions with newly generated content.
    
    Args:
        model: VoiceCraft model
        text: Full text including edited parts
        audio_path: Path to the original audio
        mask_intervals: List of (start, end) tuples indicating regions to edit
        device: Device to run inference on
    
    Returns:
        Edited audio waveform
    """
    # Setup tokenizers
    # [Code for tokenizing text and audio similar to generate_speech]
    
    # Convert mask intervals to tensor format
    mask_tensor = torch.tensor([[[s, e] for s, e in mask_intervals]])
    
    # Run inference for speech editing
    edited_tokens = model.inference(
        text_tokens,
        text_tokens_lens,
        audio_tokens,
        mask_tensor,
        top_k=40,
        top_p=1.0,
        temperature=1.0,
        stop_repetition=3,
        kvcache=1
    )
    
    # Decode tokens to audio
    edited_audio = audio_tokenizer.decode([(edited_tokens, None)])
    
    return edited_audio[0]
```

Sources: [models/voicecraft.py:561-788]()

## Patterns and Codebooks API

```mermaid
graph TD
    subgraph "Pattern & Codebook Handling"
        pattern_provider["DelayedPatternProvider"]
        get_pattern["get_pattern()"]
        build_pattern["build_pattern_sequence()"]
        revert_pattern["revert_pattern_logits()"]
    end
    
    subgraph "Mask Handling"
        prep_mask["prepare_mask_intervals()"]
        insert_mask["insert_mask()"]
        remove_mask["remove_mask()"]
    end
    
    pattern_provider --> get_pattern
    get_pattern --> build_pattern
    build_pattern --> revert_pattern
    
    prep_mask --> insert_mask
    insert_mask --> remove_mask
```

Sources: [models/voicecraft.py:198-237](), [models/voicecraft.py:264-288](), [models/voicecraft.py:376-385]()

### Pattern Handling

VoiceCraft uses patterns for handling the autoregressive generation of audio tokens across multiple codebooks. The key methods include:

#### `prepare_mask_intervals(y_lens)`

Prepares mask intervals for training or inference.

**Parameters:**
- `y_lens`: List of audio sequence lengths

**Returns:**
- `mask_intervals`: List of intervals to mask
- `non_mask_intervals`: List of intervals not to mask

Sources: [models/voicecraft.py:198-237]()

#### `shift(rearranged_y)`

Applies pattern shifting to sequence for autoregressive generation.

**Parameters:**
- `rearranged_y`: Rearranged audio sequences

**Returns:**
- `shifted_y`: Shifted sequences
- `patterns`: Pattern objects

Sources: [models/voicecraft.py:254-262]()

#### `revert_pattern(patterns, logits_use)`

Reverts pattern shifting when processing logits.

**Parameters:**
- `patterns`: Pattern objects from shift()
- `logits_use`: Logits to revert

**Returns:**
- `logits_final`: Reverted logits
- `logit_masks`: Masks for logits

Sources: [models/voicecraft.py:387-404]()

### Mask Handling

VoiceCraft uses masks to control which parts of an audio sequence to edit or generate:

#### `insert_mask(shifted_y)`

Inserts mask tokens into shifted sequences.

**Parameters:**
- `shifted_y`: Shifted audio sequences

**Returns:**
- `inserted_y`: Sequences with masks inserted
- `mask_position`: Positions of masks
- `mask_value`: Values for masks

Sources: [models/voicecraft.py:264-288]()

#### `remove_mask(logits, mask_position, new_y_lens)`

Removes mask tokens from logits.

**Parameters:**
- `logits`: Logits tensor
- `mask_position`: Positions of masks
- `new_y_lens`: New sequence lengths

**Returns:**
- `logits_use`: Logits with masks removed

Sources: [models/voicecraft.py:376-385]()

## Gradio App API

The Gradio web interface for VoiceCraft is implemented in `gradio_app.py`. For detailed information on using the Gradio interface, see [Gradio Web Interface](#3.1).

Key components include:
- Text-to-speech generation interface
- Speech editing interface
- Audio processing functions

For more details on the Gradio application components and functions, see [Gradio App API](#7.3).

Sources: [inference_tts_scale.py:42-105]()

---

