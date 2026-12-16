<!-- source: DeepWiki mcp.deepwiki.com · repo monkbai/DNN-decompiler · page 3 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [artifact-appendix-badges.pdf](artifact-appendix-badges.pdf)
- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [operator_inference/AE/accuracy.py](operator_inference/AE/accuracy.py)
- [operator_inference/AE/run_accuracy.py](operator_inference/AE/run_accuracy.py)
- [operator_inference/AE/transform.json](operator_inference/AE/transform.json)
- [operator_inference/engine.py](operator_inference/engine.py)

</details>



This guide provides comprehensive instructions for using the Binary-to-DNN (BTD) system to decompile deep neural network executables and rebuild them as functional models. It covers the entire workflow from installation to evaluation. For information about the system architecture and technical details, see [System Architecture](#2) and [Technical Details](#4).

## Installation

Before using BTD, you need to set up the environment with all required dependencies.

### Prerequisites

BTD requires the following software:

| Component | Version | Notes |
|-----------|---------|-------|
| Operating System | Ubuntu 18.04 | |
| Git | Latest | For repository management |
| GCC/G++ | 7.5.0 | For compiling PIN tools |
| Make | 4.1 | For building components |
| Python3 | 3.6.9+ | Main language for decompilation scripts |
| Intel PIN | 3.14 | For dynamic binary instrumentation |
| IDA Pro | 7.5 (optional) | For disassembly (pre-processed results included) |

Python dependencies:
- numpy==1.19.5
- torch>=1.9.0
- torchvision>=0.11.2
- fastBPE==0.1.0
- tqdm==4.64.1

Sources: [README.md:19-35]()

### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/monkbai/DNN-decompiler.git
   cd DNN-decompiler
   ```

2. **Download and set up Intel PIN 3.14**:
   - Download PIN from [Intel's website](https://www.intel.com/content/www/us/en/developer/articles/tool/pin-a-binary-instrumentation-tool-downloads.html)
   - Extract the PIN archive to a directory of your choice
   - Update the `pin_home` variable in [config.py]()

3. **Create required directories**:
   ```bash
   mkdir <path_to_pin_home>/source/tools/MyPinTool/obj-intel64
   ```

4. **Compile PIN tools**:
   ```bash
   python3 pin_tools.py
   ```

5. **Download the evaluation data**:
   - Download [BTD-data.zip](https://www.dropbox.com/s/ifzc4d7z4czbpvv/BTD-data.zip?dl=0)
   - Extract it to a directory of your choice
   - Update `DATA_DIR` in [decompile_eval.sh]()

6. **Operator inference data** (optional, for operator inference):
   - Download [data.zip](https://www.dropbox.com/s/prg0vmei2x781wy/data.zip?dl=0) and [output.zip](https://www.dropbox.com/s/e8rgxp2u3f01omn/output.zip?dl=0)
   - Extract them to `operator_inference/data` and `operator_inference/output` respectively

```mermaid
flowchart TD
    subgraph "BTD Installation Process"
        A["Clone Repository"] --> B["Download Intel PIN 3.14"]
        B --> C["Update pin_home in config.py"]
        C --> D["Create Required Directories"]
        D --> E["Compile PIN Tools with pin_tools.py"]
        E --> F["Download BTD-data.zip"]
        F --> G["Update DATA_DIR in decompile_eval.sh"]
        G --> H["Download Operator Inference Data (Optional)"]
        H --> I["Installation Complete"]
    end
```

Sources: [README.md:19-36](), [README.md:72-85](), [pin_tools.py]()

## Decompiling Models

The decompilation process involves recovering the full model specification from a compiled DNN executable.

### General Decompilation Workflow

```mermaid
flowchart LR
    subgraph "Decompilation Process"
        A["DNN Executable"] --> B["Trace Collection & Filtering"]
        B --> C["Operator Type Inference"]
        C --> D["Shape Recovery"]
        D --> E["Parameter Extraction"]
        E --> F["Generate JSON Outputs"]
    end

    F --> G["topo_list.json\nNetwork Topology"]
    F --> H["meta_data.json\nLayer Dimensions"]
    F --> I["params_*.json\nParameter Values"]
```

Sources: [README.md:114-120](), [decompile_eval.sh:13-353]()

### Decompiling a Specific Model

To decompile a model, you need:
1. The compiled executable
2. Disassembled functions (provided in the data package)
3. A sample input

The basic decompilation command follows this pattern:

```bash
cd evaluation/<model_directory>
python3 <model>_decompile.py <funcs_dir> <executable> <input_data> <log_path> <label_file>
```

For example, to decompile VGG16 compiled with TVM v0.7 O0:

```bash
cd evaluation/vgg16_tvm_v07_O0/
python3 ./vgg16_tvm_O0_decompile.py $TMP_DIR/vgg16_funcs $TMP_DIR/vgg16_tvm_O0_strip $TMP_DIR/cat.bin $TMP_DIR/func_call.log $TMP_DIR/label.txt
```

Sources: [decompile_eval.sh:153-156](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py:16-29]()

### Decompilation Outputs

The decompilation process produces several JSON files:

1. **topo_list.json**: Describes the network topology, including how layers are connected
   ```json
   [
       1,                  // node id
       "0031.txt",         // func id (func name)
       "bias_add",         // operator type
       [                   // input addresses
           "0x50a5e0",     // output address of previous node
           "0x22e2b1e0"    // biases address
       ],
       "0x114b1e0",        // output address
       [
           0               // input node id
       ],
       0                   // occurrence index of the func
   ]
   ```

2. **meta_data.json**: Contains dimensions for each operator
   ```json
   [
       "0049.txt",     // func_id (or func name)
       [               // dimensions
           [           // filter/weights dimensions
               64.0,
               3.0,
               3,
               3
           ],
           [           // input dimensions
               1,
               3.0,
               226.0,
               226.0
           ],
           [           // output dimensions
               1,
               64.0,
               224,
               224
           ]
       ],
       "0x405040",     // operator entry
       "conv2d",       // operator type
       1,              // has parameters
       1,              // stride = 1
       1               // padding = 1
   ]
   ```

3. **Parameter files**: For example, `0031.weights_0.json` contains the parameter values for the first weight tensor in function 0031.

Sources: [README.md:113-141](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:181-228]()

## Rebuilding Models

After decompiling a model, you can rebuild it as a functional PyTorch model.

### Rebuilding Process

```mermaid
flowchart TD
    subgraph "Model Rebuilding"
        A["topo_list.json\n(Network Topology)"] --> D["Instantiate PyTorch Layers"]
        B["meta_data.json\n(Layer Dimensions)"] --> D
        D --> E["Connect Layers"]
        E --> F["Load Parameters"]
        C["Parameter Files"] --> F
        F --> G["Complete PyTorch Model"]
    end
```

Sources: [README.md:181-194](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py]()

### Rebuilding a Specific Model

To rebuild a model, use the corresponding rebuild script:

```bash
cd evaluation/<model_directory>
python3 <model>_rebuild.py <input_data>
```

For example, to rebuild VGG16:

```bash
cd evaluation/vgg16_tvm_v07_O0/
python3 ./vgg16_tvm_O0_rebuild.py /path/to/input.bin
```

The rebuild script:
1. Creates a PyTorch model with the appropriate architecture
2. Loads the weights and biases from the parameter files
3. Passes the input through the model to get predictions

Sources: [decompile_eval.sh:584-588](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py:139-171]()

### Example Rebuild Code Structure

For example, here's how a VGG16 model is rebuilt:

```python
class SE_VGG(nn.Module):
    def __init__(self, num_classes):
        super().__init__()
        # Define layers
        net = []
        
        # Block 1
        net.append(nn.Conv2d(in_channels=3, out_channels=64, kernel_size=3, padding=1, stride=1))
        set_weights(net[0], './0064.weights_0.json')
        set_biases(net[0], './0019.biases_0.json')
        net.append(nn.ReLU())
        # ... more layers ...
        
        # Add net into class property
        self.extract_feature = nn.Sequential(*net)
        
        # Define classifier
        classifier = []
        classifier.append(nn.Linear(in_features=512*7*7, out_features=4096))
        set_weights(classifier[-1], './0040.dense_weights_0.json')
        set_biases(classifier[-1], './0046.biases_0.json')
        # ... more layers ...
        
        self.classifier = nn.Sequential(*classifier)

    def forward(self, x):
        feature = self.extract_feature(x)
        feature = feature.view(x.size(0), -1)
        classify_result = self.classifier(feature)
        return classify_result
```

Sources: [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py:30-136]()

## Evaluation Pipeline

The evaluation pipeline compares the outputs of the rebuilt model and the original executable to verify correctness.

### Evaluation Workflow

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["Input Data\n(e.g., cat.bin)"] --> B["Run Rebuilt Model"]
        A --> C["Run Original Executable"]
        B --> D["Rebuilt Model Output"]
        C --> E["Original Executable Output"]
        D --> F["Compare Outputs"]
        E --> F
        F --> G["Verify Correctness"]
    end
```

Sources: [README.md:184-194](), [decompile_eval.sh:357-353]()

### Running the Evaluation

The `decompile_eval.sh` script automates the entire decompilation and evaluation process for all supported models:

```bash
./decompile_eval.sh
```

This script:
1. Decompiles each model
2. Rebuilds each model
3. Runs both the rebuilt model and original executable with the same input
4. Compares the outputs

For a more targeted evaluation, you can modify the script or run individual sections.

Sources: [decompile_eval.sh:1-353]()

### Operator Inference Evaluation

To evaluate the operator inference component:

```bash
./op_infer_eval.sh
```

This evaluates how accurately the system identifies operator types from assembly code.

Sources: [README.md:86-101](), [operator_inference/AE/run_accuracy.py:4-9]()

### Results Summarization

To summarize and analyze the evaluation results:

```bash
./summarization.sh
```

This generates various accuracy metrics for:
- Operator inference accuracy
- Dimension inference accuracy
- Parameter extraction accuracy
- Recompilation correctness

Sources: [README.md:197-210]()

## Example Usage Workflow

Below is a complete example workflow for decompiling, rebuilding, and evaluating VGG16 compiled with TVM v0.7 O0:

1. **Decompile the model**:
   ```bash
   cd evaluation/vgg16_tvm_v07_O0/
   python3 ./vgg16_tvm_O0_decompile.py $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/vgg16_funcs $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/vgg16_tvm_O0_strip $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/cat.bin $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/func_call.log $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/label.txt
   ```

2. **Rebuild the model**:
   ```bash
   python3 ./vgg16_tvm_O0_rebuild.py /home/cat.bin
   ```

3. **Evaluate by comparing outputs**:
   ```bash
   # This shows both outputs for comparison
   python3 ./vgg16_tvm_O0_rebuild.py /home/cat.bin
   $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/vgg16_tvm_O0_strip /home/cat.bin
   ```

Example output:
```
 - Rebuilt model output:
Result: 282
Confidence: 9.341153
 - DNN Executable output:
The maximum position in output vector is: 282, with max-value 9.341150.
timing: 566.89 ms (create), 0.54 ms (set_input), 4034.66 ms (run), 0.00 ms (get_output), 0.61 ms (destroy)
```

The matching prediction (282) confirms that the decompilation and rebuilding were successful.

Sources: [README.md:184-194](), [decompile_eval.sh:153-156](), [decompile_eval.sh:584-588]()

## Supported Models and Compilers

BTD supports multiple DNN models and compilers:

| Models | Compilers |
|--------|-----------|
| ResNet18 | TVM v0.7 (O0, O3) |
| VGG16 | TVM v0.8 (O0, O3) |
| Inception V1 | TVM v0.9.dev (O0, O3) |
| ShuffleNet V2 | Glow 2020 |
| MobileNet | Glow 2021 |
| EfficientNet | Glow 2022 |
| FastText Embedding | |

Sources: [README.md:42-47]()

## Troubleshooting

### Common Issues

1. **Missing PIN tool directory**:
   - Ensure you've created the directory `<path_to_pin_home>/source/tools/MyPinTool/obj-intel64`
   - Run `python3 pin_tools.py` to compile the PIN tools

2. **Memory requirements**:
   - Symbolic execution can consume significant memory
   - Ensure your machine has at least 16GB RAM, preferably more

3. **Disk space requirements**:
   - Full evaluation requires about 120GB disk space
   - Individual model decompilation requires much less

4. **Precision differences**:
   - Small differences in output values (but same predicted class) are expected due to floating-point precision differences between PyTorch and compiled code

### Model-Specific Adjustments

Some models may require manual adjustments to ensure correct rebuilding:

1. **ResNet18 with TVM**:
   - Some shapes may need manual correction as shown in [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:219-225]()

2. **Missing or incorrect operator types**:
   - Check and update the operator type mapping in [operator_inference/AE/transform.json]()

Sources: [README.md:38-40](), [README.md:180-194](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:219-225]()

---

