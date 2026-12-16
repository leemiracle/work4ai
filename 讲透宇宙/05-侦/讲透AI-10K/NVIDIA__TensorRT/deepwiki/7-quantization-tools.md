<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 7 Quantization Tools · fetched 2026-11-19 -->

# Quantization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/pytorch-quantization/README.md](tools/pytorch-quantization/README.md)
- [tools/tensorflow-quantization/README.md](tools/tensorflow-quantization/README.md)
- [tools/tensorflow-quantization/docs/source/docs/installation.md](tools/tensorflow-quantization/docs/source/docs/installation.md)
- [tools/tensorflow-quantization/examples/README.md](tools/tensorflow-quantization/examples/README.md)
- [tools/tensorflow-quantization/examples/infer_engine.py](tools/tensorflow-quantization/examples/infer_engine.py)
- [tools/tensorflow-quantization/examples/requirements.txt](tools/tensorflow-quantization/examples/requirements.txt)
- [tools/tensorflow-quantization/install.sh](tools/tensorflow-quantization/install.sh)

</details>



## Purpose and scope

The quantization toolkits under `tools/` support preparing models for reduced-precision TensorRT inference. This parent page summarizes explicit quantization through Quantize/Dequantize (Q/DQ, or QDQ) nodes, distinguishes the training-oriented workflows described by the toolkits, and points to the child pages for implementation details. The TensorFlow toolkit inserts QDQ nodes in TensorFlow 2.x Keras models for QAT; the PyTorch toolkit supports simulated quantization during training and evaluation and exporting quantized models to ONNX. [tools/tensorflow-quantization/README.md:3-15](), [tools/pytorch-quantization/README.md:3-5]()

**Sources:** [tools/tensorflow-quantization/README.md:3-15](), [tools/pytorch-quantization/README.md:3-5]()

## Explicit quantization and training approaches

In explicit quantization, QDQ nodes represent quantization and dequantization operations in the model graph. The TensorFlow toolkit automates or allows manual insertion of these nodes, then provides an example path from QAT through ONNX conversion to TensorRT engine building. [tools/tensorflow-quantization/README.md:5-15](), [tools/tensorflow-quantization/examples/README.md:4-10]()

PTQ and QAT are different ways to prepare a model for quantized inference. The TensorFlow toolkit documents QAT as its supported method; the PyTorch toolkit describes simulated quantization for training and evaluation. The supplied toolkit documentation does not describe PTQ as a supported workflow for either toolkit, so consult the child pages before selecting a workflow. [tools/tensorflow-quantization/README.md:69-72](), [tools/pytorch-quantization/README.md:3-5]()

**Sources:** [tools/tensorflow-quantization/README.md:5-15](), [tools/tensorflow-quantization/README.md:69-72](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/pytorch-quantization/README.md:3-5]()

### From model preparation to code entities

This diagram connects the high-level task of quantizing and deploying a TensorFlow model to the named workflow steps and files in the repository.

```mermaid
flowchart LR
    Model["TensorFlow Keras model"] --> Quantize["quantize_model"]
    Quantize --> QAT["QAT fine-tuning"]
    QAT --> SavedModel["SavedModel"]
    SavedModel --> ONNX["ONNX conversion"]
    ONNX --> Engine["TensorRT engine build"]
    Engine --> Infer["infer_engine.py"]
```

**Sources:** [tools/tensorflow-quantization/README.md:5-15](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:48-67]()

### Toolkit-to-code map

The toolkits serve similar model-quantization goals, but expose different framework workflows. The TensorFlow example documents the `quantize_model` entry point and a QAT-to-ONNX path; the PyTorch README describes simulated quantization and ONNX export. [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/pytorch-quantization/README.md:3-5]()

```mermaid
flowchart TB
    subgraph TensorFlow["TensorFlow toolkit"]
        TFModel["TensorFlow 2.x Keras model"] --> Quantize["quantize_model"]
        Quantize --> TFQAT["QAT workflow"]
        TFQAT --> TFONNX["ONNX"]
        TFONNX --> TFTRT["TensorRT engine"]
        TFTRT --> Infer["infer_engine.py"]
    end
    subgraph PyTorch["PyTorch toolkit"]
        PTModel["PyTorch model"] --> SimQuant["Simulated quantization"]
        SimQuant --> PTONNX["ONNX export"]
        PTONNX --> PTTRT["TensorRT import"]
    end
```

**Sources:** [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:48-67](), [tools/pytorch-quantization/README.md:3-5]()

## TensorFlow Quantization Toolkit

`tools/tensorflow-quantization` is a TensorFlow 2.x toolkit for QAT that inserts QDQ nodes into Keras models. Its examples describe quantization and fine-tuning, conversion to SavedModel and ONNX, then building and evaluating a TensorRT engine. The documented example model families include ResNet, EfficientNet, MobileNet, and Inception. [tools/tensorflow-quantization/README.md:3-16](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:35-50]()

For the toolkit’s `quantize_model()` workflow, `CustomQDQInsertionCase`, QDQ placement tests, model-zoo results, and MobileNet/Inception examples, see [TensorFlow Quantization Toolkit](#7.1). [tools/tensorflow-quantization/README.md:8-16]()

**Sources:** [tools/tensorflow-quantization/README.md:3-16](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:35-50]()

## PyTorch Quantization Toolkit

`tools/pytorch-quantization` provides simulated quantization for training and evaluating PyTorch models. Its README describes adding quantization automatically or manually, tuning models for accuracy and performance, and exporting quantized models to ONNX for TensorRT import. [tools/pytorch-quantization/README.md:3-5]()

For details on `tensor_quant`, `TensorQuantizer`, `quant_modules`, calibrators, examples, notebooks, and user-guide documentation, see [PyTorch Quantization Toolkit](#7.2). The toolkit README notes that development has transitioned to TensorRT Model Optimizer and that this code remains available but will receive no further development. [tools/pytorch-quantization/README.md:1-5]()

**Sources:** [tools/pytorch-quantization/README.md:1-5]()

## Toolkit status and setup

Both toolkit READMEs state that development has transitioned to TensorRT Model Optimizer; the existing toolkits remain available but will receive no further development. Their setup paths differ: the TensorFlow toolkit provides an `install.sh` script and a test command, while PyTorch documents binary installation, source installation, and availability in an NVIDIA PyTorch container. [tools/tensorflow-quantization/README.md:1-2](), [tools/tensorflow-quantization/README.md:28-63](), [tools/pytorch-quantization/README.md:1-2](), [tools/pytorch-quantization/README.md:7-39]()

| Toolkit | Framework and workflow | Setup information |
|---|---|---|
| TensorFlow | TensorFlow 2.x Keras; QAT with QDQ insertion. [tools/tensorflow-quantization/README.md:3-15]() | `install.sh`; README lists Python, TensorFlow, and `tf2onnx` requirements. [tools/tensorflow-quantization/README.md:18-26](), [tools/tensorflow-quantization/README.md:52-63]() |
| PyTorch | PyTorch; simulated quantization for training and evaluation. [tools/pytorch-quantization/README.md:3-5]() | Binary, source, and NVIDIA container installation options. [tools/pytorch-quantization/README.md:7-39]() |

**Sources:** [tools/tensorflow-quantization/README.md:1-2](), [tools/tensorflow-quantization/README.md:18-26](), [tools/tensorflow-quantization/README.md:28-63](), [tools/pytorch-quantization/README.md:1-2](), [tools/pytorch-quantization/README.md:7-39]()

---

