<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 8 Development Guide · fetched 2026-12-09 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth](clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth)
- [clearvoice/clearvoice/models/mossformer2_sr/__init__.py](clearvoice/clearvoice/models/mossformer2_sr/__init__.py)
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py](clearvoice/clearvoice/models/mossformer2_ss/__init__.py)
- [clearvoice/pyproject.toml](clearvoice/pyproject.toml)
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py](train/target_speaker_extraction/models/visual_frontend/resnet18.py)
- [train/target_speaker_extraction/requirements.txt](train/target_speaker_extraction/requirements.txt)

</details>



This guide provides technical information for developers who want to contribute to or extend the ClearerVoice-Studio framework. It covers the system architecture, development workflow, and guidelines for adding new models and features. For information about using ClearerVoice models, see [ClearVoice Usage Guide](#2.3). For details on training models, see [Train Platform](#3).

## System Architecture

ClearerVoice-Studio consists of three main components, each serving a distinct purpose within the speech processing pipeline.

```mermaid
graph TD
    subgraph "ClearerVoice-Studio Framework"
        CV["ClearVoice<br>Inference Platform"]
        TR["Train<br>Training Platform"]
        SS["SpeechScore<br>Evaluation Platform"]
        
        CV <--> TR
        CV <--> SS
        TR <--> SS
    end
    
    subgraph "Developer Extensions"
        NM["New Models"]
        NF["New Features"]
        CT["Custom Training"]
        EM["Evaluation Metrics"]
    end
    
    NM --> CV
    NF --> CV
    CT --> TR
    EM --> SS
    
    subgraph "Core Components"
        SpeechModel["SpeechModel<br>Base Class"]
        NetworkWrapper["network_wrapper<br>Model Loader"]
        Decoder["decode.py<br>Audio Processing"]
        DataReader["DataReader<br>Input Processing"]
    end
    
    SpeechModel --> CV
    NetworkWrapper --> CV
    Decoder --> CV
    DataReader --> CV
```

Sources:
- [clearvoice/networks.py:30-135]()
- [clearvoice/network_wrapper.py:6-229]()
- [clearvoice/utils/decode.py:22-536]()
- [README.md:1-107]()

## Development Environment Setup

### Requirements

ClearerVoice-Studio requires several core dependencies as specified in the `pyproject.toml` configuration:

**Core Dependencies:**
- `torch>=2.0.1`
- `torchaudio>=2.0.2` 
- `librosa==0.10.2.post1`
- `numpy>=1.24.3,<2.0`
- `huggingface-hub>=0.26.2`
- `opencv-python==4.10.0.84` (for visual processing)
- `soundfile==0.12.1`
- `scipy>=1.10.1`

**Additional Dependencies:**
- `einops` - for tensor operations
- `rotary_embedding_torch==0.8.3` - for transformer models
- `python_speech_features==0.6` - for audio feature extraction
- `yamlargparse` - for configuration management

### Installation

```bash
# Clone the repository
git clone https://github.com/modelscope/ClearerVoice-Studio.git
cd ClearerVoice-Studio

# Install the ClearVoice package
cd clearvoice
pip install -e .

# For training components
cd ../train/target_speaker_extraction
pip install -r requirements.txt
```

**Package Structure:**
```
ClearerVoice-Studio/
├── clearvoice/           # Main inference package
│   ├── pyproject.toml   # Package configuration
│   ├── clearvoice/      # Core modules
│   │   ├── models/      # Model implementations
│   │   └── config/      # Configuration files
├── train/               # Training platform
├── speechscore/         # Evaluation platform
```

Sources:
- [clearvoice/pyproject.toml:8-57]()
- [train/target_speaker_extraction/requirements.txt:1-18]()

## Core Components

The framework is built around several key components that handle different aspects of the speech processing pipeline.

### Model Architecture Components

**Core Model Classes:**
The framework supports multiple model architectures for different speech processing tasks:

```mermaid
classDiagram
    class ClearVoice {
        +task: str
        +model_names: list
        +__call__(input_path, online_write)
        +write(output_path)
    }
    
    class SpeechModel {
        +device: torch.device
        +model: nn.Module
        +name: str
        +load_model()
        +decode()
        +process()
    }
    
    class Visual_encoder {
        +v_frontend: VisualFrontend
        +v_ds: Conv1d
        +visual_conv: Sequential
        +forward(visual)
    }
    
    class VisualFrontend {
        +frontend3D: Sequential
        +resnet: ResNet
        +forward(batch)
    }
    
    class ResNet {
        +layer1: ResNetLayer
        +layer2: ResNetLayer
        +layer3: ResNetLayer
        +layer4: ResNetLayer
        +forward(inputBatch)
    }
    
    ClearVoice --> SpeechModel
    SpeechModel --> Visual_encoder
    Visual_encoder --> VisualFrontend
    VisualFrontend --> ResNet
```

**Key Components:**

1. **Model Packages**: Each task has dedicated model implementations
   - `clearvoice.models.mossformer2_ss` - Speech separation
   - `clearvoice.models.mossformer2_sr` - Speech super-resolution
   - `clearvoice.models.av_mossformer2_tse` - Audio-visual target speaker extraction

2. **Visual Processing**: For audio-visual models, sophisticated visual frontends process lip-reading data
   - `Visual_encoder` class handles visual feature extraction
   - `VisualFrontend` uses 3D convolutions and ResNet18 architecture
   - Pre-trained ResNet18 weights loaded from HuggingFace

3. **Configuration Management**: YAML-based configuration files stored in package data
   - Task-specific parameter files
   - Model checkpoint paths
   - Processing parameters

Sources:
- [clearvoice/pyproject.toml:48-57]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:12-198]()
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py:1]()
- [clearvoice/clearvoice/models/mossformer2_sr/__init__.py:1]()

