<!-- source: DeepWiki mcp.deepwiki.com · repo deepinsight/insightface · page 4 Framework Implementations · fetched 2026-11-19 -->

# Framework Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp-package/inspireface/CMakeLists.txt](cpp-package/inspireface/CMakeLists.txt)
- [cpp-package/inspireface/README.md](cpp-package/inspireface/README.md)
- [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc](cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc)
- [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h](cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h)
- [cpp-package/inspireface/cpp/inspireface/middleware/utils.h](cpp-package/inspireface/cpp/inspireface/middleware/utils.h)
- [cpp-package/inspireface/cpp/inspireface/version.txt](cpp-package/inspireface/cpp/inspireface/version.txt)
- [cpp-package/inspireface/cpp/test/unit/api/test_face_pipeline.cpp](cpp-package/inspireface/cpp/test/unit/api/test_face_pipeline.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_face_track.cpp](cpp-package/inspireface/cpp/test/unit/api/test_face_track.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_feature_hub.cpp](cpp-package/inspireface/cpp/test/unit/api/test_feature_hub.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_feature_manage.cpp](cpp-package/inspireface/cpp/test/unit/api/test_feature_manage.cpp)
- [cpp-package/inspireface/python/inspireface/modules/__init__.py](cpp-package/inspireface/python/inspireface/modules/__init__.py)
- [cpp-package/inspireface/python/inspireface/modules/core/native.py](cpp-package/inspireface/python/inspireface/modules/core/native.py)
- [cpp-package/inspireface/python/inspireface/param.py](cpp-package/inspireface/python/inspireface/param.py)
- [cpp-package/inspireface/python/sample_face_detection.py](cpp-package/inspireface/python/sample_face_detection.py)
- [cpp-package/inspireface/python/sample_face_track_from_video.py](cpp-package/inspireface/python/sample_face_track_from_video.py)
- [detection/blazeface_paddle/README_cn.md](detection/blazeface_paddle/README_cn.md)
- [detection/blazeface_paddle/README_en.md](detection/blazeface_paddle/README_en.md)
- [recognition/arcface_paddle/README.md](recognition/arcface_paddle/README.md)
- [recognition/arcface_paddle/README_cn.md](recognition/arcface_paddle/README_cn.md)
- [recognition/arcface_paddle/README_en.md](recognition/arcface_paddle/README_en.md)
- [recognition/arcface_paddle/install_cn.md](recognition/arcface_paddle/install_cn.md)
- [recognition/arcface_paddle/install_en.md](recognition/arcface_paddle/install_en.md)
- [recognition/arcface_paddle/requirement.txt](recognition/arcface_paddle/requirement.txt)
- [recognition/arcface_paddle/tools/test_recognition.py](recognition/arcface_paddle/tools/test_recognition.py)
- [recognition/arcface_torch/README.md](recognition/arcface_torch/README.md)
- [recognition/arcface_torch/configs/base.py](recognition/arcface_torch/configs/base.py)
- [recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py](recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py)
- [recognition/arcface_torch/dataset.py](recognition/arcface_torch/dataset.py)
- [recognition/arcface_torch/dist.sh](recognition/arcface_torch/dist.sh)
- [recognition/arcface_torch/lr_scheduler.py](recognition/arcface_torch/lr_scheduler.py)
- [recognition/arcface_torch/train_v2.py](recognition/arcface_torch/train_v2.py)
- [recognition/arcface_torch/utils/utils_distributed_sampler.py](recognition/arcface_torch/utils/utils_distributed_sampler.py)

</details>



This document covers the different deep learning framework implementations available in InsightFace, including PyTorch, PaddlePaddle, and the cross-platform C++ SDK. Each implementation provides face recognition and detection capabilities with framework-specific optimizations and deployment options.

