<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 10 Model Zoo and Examples · fetched 2026-11-19 -->

# Model Zoo and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hlb_cifar10.py](examples/hlb_cifar10.py)
- [examples/mlperf/initializers.py](examples/mlperf/initializers.py)
- [examples/mlperf/model_spec.py](examples/mlperf/model_spec.py)
- [extra/models/bert.py](extra/models/bert.py)
- [extra/models/clip.py](extra/models/clip.py)
- [extra/models/convnext.py](extra/models/convnext.py)
- [extra/models/mask_rcnn.py](extra/models/mask_rcnn.py)
- [extra/models/retinanet.py](extra/models/retinanet.py)
- [extra/models/unet.py](extra/models/unet.py)
- [extra/training.py](extra/training.py)
- [test/external/mlperf_stable_diffusion/external_test_models.py](test/external/mlperf_stable_diffusion/external_test_models.py)
- [tinygrad/nn/datasets.py](tinygrad/nn/datasets.py)

</details>



This page provides a high-level overview of the reference model implementations, benchmark scripts, and export/import infrastructure included in the tinygrad repository. These components serve as validated examples spanning natural language processing, computer vision, generative AI, and MLPerf benchmarking, demonstrating tinygrad's capabilities across multiple hardware backends such as Metal, CUDA, HIP, and Qualcomm.

The "Model Zoo and Examples" section organizes the repository's key modeling resources into four main subtopics, with detailed technical treatments available on their respective child pages:

- **Large Language Models**  
- **Vision and Diffusion Models**  
- **MLPerf Benchmarks**  
- **ONNX, Export, and Framework Interop**  

Each child page expands on specific models, training pipelines, benchmark setups, or interoperability features.

---

## Repository Organization and Model Distribution

The model zoo's code is spread primarily between the `examples/` directory, containing runnable scripts for training and inference demos, and the `extra/models/` directory, which offers reusable model architecture definitions and supporting utilities.

| Model Category           | Typical File Paths                        | Representative Classes/Functions                     |
|-------------------------|-----------------------------------------|----------------------------------------------------|
| **Large Language Models**| `examples/llama3.py`, `examples/gpt2.py`, `extra/models/bert.py` | `BertForQuestionAnswering`, `Int8Linear`, `NF4Linear` [extra/models/bert.py:13-41]() |
| **Vision and Diffusion** | `extra/models/unet.py`, `extra/models/clip.py`, `extra/models/retinanet.py` | `UNetModel`, `FrozenOpenClipEmbedder`, `RetinaNet` [extra/models/unet.py:141-160](), [extra/models/clip.py:140-180](), [extra/models/retinanet.py:38-54]() |
| **MLPerf Benchmarks**    | `examples/mlperf/initializers.py`, `examples/mlperf/model_spec.py` | `Conv2dHeNormal`, `LinearBert`, `spec_resnet()` [examples/mlperf/initializers.py:26-51](), [examples/mlperf/model_spec.py:13-35]() |
| **ONNX & Export**        | `tinygrad/nn/onnx.py`, `extra/export_model.py`, `examples/openpilot/compile3.py` | `OnnxRunner`, `OnnxPBParser`, export scripts [tinygrad/nn/onnx.py:121-165]() |

---

### Mapping Natural Language Model Space to Code Entities

Graph 1: LLM & NLP Model Space to Code Entities
```mermaid
graph TB
    subgraph "Natural Language Models"
        LLaMA["examples/llama3.py and extra/models/llama.py<br/>LLaMA 1/2/3 implementations"]
        GPT2["examples/gpt2.py<br/>GPT-2 models with weight loading & GGUF support"]
        BERT["extra/models/bert.py<br/>BertForQuestionAnswering and BertForPretraining"]
    end
    
    subgraph "Primary Code Entities"
        Transformer["class Transformer<br/>extra/models/llama.py"]
        BertQA["class BertForQuestionAnswering<br/>extra/models/bert.py"]
        Int8Linear["class Int8Linear<br/>examples/llama3.py"]
        NF4Linear["class NF4Linear<br/>examples/llama3.py"]
        TinyJit["TinyJit decorator<br/>tinygrad/engine/jit.py"]
    end

    LLaMA --> Transformer
    LLaMA --> Int8Linear
    LLaMA --> NF4Linear
    GPT2 --> TinyJit
    BERT --> BertQA
```