### Model Loading and Management

**Configuration System:**
The framework uses a hierarchical configuration system with YAML files for different tasks and models:

```mermaid
flowchart TD
    UserAPI["ClearVoice API"] --> TaskConfig["Task Configuration"]
    TaskConfig --> ModelConfig["Model-Specific Config"]
    ModelConfig --> ModelLoader["Model Loader"]
    ModelLoader --> HuggingFace["HuggingFace Hub"]
    ModelLoader --> LocalModel["Local Model Files"]
    
    subgraph "Configuration Files"
        SEConfig["speech_enhancement.yaml"]
        SSConfig["speech_separation.yaml"] 
        SRConfig["speech_super_resolution.yaml"]
        TSEConfig["target_speaker_extraction.yaml"]
    end
    
    TaskConfig --> SEConfig
    TaskConfig --> SSConfig
    TaskConfig --> SRConfig
    TaskConfig --> TSEConfig
    
    subgraph "Model Weights"
        Checkpoints["Model Checkpoints"]
        PretrainedWeights["Pre-trained Weights"]
    end
    
    HuggingFace --> Checkpoints
    LocalModel --> PretrainedWeights
```

**Model Initialization Process:**
1. **Configuration Loading**: YAML files specify model parameters, checkpoint paths, and processing settings
2. **Model Instantiation**: Factory pattern creates appropriate model class based on task and model name
3. **Weight Loading**: Automatic download from HuggingFace Hub or loading from local files
4. **Device Management**: Automatic GPU detection and model placement

**Visual Model Components:**
For audio-visual target speaker extraction, the framework includes sophisticated visual processing:
- Pre-trained ResNet18 for lip-reading feature extraction
- Automatic download of visual model weights from HuggingFace
- Causal and non-causal processing modes

Sources:
- [clearvoice/pyproject.toml:48-49]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:22-30]()

### Audio Processing Pipeline

**Audio Processing Flow:**
The framework implements a sophisticated audio processing pipeline that handles various input formats and processing requirements:

