<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tinyengine · page 4 Deployment Examples · fetched 2026-11-22 -->

# Deployment Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/openmv_face_mask_detection/README.md](examples/openmv_face_mask_detection/README.md)
- [examples/openmv_person_detection/README.md](examples/openmv_person_detection/README.md)

</details>



This document provides an overview of deployment targets and example applications for TinyEngine. It covers supported hardware platforms, implementation examples, and deployment workflows. For detailed step-by-step guides for specific platforms, see [OpenMV Camera Deployment](#4.1), [STM32 Microcontroller Deployment](#4.2), and [On-Device Training](#4.3).

## Supported Deployment Targets

TinyEngine is specifically designed for deployment on resource-constrained microcontroller platforms. The framework supports several key deployment targets:

```mermaid
graph TD
    subgraph "TinyEngine Deployment Targets"
        OMVH7["OpenMV Cam H7<br>(STM32H7 based)"]
        STM32F7["STM32F7 Series MCUs"]
        STM32H7["STM32H7 Series MCUs"]
        CortexM["Other ARM Cortex-M MCUs"]
    end
    
    OMVH7 -->|"Visual Wake Words<br>Person Detection<br>Face Mask Detection"| CV["Computer Vision Applications"]
    STM32F7 -->|"Visual Wake Words<br>Inference"| IoT["IoT Applications"]
    STM32H7 -->|"Complex Models<br>Inference"| IoT
    CortexM -->|"Model-dependent"| IoT
```

Sources: [examples/openmv_person_detection/README.md:1-5](), [examples/openmv_face_mask_detection/README.md:1-5]()

## Example Applications

TinyEngine includes several reference applications that demonstrate its deployment capabilities:

```mermaid
graph LR
    subgraph "TinyEngine Example Applications"
        direction TB
        PD["person_detection_demo.py"]
        FMD["face_detection_demo.py"]
        VWW["Visual Wake Words"]
    end
    
    subgraph "Deployment Process"
        direction TB
        TFLM["TFLite Model"]
        GC["gen_code.sh"]
        PATCH["openmv_*_detection.patch"]
        FW["firmware.bin"]
    end
    
    TFLM --> GC
    GC --> PATCH
    PATCH --> FW
    FW --> PD
    FW --> FMD
    FW --> VWW
```

Sources: [examples/openmv_person_detection/README.md:66-71](), [examples/openmv_face_mask_detection/README.md:66-71]()

### Person Detection on OpenMV

The person detection example demonstrates deploying a model that identifies human presence in camera frames on the OpenMV Cam H7 platform.

![demo](../../assets/figures/person_demo.gif)

Key components:
- Binary classification model (person/no-person)
- Real-time inference on camera frames
- Deployment via custom firmware with TinyEngine

Sources: [examples/openmv_person_detection/README.md:1-5]()

### Face Mask Detection on OpenMV

The face mask detection example shows how to deploy a model that determines if a person is wearing a face mask on the OpenMV Cam H7 platform.

![demo](../../assets/figures/face_mask_demo.gif)

Key components:
- Binary classification model (mask/no-mask)
- Real-time inference on camera frames
- Demonstrates TinyEngine's capabilities for more complex visual recognition

Sources: [examples/openmv_face_mask_detection/README.md:1-5]()

## Deployment Workflow

The general deployment workflow with TinyEngine follows these steps:

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant CodeGen as "gen_code.sh"
    participant Patch as "Custom Patch"
    participant Build as "Firmware Build"
    participant Device as "Target Device"
    
    User->>CodeGen: Execute script to generate<br>model-specific code
    CodeGen->>User: Return generated code in "codegen" directory
    User->>Patch: Apply platform-specific patch<br>(e.g., openmv_person_detection.patch)
    Patch->>Build: Modify firmware to include<br>TinyEngine and application code
    User->>Build: Compile firmware with<br>"make TARGET=OPENMV4 -C src"
    Build->>Device: Flash firmware.bin to device
    User->>Device: Run demo application<br>(e.g., person_detection_demo.py)
```

Sources: [examples/openmv_person_detection/README.md:66-89](), [examples/openmv_face_mask_detection/README.md:66-89]()

### OpenMV Deployment Process

The deployment process for both person detection and face mask detection on OpenMV follows this procedure:

1. **Environment Setup**
   - Install build dependencies
   - Install GNU ARM toolchain
   - Source code: [examples/openmv_person_detection/README.md:7-25]()

2. **OpenMV Source Preparation**
   - Clone the OpenMV repository
   - Checkout a compatible version
   - Update submodules
   - Source code: [examples/openmv_person_detection/README.md:27-40]()

3. **Build Verification**
   - Build the OpenMV firmware to verify dependencies
   - Source code: [examples/openmv_person_detection/README.md:42-52]()

4. **Custom Patch Application**
   - Apply a patch that:
     - Disables unnecessary features to save SRAM and Flash
     - Sets up TinyEngine source integration
     - Adds detection application code in `exampleemodule.c`
   - Source code: [examples/openmv_person_detection/README.md:54-64]()

5. **Code Generation**
   - Run the `gen_code.sh` script to generate model-specific code
   - Copy generated code to the appropriate location
   - Source code: [examples/openmv_person_detection/README.md:66-73]()

6. **Firmware Compilation**
   - Recompile the firmware with TinyEngine integrated
   - Flash to the target device
   - Source code: [examples/openmv_person_detection/README.md:75-82]()

7. **Demo Execution**
   - Run the example script via OpenMV IDE
   - Source code: [examples/openmv_person_detection/README.md:84-89]()

Sources: [examples/openmv_person_detection/README.md](), [examples/openmv_face_mask_detection/README.md]()

## Example Application Structure

The example applications follow a consistent structure that integrates TinyEngine with the target platform:

```mermaid
graph TD
    subgraph "Application Structure"
        FW["firmware.bin"]
        EM["exampleemodule.c<br>(Detection Code)"]
        TE["TinyEngine<br>(Inference Engine)"]
        GC["Generated Code<br>(Model-specific)"]
        PY["Demo Python Script<br>(User Interface)"]
    end
    
    GC --> TE
    TE --> EM
    EM --> FW
    FW --> PY
```

Key components:
- **exampleemodule.c**: Contains the application-specific detection code
- **TinyEngine**: Core inference engine integrated into the firmware
- **Generated Code**: Model-specific code generated by TinyEngine's codegen pipeline
- **Demo Python Script**: User interface to interact with the model through OpenMV IDE

Sources: [examples/openmv_person_detection/README.md:54-64](), [examples/openmv_face_mask_detection/README.md:54-64]()

## Deployment Requirements and Considerations

When deploying TinyEngine applications to microcontrollers, consider these requirements:

| Requirement | OpenMV Cam H7 | STM32F7/H7 | Other Cortex-M |
|-------------|---------------|------------|----------------|
| RAM         | ~1MB          | 256KB-1MB  | Model-dependent |
| Flash       | ~2MB          | 512KB-2MB  | Model-dependent |
| Processor   | STM32H7 (Cortex-M7) | Cortex-M7 | Cortex-M series |
| Tools       | OpenMV IDE, ARM GCC | STM32CubeIDE, ARM GCC | Platform-specific |
| Interfaces  | Camera, GPIO, USB | Platform-dependent | Platform-dependent |

Key considerations for successful deployment:
- Memory constraints require careful optimization
- Model complexity must match the target device capabilities
- Custom patches may be needed for platform integration
- Generated code must be placed in the correct location within the firmware structure

Sources: [examples/openmv_person_detection/README.md:42-52](), [examples/openmv_face_mask_detection/README.md:42-52]()

## Troubleshooting Common Deployment Issues

Common issues when deploying TinyEngine applications include:

1. **Build Failures**
   - Ensure all dependencies are installed correctly
   - Verify that the ARM toolchain is in the PATH
   - Check that the custom patch applies cleanly

2. **Memory Overflow**
   - Disable unnecessary features in firmware
   - Optimize model size and complexity
   - Utilize TinyEngine's memory optimization techniques

3. **Performance Issues**
   - Ensure proper quantization of the model
   - Consider using patch-based inference for large inputs
   - Optimize input/output handling in application code

4. **Communication Problems**
   - Verify USB connections for OpenMV deployment
   - Check that the correct firmware version is being used
   - Ensure compatibility between OpenMV IDE and firmware version

Sources: [examples/openmv_person_detection/README.md:84-89](), [examples/openmv_face_mask_detection/README.md:84-89]()

## Additional Deployment Targets

While the provided examples focus on OpenMV Cam H7 deployment, TinyEngine supports other platforms as detailed in the related wiki pages:

- For STM32 microcontroller deployment information, see [STM32 Microcontroller Deployment](#4.2)
- For on-device training capabilities, see [On-Device Training](#4.3)
- For complete application examples, see [Visual Wake Words Example](#5), [Person Detection Example](#5.1), and [Face Mask Detection Example](#5.2)

These additional deployment targets leverage the same core TinyEngine capabilities but may require platform-specific adaptations.

---

