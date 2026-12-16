<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/smart-turn · page 7 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive information for developers who want to contribute to the Smart Turn Detection system. It covers environment setup, repository structure, contribution workflows, and guidelines for various types of contributions including code, data, and model improvements.

For information about the model architecture, see [Model Architecture](#2). For details about the training pipeline, see [Training Pipeline](#3), and for inference systems, see [Inference Systems](#4).

## Development Environment Setup

### Required Software

To contribute to the Smart Turn project, you'll need:

- Python 3.8+ (recommended: 3.11+)
- Git with Git LFS support (for large model files and datasets)
- Audio dependencies for your platform

Set up your development environment with:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Core Dependencies

The project relies on several key dependency categories:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **ML Framework** | `torch`, `transformers` | PyTorch training and Whisper model |
| **Data Processing** | `datasets`, `librosa`, `soundfile` | HuggingFace datasets and audio processing |
| **Inference** | `onnx`, `onnxruntime` | Optimized ONNX model deployment |
| **Cloud Training** | `modal`, `wandb` | Distributed training and experiment tracking |
| **Audio I/O** | `pyaudio`, `torchaudio` | Real-time audio capture and processing |
| **Analysis** | `scikit-learn`, `seaborn`, `matplotlib` | Model evaluation and visualization |

### Audio Dependencies

For real-time audio recording functionality using `record_and_predict.py`:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-dev
```

**macOS (using Homebrew):**
```bash
brew install portaudio
```

**Windows:**
- PyAudio should install automatically with the requirements
- For development, consider using Windows Subsystem for Linux (WSL)

Sources: [requirements.txt:1-15]()

## Repository Structure

### Development Components Architecture

```mermaid
flowchart TD
    subgraph "Core Development Structure"
        root["Smart Turn Repository"]
        
        subgraph training["Training & Model Development"]
            trainScript["train.py<br/>QAT Training Pipeline"]
            modelModule["model.py<br/>SmartTurnV3Model"]
            loggerModule["logger.py<br/>Logging Infrastructure"]
        end
        
        subgraph inference["Inference & Deployment"]
            inferenceScript["inference.py<br/>ONNX Inference Engine"]
            predictScript["predict.py<br/>File-based Prediction"]
            recordScript["record_and_predict.py<br/>Real-time VAD + Turn Detection"]
        end
        
        subgraph evaluation["Evaluation & Benchmarking"]
            benchmarkScript["benchmark.py<br/>Performance Evaluation"]
            datasetUtils["dataset utilities<br/>HuggingFace Integration"]
        end
        
        subgraph data["Data Management"]
            rawToHf["raw_to_hf_dataset.py<br/>Dataset Processing"]
            uploadDataset["upload_dataset_to_hf.py<br/>Dataset Publishing"]
        end
        
        root --> training
        root --> inference
        root --> evaluation
        root --> data
    end
```

### Core Development Files

| File | Purpose | Key Components |
|------|---------|----------------|
| `train.py` | Quantization-aware training pipeline | `QuantizationAwareTrainer`, `CalibrationDataset` |
| `model.py` | Smart Turn v3 model architecture | `SmartTurnV3Model`, Whisper + Linear classifier |
| `inference.py` | ONNX inference engine | `predict_endpoint()`, audio preprocessing |
| `benchmark.py` | Performance evaluation system | Accuracy metrics, confusion matrices |
| `record_and_predict.py` | Real-time audio processing | SileroVAD integration, live prediction |
| `logger.py` | Logging and monitoring | Structured logging for training/inference |

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Development Workflow"
        rawAudio["Raw Audio Files<br/>.flac format"]
        processScript["raw_to_hf_dataset.py<br/>Metadata + Audio Processing"]
        hfDataset["HuggingFace Dataset<br/>pipecat-ai/smart-turn-data-v3"]
        uploadScript["upload_dataset_to_hf.py<br/>Dataset Publishing"]
        
        rawAudio --> processScript
        processScript --> hfDataset
        hfDataset --> uploadScript
    end
```

Sources: [requirements.txt:1-15](), [.gitignore:1-7]()

## Contribution Workflow

### Development Process

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        change["Implement Changes"]
        test["Test Changes"]
        pr["Submit Pull Request"]
        review["Code Review"]
        merge["Merge to Main"]
        
        fork --> clone
        clone --> branch
        branch --> change
        change --> test
        test --> pr
        pr --> review
        review --> merge
    end
```

The Smart Turn project follows a standard open-source contribution workflow:

1. **Fork** the repository on GitHub
2. **Clone** your fork locally
3. **Create a branch** for your feature or fix
4. **Make changes** following project guidelines
5. **Test** your changes thoroughly
6. **Submit a pull request** with a clear description
7. **Respond to code review** feedback

Sources: [README.md:12-14]()

## Code Contribution Guidelines

### Architecture Experiments

When contributing code changes related to the Smart Turn v3 model architecture:

1. **Model Architecture Areas for Experimentation:**
   - Whisper encoder layer freezing strategies
   - Linear classifier head variations
   - Quantization-aware training parameters
   - Alternative audio preprocessing pipelines

2. **Performance Optimization:**
   - ONNX export configurations
   - Quantization calibration datasets
   - Inference speed vs accuracy trade-offs

3. **Documentation Requirements:**
   - Include benchmarking results using `benchmark.py`
   - Log experiments to Weights & Biases
   - Test on standard evaluation datasets

```mermaid
flowchart TD
    subgraph "Smart Turn v3 Architecture Experimentation"
        whisperBase["Whisper Tiny Encoder<br/>Feature Extraction"]
        classifier["Linear Classifier Head<br/>Binary Turn Detection"]
        qat["Quantization Aware Training<br/>INT8 Optimization"]
        
        whisperBase --> freeze["Encoder Layer Freezing<br/>Fine-tuning Strategy"]
        classifier --> headDesign["Classification Head Design<br/>Layer Architecture"]
        qat --> calibration["Calibration Dataset<br/>Quantization Quality"]
        
        freeze --> benchmarkResults["benchmark.py<br/>Performance Evaluation"]
        headDesign --> benchmarkResults
        calibration --> benchmarkResults
        
        benchmarkResults --> wandbLogging["Weights & Biases<br/>Experiment Tracking"]
    end
```

Sources: [requirements.txt:10-11]()

### Code Style

- Follow PEP 8 coding standards for Python
- Include docstrings for all functions, classes, and modules
- Add type hints where appropriate
- Maintain modular, testable code organization

## Data Contribution Guidelines

Contributing high-quality data is crucial for improving the model.

### Dataset Format Requirements

- Audio format: 16kHz mono WAV or FLAC
- Labels: Binary classification (complete/incomplete turns)
- Metadata: Speaker information, context, language

### Data Collection Focus Areas

Current priorities for data collection:

| Category | Description | Examples |
|----------|-------------|----------|
| Thinking Pauses | Inflection and pacing indicating a pause without completion | "Let me think about that..." |
| Unfinished Grammar | Grammatical structures typical of incomplete turns | "If we could just..." |
| Speaker Diversity | More individual speakers with different accents | Various regional accents |
| Regional Variation | More regional speech patterns | Different English dialects |

Sources: [README.md:213-225]()

### Synthetic Data Contribution

The project aims to develop a synthetic data generation pipeline:

1. Use speech synthesis models (e.g., Rime)
2. Generate targeted examples of complete/incomplete turns
3. Follow the data contribution guide for formatting

Current synthetic datasets:
- `rime_2`: Contains ~4,000 synthetic samples

See the data generation contribution guide for detailed instructions.

Sources: [README.md:226-229]()

## Training and Experimentation

### Local Training

Run quantization-aware training locally:

```bash
python train.py
```

### Cloud Training with Modal

For distributed training with GPU acceleration:

```bash
modal run --detach train.py
```

### Training Pipeline Components

```mermaid
flowchart TD
    subgraph "Quantization-Aware Training Pipeline"
        datasetLoad["HuggingFace Dataset Loading<br/>pipecat-ai/smart-turn-data-v3"]
        trainer["QuantizationAwareTrainer<br/>QAT Implementation"]
        model["SmartTurnV3Model<br/>Whisper + Linear Head"]
        evaluation["ExternalEvaluationCallback<br/>Multi-dataset Validation"]
        
        datasetLoad --> trainer
        trainer --> model
        trainer --> evaluation
        
        model --> pytorchExport["PyTorch Model Export<br/>Quantized Weights"]
        model --> onnxExport["ONNX Model Export<br/>INT8 Quantization"]
        
        evaluation --> wandbLogging["Weights & Biases<br/>Metrics & Artifacts"]
        evaluation --> modalStorage["Modal Volume<br/>Persistent Storage"]
    end
```

### Training Process Details

The `train.py` script executes:

1. **Dataset Preparation**: Downloads from HuggingFace Hub
2. **Model Initialization**: Creates `SmartTurnV3Model` with Whisper Tiny backbone
3. **Quantization Setup**: Configures quantization-aware training
4. **Training Loop**: Fine-tunes with QAT methodology
5. **Evaluation**: Runs `ExternalEvaluationCallback` on multiple test sets
6. **Export**: Saves both PyTorch and ONNX model formats
7. **Logging**: Uploads metrics and models to Weights & Biases

### Key Training Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `QuantizationAwareTrainer` | QAT training pipeline | INT8 quantization targeting |
| `CalibrationDataset` | Quantization calibration | Representative data sampling |
| `ExternalEvaluationCallback` | Multi-dataset evaluation | Test/validation/human-eval sets |

Sources: [requirements.txt:11-12]()

## Testing and Evaluation

### Benchmarking System

The Smart Turn system includes a comprehensive benchmarking infrastructure using `benchmark.py`:

```mermaid
flowchart TD
    subgraph "Benchmarking and Evaluation Pipeline"
        onnxModel["smart-turn-v3.0.onnx<br/>INT8 Quantized Model"]
        benchmarkScript["benchmark.py<br/>Performance Evaluation"]
        
        onnxModel --> benchmarkScript
        
        benchmarkScript --> accuracy["Accuracy Metrics<br/>Test Set Performance"]
        benchmarkScript --> confusionMatrix["Confusion Matrices<br/>Error Analysis"]
        benchmarkScript --> latency["Latency Benchmarks<br/>Inference Speed"]
        
        accuracy --> wandbUpload["Weights & Biases<br/>Metrics Logging"]
        confusionMatrix --> wandbUpload
        latency --> wandbUpload
        
        wandbUpload --> modalExecution["Modal Cloud Execution<br/>Distributed Benchmarking"]
    end
```

### Evaluation Metrics

The benchmarking system tracks:

| Metric Category | Details | Implementation |
|----------------|---------|----------------|
| **Accuracy** | Binary classification accuracy | Test/validation/human-eval datasets |
| **Confusion Matrices** | True/false positive analysis | Visual error pattern analysis |
| **Inference Latency** | End-to-end prediction time | CPU and GPU benchmarks |
| **Model Size** | INT8 quantized model footprint | ONNX model compression metrics |

### Dataset Evaluation Structure

```mermaid
flowchart LR
    subgraph "Multi-Dataset Evaluation"
        testSet["Test Dataset<br/>Standard Evaluation"]
        validationSet["Validation Dataset<br/>Hyperparameter Tuning"]
        humanEvalSet["Human Eval Dataset<br/>Real-world Performance"]
        
        benchmarkScript["benchmark.py"] --> testSet
        benchmarkScript --> validationSet
        benchmarkScript --> humanEvalSet
        
        testSet --> metrics["Performance Metrics"]
        validationSet --> metrics
        humanEvalSet --> metrics
    end
```

### Running Benchmarks

Execute comprehensive benchmarking:

```bash
# Local benchmarking
python benchmark.py

# Cloud benchmarking with Modal
modal run benchmark.py
```

The benchmarking system automatically:
- Loads the latest ONNX model
- Runs inference on all evaluation datasets  
- Generates confusion matrices and accuracy reports
- Uploads results to Weights & Biases for tracking

Sources: [requirements.txt:4-6](), [docs/static/confusion_matrix_test_1360_b0d85b27b14cc7bd6a0d.png:1]()

## Optimization and Deployment

### ONNX Quantization Pipeline

The Smart Turn v3 model uses a comprehensive quantization pipeline for deployment optimization:

```mermaid
flowchart TD
    subgraph "Model Optimization and Deployment Pipeline"
        pytorchModel["PyTorch Model<br/>SmartTurnV3Model"]
        
        pytorchModel --> onnxFP32["ONNX FP32 Export<br/>Full Precision Model"]
        onnxFP32 --> calibrationData["CalibrationDataset<br/>Representative Samples"]
        calibrationData --> onnxINT8["ONNX INT8 Quantization<br/>smart-turn-v3.0.onnx"]
        
        onnxINT8 --> inferenceEngine["ONNX Runtime<br/>onnxruntime"]
        inferenceEngine --> deployment["Deployment Targets"]
        
        deployment --> localPython["Local Python Integration<br/>inference.py"]
        deployment --> pipecatLocal["Pipecat Local<br/>LocalSmartTurnAnalyzerV3"]
        deployment --> falCloud["Fal Cloud Service<br/>Hosted API"]
    end
```

### Performance Optimization Areas

| Optimization Type | Current Implementation | Contribution Opportunities |
|------------------|----------------------|---------------------------|
| **INT8 Quantization** | ONNX quantized model (8M params) | Custom quantization schemes |
| **Inference Engine** | ONNX Runtime optimization | Alternative runtime backends |
| **Audio Preprocessing** | 16kHz mono, Whisper features | Hardware-accelerated preprocessing |
| **Memory Usage** | Optimized model loading | Streaming inference patterns |

### Deployment Integration Points

```mermaid
flowchart LR
    subgraph "Integration Architecture"
        onnxModel["smart-turn-v3.0.onnx<br/>INT8 Model"]
        
        onnxModel --> directAPI["inference.py<br/>predict_endpoint()"]
        onnxModel --> pipecatIntegration["Pipecat Framework<br/>LocalSmartTurnAnalyzerV3"]
        onnxModel --> falDeployment["Fal Cloud<br/>fal.run/fal-ai/smart-turn"]
        
        directAPI --> customApps["Custom Applications<br/>Direct Python Integration"]
        pipecatIntegration --> voiceAgents["Voice AI Agents<br/>Real-time Processing"]
        falDeployment --> cloudApps["Cloud Applications<br/>Managed Inference"]
    end
```

### Contributing to Optimization

Priority areas for optimization contributions:

1. **ONNX Runtime Optimization**: Enhance inference performance for specific hardware
2. **Alternative Quantization**: Explore different quantization strategies beyond INT8
3. **Hardware Acceleration**: Add support for specialized inference hardware
4. **Memory Optimization**: Reduce runtime memory footprint
5. **Batch Processing**: Implement efficient batch inference capabilities

Sources: [requirements.txt:14-15]()

## Development Priorities and Contribution Opportunities

### Current System Capabilities

The Smart Turn v3 system provides:
- **Model Architecture**: Whisper Tiny + Linear classifier (8M parameters, INT8 quantized)
- **Inference Performance**: Optimized ONNX runtime for production deployment
- **Integration Options**: Local Python, Pipecat framework, and Fal cloud service
- **Training Pipeline**: Quantization-aware training with Modal cloud support

### High-Priority Development Areas

| Priority Level | Area | Specific Contributions |
|---------------|------|----------------------|
| **High** | Data Quality | Diverse speaker samples, regional accents, edge cases |
| **High** | Performance Optimization | Inference speed improvements, memory optimization |
| **Medium** | Model Architecture | Alternative classification heads, preprocessing pipelines |
| **Medium** | Platform Support | Additional deployment targets, mobile optimization |
| **Low** | Language Support | Non-English language datasets and models |

### Infrastructure Development Opportunities

```mermaid
flowchart TD
    subgraph "Development Infrastructure Contributions"
        currentSystem["Current Smart Turn v3<br/>Whisper + Linear + ONNX"]
        
        currentSystem --> dataImprovement["Data Pipeline Enhancement<br/>raw_to_hf_dataset.py optimization"]
        currentSystem --> benchmarkEnhancement["Benchmarking Expansion<br/>benchmark.py feature additions"]
        currentSystem --> deploymentTools["Deployment Tooling<br/>New integration patterns"]
        
        dataImprovement --> syntheticData["Synthetic Data Generation<br/>Automated dataset creation"]
        benchmarkEnhancement --> realtimeBench["Real-time Benchmarking<br/>Live performance monitoring"]
        deploymentTools --> mobileSDK["Mobile SDK Development<br/>iOS/Android integration"]
    end
```

### Contribution Guidelines by Experience Level

**Beginner Contributors:**
- Data contribution using existing tools
- Documentation improvements and examples
- Bug fixes in utility scripts
- Testing and validation of existing features

**Intermediate Contributors:**
- Model architecture experiments
- Performance optimization of inference pipeline
- New evaluation metrics and benchmarking features
- Integration with additional frameworks

**Advanced Contributors:**
- Training pipeline optimizations
- Novel quantization strategies
- Custom deployment targets
- Large-scale dataset processing improvements

Sources: [requirements.txt:1-15]()

## Platform Support Development

Contributing to platform-specific implementations is encouraged:

### Training Platform Support

- Add support for Google Colab (previously supported)
- Port training code to Apple's MLX platform
- Create quickstart guides for various platforms

### Inference Platform Support

- Optimize for different hardware targets
- Implement platform-specific audio processing pipelines
- Add CoreML and other framework support

Sources: [README.md:246-250]()

## Getting Started with Development

The easiest ways to start contributing are:

1. **Data contribution**: Record and contribute audio samples
2. **Documentation improvements**: Update wiki pages and guides
3. **Bug fixes**: Address issues in the GitHub repository
4. **Small enhancements**: Implement minor features or optimizations
5. **Testing**: Improve test coverage and evaluation methods

The project welcomes contributions at all levels, from beginners to experts in machine learning, audio processing, and deployment optimization.

Sources: [README.md:14-22]()

---