```mermaid
flowchart TD
    subgraph "Input Handling"
        AudioFile["Audio Files<br>(wav, mp3, flac)"]
        VideoFile["Video Files<br>(mp4, avi, mov)"]
        NumpyArray["NumPy Arrays"]
    end
    
    subgraph "Preprocessing"
        AudioReader["Audio Reader<br>librosa/soundfile"]
        VideoProcessor["Video Processor<br>opencv-python"]
        Resampler["Resampling<br>scipy"]
        FeatureExtractor["Feature Extraction<br>python_speech_features"]
    end
    
    subgraph "Model Processing"
        MossFormer2SS["MossFormer2 SS<br>Speech Separation"]
        MossFormer2SR["MossFormer2 SR<br>Super-Resolution"]
        AVMossFormer2TSE["AV-MossFormer2 TSE<br>Target Speaker Extraction"]
        VisualFrontend["Visual Frontend<br>ResNet18 + 3D Conv"]
    end
    
    subgraph "Output Generation"
        AudioWriter["Audio Writer<br>soundfile"]
        FormatConverter["Format Converter<br>pydub"]
    end
    
    AudioFile --> AudioReader
    VideoFile --> VideoProcessor
    NumpyArray --> FeatureExtractor
    
    AudioReader --> Resampler
    VideoProcessor --> VisualFrontend
    
    Resampler --> MossFormer2SS
    Resampler --> MossFormer2SR
    Resampler --> AVMossFormer2TSE
    VisualFrontend --> AVMossFormer2TSE
    
    MossFormer2SS --> AudioWriter
    MossFormer2SR --> AudioWriter
    AVMossFormer2TSE --> AudioWriter
    
    AudioWriter --> FormatConverter
```

**Key Processing Components:**
- **Audio I/O**: Uses `soundfile` and `librosa` for high-quality audio reading/writing
- **Video Processing**: `opencv-python` handles video input for visual components
- **Feature Extraction**: `python_speech_features` provides spectral features
- **Format Support**: `pydub` enables output in multiple audio formats

Sources:
- [clearvoice/pyproject.toml:21-42]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:136-161]()
- [train/target_speaker_extraction/requirements.txt:1-18]()

## Development Workflow

### Adding a New Model to ClearVoice

To add a new model to ClearerVoice-Studio, follow these steps:

1. **Create model implementation**
   - Implement your model in a new directory under `models/`
   - Follow the existing pattern for model organization

2. **Create model wrapper class**
   - Add a new class in `networks.py` that inherits from `SpeechModel`
   - Implement `__init__` method to initialize your model

3. **Add decoder function**
   - Create a decoder function in `utils/decode.py`
   - Update `decode_one_audio()` to use your decoder

4. **Create configuration file**
   - Add a YAML configuration file in `config/inference/`
   - Specify all required parameters for your model

5. **Register the model**
   - Update `network_wrapper.py` to load your model
   - Add appropriate argument loading method if needed

```mermaid
flowchart TD
    Start["Start"] --> ModelImpl["1. Implement Model Architecture<br>in models/your_model/"]
    ModelImpl --> WrapperClass["2. Create Model Wrapper Class<br>in networks.py"]
    WrapperClass --> DecoderFunc["3. Add Decoder Function<br>in utils/decode.py"]
    DecoderFunc --> ConfigFile["4. Create Configuration File<br>in config/inference/"]
    ConfigFile --> RegisterModel["5. Register Model<br>in network_wrapper.py"]
    RegisterModel --> Test["6. Test Your Model<br>with demo.py"]
    Test --> End["End"]
```

Sources:
- [clearvoice/networks.py:431-617]()
- [clearvoice/network_wrapper.py:169-228]()
- [clearvoice/utils/decode.py:22-50]()

### Example: Adding a New Model

Here's a step-by-step example of adding a new model to the ClearVoice framework:

**Step 1: Create Model Package Structure**
```bash
# Create new model directory
mkdir -p clearvoice/clearvoice/models/your_new_model
touch clearvoice/clearvoice/models/your_new_model/__init__.py
```

