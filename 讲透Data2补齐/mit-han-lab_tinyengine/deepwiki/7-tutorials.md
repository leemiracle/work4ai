<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tinyengine · page 7 Tutorials · fetched 2026-11-22 -->

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/figures/imagenet_result.png](assets/figures/imagenet_result.png)
- [assets/figures/layer_vs_patch.gif](assets/figures/layer_vs_patch.gif)
- [assets/figures/mbv2_mem_compare.gif](assets/figures/mbv2_mem_compare.gif)
- [tutorial/inference/README.md](tutorial/inference/README.md)
- [tutorial/inference/Src/testing_data/golden_data.h](tutorial/inference/Src/testing_data/golden_data.h)
- [tutorial/training/README.md](tutorial/training/README.md)
- [tutorial/training/Src/testing_data/golden_data.h](tutorial/training/Src/testing_data/golden_data.h)

</details>



This page provides an overview of the step-by-step tutorials for using TinyEngine to deploy neural networks on resource-constrained microcontrollers. The tutorials demonstrate practical implementation paths for both inference and on-device training, specifically targeting STM32F746G-DISCO discovery boards.

For information about supported model architectures, please see [Model Compatibility](#8), and for detailed performance optimization techniques, refer to [Performance Optimization](#6).

## Tutorial Overview

TinyEngine provides two main tutorial paths:

1. **Inference Tutorial**: Deploy pre-trained models for inference on microcontrollers
2. **Training Tutorial**: Implement on-device training capabilities on microcontrollers

Both tutorials demonstrate the complete workflow from model preparation to device deployment and runtime operation, using a Visual Wake Words (VWW) person detection model as an example.

```mermaid
graph TD
    subgraph "Tutorial Workflow"
        Model["TFLite Model"] --> CodeGen["Code Generation"]
        CodeGen --> SrcCode["Generated C/C++ Code"]
        SrcCode --> Build["Build in STM32CubeIDE"]
        TinyEngine["TinyEngine Library"] --> Build
        Build --> Binary["Executable Binary (.elf)"]
        Binary --> Deploy["Deploy to MCU"]
        Deploy --> Run["Run Demo"]
    end

    subgraph "Tutorial Types"
        InfTut["Inference Tutorial"] -.-> Model
        InfTut -.-> Run
        TrainTut["Training Tutorial"] -.-> Model
        TrainTut -.-> Run
    end
```

Sources: [tutorial/inference/README.md:4-49]()), [tutorial/training/README.md:4-49]())

## Required Equipment

The tutorials require the following hardware and software components:

### Hardware
- STM32F746G-DISCO discovery board
- Arducam Shield Mini 2MP Plus (optional for inference, required for training)
- Male to female jumper wires (x8)

### Software
- STM32CubeIDE version 1.5.0
- TinyEngine codebase

```mermaid
graph TD
    subgraph "Hardware Setup"
        MCU["STM32F746G-DISCO"] --- LCD["LCD Display (Results)"]
        MCU --- Camera["Arducam Shield Mini 2MP"]
        MCU --- USB["USB (PC Connection)"]
        
        Camera --- SPIc["SPI Connection"]
        Camera --- I2Cc["I2C Connection"]
        
        subgraph "Camera Connection"
            SPIc --- MOSI["MOSI: PB15(D11)"]
            SPIc --- MISO["MISO: PB14(D12)"]
            SPIc --- SCK["SCK: PI_1(D13)"]
            SPIc --- CS["CS(NSS): PI_0(D5)"]
            SPIc --- VCC["VCC: 3.3V"]
            SPIc --- GND["GND: GND"]
            I2Cc --- SCL["SCL: PB8(D15)"]
            I2Cc --- SDA["SDA: PB9(D14)"]
        end
    end
```

Sources: [tutorial/inference/README.md:37-41]()), [tutorial/inference/README.md:142-152]()), [tutorial/training/README.md:37-41]()), [tutorial/training/README.md:137-147]())

## Inference Tutorial Overview

The inference tutorial demonstrates how to deploy a Visual Wake Words (VWW) model for person detection on the STM32F746G-DISCO board using TinyEngine.

### Key Steps

1. **Environment Setup**
   - Clone and set up the TinyEngine repository
   - Install required dependencies

2. **Code Generation**
   - Run `examples/vww.py` to generate optimized C code
   - Move generated `codegen` folder to the tutorial project

3. **Project Build**
   - Import the project into STM32CubeIDE
   - Configure compiler settings
   - Build the project to generate executable binary

4. **Hardware Setup**
   - Connect the Arducam (optional)
   - Connect the board via USB

5. **Run Demo**
   - Flash the binary to the board
   - View person detection results on the LCD screen

