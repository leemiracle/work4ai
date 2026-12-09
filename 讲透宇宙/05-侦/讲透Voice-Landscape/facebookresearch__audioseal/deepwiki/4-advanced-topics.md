<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audioseal · page 4 Advanced Topics · fetched 2026-12-09 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/TRAINING.md](docs/TRAINING.md)
- [examples/attack_benchmarking_example.ipynb](examples/attack_benchmarking_example.ipynb)

</details>



This document covers advanced usage scenarios for AudioSeal, including training custom models, evaluating robustness against attacks, performance optimization, and extending the system architecture. These topics are intended for researchers and developers who need to customize AudioSeal beyond basic watermarking and detection operations.

For basic usage examples and API reference, see [Getting Started Guide](#3). For development environment setup and contributing guidelines, see [Development and Contributing](#5).

## Training Pipeline Architecture

AudioSeal models are trained using the AudioCraft framework with Dora for experiment management. The training pipeline supports both generator and detector models using a joint training approach.

### Training System Components

```mermaid
graph TD
    subgraph "AudioCraft Integration"
        DORA["dora run solver=watermark/robustness"]
        CONFIG["dset=audio/voxpopuli"]
        SOLVER["WatermarkSolver"]
    end
    
    subgraph "Data Pipeline"
        VOXPOPULI["VoxPopuli Dataset"]
        MANIFEST["data.jsonl.gz"]
        AUDIOCRAFT_DATA["audiocraft.data.audio_dataset"]
    end
    
    subgraph "Model Training"
        GENERATOR["AudioSealWM Generator"]
        DETECTOR["AudioSealDetector"]
        SEANET["SEANet Architecture"]
        JOINT_LOSS["Joint Training Loss"]
    end
    
    subgraph "Output Processing"
        CHECKPOINT["checkpoint_XXX.th"]
        CONVERT_SCRIPT["src/scripts/checkpoints.py"]
        GENERATOR_PTH["generator_[suffix].pth"]
        DETECTOR_PTH["detector_[suffix].pth"]
    end
    
    DORA --> CONFIG
    CONFIG --> SOLVER
    
    VOXPOPULI --> MANIFEST
    MANIFEST --> AUDIOCRAFT_DATA
    AUDIOCRAFT_DATA --> SOLVER
    
    SOLVER --> GENERATOR
    SOLVER --> DETECTOR
    GENERATOR --> SEANET
    DETECTOR --> SEANET
    SEANET --> JOINT_LOSS
    
    JOINT_LOSS --> CHECKPOINT
    CHECKPOINT --> CONVERT_SCRIPT
    CONVERT_SCRIPT --> GENERATOR_PTH
    CONVERT_SCRIPT --> DETECTOR_PTH
```

The training system requires AudioCraft >=1.4.0a1 and uses the `watermark/robustness` solver configuration. Dataset preparation follows AudioCraft's manifest format, with VoxPopuli being the primary dataset used in the paper.

**Sources:** [docs/TRAINING.md:1-130]()

### Custom Training Configuration

Training configurations are managed through YAML files that define dataset sources, model parameters, and training hyperparameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `max_sample_rate` | Audio preprocessing | `16000` |
| `max_channels` | Channel configuration | `1` |
| `nbits` | Message bit length | `16` |
| `seanet.detector.output_dim` | Detector output dimension | `32` |

The training command structure follows the pattern:
```bash
AUDIOCRAFT_CONFIG=my_config.yaml dora run solver=watermark/robustness dset=audio/voxpopuli
```

**Sources:** [docs/TRAINING.md:38-86]()

## Attack Simulation Framework

AudioSeal includes comprehensive attack simulation capabilities for evaluating watermark robustness. The attack framework is implemented in the `attacks.py` module and demonstrated in benchmarking notebooks.

### Attack Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Audio Input Processing"
        LOAD_AUDIO["load_audio_file()"]
        GENERATE_WM["generate_watermark_audio()"]
        SECRET_MSG["secret_message tensor"]
    end
    
    subgraph "Attack Simulation"
        SHUSH_ATTACK["af.shush(watermarked_audio, fraction)"]
        ATTACK_PARAMS["fraction: {0.001, 0.01, 0.1, 0.3}"]
        ATTACKED_AUDIO["shush_attack_audio_n/s/m/l"]
    end
    
    subgraph "Detection Evaluation"
        DETECT_WM["detect_watermark_audio()"]
        DETECTOR_RESULT["detector.detect_watermark()"]
        CONFIDENCE_SCORES["watermark_confidence scores"]
    end
    
    subgraph "Benchmarking Analysis"
        SCORE_AGGREGATION["DataFrame with confidence scores"]
        STATISTICAL_ANALYSIS["mean, std, percentiles"]
        ROBUSTNESS_METRICS["performance metrics"]
    end
    
    LOAD_AUDIO --> GENERATE_WM
    SECRET_MSG --> GENERATE_WM
    GENERATE_WM --> SHUSH_ATTACK
    ATTACK_PARAMS --> SHUSH_ATTACK
    SHUSH_ATTACK --> ATTACKED_AUDIO
    
    ATTACKED_AUDIO --> DETECT_WM
    DETECT_WM --> DETECTOR_RESULT
    DETECTOR_RESULT --> CONFIDENCE_SCORES
    
    CONFIDENCE_SCORES --> SCORE_AGGREGATION
    SCORE_AGGREGATION --> STATISTICAL_ANALYSIS
    STATISTICAL_ANALYSIS --> ROBUSTNESS_METRICS
```

The attack simulation framework processes datasets like RAVDESS, applies various attack types with different intensity levels, and measures detection confidence to evaluate robustness.

**Sources:** [examples/attack_benchmarking_example.ipynb:1-2]()

### Attack Types and Parameters

The SHUSH attack implementation demonstrates the framework's capabilities:

- **Nano (n)**: `fraction=0.001` - Minimal audio masking
- **Small (s)**: `fraction=0.01` - Light audio manipulation  
- **Medium (m)**: `fraction=0.1` - Moderate audio degradation
- **Large (l)**: `fraction=0.3` - Severe audio masking

Benchmarking results show high robustness even under severe attacks, with mean confidence scores remaining above 0.69 for the most aggressive attacks.

**Sources:** [examples/attack_benchmarking_example.ipynb:1-2]()

## Model Architecture Customization

Advanced users can customize the SEANet architecture and message processing components for specific requirements.

### Architecture Extension Points

| Component | Customization | Implementation Location |
|-----------|---------------|-------------------------|
| Message Processing | Bit length, encoding | `MsgProcessor` class |
| SEANet Encoder | Architecture depth, channels | Model builder configurations |
| Detection Threshold | Confidence calibration | `message_threshold` parameter |
| Sample Rate Handling | Preprocessing pipeline | `julius` resampling components |

### Custom Model Loading

The model loading system supports custom checkpoints through the builder pattern:

```python
# Loading custom trained models
model = AudioSeal.load_generator("[OUTPUT_DIR]/generator_[suffix].pth", nbits=16)
detector = AudioSeal.load_detector("[OUTPUT_DIR]/detector_[suffix].pth", nbits=16)
```

Custom models must follow the checkpoint format produced by the conversion script at `src/scripts/checkpoints.py`.

**Sources:** [docs/TRAINING.md:96-113]()

## Performance Optimization

AudioSeal supports various optimization strategies for production deployment and research applications.

### Deployment Optimization Strategies

- **GPU Acceleration**: Models support CUDA acceleration for batch processing
- **Model Caching**: Intelligent caching system for repeated model loading
- **Batch Processing**: Support for processing multiple audio files simultaneously
- **Memory Management**: Efficient tensor handling for large audio datasets

### Multi-Channel Audio Handling

The system handles stereo audio through preprocessing, but training requires mono audio. Error handling for channel mismatches is implemented in the watermarking pipeline:

```
Error while watermarking audio: Given groups=1, weight of size [32, 1, 7], 
expected input[1, 2, 52324] to have 1 channels, but got 2 channels instead
```

**Sources:** [examples/attack_benchmarking_example.ipynb:1-2]()

## Integration Patterns

AudioSeal supports multiple integration patterns for different use cases.

### Research Integration

- **Jupyter Notebook**: Interactive experimentation and visualization
- **Dataset Integration**: Support for standard audio datasets (RAVDESS, VoxPopuli)
- **Benchmark Frameworks**: Automated robustness evaluation pipelines

### Production Integration  

- **HuggingFace Hub**: Model distribution and versioning
- **PyTorch Integration**: Native PyTorch tensor operations
- **Batch Processing**: Scalable audio processing workflows

### Custom Extension Points

Developers can extend AudioSeal through:

- Custom attack implementations in the attack framework
- New dataset formats through AudioCraft data loaders  
- Alternative architectures through the model builder system
- Custom evaluation metrics in benchmarking pipelines

**Sources:** [docs/TRAINING.md:1-130](), [examples/attack_benchmarking_example.ipynb:1-2]()

---