**Step 2: Implement Model Architecture**
```python
# clearvoice/clearvoice/models/your_new_model/model.py
import torch
import torch.nn as nn

class YourNewModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super(YourNewModel, self).__init__()
        self.layers = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim)
        )
    
    def forward(self, x):
        return self.layers(x)
```

**Step 3: Create Configuration File**
```yaml
# clearvoice/clearvoice/config/your_new_model.yaml
model_name: "YourNewModel"
task: "speech_enhancement"
sampling_rate: 16000
input_dim: 512
hidden_dim: 1024
output_dim: 512
checkpoint_url: "your-hf-repo/your-model"
```

**Step 4: Add Model to Package Configuration**
Update `pyproject.toml` to include new configuration files:
```toml
[tool.setuptools.package-data]
"clearvoice" = [
    "config/**/*.yaml", 
    "config/**/*.json",
    "config/your_new_model.yaml"  # Add your config
]
```

**Step 5: Implement Model Loading**
```python
# Add to your model's __init__.py
from .model import YourNewModel

def load_model(config_path, checkpoint_path=None):
    # Load configuration
    # Initialize model
    # Load weights if available
    pass
```

**Step 6: Test Integration**
```python
# test_new_model.py
from clearvoice import ClearVoice

# Test your new model
clearvoice_instance = ClearVoice(
    task='speech_enhancement', 
    model_names=['YourNewModel']
)

# Process test audio
result = clearvoice_instance('test_audio.wav', online_write=False)
```

**Step 7: Add Visual Components (if needed)**
For audio-visual models, extend the visual frontend:
```python
# Extend Visual_encoder for custom visual processing
class YourVisualEncoder(Visual_encoder):
    def __init__(self, args):
        super().__init__(args)
        # Add custom visual processing layers
        self.custom_layers = nn.Sequential(...)
```

Sources:
- [clearvoice/pyproject.toml:48-49]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:12-46]()
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py:1]()

## Data Processing Pipeline

Understanding the data flow is crucial for extending the system. Here's how audio data flows through ClearVoice:

```mermaid
flowchart LR
    subgraph "Input Sources"
        File["Single Audio File"]
        Dir["Directory of Files"]
        SCP["Script File (.scp)"]
    end
    
    subgraph "Processing Pipeline"
        DataReader["DataReader<br>Load & Parse Input"]
        Preprocess["Preprocessing<br>Resample, Normalize"]
        ModelInference["Model Inference<br>Apply Model"]
        Postprocess["Postprocessing<br>Format, Scale"]
    end
    
    subgraph "Output Options"
        Write["Write to Disk"]
        Return["Return as Array"]
    end
    
    File --> DataReader
    Dir --> DataReader
    SCP --> DataReader
    
    DataReader --> Preprocess
    Preprocess --> ModelInference
    ModelInference --> Postprocess
    
    Postprocess -->|online_write=True| Write
    Postprocess -->|online_write=False| Return
```

Key components in the pipeline:
- **DataReader**: Loads audio files from various sources
- **SpeechModel.process()**: Coordinates the processing pipeline
- **SpeechModel.decode()**: Applies the model to the input audio
- **SpeechModel.write_audio()**: Handles output format conversion and file writing

Sources:
- [clearvoice/networks.py:221-306]()
- [clearvoice/networks.py:307-370]()
- [clearvoice/utils/decode.py:22-50]()

## Contributing Guidelines

### Code Style

- Follow PEP 8 for Python code
- Use descriptive variable and function names
- Add docstrings to classes and functions following Google style
- Keep lines under 100 characters
- Use 4 spaces for indentation (no tabs)

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes, following the code style guidelines
3. Test your changes thoroughly
4. Submit a pull request with a clear description
5. Address any review comments

### Testing

- Test your code on both CPU and GPU environments
- Verify with different audio formats and sample rates
- Include examples that demonstrate the new functionality
- Ensure backward compatibility with existing code

