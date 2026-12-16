<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 8 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/configs/align_tts_config.py](TTS/tts/configs/align_tts_config.py)
- [TTS/tts/configs/fast_pitch_config.py](TTS/tts/configs/fast_pitch_config.py)
- [TTS/tts/configs/fast_speech_config.py](TTS/tts/configs/fast_speech_config.py)
- [TTS/tts/configs/glow_tts_config.py](TTS/tts/configs/glow_tts_config.py)
- [TTS/tts/configs/shared_configs.py](TTS/tts/configs/shared_configs.py)
- [TTS/tts/configs/speedy_speech_config.py](TTS/tts/configs/speedy_speech_config.py)
- [TTS/tts/configs/tacotron2_config.py](TTS/tts/configs/tacotron2_config.py)
- [TTS/tts/configs/tacotron_config.py](TTS/tts/configs/tacotron_config.py)
- [TTS/tts/layers/__init__.py](TTS/tts/layers/__init__.py)
- [TTS/tts/models/forward_tts.py](TTS/tts/models/forward_tts.py)
- [TTS/tts/utils/visual.py](TTS/tts/utils/visual.py)
- [tests/data_tests/test_samplers.py](tests/data_tests/test_samplers.py)

</details>



The Coqui TTS configuration system provides a structured way to define, validate, and manage parameters for TTS models, training processes, and inference. It uses a hierarchy of configuration classes built on Python's dataclasses and the Coqpit library to ensure type safety and parameter validation. This document describes the structure and usage of the configuration system.

