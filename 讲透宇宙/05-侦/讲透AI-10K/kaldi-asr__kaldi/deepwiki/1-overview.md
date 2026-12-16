<!-- source: DeepWiki mcp.deepwiki.com · repo kaldi-asr/kaldi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [egs/ami/s5/cmd.sh](egs/ami/s5/cmd.sh)
- [egs/ami/s5b/README.txt](egs/ami/s5b/README.txt)
- [egs/ami/s5b/cmd.sh](egs/ami/s5b/cmd.sh)
- [egs/ami/s5b/conf/ami_beamformit.cfg](egs/ami/s5b/conf/ami_beamformit.cfg)
- [egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh](egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh)
- [egs/ami/s5b/run.sh](egs/ami/s5b/run.sh)
- [egs/ami/s5c/run.sh](egs/ami/s5c/run.sh)
- [egs/an4/s5/cmd.sh](egs/an4/s5/cmd.sh)
- [egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh](egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh)
- [egs/rm/s5/cmd.sh](egs/rm/s5/cmd.sh)
- [egs/swbd/s5c/cmd.sh](egs/swbd/s5c/cmd.sh)
- [egs/tedlium/s5_r2/cmd.sh](egs/tedlium/s5_r2/cmd.sh)
- [egs/tedlium/s5_r2_wsj/cmd.sh](egs/tedlium/s5_r2_wsj/cmd.sh)
- [egs/timit/s5/cmd.sh](egs/timit/s5/cmd.sh)
- [egs/wsj/s5/RESULTS](egs/wsj/s5/RESULTS)
- [egs/wsj/s5/cmd.sh](egs/wsj/s5/cmd.sh)
- [egs/wsj/s5/run.sh](egs/wsj/s5/run.sh)
- [egs/wsj/s5/steps/nnet3/remove_egs.sh](egs/wsj/s5/steps/nnet3/remove_egs.sh)
- [egs/wsj/s5/utils/shuffle_list.pl](egs/wsj/s5/utils/shuffle_list.pl)
- [src/INSTALL](src/INSTALL)
- [src/Makefile](src/Makefile)
- [src/configure](src/configure)
- [src/makefiles/cuda_64bit.mk](src/makefiles/cuda_64bit.mk)
- [src/makefiles/cygwin.mk](src/makefiles/cygwin.mk)
- [src/makefiles/darwin.mk](src/makefiles/darwin.mk)
- [src/makefiles/darwin_clapack.mk](src/makefiles/darwin_clapack.mk)
- [src/makefiles/default_rules.mk](src/makefiles/default_rules.mk)
- [src/makefiles/linux_atlas.mk](src/makefiles/linux_atlas.mk)
- [src/makefiles/linux_atlas_arm.mk](src/makefiles/linux_atlas_arm.mk)
- [src/makefiles/linux_atlas_ppc64le.mk](src/makefiles/linux_atlas_ppc64le.mk)
- [src/makefiles/linux_clapack.mk](src/makefiles/linux_clapack.mk)
- [src/makefiles/linux_clapack_arm.mk](src/makefiles/linux_clapack_arm.mk)
- [src/makefiles/linux_openblas.mk](src/makefiles/linux_openblas.mk)
- [src/makefiles/linux_openblas_arm.mk](src/makefiles/linux_openblas_arm.mk)
- [src/makefiles/linux_openblas_ppc64le.mk](src/makefiles/linux_openblas_ppc64le.mk)
- [src/makefiles/linux_x86_64_mkl.mk](src/makefiles/linux_x86_64_mkl.mk)
- [src/nnet3/convolution.cc](src/nnet3/convolution.cc)
- [src/nnet3/convolution.h](src/nnet3/convolution.h)
- [src/nnet3bin/Makefile](src/nnet3bin/Makefile)
- [tools/Makefile](tools/Makefile)
- [tools/extras/check_dependencies.sh](tools/extras/check_dependencies.sh)
- [tools/extras/travis_install_bindeps.sh](tools/extras/travis_install_bindeps.sh)
- [tools/extras/travis_script.sh](tools/extras/travis_script.sh)
- [tools/extras/travis_show_failures.sh](tools/extras/travis_show_failures.sh)

