<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 12 Release Notes · fetched 2026-11-13 -->

# Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wheel_archives/README.md](wheel_archives/README.md)

</details>



This page documents the version history, feature additions, and architectural changes of the llmware framework. It provides a comprehensive timeline of releases from version 0.2.0 through the current 0.4.0 release, highlighting key dependency changes, platform support evolution, and major feature introductions.

For installation instructions and setup guidance, see [Installation](#6.1). For development environment setup, see [Development Environment](#9.1).

## Release Timeline Overview

The following diagram shows the major release milestones and their key architectural changes:

```mermaid
timeline
    title "LLMware Release Timeline"
    
    section Early Framework
        0.2.0 : "January 2024"
             : "Postgres & SQLite Integration"
             : "Enhanced C Library Parsers"
             
        0.2.2 : "February 2024"
             : "SLIM Models Introduction"
             : "LLMfx Agent Framework"
             
    section GGUF Integration
        0.2.4 : "February 2024"
             : "Major GGUF Upgrade"
             : "CUDA Support Added"
             
        0.2.5 : "March 2024"
             : "Enhanced GGUF Implementation"
             : "Ubuntu 20/22 Support"
             
    section Dependency Optimization
        0.2.11 : "April 2024"
              : "Mac x86 Deprecation"
              : "Custom CUDA Detection"
              
        0.2.13 : "May 2024"
              : "Vector DB Separation"
              : "Dependency Cleanup"
              
        0.3.0 : "June 2024"
             : "Minimal Dependencies"
             : "Extras Architecture"
             
    section Model Expansion
        0.3.7 : "October 2024"
             : "OpenVino & ONNX Integration"
             : "100+ Quantized Models"
             
        0.4.0 : "Latest"
             : "Cross-Platform GGUF"
             : "Core Dependencies Only"
```

Sources: [wheel_archives/README.md:24-108]()

## Major Version Milestones

### Version 0.4.0 - Cross-Platform Unification

The latest release represents a major milestone in platform support and dependency management:

```mermaid
graph TD
    subgraph "Platform Support Matrix"
        WinX86["Windows x86"]
        WinCUDA["Windows CUDA"]
        WinARM["Windows ARM64"]
        LinuxX86["Linux x86"]
        LinuxCUDA["Linux CUDA"]
        MacMetal["Mac Metal"]
    end
    
    subgraph "Core Dependencies"
        numpy["numpy"]
        hf_hub["huggingface_hub"]
        tokenizers["tokenizers"]
        boto3["boto3"]
        colorama["colorama"]
    end
    
    subgraph "Extras Dependencies"
        transformers["transformers"]
        torch["torch"]
        openai["openai"]
        vector_dbs["Vector DB SDKs"]
    end
    
    GGUF_Implementation["Updated GGUF Implementation"] --> WinX86
    GGUF_Implementation --> WinCUDA
    GGUF_Implementation --> WinARM
    GGUF_Implementation --> LinuxX86
    GGUF_Implementation --> LinuxCUDA
    GGUF_Implementation --> MacMetal
    
    Core_Install["pip install llmware"] --> numpy
    Core_Install --> hf_hub
    Core_Install --> tokenizers
    Core_Install --> boto3
    Core_Install --> colorama
    
    Extras_Install["pip install 'llmware[full]'"] --> transformers
    Extras_Install --> torch
    Extras_Install --> openai
    Extras_Install --> vector_dbs
```

**Key Changes:**
- Updated GGUF implementation with universal platform binaries
- Reduced core dependencies to only 5 packages
- Moved optional dependencies to extras configuration
- Out-of-the-box support for Windows ARM64

Sources: [wheel_archives/README.md:24-28]()

### Version 0.3.x Series - Model Integration Expansion

```mermaid
graph LR
    subgraph "0.3.7-0.3.8 Features"
        OV["OVGenerativeModel"]
        ONNX["ONNXGenerativeModel"]
        ModelDepot["100+ Quantized Models"]
    end
    
    subgraph "0.3.5-0.3.6 Cleanup"
        DeprecatedLinux["Linux aarch64 Deprecated"]
        DeprecatedMac["Mac x86 Deprecated"]
        StreamlinedPip["Streamlined pip Package"]
    end
    
    subgraph "0.3.0 Architecture"
        MinimalReqs["Minimal Requirements"]
        ExtrasConfig["Extras Configuration"]
        ModelExtensibility["Enhanced Model Classes"]
        InferenceHistory["InferenceHistory Manager"]
    end
    
    OV --> ModelDepot
    ONNX --> ModelDepot
    
    StreamlinedPip --> MinimalReqs
    MinimalReqs --> ExtrasConfig
```

**Major Architectural Changes:**
- Introduction of `OVGenerativeModel` and `ONNXGenerativeModel` classes
- Enhanced `BaseModel` class foundation for model lifecycle management
- Split of dependencies into core and extras with configurable installation
- New `InferenceHistory` state manager for tracking model interactions

Sources: [wheel_archives/README.md:32-44]()

### Version 0.2.x Series - Foundation Building

```mermaid
graph TD
    subgraph "0.2.15 Torch Optimization"
        DynamicTorch["Dynamic PyTorch Loading"]
        OptionalTransformers["Optional Transformers"]
        ReducedDeps["Reduced Global Dependencies"]
    end
    
    subgraph "0.2.11-0.2.13 Platform Focus"
        MacX86Deprecated["Mac x86 Deprecation"]
        CustomCUDA["Custom CUDA Detection"]
        VectorDBSeparation["Vector DB SDK Separation"]
        Python312["Python 3.12 Support"]
    end
    
    subgraph "0.2.4-0.2.5 GGUF Era"
        MajorGGUF["Major GGUF Upgrade"]
        CUDASupport["CUDA Support"]
        Ubuntu2022["Ubuntu 20/22 Support"]
    end
    
    subgraph "0.2.0-0.2.2 Core Framework"
        PostgresIntegration["Postgres Integration"]
        SQLiteIntegration["SQLite Integration"]
        SLIMModels["SLIM Models"]
        LLMfxAgents["LLMfx Agent Framework"]
    end
    
    DynamicTorch --> MacX86Deprecated
    MacX86Deprecated --> MajorGGUF
    MajorGGUF --> PostgresIntegration
```

Sources: [wheel_archives/README.md:45-108]()

## Dependency Evolution

The framework has undergone significant dependency optimization over its release history:

```mermaid
graph TB
    subgraph "Pre-0.3.0 Dependencies"
        Large["Large Dependency Matrix"]
        Required["~20+ Required Packages"]
        VectorIncluded["Vector DBs Included"]
        TorchGlobal["Global PyTorch Import"]
    end
    
    subgraph "0.3.0 Split Architecture"
        Core["Core Requirements (~10)"]
        Extras["Extras Requirements"]
        Optional["Optional Vector DBs"]
    end
    
    subgraph "0.4.0 Minimal Core"
        Five["5 Core Dependencies"]
        numpy2["numpy"]
        hf_hub2["huggingface_hub"]
        tokenizers2["tokenizers"]
        boto32["boto3"]
        colorama2["colorama"]
    end
    
    Large --> Core
    Required --> Core
    VectorIncluded --> Optional
    TorchGlobal --> Optional
    
    Core --> Five
    Extras --> Five
    Optional --> Five
    
    Five --> numpy2
    Five --> hf_hub2
    Five --> tokenizers2
    Five --> boto32
    Five --> colorama2
```

**Installation Options:**
- **Minimal**: `pip install llmware` (5 dependencies only)
- **Full**: `pip install 'llmware[full]'` (includes all extras)
- **Custom**: Install specific extras as needed

Sources: [wheel_archives/README.md:44-51]()

## Platform Support Evolution

```mermaid
graph TD
    subgraph "Current Support 0.4.0"
        WinX86_2["Windows x86"]
        WinCUDA_2["Windows CUDA"]
        WinARM64["Windows ARM64"]
        LinuxX86_2["Linux x86"]
        LinuxCUDA_2["Linux CUDA"]
        MacMetal_2["Mac Metal"]
    end
    
    subgraph "Deprecated Platforms"
        LinuxARM["Linux aarch64"]
        MacX86["Mac x86"]
    end
    
    subgraph "Platform Requirements"
        CUDA121["CUDA 12.1+"]
        GLIBC231["GLIBC 2.31+"]
        Ubuntu20["Ubuntu 20+"]
        MacAccelerate["Mac Accelerate Framework"]
    end
    
    LinuxARM -.->|"Deprecated 0.2.6"| LinuxX86_2
    MacX86 -.->|"Deprecated 0.2.11"| MacMetal_2
    
    WinCUDA_2 --> CUDA121
    LinuxCUDA_2 --> CUDA121
    LinuxX86_2 --> GLIBC231
    LinuxCUDA_2 --> Ubuntu20
    MacMetal_2 --> MacAccelerate
```

**Platform-Specific Notes:**
- Linux aarch64 support maintained through version 0.2.6
- Mac x86 support maintained through version 0.2.11
- CUDA support requires drivers 12.1+ on Windows and Linux
- Mac Metal utilizes Accelerate framework for performance

Sources: [wheel_archives/README.md:18-21](), [wheel_archives/README.md:55-84]()

## GGUF Implementation Evolution

The GGUF (GPT-Generated Unified Format) implementation has been a major focus across releases:

```mermaid
graph LR
    subgraph "0.2.4 Introduction"
        BasicGGUF["Basic GGUF Support"]
        InitialCUDA["Initial CUDA Implementation"]
        LargeWheel["Increased Wheel Size"]
    end
    
    subgraph "0.2.5 Enhancement"
        ImprovedGGUF["Enhanced GGUF"]
        BetterCUDA["Improved CUDA Support"]
        UbuntuSupport["Ubuntu 20/22 Binaries"]
    end
    
    subgraph "0.2.11 Custom Detection"
        CustomCUDACheck["Custom CUDA Detection"]
        IndependentPytorch["Independent of PyTorch"]
        FallbackCPU["Automatic CPU Fallback"]
    end
    
    subgraph "0.4.0 Universal"
        CrossPlatform["Cross-Platform Binaries"]
        OutOfBox["Out-of-Box Support"]
        ReducedSize["Optimized Package Size"]
    end
    
    BasicGGUF --> ImprovedGGUF
    ImprovedGGUF --> CustomCUDACheck
    CustomCUDACheck --> CrossPlatform
```

**GGUF Configuration Options:**
- Custom library path support via `GGUFConfigs().set_config("custom_lib_path", "/path/to/custom/llama_cpp")`
- GPU usage control via `GGUFConfigs().set_config("use_gpu", False)`
- Automatic fallback from GPU to CPU when drivers unavailable

Sources: [wheel_archives/README.md:66-95]()

## Key Architectural Introductions

### SLIM Models and LLMfx Framework (0.2.2)

```mermaid
graph TD
    subgraph "SLIM Model Introduction"
        SLIMConcept["SLIM Models"]
        FunctionCalling["Function Calling"]
        StructuredOutput["Structured Output"]
    end
    
    subgraph "LLMfx Agent Framework"
        LLMfxClass["LLMfx Class"]
        MultiModel["Multi-Model Workflows"]
        MultiStep["Multi-Step Processes"]
        AgentBased["Agent-Based Processing"]
    end
    
    SLIMConcept --> LLMfxClass
    FunctionCalling --> MultiModel
    StructuredOutput --> MultiStep
    MultiModel --> AgentBased
```

The introduction of SLIM models and the LLMfx framework in version 0.2.2 marked a significant shift toward structured, agent-based AI workflows.

Sources: [wheel_archives/README.md:97]()

### Parser and Database Integration (0.2.0)

Version 0.2.0 introduced significant enhancements to the parsing and database infrastructure:

- Integration of Postgres and SQLite drivers into C library parsers
- Enhanced document processing capabilities
- Improved cross-platform library dependencies
- Foundation for the current multi-database architecture

Sources: [wheel_archives/README.md:99-107]()

## Installation and Compatibility Notes

### Current Installation Methods

**Standard Installation:**
```bash
pip install llmware
```

**Full Installation with Extras:**
```bash
pip install 'llmware[full]'
```

**Wheel Archive Installation:**
```bash
pip install llmware-0.4.0-py3-none-any.whl
```

### Troubleshooting Common Issues

**CUDA Detection on Windows:**
- Verify CUDA 12.1+ installation: `nvcc --version` and `nvidia-smi`
- Custom CUDA library path support available
- Automatic fallback to CPU if CUDA unavailable

**Numpy Version Compatibility:**
- WhisperCPP requires numpy < 2.0
- Recommended version: `pip install numpy==1.26.4`

**Platform-Specific Requirements:**
- Ubuntu: GLIBC 2.31+ required
- Windows: CUDA 12.1+ for GPU support
- Mac: Accelerate framework for Metal performance

Sources: [wheel_archives/README.md:66-90]()