For information about model-specific configurations, see [Model Architectures](#4).

## Configuration Structure and Hierarchy

The configuration system in Coqui TTS follows a hierarchical structure, with base configuration classes providing common parameters and model-specific configuration classes extending them with specialized parameters.

```mermaid
classDiagram
    class Coqpit {
        +check_values()
    }
    
    class BaseDatasetConfig {
        +formatter: str
        +path: str
        +meta_file_train: str
        +language: str
    }
    
    class BaseAudioConfig {
        +sample_rate: int
        +fft_size: int
        +win_length: int
        +hop_length: int
        +num_mels: int
    }
    
    class BaseTrainingConfig {
        +batch_size: int
        +eval_batch_size: int
        +num_epochs: int
        +run_eval: bool
    }
    
    class BaseTTSConfig {
        +audio: BaseAudioConfig
        +datasets: List[BaseDatasetConfig]
        +optimizer: str
        +characters: CharactersConfig
        +batch_group_size: int
        +use_phonemes: bool
    }
    
    class ModelSpecificConfig {
        +model: str
        +model_args: object
        +model_params: dict
    }
    
    Coqpit <|-- BaseDatasetConfig
    Coqpit <|-- BaseAudioConfig
    Coqpit <|-- BaseTrainingConfig
    BaseTrainingConfig <|-- BaseTTSConfig
    BaseTTSConfig <|-- ModelSpecificConfig
```

Sources: [TTS/tts/configs/shared_configs.py:155-345]()

The configuration hierarchy follows this pattern:
1. **Coqpit** - Base validation class from the Coqpit library
2. **Base configs** - Foundational configuration classes with common parameters
3. **TTS-specific configs** - Configurations for TTS functionality
4. **Model-specific configs** - Parameters unique to specific model architectures

### Key Configuration Components

Coqui TTS configuration system includes several specialized configuration components:

```mermaid
graph TD
    subgraph "Configuration Components"
        BaseTTSConfig["BaseTTSConfig"]
        
        BaseTTSConfig --> AudioConfig["AudioConfig<br>- Sample rate<br>- FFT parameters<br>- Mel parameters"]
        BaseTTSConfig --> DatasetConfig["DatasetConfig<br>- Dataset path<br>- Meta files<br>- Text cleaner"]
        BaseTTSConfig --> CharactersConfig["CharactersConfig<br>- Character set<br>- Phonemes<br>- Special tokens"]
        BaseTTSConfig --> TrainingConfig["TrainingConfig<br>- Optimizer<br>- Learning rate<br>- Batch size"]
        
        ModelConfig["Model-Specific Config<br>(TacotronConfig, GlowTTSConfig, etc.)"] --> BaseTTSConfig
        ModelConfig --> ModelArgs["Model Arguments<br>(ForwardTTSArgs, AlignTTSArgs, etc.)"]
    end
```

Sources: 
- [TTS/tts/configs/shared_configs.py:95-152]()
- [TTS/tts/configs/shared_configs.py:155-345]()
- [TTS/tts/configs/tacotron_config.py:7-214]()

## Model-Specific Configurations

Each model type in Coqui TTS has its own configuration class that extends the base classes with parameters specific to that model architecture. 

```mermaid
classDiagram
    class BaseTTSConfig {
        +audio: BaseAudioConfig
        +datasets: List[BaseDatasetConfig]
        +optimizer: str
        +characters: CharactersConfig
    }
    
    class TacotronConfig {
        +model: str = "tacotron"
        +r: int
        +attention_type: str
        +stopnet: bool
    }
    
    class GlowTTSConfig {
        +model: str = "glow_tts"
        +encoder_type: str
        +num_flow_blocks_dec: int
        +inference_noise_scale: float
    }
    
    class FastPitchConfig {
        +model: str = "fast_pitch"
        +base_model: str = "forward_tts"
        +model_args: ForwardTTSArgs
    }
    
    class SpeedySpeechConfig {
        +model: str = "speedy_speech"
        +base_model: str = "forward_tts"
        +model_args: ForwardTTSArgs
    }
    
    class FastSpeechConfig {
        +model: str = "fast_speech"
        +base_model: str = "forward_tts"
        +model_args: ForwardTTSArgs
    }
    
    class AlignTTSConfig {
        +model: str = "align_tts"
        +model_args: AlignTTSArgs
        +phase_start_steps: List[int]
    }
    
    BaseTTSConfig <|-- TacotronConfig
    BaseTTSConfig <|-- GlowTTSConfig
    BaseTTSConfig <|-- FastPitchConfig
    BaseTTSConfig <|-- SpeedySpeechConfig
    BaseTTSConfig <|-- FastSpeechConfig
    BaseTTSConfig <|-- AlignTTSConfig
```

Sources:
- [TTS/tts/configs/tacotron_config.py:7-235]()
- [TTS/tts/configs/tacotron2_config.py:1-22]()
- [TTS/tts/configs/glow_tts_config.py:7-182]()
- [TTS/tts/configs/fast_pitch_config.py:8-183]()
- [TTS/tts/configs/speedy_speech_config.py:8-194]()
- [TTS/tts/configs/fast_speech_config.py:8-177]()
- [TTS/tts/configs/align_tts_config.py:8-107]()

### Model Arguments

Some model architectures have additional argument classes that define model structure parameters. For example, the Forward TTS models (like FastPitch, SpeedySpeech, and FastSpeech) use `ForwardTTSArgs` to define common architectural parameters.

```mermaid
classDiagram
    class Coqpit {
        +check_values()
    }
    
    class ForwardTTSArgs {
        +hidden_channels: int
        +encoder_type: str
        +encoder_params: dict
        +decoder_type: str
        +decoder_params: dict
        +use_pitch: bool
        +use_energy: bool
    }
    
    class AlignTTSArgs {
        +hidden_channels: int
        +encoder_type: str
        +encoder_params: dict
        +decoder_type: str
        +decoder_params: dict
    }
    
    Coqpit <|-- ForwardTTSArgs
    Coqpit <|-- AlignTTSArgs
```

Sources:
- [TTS/tts/models/forward_tts.py:22-169]()

## Using the Configuration System

The configuration system is used to define all parameters needed to initialize, train, and run TTS models. Here's how configuration objects are typically used:

### Configuration Flow

```mermaid
flowchart LR
    subgraph "Configuration Creation and Usage"
        direction TB
        Config["Create Config Object"] --> Customize["Customize Parameters"]
        Customize --> Validate["Validate Configuration"]
        Validate --> Initialize["Initialize Model"]
        Initialize --> Train["Train Model"]
        Initialize --> Inference["Run Inference"]
    end
```

### Example Configuration Workflow

1. **Create a configuration object** for the desired model type
2. **Customize parameters** specific to your use case
3. **Initialize the model** using the configuration
4. **Train or run inference** with the configured model

## Configuration Parameters

Configuration parameters can be categorized into several groups:

### Audio Processing Parameters

Audio processing parameters define how audio data is preprocessed, analyzed, and generated.

| Parameter | Description | Default |
|-----------|-------------|---------|
| sample_rate | Audio sampling rate in Hz | 22050 |
| fft_size | Size of FFT window | 1024 |
| win_length | Window length for STFT | 1024 |
| hop_length | Hop length for STFT | 256 |
| num_mels | Number of mel spectrogram channels | 80 |
| mel_fmin | Minimum frequency for mel filter | 0 |
| mel_fmax | Maximum frequency for mel filter | 8000 |

Sources: [TTS/tts/configs/shared_configs.py:155-345]()

### Text Processing Parameters

Text processing parameters control how text is preprocessed and converted into model inputs.

| Parameter | Description | Default |
|-----------|-------------|---------|
| use_phonemes | Enable phoneme-based processing | False |
| phonemizer | Phonemizer to use | None |
| phoneme_language | Language for phonemization | None |
| text_cleaner | Text cleaning method | None |
| enable_eos_bos_chars | Add beginning/end of sentence tokens | False |
| characters | Characters configuration | None |

Sources: [TTS/tts/configs/shared_configs.py:155-345]()

### Training Parameters

Training parameters control the optimization process and training procedure.

| Parameter | Description | Default |
|-----------|-------------|---------|
| batch_size | Batch size for training | Varies |
| grad_clip | Gradient clipping threshold | Varies |
| lr | Learning rate | Varies |
| optimizer | Optimizer name | "radam" |
| optimizer_params | Optimizer parameters | {"betas": [0.9, 0.998]} |
| lr_scheduler | Learning rate scheduler | Varies |
| lr_scheduler_params | Scheduler parameters | Varies |
| num_epochs | Number of training epochs | Varies |

Sources: 
- [TTS/tts/configs/shared_configs.py:155-345]()
- [TTS/tts/configs/tacotron_config.py:195-202]()
- [TTS/tts/configs/glow_tts_config.py:161-166]()

### Loss Function Parameters

Different models use different loss functions, and the configuration system allows setting their weights.

| Model | Loss Parameters |
|-------|----------------|
| Tacotron | decoder_loss_alpha, postnet_loss_alpha, postnet_diff_spec_alpha, decoder_diff_spec_alpha, decoder_ssim_alpha, postnet_ssim_alpha, ga_alpha |
| FastPitch | spec_loss_alpha, ssim_loss_alpha, pitch_loss_alpha, dur_loss_alpha |
| GlowTTS | None (uses negative log-likelihood) |
| AlignTTS | ssim_alpha, spec_loss_alpha, dur_loss_alpha, mdn_alpha |

Sources:
- [TTS/tts/configs/tacotron_config.py:205-212]()
- [TTS/tts/configs/fast_pitch_config.py:134-144]()
- [TTS/tts/configs/align_tts_config.py:75-78]()

## Parameter Validation

The configuration system includes validation mechanisms to ensure that parameters are within acceptable ranges and constraints. Validation is performed using the `check_values()` method defined in each configuration class.

For example, the `GSTConfig` validation checks:

```python
def check_values(self):
    """Check config fields"""
    c = asdict(self)
    super().check_values()
    check_argument("gst_style_input_weights", c, restricted=False)
    check_argument("gst_style_input_wav", c, restricted=False)
    check_argument("gst_embedding_dim", c, restricted=True, min_val=0, max_val=1000)
    check_argument("gst_use_speaker_embedding", c, restricted=False)
    check_argument("gst_num_heads", c, restricted=True, min_val=2, max_val=10)
    check_argument("gst_num_style_tokens", c, restricted=True, min_val=1, max_val=1000)
```

Sources: [TTS/tts/configs/shared_configs.py:37-48]()

## Multi-Speaker Configuration

For multi-speaker models, additional configuration parameters are provided:

| Parameter | Description | Default |
|-----------|-------------|---------|
| num_speakers | Number of speakers in the dataset | 0 |
| use_speaker_embedding | Enable speaker embeddings | False |
| speakers_file | Path to speakers mapping file | None |
| use_d_vector_file | Use external speaker embeddings | False |
| d_vector_file | Path to d-vectors file | None |
| d_vector_dim | Dimension of d-vectors | 0 |

Sources:
- [TTS/tts/configs/tacotron_config.py:187-193]()
- [TTS/tts/configs/fast_pitch_config.py:118-124]()
- [TTS/tts/configs/glow_tts_config.py:154-158]()

## Advanced Configuration: Weighted Samplers

The configuration system allows for customized data sampling strategies to improve training stability and performance:

```mermaid
flowchart TD
    subgraph "Weighted Sampling Configuration"
        DatasetConfig["Dataset Configuration"] --> SamplerConfig["Sampler Configuration"]
        
        SamplerConfig --> SpeakerSampler["Speaker-Weighted Sampler<br>use_speaker_weighted_sampler: bool<br>speaker_weighted_sampler_alpha: float"]
        SamplerConfig --> LanguageSampler["Language-Weighted Sampler<br>use_language_weighted_sampler: bool<br>language_weighted_sampler_alpha: float"]
        SamplerConfig --> LengthSampler["Length-Weighted Sampler<br>use_length_weighted_sampler: bool<br>length_weighted_sampler_alpha: float"]
    end
```

Sources:
- [TTS/tts/configs/shared_configs.py:328-343]()
- [tests/data_tests/test_samplers.py:10-164]()

## Model-Specific Configuration Examples

### Tacotron Configuration

```python
from TTS.tts.configs.tacotron_config import TacotronConfig

config = TacotronConfig()
config.use_gst = True  # Enable Global Style Tokens
config.gst = GSTConfig(gst_embedding_dim=256, gst_num_heads=4)
config.r = 2  # Reduction factor for faster inference
config.attention_type = "forward"  # Use forward attention for better alignment
```

Sources: [TTS/tts/configs/tacotron_config.py:7-235]()

### GlowTTS Configuration

```python
from TTS.tts.configs.glow_tts_config import GlowTTSConfig

config = GlowTTSConfig()
config.encoder_type = "rel_pos_transformer"
config.num_flow_blocks_dec = 12
config.inference_noise_scale = 0.33  # Controls randomness in output
```

Sources: [TTS/tts/configs/glow_tts_config.py:7-182]()

### FastPitch Configuration

```python
from TTS.tts.configs.fast_pitch_config import FastPitchConfig

config = FastPitchConfig()
config.model_args.use_pitch = True  # Enable pitch prediction
config.model_args.hidden_channels = 384  # Set hidden dimensions
config.use_ssim_loss = True  # Enable structural similarity loss
```

Sources: [TTS/tts/configs/fast_pitch_config.py:8-183]()

## Visualization-Related Parameters

The configuration system also includes parameters for visualizing model outputs during training and inference:

| Parameter | Description | Default |
|-----------|-------------|---------|
| test_sentences | Sample sentences for testing | List of 5 test sentences |
| test_sentences_file | Path to file with test sentences | "" |
| plot_attn | Plot attention weights | False (varies by model) |
| plot_spec | Plot spectrograms | False (varies by model) |

These parameters control the generation of visualizations like spectrograms, alignments, and pitch/energy plots.

Sources:
- [TTS/tts/configs/shared_configs.py:334-335]()
- [TTS/tts/utils/visual.py:11-239]()

## Conclusion

The Coqui TTS configuration system provides a comprehensive framework for defining, validating, and managing parameters for TTS models and their training. By using a hierarchical structure of dataclasses and the Coqpit library, it ensures type safety and parameter validation while providing flexibility for customization.

When developing with Coqui TTS, understanding the configuration system is essential for properly setting up models, configuring training processes, and running inference with appropriate parameters.

---

