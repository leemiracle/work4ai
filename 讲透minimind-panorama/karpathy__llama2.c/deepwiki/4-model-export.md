<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llama2.c · page 4 Model Export · fetched 2026-11-26 -->

# Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [export.py](export.py)

</details>



This document details the model export system in the llama2.c repository, which serves as a bridge between model training and inference. The export system converts models from various sources into optimized binary formats that can be efficiently loaded and run by the C inference engines ([run.c]() and [runq.c]()). For information about using the exported models with inference engines, see [Using the Inference Engines](#2.4).

## Overview

The model export system enables you to convert trained Llama 2 models from different sources (PyTorch checkpoints, Meta's official Llama 2 weights, or Hugging Face models) into binary formats optimized for the C-based inference engines. This conversion is essential as it translates the model architecture and weights into a format that can be directly loaded by the C code without requiring Python dependencies during inference.

```mermaid
flowchart LR
    subgraph "Input Sources"
        direction TB
        pytorch["PyTorch Models\n(llama2.c trained)"]
        meta["Meta Llama 2\nModels"]
        hf["Hugging Face\nLlama 2 Models"]
    end
    
    subgraph "Export System"
        direction TB
        export["export.py"]
    end
    
    subgraph "Output Formats"
        direction TB
        v0["Legacy Format (v0)\n.bin file"]
        v1["Float32 Format (v1)\n.bin file"]
        v2["Int8 Quantized (v2)\n.bin file"]
        hf_out["HuggingFace Format\npytorch_model.bin"]
    end
    
    pytorch --> export
    meta --> export
    hf --> export
    
    export --> v0
    export --> v1
    export --> v2
    export --> hf_out
    
    v0 --> run["run.c\n(fp32 inference)"]
    v1 --> run
    v2 --> runq["runq.c\n(int8 inference)"]
```

Sources: [export.py:1-16](), [README.md:68-141]()

## Supported Input Formats

The export system can load and convert models from three primary sources:

| Source Type | Description | Loading Function |
|-------------|-------------|------------------|
| PyTorch Checkpoints | Models trained using the llama2.c training system | `load_checkpoint()` |
| Meta Llama 2 | Official Llama 2 weights released by Meta | `load_meta_model()` |
| Hugging Face | Models available on Hugging Face Hub | `load_hf_model()` |

Each input format requires specific processing to normalize the model architecture and weights into a consistent internal representation before export.

Sources: [export.py:354-486]()

## Export Formats

The system supports multiple output formats, each with different characteristics and use cases:

```mermaid
classDiagram
    class ModelExport {
        +model_export()
        +version1_export()
        +version2_export()
        +legacy_export()
        +hf_export()
    }
    
    class Version0 {
        -No header
        -Float32 weights
        -Legacy format
        +Backward compatibility
    }
    
    class Version1 {
        -Proper 256-byte header
        -Float32 weights
        -Improved structure
        +Modern format for fp32
    }
    
    class Version2 {
        -Proper 256-byte header
        -Int8 quantized weights (Q8_0)
        -Smaller file size
        -Faster inference
        +Optimized for efficiency
    }
    
    class HuggingFace {
        -pytorch_model.bin
        -config.json
        +Standard HF format
    }
    
    ModelExport --> Version0 : exports
    ModelExport --> Version1 : exports
    ModelExport --> Version2 : exports
    ModelExport --> HuggingFace : exports
    
    Version0 -- Version1 : improved by
    Version1 -- Version2 : optimized by
```

Sources: [export.py:492-510](), [README.md:118-141]()

### Legacy Format (v0)

The original binary format used by llama2.c, which stores all weights in float32 precision without a proper header. This format is being deprecated but remains supported for backward compatibility.

Key characteristics:
- No formal header structure except for basic model parameters
- All weights stored in float32 precision
- Uses positive/negative vocab size as a flag for shared classifier

Sources: [export.py:75-127]()

### Float32 Format (v1)

An improved binary format that maintains full float32 precision but adds a proper header structure.

Key characteristics:
- 256-byte header with:
  - Magic number ("ak42" in ASCII)
  - Version identifier
  - Model parameters
  - Additional flags (e.g., shared classifier)
- All weights stored in float32 precision
- Uniform weight organization

The header structure ensures proper validation when loading models and allows for future extensions.

Sources: [export.py:132-180]()

### Int8 Quantized Format (v2)

A quantized format that reduces model size and potentially improves inference speed by storing weights in int8 precision.

Key characteristics:
- Same 256-byte header structure as v1
- Matrix multiplication weights quantized to int8 (Q8_0)
- Symmetric quantization in the range [-127, 127]
- Quantization performed in groups to reduce the effect of outliers
- RMSNorm parameters kept in float32 for accuracy
- Significantly smaller file size (roughly 4x reduction)

This format is optimized for use with the quantized inference engine ([runq.c]()) and provides a good balance between model size, inference speed, and prediction quality.

Sources: [export.py:182-260](), [README.md:118-141]()

### HuggingFace Export

Exports the model to the standard Hugging Face format for use outside of llama2.c.

Key characteristics:
- Creates a directory with `pytorch_model.bin` and `config.json`
- Follows Hugging Face's expected model structure
- Compatible with Hugging Face's Transformers library

Sources: [export.py:262-351]()

## File Format Structure

The binary file formats (v1 and v2) follow a structured layout to ensure consistency and ease of loading.

```mermaid
flowchart TD
    subgraph "Binary File Structure"
        header["Header (256 bytes)"]
        weights["Model Weights Section"]
    end
    
    subgraph "Header Details"
        magic["Magic Number ('ak42')"]
        version["Version (1 or 2)"]
        params["Model Parameters\n- dim\n- hidden_dim\n- n_layers\n- n_heads\n- n_kv_heads\n- vocab_size\n- max_seq_len"]
        flags["Additional Flags\n- shared_classifier\n- group_size (v2 only)"]
        padding["Padding (to 256 bytes)"]
    end
    
    subgraph "Weights Organization (v1)"
        attention_norm["Attention Norm Weights"]
        ffn_norm["FFN Norm Weights"]
        final_norm["Final Norm Weight"]
        embeddings["Token Embeddings"]
        attention_weights["Attention Weights\n(wq, wk, wv, wo)"]
        ffn_weights["FFN Weights\n(w1, w2, w3)"]
        classifier["Classifier (if not shared)"]
    end

    subgraph "Weights Organization (v2)"
        fp32_weights["Float32 Weights\n- All norm weights"]
        int8_weights["Int8 Weights + Scale Factors\n- Embeddings\n- Attention matrices\n- FFN matrices\n- Classifier (if not shared)"]
    end
    
    header --> magic
    header --> version
    header --> params
    header --> flags
    header --> padding
    
    weights --> attention_norm
    weights --> ffn_norm
    weights --> final_norm
    weights --> embeddings
    weights --> attention_weights
    weights --> ffn_weights
    weights --> classifier
    
    version -- "v1" --> attention_norm
    version -- "v2" --> fp32_weights
    version -- "v2" --> int8_weights
```

Sources: [export.py:132-180](), [export.py:182-260]()

## Usage Guide

The model export system is primarily accessed through the `export.py` script. Here are the main ways to use it:

### Basic Usage

To export a model, use the following command format:

```
python export.py <output_filepath> --<model_source> <path_to_model> [--version <version_number>]
```

Where:
- `<output_filepath>` is the path where the exported model will be saved
- `<model_source>` is one of: `--checkpoint`, `--meta-llama`, or `--hf`
- `<path_to_model>` is the path to the source model
- `<version_number>` is the export format version (0, 1, 2, or -1 for HuggingFace)

### Example Commands

1. Exporting a PyTorch checkpoint to float32 format:
   ```
   python export.py model.bin --checkpoint path/to/checkpoint.pt --version 1
   ```

2. Exporting Meta's Llama 2 model to quantized format:
   ```
   python export.py llama2_7b_q80.bin --meta-llama path/to/llama/model/7B --version 2
   ```

3. Exporting a Hugging Face model to float32 format:
   ```
   python export.py model.bin --hf organization/model-name --version 1
   ```

4. Exporting a model to HuggingFace format:
   ```
   python export.py hf_export_dir --checkpoint path/to/checkpoint.pt --version -1
   ```

Sources: [export.py:540-567](), [README.md:68-79]()

## Quantization Process

For int8 quantized format (v2), the system uses a technique called Q8_0 quantization, which is a symmetric quantization approach to convert float32 weights to int8.

The quantization process works as follows:

1. Weights are divided into groups of a fixed size (default: 64)
2. For each group:
   - Find the maximum absolute value
   - Calculate a scaling factor to map the range to [-127, 127]
   - Convert the float values to integers by multiplying by the scaling factor and rounding
   - Store both the quantized integers and the scaling factors

This approach allows for:
- Significant reduction in model size (approximately 4x)
- Faster inference due to integer arithmetic
- Minimal loss in model quality

The quantized model can be used with [runq.c](), which is specifically designed to work with int8 quantized weights.

Sources: [export.py:46-70](), [export.py:182-260](), [README.md:118-141]()

## Performance Considerations

When deciding which export format to use, consider the following performance trade-offs:

| Format | File Size | Inference Speed | Model Quality | Use Case |
|--------|-----------|-----------------|---------------|----------|
| v0/v1 (fp32) | Larger (4 bytes/param) | Slower | Original quality | Highest accuracy needed |
| v2 (int8) | Smaller (~1 byte/param) | Faster | Slightly reduced | Efficiency prioritized |

For most use cases, the int8 quantized format (v2) offers the best balance of size, speed, and quality. According to the documentation, users typically see around 3x speedup in inference while maintaining good output quality.

Sources: [README.md:118-141]()

## Integration with Inference Engines

The exported models are designed to be used with the C inference engines:

1. Float32 models (v0, v1) are used with [run.c]()
2. Int8 quantized models (v2) are used with [runq.c]()

To run inference with an exported model:

```
# For float32 models
./run model.bin [options]

# For int8 quantized models
./runq model_q80.bin [options]
```

For more details on inference options and capabilities, see [Using the Inference Engines](#2.4).

Sources: [README.md:118-141]()

---

