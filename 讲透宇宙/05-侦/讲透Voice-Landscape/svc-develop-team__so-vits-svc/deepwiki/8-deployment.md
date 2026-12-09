<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 8 Deployment · fetched 2026-12-09 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This page provides a comprehensive guide for deploying so-vits-svc models in production environments. It covers model compression techniques, ONNX export procedures, and various deployment options for inference. For information about performing inference during development and testing, see [Inference](#5).

## 1. Deployment Overview

So-vits-svc models can be deployed in various ways, from simple command-line inference to integration with specialized voice conversion applications. The deployment process typically involves:

1. Compressing the trained model (optional)
2. Exporting to ONNX format (for production deployments)
3. Setting up the deployment environment
4. Configuring the inference parameters

```mermaid
flowchart TD
    subgraph "Model Preparation"
        Trained["Trained Model (.pth)"] --> Compress["Model Compression"]
        Compress --> Export["ONNX Export"]
    end
    
    subgraph "Deployment Options"
        Export --> CLI["Command Line Inference"]
        Export --> WebUI["Web Interface"]
        Export --> Specialized["Specialized Applications"]
        Export --> RealTime["Real-time Voice Conversion"]
    end
    
    subgraph "Performance Options"
        PerformanceOpt["Performance Optimization"] --> CLI
        PerformanceOpt --> WebUI
        PerformanceOpt --> Specialized
        PerformanceOpt --> RealTime
    end
```

Sources: [README.md:490-502](), [README.md:445-457]()

## 2. Model Compression

Before deployment, you can compress the model to reduce its size without affecting inference quality. The compressed model is approximately 1/3 the size of the original as it removes components needed only for further training.

### 2.1 Compression Process

Use the `compress_model.py` script with the following parameters:

```
python compress_model.py -c="configs/config.json" -i="logs/44k/G_30400.pth" -o="logs/44k/release.pth"
```

Where:
- `-c`: Path to the configuration file
- `-i`: Input model path
- `-o`: Output compressed model path

The compression process removes optimizer states, EMA parameters, and other training-specific data, resulting in a significantly smaller file size while retaining full inference capabilities.

Sources: [README.md:445-457]()

## 3. ONNX Export

Converting your model to ONNX format allows for deployment across a wider range of platforms and enables integration with optimized inference runtimes.

### 3.1 Export Procedure

```mermaid
flowchart LR
    subgraph "Export Process"
        direction LR
        PrepareFolder["Create Project Folder"] --> PrepareFiles["Place Model Files"]
        PrepareFiles --> ModifyScript["Modify Export Script"]
        ModifyScript --> RunExport["Run Export Script"]
        RunExport --> ONNXModel["model.onnx"]
    end
```

1. Create a folder named `checkpoints` in the root directory
2. Inside the `checkpoints` folder, create a subfolder for your project (e.g., `my_project`)
3. Rename your trained model to `model.pth` and your configuration file to `config.json`
4. Place these files in your project subfolder
5. Modify the export script:
   - Open `onnx_export.py`
   - Change the line `path = "NyaruTaffy"` to your project folder name (e.g., `path = "my_project"`)
6. Run the export script:
   ```
   python onnx_export.py
   ```
7. After execution, a `model.onnx` file will be generated in your project folder

For speaker mixing functionality, use the `onnx_export_speaker_mix.py` script instead, which follows the same general process.

### 3.2 ONNX Export Limitations

Note that some components, particularly the Hubert speech encoder, have compatibility issues with ONNX:

- Hubert ONNX models should be obtained from MoeSS rather than converted directly
- This is due to unsupported operators and constant-related issues in the fairseq implementation
- If you need to use these components, you'll need to use pre-exported versions

Sources: [README.md:490-502]()

## 4. Deployment Options

So-vits-svc offers multiple deployment options, each with different trade-offs in terms of ease of use, functionality, and performance.

### 4.1 Deployment Comparison

| Deployment Method | Ease of Setup | Real-time Capability | UI | Special Features | Use Case |
|-------------------|---------------|----------------------|----|------------------|----------|
| Command Line | Simple | Limited | No | Full control over parameters | Batch processing, scripting |
| Web UI | Moderate | Yes | Yes | Interactive interface, speaker mixing | Development, demonstration |
| Google Colab | Simple | Limited | Yes | No local setup required | Testing, occasional use |
| MoeVoiceStudio | Complex | Yes | Yes | F0 editor, timeline editor | Production, advanced editing |
| Voice Changer | Moderate | Yes | Yes | Real-time conversion | Live streaming, performance |

### 4.2 Command Line Deployment

The simplest deployment method uses the inference script directly:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "speaker_name" -cl 0
```

Key parameters:
- `-m` / `--model_path`: Path to the model
- `-c` / `--config_path`: Path to the configuration file
- `-n` / `--clean_names`: Input WAV filename (located in the `raw` folder)
- `-t` / `--trans`: Pitch shift in semitones
- `-s` / `--spk_list`: Target speaker name
- `-cl` / `--clip`: Audio clip duration in seconds (0 for automatic)

Additional optional parameters:
- `-f0p` / `--f0_predictor`: F0 prediction method (`crepe`, `pm`, `dio`, `harvest`, `rmvpe`, `fcpe`)
- `-a` / `--auto_predict_f0`: Enable automatic pitch prediction
- `-eh` / `--enhance`: Enable NSF_HIFIGAN enhancer
- `-shd` / `--shallow_diffusion`: Enable shallow diffusion
- `-cr` / `--cluster_infer_ratio`: Clustering ratio (0-1)
- `-fr` / `--feature_retrieval`: Enable feature retrieval

Sources: [README.md:365-401]()

### 4.3 Web UI Deployment

The project includes a web-based interface (`webUI.py`) that provides a more user-friendly deployment option:

```
python webUI.py
```

The Web UI offers:
- Interactive file upload
- Speaker selection
- Real-time parameter adjustment
- Voice conversion preview
- Speaker mixing capabilities

Sources: [README.md:463-467]()

### 4.4 Specialized Applications

Several external applications support so-vits-svc models for more specialized deployment scenarios:

#### 4.4.1 MoeVoiceStudio

[MoeVoiceStudio](https://github.com/NaruseMioShirakana/MoeVoiceStudio) is a specialized application that uses ONNX models and provides:

- Visual F0 editor for precise pitch control
- Speaker mix timeline editor
- Enhanced audio processing capabilities

#### 4.4.2 Voice Changer

[Voice Changer](https://github.com/w-okada/voice-changer) supports real-time voice conversion with so-vits-svc models and is ideal for:

- Live streaming applications
- Real-time performance
- Low-latency voice conversion

Sources: [README.md:15-20]()

## 5. Real-time Deployment Considerations

Real-time voice conversion requires special considerations for latency and performance.

```mermaid
flowchart LR
    subgraph "Real-time Processing Pipeline"
        direction LR
        Audio["Audio Input"] --> Preprocess["Preprocessing"]
        Preprocess --> F0["F0 Extraction"]
        F0 --> Features["Feature Extraction"]
        Features --> Model["SVC Model Inference"]
        Model --> Vocoder["Vocoder"]
        Vocoder --> Output["Converted Output"]
    end
    
    subgraph "Optimization Points"
        OptF0["Faster F0 Predictor"] -.-> F0
        OptEnc["Optimized Encoder"] -.-> Features
        OptONNX["ONNX Runtime"] -.-> Model
        OptInf["Batch Size Tuning"] -.-> Model
    end
```

### 5.1 Optimizing for Real-time

1. **F0 Predictor Selection**:
   - For real-time applications, `dio` or `harvest` are faster than `crepe`
   - FCPE (Fast Context-based Pitch Estimator) is specifically designed for real-time applications

2. **Model Optimization**:
   - Use ONNX export for optimized inference
   - Consider using smaller models when possible
   - On Windows, DirectML acceleration can improve performance
   - On Linux, CUDA or TensorRT acceleration is recommended

3. **Hardware Requirements**:
   - Real-time conversion works best on systems with:
     - Modern CPU (Intel Core i5/i7 or AMD Ryzen 5/7 or better)
     - NVIDIA GPU with at least 4GB VRAM
     - At least 8GB system RAM

4. **Audio Settings**:
   - Lower buffer sizes reduce latency but increase CPU load
   - 44.1kHz sample rate is required for most models
   - Consider downsampling for inference and upsampling output if performance is an issue

Sources: [README.md:183-191](), [README.md:15-20]()

## 6. Advanced Deployment Features

### 6.1 Model Quantization

When deploying with ONNX, you can further reduce model size and improve inference speed through quantization:

- FP16 quantization: Reduces precision but maintains good quality
- INT8 quantization: More aggressive compression with some quality reduction

This requires using the ONNX Runtime's quantization tools after export.

### 6.2 Batch Processing

For processing multiple files, create a batch script that calls the inference script for each file:

```python
import os
import subprocess

input_dir = "raw"
output_dir = "results"
model_path = "logs/44k/G_30400.pth"
config_path = "configs/config.json"
speaker = "target_speaker"

for filename in os.listdir(input_dir):
    if filename.endswith(".wav"):
        subprocess.run([
            "python", "inference_main.py",
            "-m", model_path,
            "-c", config_path,
            "-n", filename,
            "-t", "0",
            "-s", speaker,
            "-cl", "0"
        ])
```

### 6.3 Server Deployment

For multi-user scenarios, you can deploy the model as a service:

```mermaid
flowchart TB
    subgraph "Server Deployment"
        APIServer["REST API Server"] --> ModelService["Model Service"]
        ModelService --> ModelInstance1["Model Instance 1"]
        ModelService --> ModelInstance2["Model Instance 2"]
        ModelService --> ModelInstanceN["Model Instance N"]
    end
    
    Client1["Client 1"] --> APIServer
    Client2["Client 2"] --> APIServer
    ClientN["Client N"] --> APIServer
```

This approach is suitable for:
- Web applications serving multiple users
- Centralized processing of conversion requests
- Serving multiple models from a single endpoint

## 7. Troubleshooting Deployment Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| CUDA out of memory | Model too large for GPU | Reduce batch size, use model compression |
| Slow inference | Inefficient F0 predictor | Switch to faster F0 predictor like dio or fcpe |
| Audio quality issues | Enhancement features disabled | Enable NSF_HIFIGAN enhancer or shallow diffusion |
| ONNX model fails | Unsupported operations | Use pre-exported models from MoeSS |
| Stuttering in real-time | Buffer size too small | Increase buffer size in audio settings |
| Electrical noise artifacts | Processing artifacts | Enable shallow diffusion to reduce artifacts |

Sources: [README.md:386-401]()

## 8. Summary

So-vits-svc offers flexible deployment options suitable for various use cases, from simple command-line inference to specialized real-time applications. By compressing models and exporting to ONNX format, you can optimize for production environments while maintaining conversion quality.

For most production use cases, the recommended approach is:
1. Compress the model using `compress_model.py`
2. Export to ONNX format for cross-platform compatibility
3. Choose the appropriate deployment method based on your specific requirements
4. Fine-tune performance parameters for your hardware and use case

With the right configuration, so-vits-svc models can provide high-quality voice conversion in both batch processing and real-time applications.

---

