<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/mcunet · page 2 Model Zoo · fetched 2026-11-22 -->

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcunet/model_zoo.py](mcunet/model_zoo.py)

</details>



The Model Zoo provides access to a collection of pre-trained deep learning models optimized for microcontroller units (MCUs). It serves as a central repository for models developed using the MCUNet framework, offering ready-to-use solutions for various tasks including image classification and person detection. This page explains how to access and use these pre-trained models.

For information about evaluating these models, see [Evaluation Tools](#3).

## Model Zoo Architecture

The Model Zoo is implemented as a Python module that provides simplified access to pre-trained models through two primary functions: `build_model()` for PyTorch models and `download_tflite()` for quantized TFLite models.

```mermaid
graph TD
    subgraph "Model Zoo Interface"
        build["build_model(net_id, pretrained)"]
        download["download_tflite(net_id)"]
    end
    
    User(["User"]) -->|"Access models"| build
    User -->|"Access models"| download
    
    build -->|"Returns"| PyTorchOutput["PyTorch Model\nResolution\nDescription"]
    download -->|"Returns"| TFLitePath["Path to TFLite Model"]
    
    build -->|"Uses"| NET_INFO["NET_INFO Dictionary"]
    download -->|"Uses"| NET_INFO
    
    NET_INFO -->|"Contains metadata for"| ImageNetModels["ImageNet Models\n(mcunet-in0, mcunet-in1, ...)"]
    NET_INFO -->|"Contains metadata for"| VWWModels["VWW Models\n(mcunet-vww0, mcunet-vww1, ...)"]
    NET_INFO -->|"Contains metadata for"| DetectionModels["Detection Models\n(person-det)"]
    
    build -->|"Downloads"| Config["Model Configuration"]
    build -->|"Downloads"| Weights["Model Weights"]
    download -->|"Downloads"| TFLiteModel["TFLite Model"]
```

Sources: [mcunet/model_zoo.py:1-92](), [README.md:49-64]()

## Model Catalog Structure

The Model Zoo organizes models by task and performance characteristics. Each model is identified by a unique `net_id` and contains metadata such as its internal name and description.

```mermaid
classDiagram
    class NET_INFO {
        Dictionary~string, Dictionary~
    }
    
    class ModelEntry {
        +net_name: String
        +description: String
    }
    
    class ImageNetModels {
        mcunet-in0
        mcunet-in1
        mcunet-in2
        mcunet-in3
        mcunet-in4
        mbv2-w0.35
        proxyless-w0.3
    }
    
    class VWWModels {
        mcunet-vww0
        mcunet-vww1
        mcunet-vww2
    }
    
    class DetectionModels {
        person-det
    }
    
    NET_INFO --> ImageNetModels: contains
    NET_INFO --> VWWModels: contains
    NET_INFO --> DetectionModels: contains
    
    ImageNetModels --> ModelEntry: "maps to"
    VWWModels --> ModelEntry: "maps to"
    DetectionModels --> ModelEntry: "maps to"
```

Sources: [mcunet/model_zoo.py:9-63]()

## Available Models

The Model Zoo contains models optimized for different tasks and memory/performance constraints:

### ImageNet Classification Models

| Model ID | MACs | Parameters | SRAM | Flash | Resolution | Top-1 Accuracy (fp32/int8) | Top-5 Accuracy (fp32/int8) | Description |
|----------|------|------------|------|-------|------------|----------------------------|----------------------------|-------------|
| mcunet-in0 | 6.4M | 0.75M | 266kB | 889kB | 48 | 41.5%/40.4% | 66.3%/65.2% | Runs at 10fps on STM32F746 |
| mcunet-in1 | 12.8M | 0.64M | 307kB | 992kB | 96 | 51.5%/49.9% | 75.5%/74.1% | Runs at 5fps on STM32F746 |
| mcunet-in2 | 67.3M | 0.73M | 242kB | 878kB | 160 | 60.9%/60.3% | 83.3%/82.6% | Fits 256KB SRAM and 1MB Flash |
| mcunet-in3 | 81.8M | 0.74M | 293kB | 897kB | 176 | 62.2%/61.8% | 84.5%/84.2% | Fits 320KB SRAM and 1MB Flash |
| mcunet-in4 | 125.9M | 1.73M | 456kB | 1876kB | 160 | 68.4%/68.0% | 88.4%/88.1% | Fits 512KB SRAM and 2MB Flash |
| mbv2-w0.35 | 23.5M | 0.75M | 308kB | 862kB | 144 | 49.7%/49.0% | 74.6%/73.8% | MobileNetV2 baseline |
| proxyless-w0.3 | 38.3M | 0.75M | 292kB | 892kB | 176 | 57.0%/56.2% | 80.2%/79.7% | ProxylessNet baseline |

Sources: [README.md:87-99]()

### Visual Wake Words (VWW) Models

| Model ID | MACs | Parameters | SRAM | Flash | Resolution | Top-1 Accuracy (fp32/int8) | Description |
|----------|------|------------|------|-------|------------|----------------------------|-------------|
| mcunet-vww0 | 6.0M | 0.37M | 146kB | 617kB | 64 | 87.4%/87.3% | Runs at 10fps on STM32F746 |
| mcunet-vww1 | 11.6M | 0.43M | 162kB | 689kB | 80 | 88.9%/88.9% | Runs at 5fps on STM32F746 |
| mcunet-vww2 | 55.8M | 0.64M | 311kB | 897kB | 144 | 91.7%/91.8% | Fits 320KB SRAM and 1MB Flash |

Sources: [README.md:105-109]()

### Person Detection Model

The Model Zoo also includes a person detection model used for demonstration purposes. This model takes a small input resolution (128x160) to reduce memory usage and is suitable for basic person detection tasks on microcontrollers.

Sources: [README.md:113-123]()

## Using the Model Zoo

The Model Zoo provides two main functions for accessing pre-trained models:

### Getting a PyTorch Model

To build a PyTorch `fp32` model from the Model Zoo:

```python
from mcunet.model_zoo import build_model

# Build a model with pre-trained weights
model, image_size, description = build_model(net_id="mcunet-in3", pretrained=True)
```

The `build_model()` function:
1. Validates the provided `net_id`
2. Downloads the model configuration JSON
3. Builds the model using `ProxylessNASNets.build_from_config()`
4. Downloads and loads pre-trained weights if `pretrained=True`
5. Returns the model, input resolution, and model description

```mermaid
sequenceDiagram
    participant User
    participant ModelZoo as "Model Zoo"
    participant Server as "Remote Server"
    participant ProxylessNASNets
    
    User->>ModelZoo: "build_model(net_id, pretrained=True)"
    ModelZoo->>ModelZoo: "Check if net_id exists in NET_INFO"
    ModelZoo->>ModelZoo: "Get net_info for the requested model"
    ModelZoo->>Server: "Download model configuration JSON"
    Server-->>ModelZoo: "Return configuration file"
    ModelZoo->>ProxylessNASNets: "build_from_config(net_config)"
    ProxylessNASNets-->>ModelZoo: "Return initialized model"
    
    alt pretrained=True
        ModelZoo->>Server: "Download model weights (.pth)"
        Server-->>ModelZoo: "Return weight file"
        ModelZoo->>ModelZoo: "Load weights into model"
    end
    
    ModelZoo-->>User: "Return model, resolution, description"
```

Sources: [mcunet/model_zoo.py:70-84](), [README.md:55-60]()

### Getting a TFLite Model

To download a TFLite `int8` quantized model:

```python
from mcunet.model_zoo import download_tflite

# Download TFLite model to a local path
tflite_path = download_tflite(net_id="mcunet-in3")
```

The `download_tflite()` function:
1. Validates the provided `net_id`
2. Downloads the corresponding TFLite model from the remote server
3. Returns the local path to the downloaded TFLite model file

Sources: [mcunet/model_zoo.py:87-91](), [README.md:62-63]()

### Listing Available Models

To see all available models in the Model Zoo:

```python
from mcunet.model_zoo import net_id_list
print(net_id_list)  # Prints a list of all available model IDs
```

Sources: [mcunet/model_zoo.py:65](), [README.md:56-57]()

## Model Metrics and Profiling

All memory (SRAM, Flash) and latency metrics for the models are profiled using **TinyEngine** on the STM32F746 microcontroller. These metrics represent real-world performance on target devices.

For both accuracy metrics (Top-1, Top-5), the Model Zoo reports the accuracy of both the `fp32` PyTorch models and the quantized `int8` TFLite models.

Sources: [README.md:83-85]()

## Next Steps

For instructions on how to evaluate these models:
- See [Evaluating PyTorch Models](#3.1) for evaluating the accuracy of PyTorch fp32 models
- See [Evaluating TFLite Models](#3.2) for evaluating the accuracy of quantized TFLite int8 models
- See [Person Detection Demo](#3.3) for evaluating the person detection model

Sources: [README.md:67-123]()

---