For core face recognition algorithms, see [Face Recognition Methods](#2). For face detection methods, see [Face Detection and Alignment](#3). For the Python package interface, see [Python Package](#5).

## Implementation Overview

InsightFace provides multiple framework implementations to support different development environments, deployment targets, and performance requirements. Each implementation maintains the core ArcFace algorithm while optimizing for specific framework capabilities.

```mermaid
graph TB
    subgraph "Framework Implementations"
        PYTORCH["PyTorch Implementation<br/>recognition/arcface_torch/"]
        PADDLE["PaddlePaddle Implementation<br/>recognition/arcface_paddle/"]
        CPP["C++ SDK (InspireFace)<br/>cpp-package/inspireface/"]
        
        subgraph "PyTorch Features"
            PT_TRAIN["Distributed Training<br/>train_v2.py"]
            PT_PFC["PartialFC<br/>partial_fc_v2.py"]
            PT_CONFIG["Config System<br/>configs/base.py"]
            PT_DATA["Dataset Handling<br/>dataset.py"]
        end
        
        subgraph "PaddlePaddle Features"
            PD_STATIC["Static Mode Training<br/>scripts/train_static.sh"]
            PD_DYNAMIC["Dynamic Mode Training<br/>scripts/train_dynamic.sh"]
            PD_MOBILE["Mobile Optimization<br/>MobileFace"]
            PD_DETECT["Face Detection<br/>BlazeFace"]
        end
        
        subgraph "C++ SDK Features"
            CPP_CROSS["Cross-Platform<br/>CMakeLists.txt"]
            CPP_BACKEND["Multiple Backends<br/>MNN/CUDA/CoreML"]
            CPP_API["C API<br/>inspireface.h"]
            CPP_PYTHON["Python Bindings<br/>python/"]
        end
        
        PYTORCH --> PT_TRAIN
        PYTORCH --> PT_PFC
        PYTORCH --> PT_CONFIG
        PYTORCH --> PT_DATA
        
        PADDLE --> PD_STATIC
        PADDLE --> PD_DYNAMIC
        PADDLE --> PD_MOBILE
        PADDLE --> PD_DETECT
        
        CPP --> CPP_CROSS
        CPP --> CPP_BACKEND
        CPP --> CPP_API
        CPP --> CPP_PYTHON
    end
```

Sources: [recognition/arcface_torch/README.md:1-50](), [recognition/arcface_paddle/README.md:1-50](), [cpp-package/inspireface/README.md:1-50]()

## Framework Comparison

| Feature | PyTorch | PaddlePaddle | C++ SDK |
|---------|---------|--------------|---------|
| **Primary Use Case** | Research & Training | Production Training | Deployment |
| **Distributed Training** | ✓ Multi-node | ✓ Multi-GPU | ✗ |
| **Mobile Support** | Limited | ✓ Optimized | ✓ Native |
| **Cross-Platform** | Limited | Limited | ✓ Full |
| **Memory Efficiency** | PartialFC | Pure FP16 | Optimized |
| **Backend Support** | CUDA | CUDA/CPU | MNN/CUDA/CoreML/RKNN |
| **API Language** | Python | Python | C/C++/Python |

Sources: [recognition/arcface_torch/README.md:92-112](), [recognition/arcface_paddle/README.md:183-235](), [cpp-package/inspireface/README.md:288-318]()

## Training Workflow Architecture

```mermaid
graph LR
    subgraph "Data Pipeline"
        DATASET["Dataset<br/>get_dataloader()"]
        MX_REC["MXNet Records<br/>MXFaceDataset"]
        IMG_FOLDER["Image Folders<br/>ImageFolder"]
        DALI["DALI Acceleration<br/>dali_data_iter()"]
    end
    
    subgraph "Model Architecture"
        BACKBONE["Backbone Networks<br/>get_model()"]
        MARGIN_LOSS["CombinedMarginLoss<br/>losses.py"]
        PARTIAL_FC["PartialFC_V2<br/>partial_fc_v2.py"]
    end
    
    subgraph "Training Process"
        TRAIN_V2["train_v2.py<br/>Main Training Script"]
        OPTIMIZER["SGD/AdamW<br/>Optimizer"]
        SCHEDULER["PolynomialLRWarmup<br/>lr_scheduler.py"]
        DIST["Distributed Training<br/>torch.distributed"]
    end
    
    subgraph "Configuration"
        BASE_CONFIG["base.py<br/>Base Configuration"]
        SPECIFIC_CONFIG["Dataset Configs<br/>ms1mv3_*.py"]
        CMD_ARGS["Command Line<br/>Arguments"]
    end
    
    DATASET --> MX_REC
    DATASET --> IMG_FOLDER
    DATASET --> DALI
    
    MX_REC --> TRAIN_V2
    BACKBONE --> MARGIN_LOSS
    MARGIN_LOSS --> PARTIAL_FC
    PARTIAL_FC --> TRAIN_V2
    
    BASE_CONFIG --> TRAIN_V2
    SPECIFIC_CONFIG --> TRAIN_V2
    CMD_ARGS --> TRAIN_V2
    
    TRAIN_V2 --> OPTIMIZER
    TRAIN_V2 --> SCHEDULER
    TRAIN_V2 --> DIST
```

Sources: [recognition/arcface_torch/train_v2.py:1-50](), [recognition/arcface_torch/dataset.py:19-78](), [recognition/arcface_torch/configs/base.py:1-60]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Training Outputs"
        PT_MODEL["PyTorch Models<br/>.pt files"]
        PD_MODEL["PaddlePaddle Models<br/>.pdparams files"]
        ONNX_MODEL["ONNX Models<br/>.onnx files"]
    end
    
    subgraph "Inference Backends"
        MNN_BACKEND["MNN Backend<br/>CPU/GPU/NPU"]
        CUDA_BACKEND["CUDA Backend<br/>TensorRT"]
        COREML_BACKEND["CoreML Backend<br/>Apple ANE"]
        RKNN_BACKEND["RKNN Backend<br/>Rockchip NPU"]
    end
    
    subgraph "Deployment Targets"
        SERVER["Server Deployment<br/>Linux x86_64"]
        MOBILE["Mobile Deployment<br/>iOS/Android"]
        EDGE["Edge Devices<br/>Rockchip/Jetson"]
        EMBEDDED["Embedded Systems<br/>ARM Cortex"]
    end
    
    subgraph "Language Interfaces"
        C_API["C API<br/>inspireface.h"]
        CPP_API["C++ API<br/>inspireface.hpp"]
        PYTHON_API["Python API<br/>inspireface module"]
        JAVA_API["Java API<br/>Android SDK"]
    end
    
    PT_MODEL --> ONNX_MODEL
    PD_MODEL --> ONNX_MODEL
    
    ONNX_MODEL --> MNN_BACKEND
    ONNX_MODEL --> CUDA_BACKEND
    ONNX_MODEL --> COREML_BACKEND
    ONNX_MODEL --> RKNN_BACKEND
    
    MNN_BACKEND --> SERVER
    MNN_BACKEND --> MOBILE
    CUDA_BACKEND --> SERVER
    COREML_BACKEND --> MOBILE
    RKNN_BACKEND --> EDGE
    
    SERVER --> C_API
    MOBILE --> CPP_API
    EDGE --> PYTHON_API
    EMBEDDED --> JAVA_API
```

Sources: [cpp-package/inspireface/CMakeLists.txt:88-124](), [cpp-package/inspireface/README.md:261-318](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:1-50]()

## Configuration Management

### PyTorch Configuration System

The PyTorch implementation uses a hierarchical configuration system with base configurations and dataset-specific overrides:

```python
# Base configuration in configs/base.py
config.network = "r50"
config.embedding_size = 512
config.batch_size = 128
config.optimizer = "sgd"
config.sample_rate = 1
```

**Key Configuration Files:**
- `configs/base.py` - Base configuration template
- `configs/ms1mv3_r50.py` - MS1MV3 dataset with ResNet-50
- `configs/wf42m_pfc02_r100.py` - WebFace42M with PartialFC

Sources: [recognition/arcface_torch/configs/base.py:8-30]()

### PaddlePaddle Configuration System

PaddlePaddle uses YAML-based configuration with modular includes:

```yaml
# blazeface_fpn_ssh_1000e.yml
_BASE_: [
  '../datasets/wider_face.yml',
  '../runtime.yml', 
  '_base_/optimizer_1000e.yml',
  '_base_/blazeface_fpn.yml'
]
```

Sources: [detection/blazeface_paddle/README_en.md:96-124]()

### C++ SDK Configuration

The C++ SDK uses compile-time CMake options and runtime API parameters:

```cmake
# CMake Build Options
option(ISF_ENABLE_TENSORRT "Enable TensorRT" OFF)
option(ISF_ENABLE_RKNN "Use RKNPU" OFF)
option(ISF_ENABLE_APPLE_EXTENSION "Enable CoreML" OFF)
```

```c
// Runtime Session Configuration
HFSessionCustomParameter parameter = {0};
parameter.enable_recognition = 1;
parameter.enable_liveness = 1;
parameter.enable_mask_detect = 1;
```

Sources: [cpp-package/inspireface/CMakeLists.txt:88-156](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:385-396]()

## Performance Optimization Strategies

### Memory Optimization

**PartialFC for Large-Scale Training:**
- Samples negative classes dynamically
- Reduces GPU memory from 32GB to ~6GB for 1.4M identities
- Maintains accuracy while providing 3x speed improvement

**Pure FP16 Training (PaddlePaddle):**
- Supports up to 60M identities on 8 V100 GPUs
- Better memory efficiency than mixed precision

### Computational Optimization

**DALI Data Loading:**
```python
# Enable DALI for faster data loading
def dali_data_iter(batch_size, rec_file, idx_file, 
                   num_threads, local_rank, dali_aug=False):
    # Hardware-accelerated data preprocessing
```

**Multi-Backend Support (C++ SDK):**
- MNN for CPU optimization
- CUDA/TensorRT for GPU acceleration  
- CoreML for Apple Neural Engine
- RKNN for Rockchip NPU

Sources: [recognition/arcface_torch/README.md:161-191](), [recognition/arcface_paddle/README.md:222-235](), [recognition/arcface_torch/dataset.py:193-264]()

## Cross-Platform Deployment

### Platform Support Matrix

The C++ SDK provides comprehensive cross-platform support:

| Platform | Architecture | Backend | Status |
|----------|-------------|---------|--------|
| Linux | x86_64 | CPU/CUDA | ✓ |
| Linux | ARM64 | CPU/NPU | ✓ |
| Linux | ARMv7 | CPU/NPU | ✓ |
| macOS | Intel/Apple Silicon | CPU/CoreML | ✓ |
| iOS | ARM64 | CPU/CoreML/ANE | ✓ |
| Android | ARM64/ARMv7 | CPU/GPU | ✓ |
| Windows | x86_64 | CPU/CUDA | ✓ |

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        CMAKE["CMakeLists.txt<br/>Main Build Script"]
        TOOLCHAIN["Toolchain Files<br/>Cross-compilation"]
        DOCKER["Docker Images<br/>Multi-platform Build"]
    end
    
    subgraph "Platform-Specific Builds"
        LINUX_BUILD["Linux Build<br/>build.sh"]
        IOS_BUILD["iOS Build<br/>build_ios.sh"] 
        ANDROID_BUILD["Android Build<br/>build_android.sh"]
        TENSORRT_BUILD["TensorRT Build<br/>build_linux_tensorrt.sh"]
    end
    
    subgraph "Output Artifacts"
        STATIC_LIB["Static Libraries<br/>libInspireFace.a"]
        SHARED_LIB["Shared Libraries<br/>libInspireFace.so"]
        FRAMEWORK["iOS Framework<br/>InspireFace.framework"]
        AAR["Android AAR<br/>inspireface.aar"]
    end
    
    CMAKE --> LINUX_BUILD
    CMAKE --> IOS_BUILD
    CMAKE --> ANDROID_BUILD
    CMAKE --> TENSORRT_BUILD
    
    LINUX_BUILD --> STATIC_LIB
    LINUX_BUILD --> SHARED_LIB
    IOS_BUILD --> FRAMEWORK
    ANDROID_BUILD --> AAR
```

Sources: [cpp-package/inspireface/CMakeLists.txt:1-50](), [cpp-package/inspireface/README.md:204-275]()

## API Integration Patterns

### Session Management Pattern

All implementations follow a consistent session-based API pattern:

```c
// C API Session Creation
HFSessionCustomParameter parameter = {0};
parameter.enable_recognition = 1;
HFSession session;
HFCreateInspireFaceSession(parameter, HF_DETECT_MODE_ALWAYS_DETECT, 
                          5, 320, -1, &session);
```

```python
# Python API Session Creation  
opt = isf.HF_ENABLE_FACE_RECOGNITION | isf.HF_ENABLE_QUALITY
session = isf.InspireFaceSession(opt, isf.HF_DETECT_MODE_ALWAYS_DETECT)
```

### Image Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        RAW_IMAGE["Raw Image<br/>cv::Mat/np.array"]
        IMAGE_STREAM["HFImageStream<br/>Format Conversion"]
        IMAGE_BITMAP["HFImageBitmap<br/>Memory Management"]
    end
    
    subgraph "Face Processing"
        FACE_DETECT["HFExecuteFaceTrack<br/>Face Detection"]
        FACE_FEATURE["HFFaceFeatureExtract<br/>Feature Extraction"]
        FACE_PIPELINE["HFFacePipelineProcess<br/>Extended Analysis"]
    end
    
    subgraph "Output Processing"
        FACE_DATA["HFMultipleFaceData<br/>Detection Results"]
        FACE_FEATURE_DATA["HFFaceFeature<br/>512D Embeddings"]
        EXTENDED_DATA["HFFaceExtended<br/>Quality/Liveness/Mask"]
    end
    
    RAW_IMAGE --> IMAGE_STREAM
    IMAGE_STREAM --> IMAGE_BITMAP
    IMAGE_BITMAP --> FACE_DETECT
    
    FACE_DETECT --> FACE_DATA
    FACE_DATA --> FACE_FEATURE
    FACE_DATA --> FACE_PIPELINE
    
    FACE_FEATURE --> FACE_FEATURE_DATA
    FACE_PIPELINE --> EXTENDED_DATA
```

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:24-248](), [cpp-package/inspireface/python/sample_face_detection.py:23-45]()

## Framework-Specific Optimizations

### PyTorch Distributed Training

The PyTorch implementation supports large-scale distributed training with specialized optimizations:

```python
# Multi-node distributed setup
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 \
         --master_addr="ip1" --master_port=12581 \
         train_v2.py configs/wf42m_pfc02_16gpus_r100
```

**Key Features:**
- Automatic mixed precision (AMP) support
- Gradient compression hooks
- Dynamic sampling with PartialFC
- Large dataset support (WebFace42M: 42.5M images)

Sources: [recognition/arcface_torch/train_v2.py:85-135](), [recognition/arcface_torch/README.md:38-50]()

### PaddlePaddle Static/Dynamic Modes

PaddlePaddle provides both static and dynamic graph modes for different optimization needs:

```bash
# Static mode training (better performance)
sh scripts/train_static.sh

# Dynamic mode training (easier debugging)  
sh scripts/train_dynamic.sh
```

**Performance Comparison:**
- Static mode: 60M identities on 8 V100 GPUs
- Dynamic mode: 59M identities on 8 V100 GPUs
- Pure FP16 precision for maximum efficiency

Sources: [recognition/arcface_paddle/README.md:116-126](), [recognition/arcface_paddle/README.md:222-235]()

### C++ SDK Backend Switching

The C++ SDK supports runtime backend selection based on hardware capabilities:

```cpp
// Enable different inference backends
#define ISF_ENABLE_TENSORRT     // NVIDIA GPU acceleration
#define ISF_ENABLE_RKNN        // Rockchip NPU acceleration  
#define ISF_ENABLE_APPLE_EXTENSION  // Apple CoreML acceleration
```

**Backend Selection Logic:**
1. Hardware detection at runtime
2. Automatic backend selection based on capabilities
3. Fallback to CPU implementation if specialized hardware unavailable

Sources: [cpp-package/inspireface/CMakeLists.txt:88-156](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:14-17]()

---