</details>



Kaldi is an open-source toolkit for speech recognition written in C++ that provides state-of-the-art speech recognition technologies in a modular, extensible framework. This page provides a high-level overview of the Kaldi system architecture, its major components, and their relationships, serving as an entry point for understanding the codebase organization.

For information about specific components like the build system, see [Build System](#2), neural network implementations, see [Neural Network Framework](#3), or GPU acceleration, see [GPU Acceleration](#4).

## Key Features and Design Philosophy

Kaldi is designed with the following principles:

- **Rigorous code quality**: Code follows modern C++ standards with thorough testing
- **Open license**: Apache 2.0 license allowing free usage in both academic and commercial applications
- **Extensibility**: Modular design making it easy to add new algorithms and models
- **Performance**: Efficient implementations, with optional GPU acceleration via NVIDIA CUDA/cuBLAS
- **Integration with FST technology**: Integration with OpenFst for speech decoding
- **Comprehensive recipes**: Example training and evaluation pipelines for popular speech corpora

Sources: [src/configure:1-40](), [tools/Makefile:1-34]()

## System Architecture

Kaldi consists of several interdependent subsystems arranged in a hierarchical manner. The following diagram illustrates the main components of the Kaldi ASR system and their relationships.

**Kaldi Major Subsystems and Data Flow**

```mermaid
graph TD
    Audio["Audio Data"] --> FeatureExtraction["Feature Extraction System"]
    
    subgraph BuildSystem["Build Configuration System"]
        Configure["./configure"]
        Makefiles["Makefiles"]
        CompilationRules["Compilation Rules"]
    end
    
    subgraph Acceleration["GPU Acceleration System"]
        CuDevice["CUDA Device Management"]
        CuMatrix["CUDA Matrix Operations"]
        CuAllocator["Memory Management"]
    end
    
    subgraph NeuralNetworks["Neural Network System"]
        Component["NN Components"]
        Nnet["Network Structure"]
        Training["Training Framework"]
    end
    
    subgraph Decoding["Decoding System"]
        LatticeFasterDecoder["Lattice Decoder"]
        GrammarFst["Grammar FST"]
        Lattice["Lattice Generation"]
    end
    
    subgraph DataPrep["Data Preparation"]
        ValidateLang["Language Validation"]
        PrepareLang["Language Preparation"]
        MkGraph["Graph Construction"]
    end
    
    subgraph Recipes["Training Recipes"]
        TDNN["TDNN Training"]
        LSTM["LSTM Training"]
        Chain["Chain Model Training"]
    end
    
    FeatureExtraction --> |MFCC/PLP/Pitch| NeuralNetworks
    FeatureExtraction --> |MFCC/PLP/Pitch| Decoding
    
    NeuralNetworks --> |Acoustic Model| Decoding
    DataPrep --> |Language Model| Decoding
    
    Acceleration --> NeuralNetworks
    Acceleration --> Decoding
    
    BuildSystem --> Acceleration
    BuildSystem --> NeuralNetworks
    BuildSystem --> Decoding
    
    Recipes --> |Orchestrates| NeuralNetworks
    Recipes --> |Uses| DataPrep
    
    Decoding --> Text["Transcribed Text"]
```

Sources: [src/Makefile:1-50](), [egs/wsj/s5/run.sh:1-100]()

## Build System

The build system is managed through a configuration script and a set of Makefiles. The `configure` script generates a `kaldi.mk` file which contains build parameters, while the Makefiles in various directories use these parameters for compiling specific components.

### Configuration Options

Kaldi's `configure` script supports extensive customization, including:

- Math library selection (ATLAS, MKL, OpenBLAS)
- GPU acceleration via CUDA or ROCm
- Static or dynamic library building
- Cross-compilation options

**Build Configuration Process**

```mermaid
flowchart TD
    subgraph "Configuration"
        Configure["./configure"]
        ConfigOptions["Configuration Options"]
        EnvDetection["Environment Detection"]
        
        ConfigOptions --> Configure
        EnvDetection --> Configure
        Configure --> KaldiMk["kaldi.mk"]
    end
    
    subgraph "Makefiles Hierarchy"
        KaldiMk --> TopLevelMakefile["src/Makefile"]
        TopLevelMakefile --> SubdirMakefiles["Subdirectory Makefiles"]
        
        SubdirMakefiles --> LibraryMakefiles["Library Makefiles"]
        SubdirMakefiles --> BinaryMakefiles["Binary Makefiles"]
        
        KaldiMk --> CudaMakefile["CUDA Makefile"]
    end
    
    subgraph "Compilation Rules"
        DefaultRules["default_rules.mk"]
        PlatformRules["Platform-specific Rules"]
        
        DefaultRules --> CompileFlags["Compiler Flags"]
        PlatformRules --> CompileFlags
        
        CompileFlags --> NvccRules["NVCC Rules"]
        CompileFlags --> CppRules["C++ Rules"]
    end
    
    KaldiMk --> DefaultRules
    KaldiMk --> PlatformRules
```

Sources: [src/configure:100-400](), [src/Makefile:1-50](), [src/makefiles/default_rules.mk:1-50]()

### Library Dependencies

Kaldi relies on several external libraries:

| Library | Purpose | Location |
|---------|---------|----------|
| OpenFst | Finite-state transducer toolkit | `tools/openfst/` |
| ATLAS/MKL/OpenBLAS | Linear algebra operations | System or `tools/` |
| CUDA/cuBLAS | GPU acceleration | System |
| CUB | CUDA utility library | `tools/cub/` |
| SCTK | Scoring toolkit | `tools/sctk/` |
| sph2pipe | Audio format conversion | `tools/sph2pipe/` |

Sources: [tools/Makefile:29-60](), [src/configure:400-500]()

## Core Components

Kaldi's functionality is organized into a hierarchy of libraries, each responsible for specific functionalities:

### Basic Matrix and Vector Operations

The foundation of Kaldi is its matrix library (located in `src/matrix/` and `src/base/`), providing linear algebra operations that are essential for all other components. The GPU acceleration layer (`src/cudamatrix/`) extends this with CUDA implementations.

**Matrix Library Dependencies**

```mermaid
graph TD
    subgraph "Core Libraries"
        Base["base: Basic utilities"]
        Matrix["matrix: Linear algebra"]
        Util["util: Utility functions"]
        CudaMatrix["cudamatrix: GPU acceleration"]
        Tree["tree: Decision trees"]
    end
    
    Matrix --> Base
    Util --> Matrix
    CudaMatrix --> Util
    Tree --> Util
    
    subgraph "Higher-level Libraries"
        FSText["fstext: FST extensions"]
        HMM["hmm: HMM modeling"]
        Transform["transform: Feature transforms"]
        GMM["gmm: Gaussian mixture models"]
        Feat["feat: Feature extraction"]
        Decoder["decoder: Decoding algorithms"]
        Lat["lat: Lattice operations"]
        LM["lm: Language modeling"]
        Nnet2["nnet2: Neural networks v2"]
        Nnet3["nnet3: Neural networks v3"]
        Chain["chain: Chain models"]
        IVector["ivector: i-vector extraction"]
    end
    
    FSText --> Tree
    HMM --> Tree
    Transform --> Tree
    GMM --> Tree
    
    Feat --> GMM
    Feat --> Transform
    
    Decoder --> FSText
    Decoder --> HMM
    Decoder --> Lat
    
    Nnet2 --> CudaMatrix
    Nnet2 --> HMM
    
    Nnet3 --> Chain
    Nnet3 --> Decoder
    Nnet3 --> Transform
    
    Chain --> CudaMatrix
    Chain --> FSText
    
    IVector --> GMM
    IVector --> Transform
```

Sources: [src/Makefile:189-253]()

### Feature Extraction

The feature extraction subsystem (`src/feat/`) processes raw audio into acoustic features such as MFCC, PLP, or filter banks. Additional transforms like LDA, MLLT, and fMLLR can be applied to these features.

### Neural Network Framework

Kaldi has evolved multiple neural network frameworks:

- `nnet1`: Original implementation (now deprecated)
- `nnet2`: Improved version with better parallelization
- `nnet3`: Latest version with support for complex network topologies
- `chain`: Extension for lattice-free MMI training

**Neural Network Architecture (nnet3)**

```mermaid
classDiagram
    class Nnet {
        +Components
        +Propagate()
        +Backpropagate()
        +Read()/Write()
    }
    
    class Component {
        <<interface>>
        +Propagate()
        +Backpropagate()
        +Properties()
        +Read()/Write()
    }
    
    class SimpleComponent {
        +PropagateFnc()
        +BackpropagateFnc()
    }
    
    class UpdatableComponent {
        +Scale()
        +Add()
        +LearningRate()
        +DotProduct()
        +Vectorize()
    }
    
    class ComputationRequest {
        +inputs
        +outputs
    }
    
    class NnetComputation {
        +matrices
        +commands
        +submatrices
    }
    
    class Compiler {
        +Compile()
    }
    
    class NnetTrainer {
        +Train()
    }
    
    Nnet o-- "many" Component : contains
    Component <|-- SimpleComponent
    Component <|-- UpdatableComponent
    
    ComputationRequest --> Compiler
    Compiler --> NnetComputation
    NnetComputation --> NnetTrainer
    NnetTrainer --> Nnet : updates
```

Sources: [src/nnet3bin/Makefile:1-50](), [src/nnet3/convolution.h:1-50]()

### Decoding System

The decoding subsystem (`src/decoder/`) uses weighted finite-state transducers (WFSTs) to represent and combine acoustic, lexical, and language models. The decoding process generates word lattices that represent alternative hypotheses.

**Decoding Process**

```mermaid
flowchart TD
    subgraph "Decoding Graph"
        HCLG["HCLG.fst"]
        GrammarFst["GrammarFst"]
    end
    
    subgraph "Input Processing"
        Features["Feature Vectors"]
        AcousticModel["Acoustic Model"]
        DecodableInterface["DecodableInterface"]
    end
    
    subgraph "Decoder Components"
        TokenManagement["Token Management"]
        Pruning["Beam Pruning"]
        LatticeGeneration["Lattice Construction"]
    end
    
    Features --> DecodableInterface
    AcousticModel --> DecodableInterface
    DecodableInterface --> Decoder["Lattice Decoder"]
    
    HCLG --> Decoder
    GrammarFst --> Decoder
    
    Decoder --> TokenManagement
    TokenManagement --> Pruning
    Pruning --> LatticeGeneration
    
    LatticeGeneration --> LatticeOutput["Output Lattice"]
    LatticeOutput --> BestPath["Best Path"]
    LatticeOutput --> Rescore["Lattice Rescoring"]
    
    BestPath --> Transcript["Transcript"]
    Rescore --> Transcript
```

Sources: [src/makefiles/default_rules.mk:73-100]()

### GPU Acceleration

Kaldi supports GPU acceleration through the `cudamatrix` library, which provides GPU-accelerated versions of matrix operations using NVIDIA CUDA.

**CUDA Acceleration Infrastructure**

```mermaid
flowchart TB
    subgraph "CUDA Memory Management"
        CuDevice["CuDevice Singleton"]
        CuAllocator["Memory Allocator"]
        ThreadLocal["Thread-Local Handles"]
        
        CuDevice --> CuAllocator
        CuDevice --> ThreadLocal
    end
    
    subgraph "Matrix Operations"
        CuMatrix["CuMatrix"]
        CuVector["CuVector"]
        CuSparseMatrix["CuSparseMatrix"]
        CuKernels["CUDA Kernels"]
        
        CuMatrix --> CuKernels
        CuVector --> CuKernels
        CuSparseMatrix --> CuKernels
    end
    
    subgraph "CPU Fallback"
        CPUMatrix["Matrix Operations"]
        BLASWrapper["BLAS Wrappers"]
        
        CPUMatrix --> BLASWrapper
    end
    
    CuDevice --> |"CUDA available?"| CuMatrix
    CuDevice -->|"No CUDA"| CPUMatrix
```

Sources: [src/makefiles/cuda_64bit.mk:1-20](), [src/configure:300-400]()

## Training Recipes and Example Usage

Kaldi includes complete recipes for training ASR systems on various speech corpora (in the `egs/` directory). These recipes demonstrate the standard Kaldi workflow and serve as practical examples.

**Training Pipeline Example**

```mermaid
flowchart TB
    subgraph "Data Preparation"
        Audio["Audio"] --> Features["Feature Extraction"]
        Features --> iVectors["iVector Extraction"]
        Transcripts["Transcripts"] --> Alignment["Forced Alignment"]
        
        Features --> Examples["Training Examples"]
        iVectors --> Examples
        Alignment --> Examples
    end
    
    subgraph "Training"
        Examples --> BatchFormation["Batch Formation"]
        BatchFormation --> ForwardPass["Forward Propagation"]
        ForwardPass --> GradientComputation["Gradient Calculation"]
        GradientComputation --> BackwardPass["Backward Propagation"]
        BackwardPass --> ModelUpdate["Parameter Update"]
        ModelUpdate --> |"Next Batch"| BatchFormation
    end
    
    ModelUpdate --> |"Every n batches"| ModelAveraging["Model Averaging"]
    ModelAveraging --> FinalModel["Final Model"]
    
    subgraph "Evaluation"
        FinalModel --> Decode["Decoding"]
        TestAudio["Test Audio"] --> TestFeatures["Test Features"]
        TestFeatures --> Decode
        Decode --> WER["Word Error Rate"]
    end
```

A typical Kaldi workflow includes:

1. **Data preparation**: Preparing audio files and transcriptions
2. **Feature extraction**: Converting audio to feature vectors (MFCC, PLP)
3. **Model training**: Training acoustic models (GMM, TDNN, LSTM, etc.)
4. **Decoding**: Generating transcriptions for test data
5. **Scoring**: Evaluating system performance using WER

Sources: [egs/wsj/s5/run.sh:30-150](), [egs/wsj/s5/RESULTS:1-50]()

## Directory Structure

Kaldi's codebase is organized into two main directories:

1. **src/**: Contains the C++ source code organized by functionality
2. **tools/**: External dependencies and tools needed for building Kaldi
3. **egs/**: Example training recipes for various speech corpora

The main source directories and their purposes are:

| Directory | Purpose |
|-----------|---------|
| `src/base/` | Basic utilities and definitions |
| `src/matrix/` | Matrix and vector operations |
| `src/cudamatrix/` | GPU-accelerated matrix operations |
| `src/feat/` | Feature extraction |
| `src/gmm/` | Gaussian mixture models |
| `src/transform/` | Feature transformation |
| `src/tree/` | Decision tree clustering |
| `src/hmm/` | Hidden Markov models |
| `src/nnet3/` | Neural network framework |
| `src/chain/` | Chain model training |
| `src/decoder/` | Decoding algorithms |
| `src/fstext/` | Finite-state transducer extensions |
| `src/lat/` | Lattice operations |
| `src/lm/` | Language modeling |
| `src/bin/`, `src/gmmbin/`, etc. | Command-line utilities |

Sources: [.gitignore:1-20](), [src/Makefile:8-18]()

## Getting Started

To build Kaldi, follow these steps:

1. Clone the repository
2. Build dependencies: `cd tools/ && make`
3. Configure the build: `cd ../src && ./configure --shared`
4. Build the toolkit: `make -j clean depend; make -j`

After building, you can run the example recipes to train models:

```bash
cd egs/wsj/s5
# Edit cmd.sh and path.sh as needed
./run.sh
```

Sources: [src/INSTALL:1-20](), [egs/wsj/s5/cmd.sh:1-15]()

## Debugging and Development

Kaldi includes extensive logging and debugging facilities. Most binaries support the following flags:

- `--verbose`: Increase verbosity of output
- `--config`: Read configuration from file
- `--print-args`: Print command-line arguments

For development, Kaldi has a testing infrastructure that can be invoked with:
```bash
cd src/
make test
```

Sources: [tools/extras/travis_script.sh:1-20](), [tools/extras/travis_show_failures.sh:1-15]()

## Conclusion

Kaldi provides a comprehensive toolkit for speech recognition research and development. Its modular design, extensive documentation, and complete example recipes make it suitable for both beginners and experts in the field. By understanding the organization and relationships between components described in this overview, you can navigate the codebase more effectively and extend it for your specific needs.

---