---

### Mapping Vision and Diffusion Model Space to Code Entities

Graph 2: Vision & Diffusion Model Space to Code Entities
```mermaid
graph TB
    subgraph "Vision and Diffusion Models"
        SD["examples/stable_diffusion.py<br/>Stable Diffusion pipelines"]
        UNet["extra/models/unet.py<br/>UNetModel denoiser"]
        CLIP["extra/models/clip.py<br/>FrozenOpenClipEmbedder"]
        RetinaNet["extra/models/retinanet.py<br/>RetinaNet object detector"]
        MaskRCNN["extra/models/mask_rcnn.py<br/>Mask R-CNN detector"]
        ConvNeXtM["extra/models/convnext.py<br/>ConvNeXt classifier"]
    end
    
    subgraph "Core Code Components"
        UNetModel["class UNetModel<br/>extra/models/unet.py"]
        ClipEmbedder["class Closed.ClipEncoderLayer<br/>extra/models/clip.py"]
        RetinaNetModel["class RetinaNet<br/>extra/models/retinanet.py"]
        MaskRCNNModel["class BoxList & MaskRCNN<br/>extra/models/mask_rcnn.py"]
        ConvNeXtModel["class ConvNeXt<br/>extra/models/convnext.py"]
    end
    
    UNet --> UNetModel
    CLIP --> ClipEmbedder
    RetinaNet --> RetinaNetModel
    MaskRCNN --> MaskRCNNModel
    ConvNeXtM --> ConvNeXtModel
```

---