```mermaid
graph TD
    subgraph "Inference Code Generation Pipeline"
        TFLite["TFLite VWW Model"] --> CodeGen["examples/vww.py Script"]
        CodeGen --> GenCode["Generated Code"]
        GenCode --> StructureCode["Structured Project Files"]
        StructureCode --> ImportIDE["Import to STM32CubeIDE"]
        ImportIDE --> Build["Build Project"]
        Build --> Run["Run on MCU"]
    end

    subgraph "Generated Project Structure"
        Project["TinyEngine_vww_tutorial/"] --> SrcFolder["Src/"]
        SrcFolder --> MainCpp["main.cpp"]
        SrcFolder --> TEFolder["TinyEngine/"]
        TEFolder --> CodegenFolder["codegen/"]
        TEFolder --> IncludeFolder["include/"]
        TEFolder --> SrcKernels["src/kernels/"]
        CodegenFolder --> GenModel["genModel.c (Computational Graph)"]
    end
```

Sources: [tutorial/inference/README.md:50-175]()), [tutorial/inference/README.md:7-34]())

### Inference Demo Mode

When running the inference tutorial:
- The LCD screen displays "person" or "no person" based on camera input
- Frames per second (FPS) are shown for performance monitoring
- Camera input can be enabled/disabled via configuration in `main.cpp`

Sources: [tutorial/inference/README.md:173-189]())

## Training Tutorial Overview

The training tutorial demonstrates on-device training capabilities of TinyEngine using a Visual Wake Words (VWW) model on the STM32F746G-DISCO board.

### Key Steps

1. **Environment Setup**
   - Clone and set up the TinyEngine repository
   - Install required dependencies

2. **Code Generation**
   - Run the code generation script with floating-point requantization
   - Move generated files to the tutorial project structure

3. **Project Build**
   - Import the project into STM32CubeIDE
   - Configure compiler settings
   - Build the project to generate executable binary

4. **Hardware Setup**
   - Connect the Arducam (required for training)
   - Connect the board via USB

5. **Run Demo**
   - Flash the binary to the board
   - Switch between inference and training modes via UART commands
   - Set training ground truth labels during training

```mermaid
graph TD
    subgraph "Training Code Generation and Execution"
        TFLite["TFLite VWW Model"] --> CodeGen["Tiny Training Script"]
        Params["Model Parameters"] --> CodeGen
        Scales["Quantization Scales"] --> CodeGen
        CodeGen --> GenCode["Generated Code with Training Support"]
        GenCode --> Project["Import to STM32CubeIDE"]
        Project --> Deploy["Deploy to MCU"]
        Deploy --> Run["Run Demo"]
        
        subgraph "Operation Modes"
            Run --> Inference["Inference Mode (UART '4')"]
            Run --> Training["Training Mode (UART '3')"]
            Training --> GT0["Set Ground Truth: Class 0 (UART '2')"]
            Training --> GT1["Set Ground Truth: Class 1 (UART '1')"]
        end
    end
```

Sources: [tutorial/training/README.md:50-176]()), [tutorial/training/README.md:7-34]())

### Training Demo Mode

The training tutorial supports:
- Switching between inference and training modes via UART commands
- Setting ground truth labels for training samples
- Displaying training progress and results on the LCD screen

Control commands:
- Send "4" to enable inference mode
- Send "3" to enable training mode
- In training mode:
  - Send "2" to set ground truth to "class 0" (no person)
  - Send "1" to set ground truth to "class 1" (person)

Sources: [tutorial/training/README.md:176-182]())

## Project Structure

Both inference and training tutorials follow a similar project structure:

```
.
├── Debug                                  # Debug file folder
│   ├── TinyEngine_vww_tutorial.elf        # The ELF file to be run on MCUs
│   └── ...
├── Drivers                                # Driver file folder
├── Inc                                    # Header file folder
├── Src                                    # Source file folder
│   ├── main.cpp                           # Main source file
│   ├── TinyEngine                         # TinyEngine folder
│   │   ├── codegen                        # Code generation folder
│   │   │   ├── Include
│   │   │   │   ├── genModel.h             # Header file of memory allocation
│   │   │   │   └── ...
│   │   │   └── Source
│   │   │       ├── genModel.c             # Codegen of computational graph
│   │   │       └── ...
│   │   ├── include                        # Core include files
│   │   └── src/kernels                    # Operator implementations
│   │       ├── fp_requantize_op           # Operators with fp requantization
│   │       ├── fp_backward_op             # FP32 Operators for backprop
│   │       └── int_forward_op             # INT Operators for forward pass
│   └── ...
└── ...
```

Sources: [tutorial/inference/README.md:9-34]()), [tutorial/training/README.md:9-34]())

## Customization Options

The tutorials can be customized:

1. **For Inference**:
   - Use `example/vww_patchbased.py` instead of `example/vww.py` to apply patch-based inference for greater memory efficiency
   - The `UseCamera` flag in `main.cpp` can be set to 0 to run without camera input

2. **For Training**:
   - Different model architectures can be used by modifying the code generation parameters
   - Refer to the [Tiny Training repo](https://github.com/mit-han-lab/tiny-training) for additional models or update schemes

Sources: [tutorial/inference/README.md:67-72]()), [tutorial/inference/README.md:105-112]()), [tutorial/training/README.md:67-72]())

## Limitations

Both tutorials have been specifically tested on STM32CubeIDE version 1.5.0. Other versions may work but are not officially supported.

Sources: [tutorial/inference/README.md:191-193]()), [tutorial/training/README.md:185-186]())

---