## Troubleshooting

### Common Issues

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| Model loading fails | Missing checkpoint, incorrect model name | Check path in `last_best_checkpoint`, verify model name matches configuration |
| CUDA out of memory | Large audio file, insufficient GPU memory | Reduce `one_time_decode_length` in config, use CPU with `use_cuda=0` |
| Audio quality issues | Incorrect sample rate, preprocessing problems | Check `sampling_rate` in config, verify audio format compatibility |
| Missing dependencies | Incomplete installation | Run `pip install -r requirements.txt` to install all dependencies |
| Slow processing | Inefficient chunk size, CPU-only mode | Adjust `decode_window` parameter, use GPU if available |

### Debugging Tips

- Enable verbose logging to trace the execution flow
- Use smaller test files during development
- Validate intermediate results at each processing stage
- Compare your implementation with existing models
- Use PyTorch's profiling tools to identify performance bottlenecks

Sources:
- [clearvoice/networks.py:83-109]()
- [clearvoice/networks.py:111-134]()
- [clearvoice/utils/misc.py:1-134]()

## Advanced Topics

### Multi-Modal Processing

**Audio-Visual Integration:**
For target speaker extraction tasks, the framework supports sophisticated audio-visual processing:

```mermaid
flowchart LR
    subgraph "Input Modalities"
        Audio["Audio Stream<br>16kHz/48kHz"]
        Video["Video Stream<br>Face Detection"]
    end
    
    subgraph "Visual Processing"
        FaceDetector["S3FD Face Detector"]
        VisualFrontend["VisualFrontend<br>3D Conv + ResNet18"]
        VisualConv1D["VisualConv1D Layers"]
    end
    
    subgraph "Audio Processing" 
        AudioEncoder["Audio Encoder"]
        MossFormer["MossFormer2 Backbone"]
    end
    
    subgraph "Fusion"
        CrossAttention["Cross-Modal Attention"]
        OutputDecoder["Output Decoder"]
    end
    
    Video --> FaceDetector
    FaceDetector --> VisualFrontend
    VisualFrontend --> VisualConv1D
    
    Audio --> AudioEncoder
    AudioEncoder --> MossFormer
    
    VisualConv1D --> CrossAttention
    MossFormer --> CrossAttention
    CrossAttention --> OutputDecoder
```

**Key Features:**
- **Pre-trained Visual Models**: Automatic download of ResNet18 weights from HuggingFace
- **Causal Processing**: Support for both causal and non-causal visual processing modes
- **Face Detection**: Integration with S3FD face detector for robust face tracking

### Custom Model Architectures

**Memory Management:**
- Use `torch.jit.script` for model optimization
- Implement gradient checkpointing for large models
- Consider mixed precision training with `torch.cuda.amp`

**Real-time Processing:**
- Implement streaming interfaces for continuous audio processing
- Use chunked processing with overlap-and-add methods
- Optimize model inference with TensorRT or ONNX conversion

**Device Management:**
- Automatic GPU detection and utilization
- Fallback to CPU processing when GPU memory is insufficient
- Support for distributed processing across multiple devices

### Extending Visual Processing

**Custom Visual Frontends:**
```python
class CustomVisualFrontend(VisualFrontend):
    def __init__(self, args):
        super().__init__(args)
        # Add custom layers
        self.custom_processing = nn.Sequential(...)
    
    def forward(self, batch):
        # Custom preprocessing
        features = super().forward(batch)
        # Custom postprocessing
        return self.custom_processing(features)
```

**Visual Model Integration:**
- Load pre-trained weights with `huggingface_hub.hf_hub_download`
- Handle different input resolutions and frame rates
- Implement temporal consistency constraints

Sources:
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:22-30]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:121-161]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:166-198]()
- [clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth:1-20]()

This development guide provides a foundation for contributing to and extending ClearerVoice-Studio. For more specific details on adding new models, see [Adding New Models](#5.1), and for deployment information, see [Model Deployment](#5.2).

---