## Large Language Models  
For comprehensive details, see the child page [Large Language Models](#10.1).

tinygrad provides several state-of-the-art transformer-based LLM implementations with efficient inference features:

- **LLaMA 1/2/3 Family**: Full LLaMA models supporting memory-saving quantized linear layers (`Int8Linear`, `NF4Linear`), rotary embeddings, grouped query attention, and multi-device sharding [extra/models/llama.py:20-109](), [examples/llama3.py:71-143]().
- **GPT-2**: Standard transformer-based GPT-2 models with pretrained weight loading and GGUF format integration, including a JIT-optimized inference loop via the `TinyJit` decorator [examples/gpt2.py:70-158]().
- **BERT & Reasoning Models**: Implementation of encoder architectures like `BertForQuestionAnswering` and `BertForPretraining` with custom initialization routines [extra/models/bert.py:13-62](), [examples/mlperf/initializers.py:44-62]().

All LLM examples demonstrate advanced techniques like KV caching, quantization, and multi-GPU support to enable practical inference workloads.

---

## Vision and Diffusion Models  
For detailed coverage, see [Vision and Diffusion Models](#10.2).

tinygrad's vision model implementations span traditional CNN architectures and modern generative pipelines:

- **Diffusion Models**: Stable Diffusion v1.x/v2.x pipelines, composed of denoisers (`UNetModel`), variational autoencoders, and CLIP text encoders (`FrozenOpenClipEmbedder`) [extra/models/unet.py:141-160](), [extra/models/clip.py:140-180]().
- **Vision Backbones**: ResNet, EfficientNet, and `ConvNeXt` for image classification and feature extraction tasks [extra/models/convnext.py:19-33]().
- **Object Detection**: RetinaNet and Mask R-CNN implementations with anchor generation, NMS, and pretrained weight loaders [extra/models/retinanet.py:38-54](), [extra/models/mask_rcnn.py:116-200]().

Key components like group normalization, positional embeddings, and attention blocks underpin these architectures, illustrating tinygrad's broad expressivity.

---

## MLPerf Benchmarks  
See [MLPerf Benchmarks](#10.3) for implementation and performance details.

tinygrad includes MLPerf training and inference benchmark implementations, validating model accuracy and performance targets across supported hardware configurations (including "tinybox" setups):

- **Training and Inference**: Benchmarked via `examples/mlperf/model_spec.py` covering ResNet, RetinaNet, UNet3D, BERT, and Mask R-CNN [examples/mlperf/model_spec.py:13-59]().
- **Special Initializers**: Implements truncated normal sampling (`rand_truncn`), BERT-style initializations (`LinearBert`), and gelu activations (`gelu_erf`) conforming to MLPerf specifications [examples/mlperf/initializers.py:10-51]().
- **Performance Validation**: Includes test harnesses and training/evaluation loops [extra/training.py:7-57]().

---

## ONNX, Export, and Framework Interop  
For detailed treatment, see [ONNX, Export, and Framework Interop](#10.4).

tinygrad supports a variety of model import/export and interop features enhancing usability:

- **ONNX Parsing and Execution**: `OnnxPBParser` provides a pure-Python protobuf decoder that obviates external dependencies while parsing ONNX protobuf format [tinygrad/nn/onnx.py:121-165](). The `OnnxRunner` orchestrates execution of loaded ONNX models.
- **WebGPU and JS Export**: Models can be exported to WebGPU/JavaScript formats via `extra/export_model.py` facilitating deployment in browsers.
- **OpenPilot Compilation**: Demonstrates compiling a full ONNX driving model into native tinygrad code using JIT capture and backend scheduling [examples/openpilot/compile3.py:46-79]().
- **PyTorch Backend**: Interoperability layer for loading and using PyTorch weights and jit models, bridging established ecosystems with tinygrad.

---

## Common Implementation Patterns

### Weight Loading and Assignment Pipeline

| Step        | Code Reference                                | Description                               |
|-------------|-----------------------------------------------|-------------------------------------------|
| Fetching    | `fetch(url)` [examples/gpt2.py:124]()        | Downloads model weights from URL           |
| Loading     | `torch_load()` / `gguf_load()` [examples/llama3.py:57-68]() | Loads from PyTorch or GGUF format          |
| Assigning   | `get_child().assign()` [extra/models/bert.py:31]()| Assigns weight tensors to model parameters |
| Quantizing  | `Int8Linear.quantize()` [examples/llama3.py:81-97]() | Converts weights to quantized tensors       |

### JIT and Multi-Device Execution

Inference speedups utilize the `TinyJit` decorator to capture execution graphs for optimized replay, reducing Python overhead especially in autoregressive text generation or diffusion denoising loops [examples/gpt2.py:70-72](), [examples/openpilot/compile3.py:64-79]().

Large models are sharded across multiple devices using `shard()` [test/external/mlperf_stable_diffusion/external_test_models.py:38]() for parallelized weight storage and computation.

---

This parent page serves to provide a big-picture view and guide users to the specialized child pages for deeper technical and code-level details.

---

# Child Pages for Details

- [Large Language Models](#10.1) — LLaMA, GPT-2, BERT, Mixtral, QwQ, and gpt-oss implementations including quantization support. Covers files like `examples/llama3.py`, `examples/gpt2.py`, `extra/models/llama.py`, and the `examples/tinychat` chatbot example.

- [Vision and Diffusion Models](#10.2) — ResNet, RetinaNet, UNet3D, Mask R-CNN, CLIP, Stable Diffusion, SDXL, Whisper, YOLOv8, and EfficientNet implementations.

- [MLPerf Benchmarks](#10.3) — MLPerf training and inference benchmark scripts, model_train pipelines, optimizer implementations, and various training submissions on tinybox hardware.

- [ONNX, Export, and Framework Interop](#10.4) — ONNX import, export workflows, WebGPU/JavaScript model export, OpenPilot compilation, and PyTorch backend integration.

---

Sources:  
[examples/llama3.py:70-143](), [extra/models/llama.py:10-150](), [examples/gpt2.py:70-158](), [extra/models/bert.py:13-62](),  
[extra/models/unet.py:141-160](), [extra/models/clip.py:140-180](), [extra/models/convnext.py:19-33](),  
[extra/models/retinanet.py:38-54](), [extra/models/mask_rcnn.py:116-200](), [examples/mlperf/initializers.py:10-51](),  
[examples/mlperf/model_spec.py:13-59](), [tinygrad/nn/onnx.py:121-165](), [examples/openpilot/compile3.py:46-79]()

---

