# Page: Overview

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh](egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh)
- [egs/wsj/s5/steps/nnet3/remove_egs.sh](egs/wsj/s5/steps/nnet3/remove_egs.sh)
- [src/INSTALL](src/INSTALL)
- [src/Makefile](src/Makefile)
- [src/TODO](src/TODO)
- [src/bin/Makefile](src/bin/Makefile)
- [src/configure](src/configure)
- [src/cudamatrix/Makefile](src/cudamatrix/Makefile)
- [src/decoder/Makefile](src/decoder/Makefile)
- [src/feat/Makefile](src/feat/Makefile)
- [src/featbin/Makefile](src/featbin/Makefile)
- [src/fgmmbin/Makefile](src/fgmmbin/Makefile)
- [src/fstbin/Makefile](src/fstbin/Makefile)
- [src/fstext/Makefile](src/fstext/Makefile)
- [src/gmm/Makefile](src/gmm/Makefile)
- [src/gmmbin/Makefile](src/gmmbin/Makefile)
- [src/hmm/Makefile](src/hmm/Makefile)
- [src/lat/Makefile](src/lat/Makefile)
- [src/lat/lattice-functions.cc](src/lat/lattice-functions.cc)
- [src/lat/lattice-functions.h](src/lat/lattice-functions.h)
- [src/latbin/Makefile](src/latbin/Makefile)
- [src/latbin/nbest-to-prons.cc](src/latbin/nbest-to-prons.cc)
- [src/lm/Makefile](src/lm/Makefile)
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
- [src/nnet/Makefile](src/nnet/Makefile)
- [src/nnet/nnet-activation.h](src/nnet/nnet-activation.h)
- [src/nnet/nnet-affine-transform.h](src/nnet/nnet-affine-transform.h)
- [src/nnet/nnet-average-pooling-component.h](src/nnet/nnet-average-pooling-component.h)
- [src/nnet/nnet-component-test.cc](src/nnet/nnet-component-test.cc)
- [src/nnet/nnet-component.cc](src/nnet/nnet-component.cc)
- [src/nnet/nnet-component.h](src/nnet/nnet-component.h)
- [src/nnet/nnet-convolutional-component.h](src/nnet/nnet-convolutional-component.h)
- [src/nnet/nnet-frame-pooling-component.h](src/nnet/nnet-frame-pooling-component.h)
- [src/nnet/nnet-linear-transform.h](src/nnet/nnet-linear-transform.h)
- [src/nnet/nnet-loss.cc](src/nnet/nnet-loss.cc)
- [src/nnet/nnet-loss.h](src/nnet/nnet-loss.h)
- [src/nnet/nnet-max-pooling-component.h](src/nnet/nnet-max-pooling-component.h)
- [src/nnet/nnet-nnet.cc](src/nnet/nnet-nnet.cc)
- [src/nnet/nnet-nnet.h](src/nnet/nnet-nnet.h)
- [src/nnet/nnet-parallel-component.h](src/nnet/nnet-parallel-component.h)
- [src/nnet/nnet-rbm.h](src/nnet/nnet-rbm.h)
- [src/nnet/nnet-sentence-averaging-component.h](src/nnet/nnet-sentence-averaging-component.h)
- [src/nnet/nnet-various.h](src/nnet/nnet-various.h)
- [src/nnet3/convolution.cc](src/nnet3/convolution.cc)
- [src/nnet3/convolution.h](src/nnet3/convolution.h)
- [src/nnet3bin/Makefile](src/nnet3bin/Makefile)
- [src/nnetbin/Makefile](src/nnetbin/Makefile)
- [src/transform/Makefile](src/transform/Makefile)
- [src/tree/Makefile](src/tree/Makefile)
- [src/util/Makefile](src/util/Makefile)
- [tools/Makefile](tools/Makefile)
- [tools/extras/check_dependencies.sh](tools/extras/check_dependencies.sh)
- [tools/extras/travis_install_bindeps.sh](tools/extras/travis_install_bindeps.sh)
- [tools/extras/travis_script.sh](tools/extras/travis_script.sh)
- [tools/extras/travis_show_failures.sh](tools/extras/travis_show_failures.sh)

</details>



The Kaldi build system manages the configuration and compilation of the toolkit across different platforms and with various options. This page explains how the build system works, from configuration to compilation, and how various build options can be selected.

## Overview

Kaldi uses a Makefile-based build system with a configuration script that adapts the build to the host environment. The system supports various platforms (Linux, macOS, Windows/Cygwin), processor architectures, and optional dependencies like CUDA for GPU acceleration.

```mermaid
flowchart TD
    configure["./configure script"]
    kaldiMk["kaldi.mk configuration file"]
    makefiles["Platform-specific makefiles"]
    defaultRules["default_rules.mk"]
    topMakefile["src/Makefile"]
    subdir["Subdirectory Makefiles"]
    
    configure --> |"generates"| kaldiMk
    kaldiMk --> |"included by"| topMakefile
    kaldiMk --> |"sets variables for"| makefiles
    defaultRules --> |"included by"| subdir
    topMakefile --> |"calls"| subdir
    makefiles --> |"included based on platform"| subdir
```

Sources: [src/configure:1-489](), [src/Makefile:1-52](), [src/makefiles/default_rules.mk:1-40]()

## Configuration Process

The configuration is handled by the `./configure` script in the src directory. This script:

1. Accepts numerous command-line options to customize the build
2. Detects the host environment (compiler, CPU architecture, available libraries)
3. Selects appropriate math libraries (ATLAS, MKL, OpenBLAS, etc.)
4. Sets up GPU acceleration if requested (CUDA or ROCm)
5. Generates a `kaldi.mk` file with all settings for the build

### Basic Configuration

```bash
# Default configuration (static libraries)
cd src
./configure

# Dynamic libraries
./configure --shared

# With CUDA support
./configure --use-cuda=yes

# With a specific math library
./configure --mathlib=OPENBLAS
```

Sources: [src/configure:9-22]()

### Configuration Options

The configure script offers numerous options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `--static` | Build with static libraries | no |
| `--shared` | Build with shared libraries | no |
| `--use-cuda` | Build with CUDA support | no |
| `--with-cudadecoder` | Include CUDA decoder | yes (if CUDA enabled) |
| `--mathlib` | Math library to use | Platform-dependent |
| `--debug-level` | Set debug level (0, 1, 2) | 1 |
| `--double-precision` | Use double precision | no |
| `--static-math` | Link math libraries statically | no |

Sources: [src/configure:58-122](), [src/configure:656-903]()

### Generated Configuration

The script generates `kaldi.mk` with all configuration variables, which is then included by all Makefiles. It contains:

- Compiler and linker flags
- Library paths and options
- Platform-specific settings
- Feature flags (CUDA, double precision, etc.)

Sources: [src/configure:439-498](), [src/kaldi.mk]() (generated)

## Makefile Hierarchy

```mermaid
flowchart TD
    config["kaldi.mk (generated)"]
    top["src/Makefile"]
    platform["Platform-specific makefiles
    (linux_atlas.mk, linux_openblas.mk, etc.)"]
    rules["default_rules.mk"]
    
    subgraph "Component Makefiles"
        base["base/Makefile"]
        matrix["matrix/Makefile"]
        util["util/Makefile"]
        feat["feat/Makefile"]
        other["...other subdirectory Makefiles"]
    end
    
    config --> top
    config --> platform
    top --> base
    top --> matrix
    top --> util
    top --> feat
    top --> other
    rules --> base
    rules --> matrix
    rules --> util
    rules --> feat
    rules --> other
```

Sources: [src/Makefile:1-30](), [src/makefiles/default_rules.mk:1-20](), [src/bin/Makefile:1-10]()

### Main Makefile

The top-level Makefile (`src/Makefile`):
- Defines the directory structure and subdirectories
- Manages the build order based on dependencies
- Provides high-level targets (all, clean, test, etc.)
- Handles library and binary building

Sources: [src/Makefile:1-54](), [src/Makefile:182-253]()

### Subdirectory Makefiles

Each subdirectory contains a Makefile that:
- Defines the library or binaries to build
- Lists the required object files
- Specifies library dependencies
- May include specialized compilation flags

Example from bin/Makefile:

```
include ../kaldi.mk

BINFILES = align-equal align-equal-compiled acc-tree-stats ...

OBJFILES =

ADDLIBS = ../decoder/kaldi-decoder.a ../lat/kaldi-lat.a ../lm/kaldi-lm.a \
          ../fstext/kaldi-fstext.a ../hmm/kaldi-hmm.a \
          ../transform/kaldi-transform.a ../gmm/kaldi-gmm.a \
          ../tree/kaldi-tree.a ../util/kaldi-util.a ../matrix/kaldi-matrix.a \
          ../base/kaldi-base.a

include ../makefiles/default_rules.mk
```

Sources: [src/bin/Makefile:1-40](), [src/latbin/Makefile:1-42](), [src/featbin/Makefile:1-32]()

## Build Process

### Dependency Management

Kaldi uses a sophisticated dependency system to ensure correct build order:

```mermaid
flowchart TD
    base["base/"]
    matrix["matrix/"]
    util["util/"]
    tree["tree/"]
    cudamatrix["cudamatrix/"]
    feat["feat/"]
    hmm["hmm/"]
    transform["transform/"]
    gmm["gmm/"]
    fstext["fstext/"]
    decoder["decoder/"]
    lat["lat/"]
    nnet3["nnet3/"]
    bin["bin/"]
    
    base --> matrix
    matrix --> util
    util --> tree
    util --> cudamatrix
    tree --> hmm
    tree --> fstext
    tree --> transform
    tree --> gmm
    hmm --> lat
    transform --> feat
    transform --> gmm
    gmm --> feat
    fstext --> decoder
    gmm --> decoder
    hmm --> decoder
    lat --> decoder
    transform --> decoder
    tree --> decoder
    
    decoder --> bin
    fstext --> bin
    gmm --> bin
    hmm --> bin
    lat --> bin
    transform --> bin
    tree --> bin
```

Sources: [src/Makefile:182-253]()

### Build Targets

The build system provides several key targets:

| Target | Description |
|--------|-------------|
| `all` | Build all libraries and binaries |
| `clean` | Remove build artifacts |
| `test` | Run unit tests |
| `valgrind` | Run memory leak checks |
| `depend` | Update dependencies |
| `libs` | Build only libraries, not binaries |

Sources: [src/Makefile:42-177](), [src/makefiles/default_rules.mk:41-142]()

## Special Build Configurations

### CUDA and GPU Support

When CUDA is enabled:

1. The configure script detects CUDA installation and capabilities
2. It sets appropriate CUDA architecture flags for your GPU
3. Additional CUDA-specific makefiles are included
4. CUDA compiler (nvcc) is used for CUDA sources
5. CUDA libraries are linked with the executables

```mermaid
flowchart LR
    subgraph "CUDA Support"
        cudaConfig["CUDA Configuration"]
        cudaMake["cuda_64bit.mk"]
        nvcc["NVCC Compiler"]
        cudaLib["CUDA Libraries"]
    end
    
    subgraph "CUDA-Based Components"
        cudaMatrix["cudamatrix/"]
        nnet3["nnet3/"]
        cudaDecoder["cudadecoder/"]
    end
    
    cudaConfig --> cudaMake
    cudaMake --> cudaMatrix
    cudaMake --> nnet3
    cudaMake --> cudaDecoder
    nvcc --> cudaMatrix
    cudaLib --> cudaMatrix
    cudaLib --> nnet3
    cudaLib --> cudaDecoder
```

Sources: [src/configure:318-489](), [src/makefiles/cuda_64bit.mk:1-20](), [src/cudamatrix/Makefile:1-42]()

### Math Library Selection

Kaldi can be configured to use different math libraries:

| Library | Notes |
|---------|-------|
| MKL | Intel's Math Kernel Library (fastest on Intel CPUs) |
| OpenBLAS | Open-source BLAS implementation (good performance, cross-platform) |
| ATLAS | Automatically Tuned Linear Algebra System |
| CLAPACK | Basic reference implementation |

The build system will detect and configure the chosen math library, setting appropriate compiler flags and linking options.

Sources: [src/configure:946-1098](), [src/makefiles/linux_openblas.mk:1-58](), [src/makefiles/linux_atlas.mk:1-52](), [src/makefiles/linux_mkl.mk:1-51]()

## Cross-Platform Support

Kaldi's build system supports:

- Linux (primary development platform)
- macOS (Darwin)
- Windows via Cygwin
- Various architectures (x86_64, arm64, etc.)

Platform-specific configuration is handled through dedicated makefiles in `src/makefiles/`.

Sources: [src/configure:857-915](), [src/makefiles/cygwin.mk:1-36](), [src/makefiles/darwin_10_9.mk]()

## Common Build Issues

1. **Math library problems**: Ensure you have the required math libraries installed or use `--mathlib=OPENBLAS` with the default OpenBLAS in `../tools/`
2. **Compiler version**: Kaldi requires a modern C++ compiler (g++ ≥ 5.0, Apple clang ≥ 6.0, or LLVM clang ≥ 3.5)
3. **CUDA compatibility**: CUDA version must be compatible with your compiler version and GPU architecture
4. **Missing dependencies**: Run `tools/extras/check_dependencies.sh` to verify all required dependencies

Sources: [src/configure:200-233](), [tools/extras/check_dependencies.sh:1-236]()

## Build System Implementation Details

### Dependency Generation

The build system can automatically generate dependencies between source files:

```make
.PHONY: depend
depend:
    rm -f .depend.mk
ifneq ($(CC_DEP_COMMAND),)
    -$(CC_DEP_COMMAND) >> .depend.mk
endif
ifneq ($(NVCC_DEP_COMMAND),)
    -$(NVCC_DEP_COMMAND) >> .depend.mk
endif
```

This creates `.depend.mk` files with automatically detected dependencies.

Sources: [src/makefiles/default_rules.mk:161-173]()

### Build Verification

After configuration, the build system checks that:
- The configure script version matches `kaldi.mk`
- Required libraries are available
- Compiler toolchain is compatible
- Platform-specific requirements are met

Sources: [src/Makefile:76-91](), [tools/extras/check_dependencies.sh:1-236]()

## Extending the Build System

When adding new components to Kaldi:

1. Create a directory with a Makefile following the standard pattern
2. Add the directory to `SUBDIRS` in `src/Makefile`
3. Add dependency information in the dependency section of `src/Makefile`
4. Run `make depend` to update dependencies

Sources: [src/Makefile:9-16](), [src/Makefile:182-253]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh](egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh)
- [egs/wsj/s5/steps/nnet3/remove_egs.sh](egs/wsj/s5/steps/nnet3/remove_egs.sh)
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



This page documents the configuration options available when building the Kaldi speech recognition toolkit. The build system uses a `./configure` script that generates a `kaldi.mk` file, which is then included by makefiles in subdirectories. This allows for a flexible build process that can be adapted to different platforms, hardware configurations, and requirements.

For information about the overall build system architecture, see [Build System](#2).
For platform-specific configuration details, see [Platform-Specific Considerations](#2.2).

## Configuration Process Overview

The configuration process in Kaldi involves running the `./configure` script, which detects the environment, processes command-line options, and generates the appropriate build configuration.

```mermaid
flowchart TD
    User["User runs ./configure"] --> ConfigScript["src/configure script"]
    ConfigScript --> CheckDeps["Check required dependencies"]
    CheckDeps --> DetectPlatform["Detect platform/architecture"]
    DetectPlatform --> ProcessOptions["Process command-line options"]
    ProcessOptions --> DetectMathLib["Detect/configure math library"]
    DetectMathLib --> CheckGPU{"GPU requested?"}
    CheckGPU -- "Yes" --> ConfigureGPU["Configure CUDA/ROCm"]
    CheckGPU -- "No" --> WriteConfig["Write configuration to kaldi.mk"]
    ConfigureGPU --> WriteConfig
    WriteConfig --> BuildSystem["Build system uses kaldi.mk"]
```

Sources: [src/configure:1-56](), [src/Makefile:76-91]()

## Basic Configuration Options

### Static vs. Dynamic Libraries

Kaldi can be built with either static or dynamic libraries, controlled by the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `--static` | Build and link against static libraries | No |
| `--shared` | Build and link against shared libraries | No |

When neither option is specified, Kaldi builds static libraries for itself and links dynamically to external libraries. Using `--static` enables static linking for all libraries, while `--shared` enables dynamic linking for all libraries.

Sources: [src/configure:70-73](), [src/configure:710-717]()

### Debug Level Configuration

The debug level determines the amount of runtime checking and debug information included in the build:

| Debug Level | Description | Effect |
|-------------|-------------|--------|
| 0 | Disabled | Defines `NDEBUG`, disables assertions |
| 1 | Default | Normal assertions enabled |
| 2 | High | Enables extra debugging (`KALDI_PARANOID`) and disables optimizations |

This is controlled by the `--debug-level=N` option where N is 0, 1, or 2.

Sources: [src/configure:80](), [src/makefiles/linux_x86_64_mkl.mk:32-37]()

### Double Precision

By default, Kaldi uses single precision (float) for most computations. The `--double-precision` option can be used to build Kaldi with double precision instead, which may be useful for testing or certain precision-critical applications.

Sources: [src/configure:81-83](), [src/makefiles/default_rules.mk:1-3]()

## Math Library Configuration

Kaldi requires a linear algebra library for mathematical operations. The build system supports several options:

```mermaid
flowchart TD
    Start["Math Library Selection"] --> ExplicitLib{"--mathlib specified?"}
    ExplicitLib -- "Yes" --> ValidLib{"Valid library?"}
    ValidLib -- "No" --> Error["Error: Unknown library"]
    ValidLib -- "Yes" --> SetLib["Set specified library"]
    
    ExplicitLib -- "No" --> PlatformCheck{"Check platform"}
    PlatformCheck -- "x86_64" --> TryMKL["Try MKL"]
    PlatformCheck -- "Other platforms" --> TryOpenBLAS["Try OpenBLAS"]
    
    TryMKL -- "MKL found" --> UseMKL["Use MKL"]
    TryMKL -- "MKL not found" --> TryOpenBLAS
    TryOpenBLAS -- "OpenBLAS found" --> UseOpenBLAS["Use OpenBLAS"]
    TryOpenBLAS -- "OpenBLAS not found" --> TryATLAS["Try ATLAS"]
    TryATLAS -- "ATLAS found" --> UseATLAS["Use ATLAS"]
    TryATLAS -- "ATLAS not found" --> TryCLAPACK["Try CLAPACK"]
    TryCLAPACK -- "CLAPACK found" --> UseCLAPACK["Use CLAPACK"]
    TryCLAPACK -- "CLAPACK not found" --> Error2["Error: No math library found"]
    
    SetLib --> SelectMakefile["Select appropriate makefile"]
    UseMKL --> SelectMakefile
    UseOpenBLAS --> SelectMakefile
    UseATLAS --> SelectMakefile
    UseCLAPACK --> SelectMakefile
```

The following options are available for configuring the math library:

| Option | Description |
|--------|-------------|
| `--mathlib=LIB` | Specify the math library (ATLAS, MKL, CLAPACK, OPENBLAS) |
| `--atlas-root=DIR` | Specify the ATLAS root directory |
| `--openblas-root=DIR` | Specify the OpenBLAS root directory |
| `--clapack-root=DIR` | Specify the CLAPACK root directory |
| `--mkl-root=DIR` | Specify the MKL root directory |
| `--mkl-libdir=DIR` | Specify the MKL library directory |
| `--static-math` | Build with static math libraries |

Sources: [src/configure:86-92](), [src/configure:930-962]()

## GPU Acceleration Configuration

Kaldi supports GPU acceleration using either CUDA (for NVIDIA GPUs) or ROCm (for AMD GPUs). This acceleration is primarily used for neural network training and decoding.

### CUDA Configuration

```mermaid
flowchart TD
    Start["CUDA Configuration"] --> GPURequested{"--use-cuda specified?"}
    GPURequested -- "Yes" --> FindCUDA["Look for CUDA toolkit"]
    GPURequested -- "No" --> NoGPU["Disable GPU support"]
    
    FindCUDA --> CUDAFound{"CUDA toolkit found?"}
    CUDAFound -- "Yes" --> CheckCompiler["Check compiler compatibility"]
    CUDAFound -- "No" --> CUDAError["Warning: CUDA toolkit not found"]
    
    CheckCompiler --> CompilerCompatible{"Compiler compatible?"}
    CompilerCompatible -- "Yes" --> DetermineArch["Determine CUDA architecture"]
    CompilerCompatible -- "No" --> CompilerError["Error: Compiler not compatible"]
    
    DetermineArch --> ConfigureCUDA["Configure CUDA flags"]
    ConfigureCUDA --> SetupMakefile["Include cuda_64bit.mk"]
    
    NoGPU --> FinishConfig["Finish configuration"]
    CUDAError --> FinishConfig
    SetupMakefile --> FinishConfig
```

The following options are available for configuring CUDA support:

| Option | Description |
|--------|-------------|
| `--use-cuda=yes/no` | Enable or disable CUDA support |
| `--with-cudadecoder=yes/no` | Enable or disable CUDA decoder |
| `--cudatk-dir=DIR` | Specify the CUDA toolkit directory |
| `--cuda-arch=FLAGS` | Override the default CUDA architecture flags |

Sources: [src/configure:72-76](), [src/configure:318-489](), [src/makefiles/cuda_64bit.mk:1-20]()

### ROCm Configuration

Similar to CUDA, ROCm support can be configured for AMD GPUs:

| Option | Description |
|--------|-------------|
| `--use-rocm` | Enable ROCm support |
| `--rocm-dir=DIR` | Specify the ROCm directory |
| `--rocm-targets=TGTS` | Comma-separated list of GPU targets for ROCm |

Sources: [src/configure:77-79](), [src/configure:258-315]()

## External Dependencies Configuration

Kaldi depends on several external libraries, with configuration options for each.

### OpenFST Configuration

| Option | Description |
|--------|-------------|
| `--static-fst` | Build with static OpenFST libraries |
| `--fst-root=DIR` | Specify the OpenFST root directory |
| `--fst-version=STR` | Specify the OpenFST version string |

Sources: [src/configure:85-86](), [tools/Makefile:10-26]()

### Other Dependencies

| Option | Description |
|--------|-------------|
| `--speex-root=DIR` | Specify the Speex root directory |
| `--speex-libdir=DIR` | Specify the Speex library directory |
| `--speex-incdir=DIR` | Specify the Speex include directory |
| `--static-speex` | Build with static Speex libraries |
| `--enable-kenlm` | Enable KenLM runtime library |
| `--enable-tcmalloc` | Enable tcmalloc library |

Sources: [src/configure:95-105](), [src/configure:491-524]()

## Cross-Compilation Options

Kaldi supports cross-compilation for various platforms, primarily controlled through the `--host` option:

| Option | Description |
|--------|-------------|
| `--host=HOST` | Specify the host triple in the format 'cpu-vendor-os' |
| `--android-incdir=DIR` | Specify the Android include directory for Android builds |

Examples of host triples:
- `armv8-rpi3-linux-gnueabihf` for a Raspberry Pi 3
- `arm-linux-androideabi` for Android on ARM
- `aarch64-linux-android` for 64-bit ARM on Android

Sources: [src/configure:100-101](), [src/configure:877-915]()

## Platform-Specific Makefiles

Kaldi uses different makefiles for different platforms and architectures, selected automatically based on platform detection and configuration options.

| Makefile | Platform | Math Library | Architecture | Purpose |
|----------|----------|--------------|--------------|---------|
| linux_x86_64_mkl.mk | Linux | MKL | x86_64 | Intel Math Kernel Library optimizations |
| linux_openblas.mk | Linux | OpenBLAS | x86_64 | Open-source BLAS implementation |
| linux_atlas.mk | Linux | ATLAS | x86_64 | ATLAS math library |
| linux_clapack.mk | Linux | CLAPACK | x86_64 | CLAPACK implementation |
| linux_openblas_arm.mk | Linux | OpenBLAS | ARM | ARM-specific optimizations |
| linux_atlas_arm.mk | Linux | ATLAS | ARM | ARM-specific optimizations |
| linux_openblas_ppc64le.mk | Linux | OpenBLAS | POWER | PowerPC optimizations |
| linux_atlas_ppc64le.mk | Linux | ATLAS | POWER | PowerPC optimizations |
| darwin.mk | macOS | Accelerate | x86_64/ARM | macOS native optimizations |
| cygwin.mk | Windows (Cygwin) | ATLAS/CLAPACK | x86_64 | Windows build via Cygwin |

Sources: [src/makefiles/linux_x86_64_mkl.mk:1-50](), [src/makefiles/linux_openblas.mk:1-58](), [src/makefiles/darwin.mk:1-38](), [src/makefiles/cygwin.mk:1-30]()

## Common Configuration Examples

Here are common configuration examples for various scenarios:

### Basic Configuration

For a standard build using dynamic libraries:

```bash
./configure --shared
```

### GPU-Enabled Configuration

For a build with CUDA support:

```bash
./configure --use-cuda=yes --cudatk-dir=/usr/local/cuda
```

### Cross-Compilation for ARM

For cross-compiling to ARM architecture:

```bash
./configure --static --openblas-root=/opt/cross/arm --fst-root=/opt/cross/arm --host=arm-linux-gnueabihf
```

### Android Build

For building for Android:

```bash
./configure --static --openblas-root=/opt/cross/arm-linux-androideabi \
  --fst-root=/opt/cross/arm-linux-androideabi \
  --android-incdir=/opt/cross/arm-linux-androideabi/sysroot/usr/include \
  --host=arm-linux-androideabi
```

Sources: [src/configure:9-38](), [src/INSTALL:9-17]()

## Environment Variables

The following environment variables can be used to override the default toolchain:

| Variable | Description | Default |
|----------|-------------|---------|
| CXX | C++ compiler | g++ or host-specific compiler |
| AR | Archive maintenance utility | ar |
| AS | Assembler | as |
| RANLIB | Archive indexing utility | ranlib |

Additionally, these environment variables provide additional flags:

| Variable | Description |
|----------|-------------|
| CXXFLAGS | Additional C++ compiler flags |
| LDFLAGS | Additional linker flags |
| LDLIBS | Additional libraries to pass to the linker |

Sources: [src/configure:107-119](), [src/configure:916-922]()

## Dependency Checking

Before configuration, Kaldi checks for required dependencies. The `check_dependencies.sh` script verifies that necessary programs and libraries are installed:

- C++ compiler (g++ >= 4.8.3, Apple clang >= 5.0, or LLVM clang >= 3.3)
- Build tools (make, automake, autoconf, patch)
- Required libraries (zlib)
- Python (2.7 or 3.x)
- Math libraries (MKL or OpenBLAS recommended)

If dependencies are missing, the script suggests how to install them based on your distribution.

Sources: [tools/extras/check_dependencies.sh:1-236]()

This concludes the documentation of Kaldi's configuration options. By understanding these options, you can customize the build process to suit your specific requirements.

---

# Page: Platform-Specific Considerations

# Platform-Specific Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh](egs/mini_librispeech/s5/local/chain/tuning/run_tdnn_1h.sh)
- [egs/wsj/s5/steps/nnet3/remove_egs.sh](egs/wsj/s5/steps/nnet3/remove_egs.sh)
- [src/INSTALL](src/INSTALL)
- [src/Makefile](src/Makefile)
- [src/configure](src/configure)
- [src/cudamatrix/Makefile](src/cudamatrix/Makefile)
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
- [src/nnet/Makefile](src/nnet/Makefile)
- [src/nnet/nnet-activation.h](src/nnet/nnet-activation.h)
- [src/nnet/nnet-affine-transform.h](src/nnet/nnet-affine-transform.h)
- [src/nnet/nnet-average-pooling-component.h](src/nnet/nnet-average-pooling-component.h)
- [src/nnet/nnet-component-test.cc](src/nnet/nnet-component-test.cc)
- [src/nnet/nnet-component.cc](src/nnet/nnet-component.cc)
- [src/nnet/nnet-component.h](src/nnet/nnet-component.h)
- [src/nnet/nnet-convolutional-component.h](src/nnet/nnet-convolutional-component.h)
- [src/nnet/nnet-frame-pooling-component.h](src/nnet/nnet-frame-pooling-component.h)
- [src/nnet/nnet-linear-transform.h](src/nnet/nnet-linear-transform.h)
- [src/nnet/nnet-loss.cc](src/nnet/nnet-loss.cc)
- [src/nnet/nnet-loss.h](src/nnet/nnet-loss.h)
- [src/nnet/nnet-max-pooling-component.h](src/nnet/nnet-max-pooling-component.h)
- [src/nnet/nnet-nnet.cc](src/nnet/nnet-nnet.cc)
- [src/nnet/nnet-nnet.h](src/nnet/nnet-nnet.h)
- [src/nnet/nnet-parallel-component.h](src/nnet/nnet-parallel-component.h)
- [src/nnet/nnet-rbm.h](src/nnet/nnet-rbm.h)
- [src/nnet/nnet-sentence-averaging-component.h](src/nnet/nnet-sentence-averaging-component.h)
- [src/nnet/nnet-various.h](src/nnet/nnet-various.h)
- [src/nnet3/convolution.cc](src/nnet3/convolution.cc)
- [src/nnet3/convolution.h](src/nnet3/convolution.h)
- [src/nnet3bin/Makefile](src/nnet3bin/Makefile)
- [src/nnetbin/Makefile](src/nnetbin/Makefile)
- [tools/Makefile](tools/Makefile)
- [tools/extras/check_dependencies.sh](tools/extras/check_dependencies.sh)
- [tools/extras/travis_install_bindeps.sh](tools/extras/travis_install_bindeps.sh)
- [tools/extras/travis_script.sh](tools/extras/travis_script.sh)
- [tools/extras/travis_show_failures.sh](tools/extras/travis_show_failures.sh)

</details>



This page details how Kaldi handles different operating systems, hardware architectures, and compilation environments. It explains the platform detection mechanisms, build system adaptations, and optimizations for specific platforms. For information about general build configuration options, see [Configuration Options](#2.1).

## Platform Detection and Build System Overview

Kaldi's build system automatically detects the host platform and configures itself accordingly. This detection happens primarily in the `configure` script, which generates a `kaldi.mk` file with platform-specific settings.

```mermaid
flowchart TD
    Configure["./configure Script"] --> DetectOS["OS Detection\nuname -s"]
    Configure --> DetectArch["Architecture Detection\nuname -m"]
    Configure --> DetectCompiler["Compiler Detection\nCXX --version"]
    
    DetectOS --> Linux["Linux"]
    DetectOS --> Darwin["macOS/Darwin"]
    DetectOS --> Cygwin["Cygwin/Windows"]
    
    DetectArch --> X86_64["x86_64"]
    DetectArch --> ARM["arm64/aarch64"]
    DetectArch --> PPC["ppc64le"]
    
    DetectCompiler --> GCC["GCC"]
    DetectCompiler --> Clang["Clang"]
    DetectCompiler --> AppleClang["Apple Clang"]
    
    Linux --> LinuxMK["linux_*.mk"]
    Darwin --> DarwinMK["darwin.mk"]
    Cygwin --> CygwinMK["cygwin.mk"]
    
    LinuxMK --> KaldiMK["kaldi.mk"]
    DarwinMK --> KaldiMK
    CygwinMK --> KaldiMK
    
    KaldiMK --> MakeProcess["make process"]
```

Sources: [src/configure:146-172](), [src/configure:877-915]()

### Platform-Specific Makefile Selection

The `configure` script selects the appropriate makefile based on the detected platform, architecture, and math library:

| Platform/Architecture | Math Library | Makefile |
|-----------------------|--------------|----------|
| Linux x86_64 | MKL | linux_x86_64_mkl.mk |
| Linux x86_64 | OpenBLAS | linux_openblas.mk |
| Linux x86_64 | ATLAS | linux_atlas.mk |
| Linux ARM | OpenBLAS | linux_openblas_arm.mk |
| Linux ARM | ATLAS | linux_atlas_arm.mk |
| Linux PowerPC | OpenBLAS | linux_openblas_ppc64le.mk |
| Linux PowerPC | ATLAS | linux_atlas_ppc64le.mk |
| macOS | Accelerate | darwin.mk |
| Cygwin | CLAPACK | cygwin.mk |

Sources: [src/configure:927-995]()

## Math Library Selection and Configuration

Kaldi's performance is heavily dependent on the math library used for matrix operations. The configure script attempts to select the most optimized library for the detected platform.

```mermaid
flowchart TB
    MathLib["Math Library Selection"] --> CheckMKL["Check for MKL"]
    MathLib --> CheckOpenBLAS["Check for OpenBLAS"]
    MathLib --> CheckATLAS["Check for ATLAS"]
    MathLib --> CheckCLAPACK["Check for CLAPACK"]
    
    subgraph "Intel x86_64 Systems"
        CheckMKL --> MKL["MKL\nIntel Math Kernel Library\n(Preferred on Intel)"]
    end
    
    subgraph "Cross-Platform"
        CheckOpenBLAS --> OpenBLAS["OpenBLAS\n(Optimized for many platforms)"]
    end
    
    subgraph "Legacy Support"
        CheckATLAS --> ATLAS["ATLAS\n(Older optimized BLAS)"]
        CheckCLAPACK --> CLAPACK["CLAPACK\n(C version of LAPACK)"]
    end
    
    subgraph "macOS Specific"
        AppleAccelerate["Apple Accelerate Framework\n(Built-in on macOS)"]
    end
    
    MKL -- "Fastest on Intel" --> SelectedLib["Selected Math Library"]
    OpenBLAS -- "Good performance on most platforms" --> SelectedLib
    ATLAS -- "Legacy support" --> SelectedLib
    CLAPACK -- "Fallback option" --> SelectedLib
    AppleAccelerate -- "Native on macOS" --> SelectedLib
```

Sources: [src/configure:526-548](), [src/configure:926-963](), [src/configure:149-190]()

### Math Library Detection

The configure script follows this priority order for math libraries:

1. **MKL**: Preferred for Intel x86_64 systems
   ```bash
   # Check for MKL in standard locations
   MKL_ROOT="${MKL_ROOT:-/opt/intel/mkl}"
   if [[ -f "${MKL_ROOT}/include/mkl.h" ]] || pkg-config mkl-dynamic-lp64-seq --exists; then
     # Use MKL
     MATHLIB="MKL"
   fi
   ```

2. **OpenBLAS**: Preferred for non-Intel systems or when MKL is not available
   ```bash
   # Check for OpenBLAS
   if [ -f $(pwd)/OpenBLAS/install/include/openblas_config.h ]; then
     # Use OpenBLAS
     MATHLIB="OPENBLAS"
   fi
   ```

3. **ATLAS**: Used as a fallback
   ```bash
   # Check for ATLAS in various locations
   for dir in /usr{,/local}/lib{64,}{,/atlas,/atlas-sse2,/atlas-sse3}; do
     if linux_atlas_check_static; then
       MATHLIB="ATLAS"
       ATLASLIBDIR=$dir
     fi
   done
   ```

4. **CLAPACK**: Final fallback option
   ```bash
   # Last resort fallback
   MATHLIB="CLAPACK"
   ```

5. **Accelerate Framework**: Default on macOS 
   ```bash
   # Apple Silicon uses Accelerate Framework
   if [[ $(uname -m) == "arm64" && $(uname) == "Darwin" ]]; then
     echo "$0: Relying on Acceleration framework"
   fi
   ```

Sources: [src/configure:149-173](), [src/configure:570-653]()

## GPU Acceleration Across Platforms

Kaldi supports GPU acceleration through CUDA on NVIDIA GPUs and ROCm on AMD GPUs, with platform-specific configurations.

```mermaid
flowchart TD
    GPU["GPU Acceleration"] --> CUDA["CUDA for NVIDIA GPUs"]
    GPU --> ROCm["ROCm for AMD GPUs"]
    
    CUDA --> CUDADetect["Detect CUDA Toolkit"]
    CUDADetect --> CUDAVersion["Check CUDA Version"]
    CUDAVersion --> GCCCompat["Check Compiler Compatibility"]
    CUDAVersion --> CUDAArch["Select GPU Architecture"]
    
    ROCm --> ROCmDetect["Detect ROCm Installation"]
    ROCmDetect --> ROCmVersion["Check ROCm Version"]
    ROCmVersion --> ROCmTargets["Configure GPU Targets"]
    
    GCCCompat --> CompatMatrix["Compatibility Matrix:\nCUDA 9.x: GCC < 7.0\nCUDA 10.x: GCC < 8.0\nCUDA 11.x: GCC < 10.0\nCUDA 12.x: GCC < 12.3"]
    
    CUDAArch --> x86_64CUDA["x86_64 CUDA Flags"]
    CUDAArch --> ARM64CUDA["aarch64 CUDA Flags"]
    
    CUDA --> CUDAMake["cuda_64bit.mk"]
    ROCm --> ROCmMake["hip_64bit.mk"]
    
    CUDAMake --> BuildSystem["Kaldi Build System"]
    ROCmMake --> BuildSystem
```

Sources: [src/configure:317-489](), [src/configure:258-316](), [src/makefiles/cuda_64bit.mk:1-20]()

### CUDA Configuration by Platform

CUDA support is configured differently based on the platform:

1. **x86_64 Linux**: Full CUDA support with platform-specific optimizations
   ```bash
   if [ "`uname -m`" == "x86_64" ]; then
     cat makefiles/cuda_64bit.mk >> kaldi.mk
   fi
   ```

2. **ARM64/AArch64**: Specialized flags for ARM-based GPUs
   ```bash
   elif [ "`uname -m`" == "aarch64" ]; then
     cat makefiles/cuda_64bit.mk >> kaldi.mk
   fi
   ```

3. **PowerPC**: Support for NVIDIA GPUs on PowerPC systems
   ```bash
   elif [ "`uname -m`" == "ppc64le" ]; then
     cat makefiles/cuda_64bit.mk >> kaldi.mk
   fi
   ```

4. **macOS**: Adjusted library paths for macOS
   ```bash
   if [ "`uname`" == "Darwin" ]; then
     sed 's/lib64/lib/g' < makefiles/cuda_64bit.mk >> kaldi.mk
   fi
   ```

Each platform requires specific CUDA architectures flags (`-gencode` options) based on the GPUs typically available for that platform.

Sources: [src/configure:461-476](), [src/configure:415-439]()

### ROCm Support (AMD GPUs)

ROCm support is newer in Kaldi and has specific platform requirements:

```bash
# ROCm is currently supported only on x86_64 Linux
if [ "`uname -m`" == "x86_64" ] && [ "`uname`" == "Linux" ]; then
  cat makefiles/hip_64bit.mk >> kaldi.mk
else
  echo "WARNING: ROCm will not be used! ROCm is only supported with 64-bit Linux builds."
  exit 1;
fi
```

Sources: [src/configure:307-314]()

## Compiler-Specific Adaptations

Kaldi adapts its build flags based on the detected compiler, with specific handling for GCC, Clang, and Apple Clang.

```mermaid
flowchart LR
    CompilerDetection["Compiler Detection"] --> GCC["GCC"]
    CompilerDetection --> Clang["LLVM Clang"]
    CompilerDetection --> AppleClang["Apple Clang"]
    
    GCC --> GCCVersion["Version >= 4.8.3 required"]
    Clang --> ClangVersion["Version >= 3.3 required"]
    AppleClang --> AppleClangVersion["Version >= 5.0 required"]
    
    GCCVersion --> CompilerFlags["Compiler-Specific Flags"]
    ClangVersion --> CompilerFlags
    AppleClangVersion --> CompilerFlags
    
    CompilerFlags --> WarningFlags["Warning Control\n-Wno-sign-compare\n-Wno-unused-local-typedefs\n-Wno-deprecated-declarations"]
    CompilerFlags --> ClangSpecific["Clang-Specific Flags\n-Wno-mismatched-tags"]
    
    CompilerFlags --> BuildSystem["Kaldi Build System"]
```

Sources: [src/configure:194-233](), [tools/extras/check_dependencies.sh:21-59]()

### Compiler Compatibility

The build system checks compiler versions to ensure compatibility:

| Compiler | Minimum Version Required |
|----------|--------------------------|
| GCC | 4.8.3 |
| Clang | 3.3 |
| Apple Clang | 5.0 |

Additionally, each CUDA version has specific compiler compatibility requirements:

| CUDA Version | Maximum GCC Version |
|--------------|---------------------|
| CUDA 9.0/9.1 | GCC < 7.0 |
| CUDA 9.2/10.0 | GCC < 8.0 |
| CUDA 10.1/10.2/11.0-11.3 | GCC < 10.0 |
| CUDA 11.4+ | GCC < 12.0 |
| CUDA 12.x | GCC < 12.3 |

Sources: [src/configure:349-404](), [tools/extras/check_dependencies.sh:29-58]()

## Cross-Compilation Support

Kaldi supports cross-compilation for different target architectures.

```mermaid
flowchart TD
    CrossCompile["Cross-Compilation"] --> HostTriple["Specify Host Triple\n--host=cpu-vendor-os"]
    HostTriple --> ARM["ARM Targets\narmv8-rpi3-linux-gnueabihf"]
    HostTriple --> Android["Android\narm-linux-androideabi\naarch64-linux-android"]
    HostTriple --> WASM["WebAssembly\nWASM"]
    
    ARM --> ARMToolchain["ARM Toolchain\nCrossBuild prefix"]
    Android --> AndroidToolchain["Android NDK\nSpecial include paths"]
    WASM --> WASMFlags["WASM-specific flags\nStatic linking required"]
    
    ARMToolchain --> ToolchainPrefix["Prefix for CXX, AR, AS, RANLIB\narmv8-rpi3-linux-gnueabihf-g++"]
    AndroidToolchain --> AndroidInclude["--android-incdir\nfor C++ stdlib headers"]
    
    ToolchainPrefix --> CrossMakefile["Generated kaldi.mk\nwith cross-compilation flags"]
    AndroidInclude --> CrossMakefile
    WASMFlags --> CrossMakefile
```

Sources: [src/configure:832-909](), [src/configure:22-39]()

### Cross-Compilation Configuration

Cross-compilation is configured using the `--host` option which specifies the target architecture:

```bash
# Example for cross-compiling for ARM
./configure --static --fst-root=/opt/cross/armv8hf \
  --atlas-root=/opt/cross/armv8hf --host=armv8-rpi3-linux-gnueabihf

# Example for Android
./configure --static --openblas-root=/opt/cross/arm-linux-androideabi \
  --fst-root=/opt/cross/arm-linux-androideabi --fst-version=1.6.9 \
  --android-incdir=/opt/cross/arm-linux-androideabi/sysroot/usr/include \
  --host=arm-linux-androideabi
```

When a host triple is provided, it is used to prefix the compiler and tool names:

```bash
HOST_CXX="$HOST-c++"
HOST_AR="$HOST-ar"
HOST_AS="$HOST-as"
HOST_RANLIB="$HOST-ranlib"
```

For WebAssembly targets, special handling enforces static linking:

```bash
if [[ "$HOST" == WASM ]]; then
  TARGET_ARCH="$HOST"
  if ! $static_fst || ! $static_math || $dynamic_kaldi; then
    echo "WARNING: Dynamic libraries are not currently supported when compiling to WASM. Overriding --static, --static-math, and --static-fst."
  fi
  dynamic_kaldi=false
  static_math=true
  static_fst=true
fi
```

Sources: [src/configure:877-902](), [src/configure:22-39]()

## Platform-Specific Issues and Optimizations

Various platform-specific issues are addressed in the build system.

```mermaid
flowchart TD
    PlatformIssues["Platform-Specific Issues"] --> ExpfPerformance["expf() Performance"]
    PlatformIssues --> MicrocodeErrors["x86 Microcode Errors"]
    PlatformIssues --> MacosLibPaths["macOS Library Paths"]
    PlatformIssues --> CygwinCompileOptions["Cygwin Compile Options"]
    
    ExpfPerformance --> ExpfTest["Check if expf() is slower than exp()"]
    ExpfTest --> UsePowFix["Use exp() instead of expf() if needed"]
    
    MacosLibPaths --> DylibFix["lib64 → lib symlink"]
    MacosLibPaths --> Sph2pipeFix["Fix for macOS bug #19363342"]
    
    CygwinCompileOptions --> CygwinFlags["-O2 -Wa,-mbig-obj flags"]
    
    MicrocodeErrors --> AVXDisable["Disable AVX if needed"]
```

Sources: [src/configure:236-252](), [tools/Makefile:170-174]()

### Platform-Specific Optimizations

1. **expf() Performance Issues**:
   On some platforms, the single-precision `expf()` can be slower than double-precision `exp()`:
   ```bash
   # Check if expf() is slower than exp()
   if ! ./exp-test; then
     echo "*** WARNING: expf() seems to be slower than exp() on your machine. This is"
     echo "***          a known bug in old versions of glibc. Please consider updating it."
     echo "***          Kaldi will be configured to use exp() instead of expf() in"
     echo "***          base/kaldi-math.h Exp() routine for single-precision floats."
     echo "CXXFLAGS += -DKALDI_NO_EXPF" >> ../kaldi.mk
   fi
   ```

2. **macOS Library Path Fixing**:
   ```bash
   # Create lib64 → lib symlink if needed on macOS
   cd openfst-$(OPENFST_VERSION) && \
   [ -d lib64 ] && [ ! -d lib ] && ln -s lib64 lib
   ```

3. **Cygwin Big Object Handling**:
   ```bash
   # Add the -O flag to CXXFLAGS on cygwin as it can fix the compilation error
   # "file too big".
   ifeq ($(OSTYPE),cygwin)
     # Note: OSTYPE path is probably dead for latest cygwin64 (installed on 2016/11/11).
     openfst_add_CXXFLAGS = -g -O2 -Wa,-mbig-obj
   else ifeq ($(OS),Windows_NT)
     # This new OS path is confirmed working on Windows 10 / Cygwin64.
     openfst_add_CXXFLAGS = -g -O2 -Wa,-mbig-obj
   else
     openfst_add_CXXFLAGS = -g -O2
   endif
   ```

4. **SPH2PIPE macOS Workaround**:
   ```bash
   # Workaround for macOS bug <rdar://problem/19363342>
   if [ `uname` = "Darwin" ]; then
     sed -i -e "s/#define _XOPEN_SOURCE 500/#define _XOPEN_SOURCE 600/g" sph2pipe_v$(SPH2PIPE_VERSION)/sph2pipe.c;
     sed -i -e "s/#define _XOPEN_SOURCE 500/#define _XOPEN_SOURCE 600/g" sph2pipe_v$(SPH2PIPE_VERSION)/file_headers.c;
   fi
   ```

Sources: [src/configure:236-252](), [tools/Makefile:170-174](), [tools/Makefile:70-80]()

## Platform-Specific Testing and Continuous Integration

Kaldi uses Travis CI for automated testing across different platforms.

```mermaid
flowchart TD
    CI["Continuous Integration"] --> TravisCI["Travis CI"]
    
    TravisCI --> CompilerMatrix["Test Matrix\nGCC 4.9\nClang 3.8"]
    TravisCI --> BuildTargets["Build Targets\n'all ext'\n'test'"]
    
    CompilerMatrix --> TestScripts["Test Scripts"]
    BuildTargets --> TestScripts
    
    TestScripts --> ScriptCheck["Check for relevant changes"]
    ScriptCheck --> ToolBuild["Build Required Tools"]
    ToolBuild --> KaldiBuild["Build Kaldi Components"]
    KaldiBuild --> RunTests["Run Tests"]
```

Sources: [.travis.yml:1-64](), [tools/extras/travis_script.sh:1-88]()

### Platform Detection in CI

The Travis CI setup detects the platform and adjusts the build accordingly:

```bash
# Detect platform
runvx uname -a
runvx env

# Configure build based on random selection and platform detection
runvx "$CXX" CXXFLAGS="$CF" LDFLAGS="$LDF" ./configure --shared --use-cuda=no "$DPF" --mathlib=OPENBLAS --openblas-root="$XROOT/usr"
```

Sources: [tools/extras/travis_script.sh:38-79]()

## Common Platform-Specific Issues

These are common issues that users might encounter on different platforms:

1. **Linux-specific**:
   - Dependency issues with math libraries
   - Compiler version compatibility with CUDA

2. **macOS-specific**:
   - Library path differences (`lib` vs `lib64`)
   - OpenBLAS or native Accelerate framework selection
   - Different behavior with Apple Clang

3. **Windows/Cygwin-specific**:
   - Big object file limitations
   - Path handling differences
   - Dynamic library loading differences

4. **ARM platforms**:
   - Specific optimizations for ARM NEON
   - Cross-compilation setup

Sources: [src/configure:461-487](), [tools/Makefile:70-80](), [src/INSTALL:1-15]()

---

# Page: Neural Network Framework

# Neural Network Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chainbin/nnet3-chain-train.cc](src/chainbin/nnet3-chain-train.cc)
- [src/doc/dnn3_code_data_types.dox](src/doc/dnn3_code_data_types.dox)
- [src/nnet3/Makefile](src/nnet3/Makefile)
- [src/nnet3/nnet-analyze-test.cc](src/nnet3/nnet-analyze-test.cc)
- [src/nnet3/nnet-analyze.cc](src/nnet3/nnet-analyze.cc)
- [src/nnet3/nnet-analyze.h](src/nnet3/nnet-analyze.h)
- [src/nnet3/nnet-chain-training.cc](src/nnet3/nnet-chain-training.cc)
- [src/nnet3/nnet-chain-training.h](src/nnet3/nnet-chain-training.h)
- [src/nnet3/nnet-common.cc](src/nnet3/nnet-common.cc)
- [src/nnet3/nnet-common.h](src/nnet3/nnet-common.h)
- [src/nnet3/nnet-compile-test.cc](src/nnet3/nnet-compile-test.cc)
- [src/nnet3/nnet-compile.cc](src/nnet3/nnet-compile.cc)
- [src/nnet3/nnet-compile.h](src/nnet3/nnet-compile.h)
- [src/nnet3/nnet-component-itf.cc](src/nnet3/nnet-component-itf.cc)
- [src/nnet3/nnet-component-itf.h](src/nnet3/nnet-component-itf.h)
- [src/nnet3/nnet-component-test.cc](src/nnet3/nnet-component-test.cc)
- [src/nnet3/nnet-computation-graph.cc](src/nnet3/nnet-computation-graph.cc)
- [src/nnet3/nnet-computation-graph.h](src/nnet3/nnet-computation-graph.h)
- [src/nnet3/nnet-computation.cc](src/nnet3/nnet-computation.cc)
- [src/nnet3/nnet-computation.h](src/nnet3/nnet-computation.h)
- [src/nnet3/nnet-compute-test.cc](src/nnet3/nnet-compute-test.cc)
- [src/nnet3/nnet-compute.cc](src/nnet3/nnet-compute.cc)
- [src/nnet3/nnet-compute.h](src/nnet3/nnet-compute.h)
- [src/nnet3/nnet-derivative-test.cc](src/nnet3/nnet-derivative-test.cc)
- [src/nnet3/nnet-descriptor-test.cc](src/nnet3/nnet-descriptor-test.cc)
- [src/nnet3/nnet-descriptor.cc](src/nnet3/nnet-descriptor.cc)
- [src/nnet3/nnet-descriptor.h](src/nnet3/nnet-descriptor.h)
- [src/nnet3/nnet-general-component.cc](src/nnet3/nnet-general-component.cc)
- [src/nnet3/nnet-general-component.h](src/nnet3/nnet-general-component.h)
- [src/nnet3/nnet-nnet.cc](src/nnet3/nnet-nnet.cc)
- [src/nnet3/nnet-nnet.h](src/nnet3/nnet-nnet.h)
- [src/nnet3/nnet-optimize-test.cc](src/nnet3/nnet-optimize-test.cc)
- [src/nnet3/nnet-optimize-utils.cc](src/nnet3/nnet-optimize-utils.cc)
- [src/nnet3/nnet-optimize-utils.h](src/nnet3/nnet-optimize-utils.h)
- [src/nnet3/nnet-optimize.cc](src/nnet3/nnet-optimize.cc)
- [src/nnet3/nnet-optimize.h](src/nnet3/nnet-optimize.h)
- [src/nnet3/nnet-parse-test.cc](src/nnet3/nnet-parse-test.cc)
- [src/nnet3/nnet-parse.cc](src/nnet3/nnet-parse.cc)
- [src/nnet3/nnet-parse.h](src/nnet3/nnet-parse.h)
- [src/nnet3/nnet-simple-component.cc](src/nnet3/nnet-simple-component.cc)
- [src/nnet3/nnet-simple-component.h](src/nnet3/nnet-simple-component.h)
- [src/nnet3/nnet-test-utils.cc](src/nnet3/nnet-test-utils.cc)
- [src/nnet3/nnet-test-utils.h](src/nnet3/nnet-test-utils.h)
- [src/nnet3/nnet-training.cc](src/nnet3/nnet-training.cc)
- [src/nnet3/nnet-training.h](src/nnet3/nnet-training.h)
- [src/nnet3/nnet-utils.cc](src/nnet3/nnet-utils.cc)
- [src/nnet3/nnet-utils.h](src/nnet3/nnet-utils.h)
- [src/nnet3bin/nnet3-am-copy.cc](src/nnet3bin/nnet3-am-copy.cc)

</details>



The Kaldi Neural Network Framework (nnet3) provides a flexible architecture for defining, training, and using neural networks for speech recognition. This page explains the core component architecture, computation model, and workflow of nnet3. For specific information about GPU acceleration, see [GPU Acceleration](#4), and for network training procedures see [Training Recipes](#7).

## Architecture Overview

The nnet3 framework is built around a component-based architecture where networks are constructed from modular building blocks. This design allows for rapid development of new network topologies while maintaining computational efficiency.

```mermaid
classDiagram
    class Component {
        <<interface>>
        +Propagate()*
        +Backprop()*
        +Properties()*
        +Type()*
        +InputDim()*
        +OutputDim()*
    }
    
    class UpdatableComponent {
        +Scale()
        +Add()
        +DotProduct()
        +Vectorize()
        +learning_rate_
    }
    
    class SimpleComponent {
        +Propagate()
        +Backprop()
    }
    
    class NonlinearComponent {
        +StoreStats()
        +value_sum_
        +deriv_sum_
    }
    
    class RandomComponent {
        +random_generator_
    }
    
    Component <|-- UpdatableComponent
    Component <|-- SimpleComponent
    Component <|-- RandomComponent
    SimpleComponent <|-- NonlinearComponent
    
    class SigmoidComponent
    class TanhComponent
    class RectifiedLinearComponent
    class AffineComponent
    class DropoutComponent
    class LstmNonlinearityComponent
    
    NonlinearComponent <|-- SigmoidComponent
    NonlinearComponent <|-- TanhComponent
    NonlinearComponent <|-- RectifiedLinearComponent
    UpdatableComponent <|-- AffineComponent
    RandomComponent <|-- DropoutComponent
```

Sources: 
- [src/nnet3/nnet-component-itf.h:113-624]()
- [src/nnet3/nnet-simple-component.h:48-376]()
- [src/nnet3/nnet-component-itf.cc:82-197]()

## Component Architecture

The nnet3 framework is built around the `Component` interface, which defines the core behavior required for any neural network layer.

### Component Interface

Components are the building blocks of networks in nnet3. Each component implements a specific mathematical operation in the network, such as a nonlinearity (sigmoid, tanh), a transformation (affine), or a special operation (LSTM cell, dropout).

```mermaid
classDiagram
    class Component {
        <<interface>>
        +Propagate(indexes, in, out)* : void*
        +Backprop(debug_info, indexes, in_value, out_value, out_deriv, memo, to_update, in_deriv)*
        +Properties()* : int32
        +Type()* : string
        +Copy()* : Component*
        +InputDim()* : int32
        +OutputDim()* : int32
    }
    
    class ComponentPrecomputedIndexes {
        <<interface>>
        +Copy()* : ComponentPrecomputedIndexes*
        +Write()* : void
        +Read()* : void
        +Type()* : string
    }

    Component --> ComponentPrecomputedIndexes : uses
```

The key methods of the Component interface include:

- **Propagate()**: Forward pass computation, transforming input to output (returns memo for special components)
- **Backprop()**: Backward pass for computing gradients and updating parameters
- **Properties()**: Returns a bitmask of component properties (constants like kSimpleComponent, kUpdatableComponent)
- **Type()**: Returns the component type as a string

Sources:
- [src/nnet3/nnet-component-itf.h:113-193]()
- [src/nnet3/nnet-component-itf.h:97-108]()

### Component Properties

The properties system uses a bitmask to efficiently encode component behaviors. These properties determine how the computation framework handles each component.

| Property Flag | Description |
|--------------|-------------|
| kSimpleComponent | Component maps each row of input to a row of output |
| kUpdatableComponent | Component has parameters that can be updated |
| kPropagateInPlace | Propagate operation can be done in-place |
| kBackpropInPlace | Backprop operation can be done in-place |
| kBackpropNeedsInput | Backprop needs access to forward-pass input |
| kBackpropNeedsOutput | Backprop needs access to forward-pass output |
| kStoresStats | Component stores statistics during operation |
| kRandomComponent | Component has some randomness (like dropout) |

Sources:
- [src/nnet3/nnet-component-itf.h:34-85]()

### Simple Components

Simple components are those that operate on each row of the input matrix independently, without regard to the index values. Most common neural network operations fall into this category.

```mermaid
classDiagram
    class SimpleComponent {
        +Propagate()
        +Backprop()
    }
    
    class NonlinearComponent {
        +StoreStats()
        +value_sum_
        +deriv_sum_
        +dim_
    }
    
    SimpleComponent <|-- NonlinearComponent
    
    class SigmoidComponent {
        +Propagate()
        +Backprop()
        +RepairGradients()
    }
    
    class TanhComponent {
        +Propagate()
        +Backprop()
        +RepairGradients()
    }
    
    class RectifiedLinearComponent {
        +Propagate()
        +Backprop()
        +RepairGradients()
    }
    
    class PnormComponent {
        +input_dim_
        +output_dim_
    }
    
    class ElementwiseProductComponent {
        +input_dim_
        +output_dim_
    }
    
    class NoOpComponent {
        +dim_
        +backprop_scale_
    }
    
    class ClipGradientComponent {
        +dim_
        +clipping_threshold_
        +norm_based_clipping_
    }
    
    NonlinearComponent <|-- SigmoidComponent
    NonlinearComponent <|-- TanhComponent
    NonlinearComponent <|-- RectifiedLinearComponent
    SimpleComponent <|-- PnormComponent
    SimpleComponent <|-- ElementwiseProductComponent
    SimpleComponent <|-- NoOpComponent
    SimpleComponent <|-- ClipGradientComponent
```

Some key simple components:

- **SigmoidComponent**: Applies sigmoid nonlinearity
- **TanhComponent**: Applies tanh nonlinearity
- **RectifiedLinearComponent**: Applies ReLU activation
- **PnormComponent**: Performs p-norm pooling
- **ElementwiseProductComponent**: Element-wise multiplication
- **ClipGradientComponent**: Limits gradient magnitudes to prevent exploding gradients

Sources:
- [src/nnet3/nnet-simple-component.h:222-313]()
- [src/nnet3/nnet-simple-component.h:47-90]()
- [src/nnet3/nnet-simple-component.h:153-190]()
- [src/nnet3/nnet-simple-component.cc:320-822]()

### Updatable Components

Updatable components contain trainable parameters that are modified during backpropagation.

```mermaid
classDiagram
    class UpdatableComponent {
        +learning_rate_
        +learning_rate_factor_
        +l2_regularize_
        +is_gradient_
        +max_change_
        +Scale(scale)
        +Add(alpha, other)
        +DotProduct(other)
        +Vectorize(params)
        +UnVectorize(params)
    }
    
    class AffineComponent {
        +linear_params_ : CuMatrix
        +bias_params_ : CuVector
        +orthonormal_constraint_
        +Update(in_value, out_deriv)
    }
    
    class NaturalGradientAffineComponent {
        +preconditioner_in_
        +preconditioner_out_
        +Update(in_value, out_deriv)
    }
    
    class RepeatedAffineComponent {
        +linear_params_
        +bias_params_
        +num_repeats_
    }
    
    class BlockAffineComponent {
        +linear_params_
        +bias_params_
        +num_blocks_
    }
    
    UpdatableComponent <|-- AffineComponent
    AffineComponent <|-- NaturalGradientAffineComponent
    UpdatableComponent <|-- RepeatedAffineComponent
    RepeatedAffineComponent <|-- NaturalGradientRepeatedAffineComponent
    UpdatableComponent <|-- BlockAffineComponent
```

Key updatable components:

- **AffineComponent**: Standard linear transformation with bias (y = Wx + b)
- **NaturalGradientAffineComponent**: Affine with natural gradient optimization
- **RepeatedAffineComponent**: Affine that repeats the same transform on different parts of input
- **BlockAffineComponent**: Affine with block-diagonal structure

Sources:
- [src/nnet3/nnet-simple-component.h:406-494]()
- [src/nnet3/nnet-component-itf.h:625-865]()
- [src/nnet3/nnet-component-itf.cc:229-347]()

### Random Components

Random components inject randomness during the forward pass (like dropout).

```mermaid
classDiagram
    class RandomComponent {
        +random_generator_
        +SetStream()
    }
    
    class DropoutComponent {
        +dim_
        +dropout_proportion_
        +dropout_per_frame_
        +Propagate()
        +Backprop()
    }
    
    RandomComponent <|-- DropoutComponent
```

Key random components:

- **DropoutComponent**: Randomly zeros elements with probability `dropout_proportion_`

Sources:
- [src/nnet3/nnet-simple-component.h:92-151]()
- [src/nnet3/nnet-simple-component.cc:94-236]()

## Computation Model

The nnet3 computation model revolves around turning high-level requests into optimized, executable computation graphs.

### Computation Request and Compilation

To run a forward or backward pass through a neural network, the system starts with a ComputationRequest that specifies:
- Input nodes and their indexes (time, batch)
- Output nodes and their indexes
- Whether derivatives are needed

```mermaid
flowchart TD
    subgraph "Computation Pipeline"
        Request[ComputationRequest]
        Graph[ComputationGraph]
        Compiler[Compiler]
        Phases[Computation Phases]
        Steps[Computation Steps]
        Commands[NnetComputation Commands]
        Optimize[Optimizer]
        Execute[NnetComputer]
        
        Request --> Compiler
        Compiler --> Graph
        Graph --> Phases
        Phases --> Steps
        Steps --> Commands
        Commands --> Optimize
        Optimize --> Execute
    end
    
    subgraph "ComputationRequest"
        Inputs[Input Indexes]
        Outputs[Output Indexes]
        Derivatives[Need Derivatives?]
        ModelUpdate[Need Model Update?]
    end
    
    Inputs --> Request
    Outputs --> Request
    Derivatives --> Request
    ModelUpdate --> Request
```

Sources:
- [src/nnet3/nnet-computation.h:69-101]()
- [src/nnet3/nnet-compile.cc:29-105]()
- [src/nnet3/nnet-compile.h:93-158]()

### NnetComputation Structure

The NnetComputation represents an executable program for the neural network. It contains:

1. **Matrices**: All matrices needed for the computation
2. **Submatrices**: Views into parts of matrices
3. **Commands**: Sequence of operations to perform

```mermaid
classDiagram
    class NnetComputation {
        +matrices
        +submatrices
        +indexes
        +indexes_multi
        +indexes_ranges
        +commands
        +need_model_derivative
        +GetWholeSubmatrices()
        +GetSubmatrixRange()
        +IsWholeMatrix()
    }
    
    class Command {
        +command_type : CommandType
        +arg1, arg2, arg3...
        +alpha
    }
    
    class CommandType {
        <<enumeration>>
        kAllocMatrix
        kDeallocMatrix
        kPropagate
        kBackprop
        kMatrixCopy
        kMatrixAdd
        kAcceptInput
        kProvideOutput
    }
    
    NnetComputation *-- Command : contains
    Command -- CommandType : uses
```

The commands in a NnetComputation perform operations like:
- Matrix allocation/deallocation
- Component forward/backward pass
- Matrix operations (copy, add)
- External input/output operations

Sources:
- [src/nnet3/nnet-computation.h:142-371]()
- [src/nnet3/nnet-optimize.cc:127-139]()

### Computation Optimization

After initial compilation, the computation undergoes optimization to improve efficiency:

```mermaid
flowchart LR
    subgraph "Optimization Passes"
        MoveSizing["Move Sizing Commands"]
        RemoveZeroing["Remove Unnecessary Zeroing"]
        RemoveAllocation["Remove Unnecessary Allocation"]
        VariableMerging["Variable Merging"]
        ConvertAddition["Convert Addition to Assignment"]
        InPlace["In-Place Optimization"]
        RemoveAssignments["Remove Redundant Assignments"]
        OptimizeRowOps["Optimize Row Operations"]
    end
    
    Original[Original Computation] --> MoveSizing
    MoveSizing --> RemoveZeroing
    RemoveZeroing --> RemoveAllocation
    RemoveAllocation --> VariableMerging
    VariableMerging --> ConvertAddition
    ConvertAddition --> InPlace
    InPlace --> RemoveAssignments
    RemoveAssignments --> OptimizeRowOps
    OptimizeRowOps --> Optimized[Optimized Computation]
```

Sources:
- [src/nnet3/nnet-optimize.h:31-148]()
- [src/nnet3/nnet-optimize.cc:149-822]()

## Execution and Training

### Execution Model

The NnetComputer class executes a compiled computation:

```mermaid
flowchart LR
    subgraph "Execution"
        Computer[NnetComputer]
        AcceptInput["Accept Input Matrices"]
        ExecuteCommands["Execute Commands"]
        GetOutput["Get Output Matrices"]
    end
    
    subgraph "Commands"
        Forward["Forward Propagation"]
        Backward["Backward Propagation"]
        ModelUpdate["Model Update"]
    end
    
    Computation[NnetComputation] --> Computer
    Computer --> AcceptInput
    AcceptInput --> ExecuteCommands
    ExecuteCommands --> Forward
    Forward --> Backward
    Backward --> ModelUpdate
    ExecuteCommands --> GetOutput
```

Sources:
- [src/nnet3/nnet-compute.cc:1-417]()

### Training Framework

The NnetTrainer class manages the training process:

```mermaid
classDiagram
    class NnetTrainer {
        +config_ : NnetTrainerOptions
        +nnet_ : Nnet
        +delta_nnet_ : Nnet
        +compiler_ : CachingOptimizingCompiler
        +Train(examples)
        +ProcessMinibatch(minibatch)
        +UpdateNnetWithMaxChange()
        +PrintMaxChangeStats()
    }
    
    class NnetTrainerOptions {
        +nnet_config
        +optimize_config
        +compiler_config
        +momentum
        +max_param_change
        +backstitch_training_scale
        +backstitch_training_interval
    }
    
    NnetTrainer --> Nnet : updates
    NnetTrainer --> NnetTrainerOptions : uses
    NnetTrainer --> CachingOptimizingCompiler : compiles computations
```

The training workflow:
1. Parse examples into minibatches
2. Create/retrieve computation for the minibatch
3. Forward propagation to compute activations
4. Backward propagation to compute gradients
5. Update model parameters with optional gradient clipping
6. Apply momentum and scale learning rates

Sources:
- [src/nnet3/nnet-training.cc:27-229]()
- [src/nnet3/nnet-training.h:37-124]()

## Component Registration and Factory System

The nnet3 framework uses a factory pattern to create components based on their string types.

```mermaid
flowchart LR
    subgraph "Component Factory"
        ReadNew["Component::ReadNew()"]
        ParseType["Parse Type String"]
        FindFactory["Look up in Factory Map"]
        CreateComponent["Create Component"]
    end
    
    ReadNew --> ParseType
    ParseType --> FindFactory
    FindFactory --> CreateComponent
    CreateComponent --> ReturnComponent["Return Component"]
```

The Component registration function:

```mermaid
flowchart TB
    subgraph "NewComponentOfType"
        TypeCheck{"Check component\ntype string"}
        TypeCheck -->|"SigmoidComponent"| CreateSigmoid["return new SigmoidComponent()"]
        TypeCheck -->|"TanhComponent"| CreateTanh["return new TanhComponent()"]
        TypeCheck -->|"RectifiedLinearComponent"| CreateReLU["return new RectifiedLinearComponent()"]
        TypeCheck -->|"AffineComponent"| CreateAffine["return new AffineComponent()"]
        TypeCheck -->|"LstmNonlinearityComponent"| CreateLSTM["return new LstmNonlinearityComponent()"]
        TypeCheck -->|"..."| CreateOther["return new ..."]
    end
```

Sources:
- [src/nnet3/nnet-component-itf.cc:98-197]()

## Cross-cutting Design Patterns

The nnet3 framework uses several consistent design patterns for operations:

### Common Operations Across Components

```mermaid
flowchart TD
    subgraph "Component Operations"
        direction LR
        
        Initialization["Initialization\nInit(), InitFromConfig()"]
        Forward["Forward Propagation\nPropagate()"]
        Backward["Backward Propagation\nBackprop()"]
        Update["Parameter Update\nUpdate()"]
        Serialization["Serialization\nRead(), Write()"]
        Info["Diagnostics\nInfo(), Type()"]
    end
```

### Memory Management

The framework carefully manages memory through matrix allocation and deallocation:

```mermaid
flowchart TD
    subgraph "Matrix Lifecycle"
        Allocate["kAllocMatrix command\nAllocate matrix memory"]
        Initialize["kSetConst command\nInitialize matrix values"]
        Use["Use matrix in computation"]
        Deallocate["kDeallocMatrix command\nDeallocate matrix memory"]
        Reuse["kSwapMatrix command\nReuse previously allocated memory"]
    end
    
    Allocate --> Initialize
    Initialize --> Use
    Use --> Deallocate
    Deallocate --> Reuse
    Reuse --> Use
```

Sources:
- [src/nnet3/nnet-optimize.cc:260-314]()
- [src/nnet3/nnet-optimize.cc:355-414]()

## Summary

The nnet3 neural network framework provides a modular, efficient architecture for building, training, and using neural networks for speech recognition. Its component-based design allows for easy extension with new layer types, while the computation model enables high-performance execution with memory optimization.

The key design elements include:
- Component interfaces for all neural network operations
- Hierarchical component types for different layer behaviors
- Computation requests that specify network inputs/outputs 
- Compilation and optimization of computations
- Efficient execution with reuse of memory

This framework forms the foundation for training the neural network models used throughout the Kaldi ASR system.

Sources:
- [src/nnet3/Makefile:42-50]()
- [src/nnet3/nnet-component-itf.h:113-624]()
- [src/nnet3/nnet-computation.h:41-47]()

---

# Page: Neural Network Components

# Neural Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chainbin/nnet3-chain-train.cc](src/chainbin/nnet3-chain-train.cc)
- [src/cudamatrix/Makefile](src/cudamatrix/Makefile)
- [src/nnet/Makefile](src/nnet/Makefile)
- [src/nnet/nnet-activation.h](src/nnet/nnet-activation.h)
- [src/nnet/nnet-affine-transform.h](src/nnet/nnet-affine-transform.h)
- [src/nnet/nnet-average-pooling-component.h](src/nnet/nnet-average-pooling-component.h)
- [src/nnet/nnet-component-test.cc](src/nnet/nnet-component-test.cc)
- [src/nnet/nnet-component.cc](src/nnet/nnet-component.cc)
- [src/nnet/nnet-component.h](src/nnet/nnet-component.h)
- [src/nnet/nnet-convolutional-component.h](src/nnet/nnet-convolutional-component.h)
- [src/nnet/nnet-frame-pooling-component.h](src/nnet/nnet-frame-pooling-component.h)
- [src/nnet/nnet-linear-transform.h](src/nnet/nnet-linear-transform.h)
- [src/nnet/nnet-loss.cc](src/nnet/nnet-loss.cc)
- [src/nnet/nnet-loss.h](src/nnet/nnet-loss.h)
- [src/nnet/nnet-max-pooling-component.h](src/nnet/nnet-max-pooling-component.h)
- [src/nnet/nnet-nnet.cc](src/nnet/nnet-nnet.cc)
- [src/nnet/nnet-nnet.h](src/nnet/nnet-nnet.h)
- [src/nnet/nnet-parallel-component.h](src/nnet/nnet-parallel-component.h)
- [src/nnet/nnet-rbm.h](src/nnet/nnet-rbm.h)
- [src/nnet/nnet-sentence-averaging-component.h](src/nnet/nnet-sentence-averaging-component.h)
- [src/nnet/nnet-various.h](src/nnet/nnet-various.h)
- [src/nnet3/nnet-chain-training.cc](src/nnet3/nnet-chain-training.cc)
- [src/nnet3/nnet-chain-training.h](src/nnet3/nnet-chain-training.h)
- [src/nnet3/nnet-common.cc](src/nnet3/nnet-common.cc)
- [src/nnet3/nnet-common.h](src/nnet3/nnet-common.h)
- [src/nnet3/nnet-compile-test.cc](src/nnet3/nnet-compile-test.cc)
- [src/nnet3/nnet-component-itf.cc](src/nnet3/nnet-component-itf.cc)
- [src/nnet3/nnet-component-itf.h](src/nnet3/nnet-component-itf.h)
- [src/nnet3/nnet-component-test.cc](src/nnet3/nnet-component-test.cc)
- [src/nnet3/nnet-general-component.cc](src/nnet3/nnet-general-component.cc)
- [src/nnet3/nnet-general-component.h](src/nnet3/nnet-general-component.h)
- [src/nnet3/nnet-parse-test.cc](src/nnet3/nnet-parse-test.cc)
- [src/nnet3/nnet-parse.cc](src/nnet3/nnet-parse.cc)
- [src/nnet3/nnet-parse.h](src/nnet3/nnet-parse.h)
- [src/nnet3/nnet-simple-component.cc](src/nnet3/nnet-simple-component.cc)
- [src/nnet3/nnet-simple-component.h](src/nnet3/nnet-simple-component.h)
- [src/nnet3/nnet-test-utils.cc](src/nnet3/nnet-test-utils.cc)
- [src/nnet3/nnet-test-utils.h](src/nnet3/nnet-test-utils.h)
- [src/nnet3/nnet-training.cc](src/nnet3/nnet-training.cc)
- [src/nnet3/nnet-training.h](src/nnet3/nnet-training.h)
- [src/nnet3/nnet-utils.cc](src/nnet3/nnet-utils.cc)
- [src/nnet3/nnet-utils.h](src/nnet3/nnet-utils.h)
- [src/nnet3bin/nnet3-am-copy.cc](src/nnet3bin/nnet3-am-copy.cc)
- [src/nnetbin/Makefile](src/nnetbin/Makefile)

</details>



This document describes the neural network components in the Kaldi nnet3 framework, which are the fundamental building blocks used to construct neural network models. Components encapsulate operations like non-linearities, affine transforms, normalization, dropout, and more specialized operations required in speech recognition. For information about how computation graphs are constructed and optimized with these components, see [Computation Graph and Optimization](#3.2).

## Component Interface and Architecture

Components in Kaldi nnet3 follow a common interface defined by the `Component` base class. Every component must implement core functions like forward propagation, backpropagation, and provide information about its properties.

```mermaid
classDiagram
    class Component {
        <<interface>>
        +Propagate()
        +Backprop()
        +Properties()
        +InputDim()
        +OutputDim()
        +Copy()
        +Read()/Write()
    }
    
    class SimpleComponent {
        <<interface>>
        +kSimpleComponent flag
    }
    
    class GeneralComponent {
        <<interface>>
        +GetInputIndexes()
        +IsComputable()
    }
    
    class UpdatableComponent {
        -learning_rate_
        -l2_regularize_
        -max_change_
        +Scale()
        +Add()
        +SetUnderlyingLearningRate()
    }
    
    Component <|-- SimpleComponent
    Component <|-- GeneralComponent
    Component <|-- UpdatableComponent
    
    SimpleComponent <|-- NonlinearComponent
    SimpleComponent <|-- NoOpComponent
    SimpleComponent <|-- ClipGradientComponent
    UpdatableComponent <|-- AffineComponent
    
    class NonlinearComponent {
        +StoreStats()
        +ZeroStats()
    }
    
    NonlinearComponent <|-- SigmoidComponent
    NonlinearComponent <|-- TanhComponent
    NonlinearComponent <|-- RectifiedLinearComponent
    NonlinearComponent <|-- SoftmaxComponent
```

Sources:
- [src/nnet3/nnet-component-itf.h:113-227]()
- [src/nnet3/nnet-component-itf.cc:40-196]()
- [src/nnet3/nnet-simple-component.h:26-88]()

### Component Types

Components are divided into two main categories:

1. **Simple Components**: Components that operate element-wise or transform dimensions uniformly. They don't care about the specific time indexes in the computation. 
   - Report the `kSimpleComponent` flag in their Properties()
   - Map one input row to one output row

2. **General Components**: Components that care about the specific time or sequence indexes they operate on.
   - Implement additional methods like GetInputIndexes() and IsComputable()
   - May modify the time structure of the data

### Core Properties and Flags

Each component reports properties through a bitwise flags system that defines its behavior:

| Flag | Meaning |
|------|---------|
| `kSimpleComponent` | Component operates independently on each row of input |
| `kUpdatableComponent` | Component has trainable parameters |
| `kPropagateInPlace` | Forward pass can be done in-place (input/output share memory) |
| `kBackpropInPlace` | Backward pass can be done in-place |
| `kBackpropNeedsInput` | Backward pass needs the forward-pass input |
| `kBackpropNeedsOutput` | Backward pass needs the forward-pass output |
| `kStoresStats` | Component stores statistics about activations/derivatives |

Sources:
- [src/nnet3/nnet-component-itf.h:33-84]()
- [src/nnet3/nnet-simple-component.h:37-46]()

## Component Implementation Functions

Each component must implement several key functions:

### Propagate (Forward Pass)

```cpp
void* Propagate(const ComponentPrecomputedIndexes *indexes,
                const CuMatrixBase<BaseFloat> &in,
                CuMatrixBase<BaseFloat> *out) const;
```

Performs the forward computation from input to output. For example, a SigmoidComponent applies the sigmoid function to each element of the input.

### Backprop (Backward Pass)

```cpp
void Backprop(const std::string &debug_info,
              const ComponentPrecomputedIndexes *indexes,
              const CuMatrixBase<BaseFloat> &in_value,
              const CuMatrixBase<BaseFloat> &out_value,
              const CuMatrixBase<BaseFloat> &out_deriv,
              void *memo,
              Component *to_update,
              CuMatrixBase<BaseFloat> *in_deriv) const;
```

Computes the gradient with respect to the component's input and updates the component's parameters (if it's updatable).

Sources:
- [src/nnet3/nnet-component-itf.h:116-172]()
- [src/nnet3/nnet-simple-component.cc:54-75]() (PnormComponent example)
- [src/nnet3/nnet-simple-component.cc:321-326]() (SigmoidComponent example)

## Common Component Types

### Nonlinear Activation Components

These components apply element-wise nonlinear activations:

1. **SigmoidComponent**: Applies sigmoid function (σ(x) = 1/(1+e^(-x)))
2. **TanhComponent**: Applies tanh function
3. **RectifiedLinearComponent**: Applies ReLU function (max(0,x))
4. **SoftmaxComponent**: Applies softmax normalization across output dimension

```mermaid
flowchart LR
    Input["Input x"] --> Sigmoid["SigmoidComponent\n(σ(x) = 1/(1+e^(-x)))"]
    Input --> Tanh["TanhComponent\n(tanh(x))"]
    Input --> ReLU["RectifiedLinearComponent\n(max(0,x))"]
    Input --> Softmax["SoftmaxComponent\n(exp(xi)/Σexp(xj))"]
    
    Sigmoid --> Output["Activated Output"]
    Tanh --> Output
    ReLU --> Output
    Softmax --> Output
```

Sources:
- [src/nnet3/nnet-simple-component.h:221-253]() (SigmoidComponent)
- [src/nnet3/nnet-simple-component.h:282-313]() (TanhComponent)
- [src/nnet3/nnet-simple-component.h:344-376]() (RectifiedLinearComponent)
- [src/nnet3/nnet-simple-component.h:677-687]() (SoftmaxComponent)

### Transformation Components

1. **AffineComponent**: Linear transformation with bias (y = Wx + b)
2. **LinearComponent**: Linear transformation without bias (y = Wx)
3. **NaturalGradientAffineComponent**: Affine transform using natural gradient for optimization
4. **BlockAffineComponent**: Affine transform using block diagonal matrices
5. **RepeatedAffineComponent**: Applies same affine transform to blocks of the input

```mermaid
flowchart TD
    Input["Input x (dim=input_dim)"] --> Affine["AffineComponent"]
    Input --> Linear["LinearComponent"]
    Input --> NatGrad["NaturalGradientAffineComponent"]
    
    subgraph AffineOperations
        Affine -- "y = Wx + b" --> Output["Output y (dim=output_dim)"]
        Linear -- "y = Wx" --> Output
        NatGrad -- "y = Wx + b\n(optimized with natural gradient)" --> Output
    end
    
    LinearParams["linear_params_\n(output_dim × input_dim)"] --> Affine
    BiasParams["bias_params_\n(output_dim)" ] --> Affine
    LinearParams --> Linear
    LinearParams --> NatGrad
    BiasParams --> NatGrad
    NGPreconditioner["Natural Gradient\nPreconditioner"] --> NatGrad
```

Sources:
- [src/nnet3/nnet-simple-component.h:406-494]() (AffineComponent)
- [src/nnet3/nnet-simple-component.h:505-568]() (BlockAffineComponent)
- [src/nnet3/nnet-simple-component.h:570-636]() (RepeatedAffineComponent)

### Regularization Components

1. **DropoutComponent**: Randomly zeroes elements with probability p
2. **ClipGradientComponent**: Clips gradients to prevent exploding gradients

```mermaid
flowchart LR
    Input["Input Activations"] --> Dropout["DropoutComponent\n(p=dropout_proportion_)"]
    Dropout -- "Training: Mask with zeros\n(probability p)" --> Output["Output Activations"]
    Dropout -- "Test: Scale by (1-p)" --> Output
    
    Gradients["Gradient Flow"] --> ClipGrad["ClipGradientComponent\n(threshold=clipping_threshold_)"]
    ClipGrad -- "Clip if |gradient| > threshold" --> ClippedGrad["Clipped Gradients"]
```

Sources:
- [src/nnet3/nnet-simple-component.h:92-151]() (DropoutComponent)
- [src/nnet3/nnet-simple-component.cc:94-176]() (DropoutComponent implementation)
- [src/nnet3/nnet-simple-component.cc:536-674]() (ClipGradientComponent implementation)

### Utility Components

1. **NoOpComponent**: Passes through input unchanged (useful for testing or gradient manipulation)
2. **ElementwiseProductComponent**: Multiplies corresponding elements across blocks of input
3. **PnormComponent**: Computes p-norm across groups of input dimensions

Sources:
- [src/nnet3/nnet-simple-component.h:35-87]() (PnormComponent)
- [src/nnet3/nnet-simple-component.cc:35-92]() (PnormComponent implementation)
- [src/nnet3/nnet-simple-component.h:153-190]() (ElementwiseProductComponent)
- [src/nnet3/nnet-simple-component.h:315-343]() (NoOpComponent)

## Component Interaction Pattern

Components are typically arranged in a sequence to form a neural network. The pattern of interaction usually follows this flow:

```mermaid
flowchart LR
    Input[/"Input Features\n(MFCC/PLP)"/] --> Affine1["AffineComponent"]
    Affine1 --> Nonlin1["NonlinearComponent\n(ReLU/Sigmoid/Tanh)"]
    Nonlin1 --> Dropout1["DropoutComponent\n(Training Only)"]
    Dropout1 --> Affine2["AffineComponent"]
    Affine2 --> Nonlin2["NonlinearComponent"]
    Nonlin2 --> FinalAffine["AffineComponent"]
    FinalAffine --> Softmax["SoftmaxComponent"]
    Softmax --> Output[/"Output\n(Posterior Probabilities)"/]
```

Sources:
- [src/nnet3/nnet-test-utils.cc:108-202]() (GenerateConfigSequenceSimple function)
- [src/nnet3/nnet-utils.cc:33-79]() (IsSimpleNnet and related functions)

## Component Memory Management

Neural network components use CUDA-accelerated matrices for efficient computation. The memory management is handled by:

1. **CuMatrix**: GPU-accelerated matrix for primary computation
2. **InputPointers/OutputPointers**: For specialized components that need custom memory access
3. **ComponentPrecomputedIndexes**: Pre-computed indices for efficient computation in general components

Sources:
- [src/cudamatrix/Makefile:12-16]() (CuMatrix objects)
- [src/nnet3/nnet-general-component.cc:134-176]() (ComputeInputPointers examples)

## Component Initialization and Serialization

Components can be:

1. **Created from configuration**: Using the InitFromConfig method and ConfigLine
2. **Read from disk**: Using Read method from a binary or text stream
3. **Cloned from existing components**: Using the Copy method

```mermaid
flowchart LR
    Config["Configuration String"] --> |"InitFromConfig()"| NewComponent["New Component\n(runtime instantiation)"]
    DiskBinary["Saved Model (Binary)"] --> |"Read()"| LoadedComponent["Loaded Component"]
    DiskText["Saved Model (Text)"] --> |"Read()"| LoadedComponent
    ExistingComponent["Existing Component"] --> |"Copy()"| ClonedComponent["Cloned Component"]
```

Sources:
- [src/nnet3/nnet-component-itf.cc:83-197]() (ReadNew and NewComponentOfType functions)
- [src/nnet3/nnet-simple-component.cc:42-51]() (PnormComponent::InitFromConfig example)
- [src/nnet3/nnet-simple-component.cc:76-92]() (PnormComponent::Read/Write example)

## Testing and Training Components

Components are verified through unit tests and gradient checks:

1. **Propagate/Backprop Consistency**: Tests ensure gradients are correct using finite difference approximations
2. **Serialization Consistency**: Tests ensure components can be saved and loaded correctly
3. **Component Properties**: Tests validate that the reported properties match the actual behavior

Sources:
- [src/nnet3/nnet-component-test.cc:52-886]() (Component testing framework)
- [src/nnet3/nnet-training.cc:57-128]() (Component usage in training)

## Creating New Components

To create a new component type:
1. Inherit from appropriate base class (Component, SimpleComponent, UpdatableComponent)
2. Implement required methods (Propagate, Backprop, Copy, etc.)
3. Add component type to the Component::NewComponentOfType factory method
4. Register the component for serialization

Sources:
- [src/nnet3/nnet-component-itf.cc:98-197]() (NewComponentOfType factory method)

---

# Page: Computation Graph and Optimization

# Computation Graph and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chainbin/nnet3-chain-train.cc](src/chainbin/nnet3-chain-train.cc)
- [src/doc/dnn3_code_data_types.dox](src/doc/dnn3_code_data_types.dox)
- [src/nnet3/Makefile](src/nnet3/Makefile)
- [src/nnet3/nnet-analyze-test.cc](src/nnet3/nnet-analyze-test.cc)
- [src/nnet3/nnet-analyze.cc](src/nnet3/nnet-analyze.cc)
- [src/nnet3/nnet-analyze.h](src/nnet3/nnet-analyze.h)
- [src/nnet3/nnet-chain-training.cc](src/nnet3/nnet-chain-training.cc)
- [src/nnet3/nnet-chain-training.h](src/nnet3/nnet-chain-training.h)
- [src/nnet3/nnet-common.cc](src/nnet3/nnet-common.cc)
- [src/nnet3/nnet-common.h](src/nnet3/nnet-common.h)
- [src/nnet3/nnet-compile-test.cc](src/nnet3/nnet-compile-test.cc)
- [src/nnet3/nnet-compile.cc](src/nnet3/nnet-compile.cc)
- [src/nnet3/nnet-compile.h](src/nnet3/nnet-compile.h)
- [src/nnet3/nnet-component-itf.cc](src/nnet3/nnet-component-itf.cc)
- [src/nnet3/nnet-component-itf.h](src/nnet3/nnet-component-itf.h)
- [src/nnet3/nnet-component-test.cc](src/nnet3/nnet-component-test.cc)
- [src/nnet3/nnet-computation-graph.cc](src/nnet3/nnet-computation-graph.cc)
- [src/nnet3/nnet-computation-graph.h](src/nnet3/nnet-computation-graph.h)
- [src/nnet3/nnet-computation.cc](src/nnet3/nnet-computation.cc)
- [src/nnet3/nnet-computation.h](src/nnet3/nnet-computation.h)
- [src/nnet3/nnet-compute-test.cc](src/nnet3/nnet-compute-test.cc)
- [src/nnet3/nnet-compute.cc](src/nnet3/nnet-compute.cc)
- [src/nnet3/nnet-compute.h](src/nnet3/nnet-compute.h)
- [src/nnet3/nnet-derivative-test.cc](src/nnet3/nnet-derivative-test.cc)
- [src/nnet3/nnet-descriptor-test.cc](src/nnet3/nnet-descriptor-test.cc)
- [src/nnet3/nnet-descriptor.cc](src/nnet3/nnet-descriptor.cc)
- [src/nnet3/nnet-descriptor.h](src/nnet3/nnet-descriptor.h)
- [src/nnet3/nnet-general-component.cc](src/nnet3/nnet-general-component.cc)
- [src/nnet3/nnet-general-component.h](src/nnet3/nnet-general-component.h)
- [src/nnet3/nnet-nnet.cc](src/nnet3/nnet-nnet.cc)
- [src/nnet3/nnet-nnet.h](src/nnet3/nnet-nnet.h)
- [src/nnet3/nnet-optimize-test.cc](src/nnet3/nnet-optimize-test.cc)
- [src/nnet3/nnet-optimize-utils.cc](src/nnet3/nnet-optimize-utils.cc)
- [src/nnet3/nnet-optimize-utils.h](src/nnet3/nnet-optimize-utils.h)
- [src/nnet3/nnet-optimize.cc](src/nnet3/nnet-optimize.cc)
- [src/nnet3/nnet-optimize.h](src/nnet3/nnet-optimize.h)
- [src/nnet3/nnet-parse-test.cc](src/nnet3/nnet-parse-test.cc)
- [src/nnet3/nnet-parse.cc](src/nnet3/nnet-parse.cc)
- [src/nnet3/nnet-parse.h](src/nnet3/nnet-parse.h)
- [src/nnet3/nnet-simple-component.cc](src/nnet3/nnet-simple-component.cc)
- [src/nnet3/nnet-simple-component.h](src/nnet3/nnet-simple-component.h)
- [src/nnet3/nnet-test-utils.cc](src/nnet3/nnet-test-utils.cc)
- [src/nnet3/nnet-test-utils.h](src/nnet3/nnet-test-utils.h)
- [src/nnet3/nnet-training.cc](src/nnet3/nnet-training.cc)
- [src/nnet3/nnet-training.h](src/nnet3/nnet-training.h)
- [src/nnet3/nnet-utils.cc](src/nnet3/nnet-utils.cc)
- [src/nnet3/nnet-utils.h](src/nnet3/nnet-utils.h)
- [src/nnet3bin/nnet3-am-copy.cc](src/nnet3bin/nnet3-am-copy.cc)

</details>



This page provides an overview of how neural network computations are represented, compiled, and optimized in the Kaldi nnet3 framework. The computation graph is a fundamental data structure that represents the flow of operations in a neural network, while optimization refers to the techniques used to make these computations more efficient in terms of memory usage and execution speed.

For information about training with these optimized computations, see [Neural Network Training Framework](#3.3).

## Computation Graph Representation

The nnet3 framework uses a unique approach to represent neural network computations. Instead of operating on entire tensors as in frameworks like TensorFlow or PyTorch, nnet3 works with individual tensor elements, providing fine-grained control for operations in recurrent neural networks.

### Key Concepts

- **Cindex (Computation Index)**: Represents a specific tensor element in the computation graph
- **ComputationGraph**: Contains all Cindexes and their dependencies
- **ComputationRequest**: Defines the inputs available and outputs desired

```mermaid
graph TD
    A["Cindex"] -->|"part of"| B["ComputationGraph"]
    C["ComputationRequest"] -->|"generates"| B
    D["Node"] -->|"contains"| A
    E["Index"] -->|"part of"| A
    
    subgraph "Cindex Structure"
        D -->|"paired with"| E
    end
    
    subgraph "ComputationRequest Structure"
        F["Input Specifications"] 
        G["Output Specifications"]
        H["Need Model Derivative?"]
        I["Store Component Stats?"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [src/nnet3/nnet-computation-graph.h](), [src/nnet3/nnet-computation.h]()

### Graph Construction Process

The computation graph is built when a neural network is presented with a computation request:

1. **Input Registration**: Add Cindexes for all inputs in the request
2. **Dependency Analysis**: For each component, determine which inputs are needed to compute each output
3. **Reachability Analysis**: Identify all computable Cindexes based on available inputs
4. **Pruning**: Remove Cindexes that aren't needed to compute the requested outputs

```mermaid
flowchart TD
    A["Create ComputationRequest"] --> B["Build ComputationGraph"]
    B --> C["Add Input Cindexes"]
    C --> D["Compute Dependencies"]
    D --> E["Determine Computable Nodes"]
    E --> F["Prune Unneeded Nodes"]
    F --> G["Organize into Phases"]
    G --> H["Convert to Steps"]
```

Sources: [src/nnet3/nnet-computation-graph.cc](), [src/nnet3/nnet-compile.cc]()

## Compilation Pipeline

Compilation is the process of transforming a high-level computation request into a low-level executable form.

### The Compiler Class

The `Compiler` class takes a `ComputationRequest` and compiles it into an `NnetComputation`:

```mermaid
classDiagram
    class Compiler {
        -ComputationGraph graph_
        -std::vector<const ComputationRequest*> requests_
        -const Nnet& nnet_
        -std::vector<std::vector<int32>> steps_
        -unordered_map<int32, StepInfo> step_info_
        -void CreateComputation(CompilerOptions opts, NnetComputation* computation)
        -void ComputeStepDependencies(std::vector<int32> this_step, int32 step_index, unordered_set<int32>* dep_steps)
        -void AddCommands(std::vector<bool> deriv_needed, std::vector<int32> step_to_segment, NnetComputation* computation)
    }
    
    class NnetComputation {
        +std::vector<Command> commands
        +std::vector<MatrixInfo> matrices
        +std::vector<SubMatrixInfo> submatrices
        +bool need_model_derivative
    }
    
    Compiler --> NnetComputation : creates
```

Sources: [src/nnet3/nnet-compile.cc](), [src/nnet3/nnet-compile.h]()

### Compilation Steps

1. **Build ComputationGraph**: Translates a request into a graph of Cindexes
2. **Compute Phases**: Groups Cindexes into phases of computation
3. **Create Steps**: Breaks down phases into executable steps
4. **Add Commands**: Generates specific matrix operations and component calls
5. **Allocate Memory**: Adds commands to allocate and deallocate matrices

### NnetComputation Structure

The `NnetComputation` class represents a compiled computation, containing:

| Component | Description |
|-----------|-------------|
| Commands | Operations to execute (e.g., matrix allocation, component propagation) |
| Matrices | Information about matrix dimensions and allocation |
| Submatrices | Parts of matrices used in various operations |
| Indexes | Index mappings for operations like AddRows |
| Component-precomputed indexes | Cached information for component operations |

Sources: [src/nnet3/nnet-computation.h](), [src/nnet3/nnet-computation.cc]()

## Optimization Framework

After compilation, the computation undergoes various optimizations to improve efficiency. These optimizations are controlled by the `NnetOptimizeOptions` class.

### Key Optimization Passes

```mermaid
flowchart TD
    A["Compiled NnetComputation"] --> B["MoveSizingCommands"]
    B --> C["RemoveUnnecessaryZeroing"]
    C --> D["RemoveUnnecessaryAllocation"]
    D --> E["VariableMergingOptimization"]
    E --> F["ConvertAdditionToAssignment"]
    F --> G["Optimized NnetComputation"]
```

Sources: [src/nnet3/nnet-optimize.cc](), [src/nnet3/nnet-optimize.h]()

### Memory Optimization Techniques

1. **MoveSizingCommands**: Reorders matrix allocation and deallocation commands to minimize peak memory usage.

   ```mermaid
   graph LR
      A["Before: Allocate 1, Allocate 2, Use 1, Use 2, Deallocate 1, Deallocate 2"]
      B["After: Allocate 1, Use 1, Deallocate 1, Allocate 2, Use 2, Deallocate 2"]
      
      A --> B
   ```

2. **RemoveUnnecessaryZeroing**: Identifies matrices that don't need to be zeroed before use. This happens when the first operation on a matrix overwrites all its values.

3. **RemoveUnnecessaryAllocation**: Replaces patterns like "deallocate matrix A, allocate matrix B of same size" with a single "swap" operation, reusing memory.

   From [src/nnet3/nnet-optimize.cc:409-410]():
   ```
   dealloc_command.command_type = kNoOperation;
   alloc_command.command_type = kSwapMatrix;
   ```

Sources: [src/nnet3/nnet-optimize.cc:152-257](), [src/nnet3/nnet-optimize.cc:262-313](), [src/nnet3/nnet-optimize.cc:355-413]()

### Computational Optimization Techniques

1. **VariableMergingOptimization**: Merges variables that have non-overlapping lifetimes, reducing the total number of matrices needed.

2. **ConvertAdditionToAssignment**: Converts addition operations to assignment operations when adding to an uninitialized matrix, which is more efficient.

   From [src/nnet3/nnet-optimize.cc:462-469]():
   ```
   switch (c.command_type) {
     case kMatrixAdd: c.command_type = kMatrixCopy;
       break;
     case kAddRows: c.command_type = kCopyRows;
        break;
     case kAddRowsMulti: c.command_type = kCopyRowsMulti;
       break;
   }
   ```

Sources: [src/nnet3/nnet-optimize.cc:417-426](), [src/nnet3/nnet-optimize.cc:430-464]()

### Optimization Options

The `NnetOptimizeOptions` class provides control over which optimizations are applied:

| Option | Default | Description |
|--------|---------|-------------|
| optimize | true | Master switch for all optimizations |
| propagate_in_place | true | Allow in-place propagation |
| backprop_in_place | true | Allow in-place backpropagation |
| optimize_row_ops | true | Optimize operations of type *Row* |
| extend_matrices | true | Reduce memory requirements for TDNNs |
| convert_addition | true | Convert Add commands to Copy when possible |
| move_sizing_commands | true | Move matrix allocation to minimize memory |
| allocate_from_other | true | Allow reuse of deallocated matrices |

Sources: [src/nnet3/nnet-optimize.h:32-82](), [src/nnet3/nnet-optimize.h:84-147]()

## Component Integration with Computation Graph

Neural network components interface with the computation graph through a standardized API that determines what properties the component has and how it can be included in the graph.

```mermaid
classDiagram
    class Component {
        <<interface>>
        +int32 Properties()
        +void* Propagate(ComponentPrecomputedIndexes* indexes, CuMatrixBase<BaseFloat>& in, CuMatrixBase<BaseFloat>* out)
        +void Backprop(string debug_info, ComponentPrecomputedIndexes* indexes, CuMatrixBase<BaseFloat>& in_value, CuMatrixBase<BaseFloat>& out_value, CuMatrixBase<BaseFloat>& out_deriv, void* memo, Component* to_update, CuMatrixBase<BaseFloat>* in_deriv)
        +ComponentPrecomputedIndexes* PrecomputeIndexes(MiscComputationInfo misc_info, vector<Index> input_indexes, vector<Index> output_indexes, bool need_backprop)
    }
    
    class SimpleComponent {
        <<interface>>
        +int32 Properties()
        +void* Propagate(ComponentPrecomputedIndexes* indexes, CuMatrixBase<BaseFloat>& in, CuMatrixBase<BaseFloat>* out)
        +void Backprop(string debug_info, ComponentPrecomputedIndexes* indexes, CuMatrixBase<BaseFloat>& in_value, CuMatrixBase<BaseFloat>& out_value, CuMatrixBase<BaseFloat>& out_deriv, void* memo, Component* to_update, CuMatrixBase<BaseFloat>* in_deriv)
    }
    
    class SigmoidComponent {
        +void* Propagate(ComponentPrecomputedIndexes* indexes, CuMatrixBase<BaseFloat>& in, CuMatrixBase<BaseFloat>* out)
        +void Backprop(string debug_info, ComponentPrecomputedIndexes* indexes, CuMatrixBase<BaseFloat>& in_value, CuMatrixBase<BaseFloat>& out_value, CuMatrixBase<BaseFloat>& out_deriv, void* memo, Component* to_update, CuMatrixBase<BaseFloat>* in_deriv)
    }
    
    Component <|-- SimpleComponent
    SimpleComponent <|-- SigmoidComponent
```

### Component Properties and Optimization

Components can declare various properties that the optimization system uses to optimize the computation:

| Property | Description | Optimization Impact |
|----------|-------------|---------------------|
| kSimpleComponent | Row-wise operation, input dim = output dim | Enables simpler indexing |
| kPropagateInPlace | Input and output can be the same matrix | Reduces memory usage |
| kBackpropInPlace | Input and output derivatives can be the same | Reduces memory usage |
| kBackpropNeedsInput | Backprop needs access to forward-pass input | Affects memory management |
| kBackpropNeedsOutput | Backprop needs access to forward-pass output | Affects memory management |

Sources: [src/nnet3/nnet-component-itf.h:37-84](), [src/nnet3/nnet-simple-component.h:48-57](), [src/nnet3/nnet-simple-component.h:222-229]()

## Execution of Optimized Computations

After compilation and optimization, the `NnetComputation` is executed by the `NnetComputer` class:

```mermaid
sequenceDiagram
    participant R as Request
    participant C as Compiler
    participant O as Optimizer
    participant E as NnetComputer
    participant N as Neural Network
    
    R->>C: Create computation request
    C->>O: Generate initial computation
    O->>E: Provide optimized computation
    E->>N: Execute forward propagation
    Note over E,N: (If training mode)
    E->>N: Execute backward propagation
    N->>E: Return results
```

### Command Execution

The `NnetComputer` executes each command in the optimized computation:

1. **Matrix Operations**: Commands like `kMatrixCopy`, `kCopyRows` operate directly on matrices
2. **Component Operations**: `kPropagate` and `kBackprop` invoke component methods
3. **Memory Management**: `kAllocMatrix`, `kDeallocMatrix`, `kSwapMatrix` manage matrix memory

### Propagation and Backpropagation

Components receive their inputs and produce outputs through the standardized interface:

```cpp
void* Propagate(const ComponentPrecomputedIndexes *indexes,
               const CuMatrixBase<BaseFloat> &in,
               CuMatrixBase<BaseFloat> *out) const;

void Backprop(const std::string &debug_info,
              const ComponentPrecomputedIndexes *indexes,
              const CuMatrixBase<BaseFloat> &in_value,
              const CuMatrixBase<BaseFloat> &out_value,
              const CuMatrixBase<BaseFloat> &out_deriv,
              void *memo,
              Component *to_update,
              CuMatrixBase<BaseFloat> *in_deriv) const;
```

Sources: [src/nnet3/nnet-compute.cc](), [src/nnet3/nnet-component-itf.h:130-166]()

## Conclusion

The computation graph and optimization system in Kaldi's nnet3 framework provides a powerful infrastructure for efficient neural network computation. By representing computations at a fine-grained level with Cindexes, and applying sophisticated optimizations to the compiled computation, nnet3 can efficiently handle complex neural network architectures, especially recurrent networks.

The optimization system is particularly notable for its memory management techniques, which are critical for training large neural networks with limited GPU memory. By reordering operations, reusing matrices, and performing operations in-place where possible, the system significantly reduces peak memory usage.

Sources: [src/nnet3/nnet-optimize.cc](), [src/nnet3/nnet-optimize-utils.cc](), [src/nnet3/nnet-compile.cc](), [src/nnet3/nnet-computation-graph.cc]()

---

# Page: Training Framework

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/wsj/s5/steps/libs/common.py](egs/wsj/s5/steps/libs/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/common.py](egs/wsj/s5/steps/libs/nnet3/train/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py)
- [egs/wsj/s5/steps/nnet3/chain/train.py](egs/wsj/s5/steps/nnet3/chain/train.py)
- [egs/wsj/s5/steps/nnet3/train_dnn.py](egs/wsj/s5/steps/nnet3/train_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_dnn.py](egs/wsj/s5/steps/nnet3/train_raw_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_rnn.py](egs/wsj/s5/steps/nnet3/train_raw_rnn.py)
- [egs/wsj/s5/steps/nnet3/train_rnn.py](egs/wsj/s5/steps/nnet3/train_rnn.py)
- [src/chainbin/nnet3-chain-train.cc](src/chainbin/nnet3-chain-train.cc)
- [src/nnet3/nnet-chain-training.cc](src/nnet3/nnet-chain-training.cc)
- [src/nnet3/nnet-chain-training.h](src/nnet3/nnet-chain-training.h)
- [src/nnet3/nnet-common.cc](src/nnet3/nnet-common.cc)
- [src/nnet3/nnet-common.h](src/nnet3/nnet-common.h)
- [src/nnet3/nnet-compile-test.cc](src/nnet3/nnet-compile-test.cc)
- [src/nnet3/nnet-component-itf.cc](src/nnet3/nnet-component-itf.cc)
- [src/nnet3/nnet-component-itf.h](src/nnet3/nnet-component-itf.h)
- [src/nnet3/nnet-component-test.cc](src/nnet3/nnet-component-test.cc)
- [src/nnet3/nnet-general-component.cc](src/nnet3/nnet-general-component.cc)
- [src/nnet3/nnet-general-component.h](src/nnet3/nnet-general-component.h)
- [src/nnet3/nnet-parse-test.cc](src/nnet3/nnet-parse-test.cc)
- [src/nnet3/nnet-parse.cc](src/nnet3/nnet-parse.cc)
- [src/nnet3/nnet-parse.h](src/nnet3/nnet-parse.h)
- [src/nnet3/nnet-simple-component.cc](src/nnet3/nnet-simple-component.cc)
- [src/nnet3/nnet-simple-component.h](src/nnet3/nnet-simple-component.h)
- [src/nnet3/nnet-test-utils.cc](src/nnet3/nnet-test-utils.cc)
- [src/nnet3/nnet-test-utils.h](src/nnet3/nnet-test-utils.h)
- [src/nnet3/nnet-training.cc](src/nnet3/nnet-training.cc)
- [src/nnet3/nnet-training.h](src/nnet3/nnet-training.h)
- [src/nnet3/nnet-utils.cc](src/nnet3/nnet-utils.cc)
- [src/nnet3/nnet-utils.h](src/nnet3/nnet-utils.h)
- [src/nnet3bin/nnet3-am-copy.cc](src/nnet3bin/nnet3-am-copy.cc)

</details>



The Training Framework in Kaldi's nnet3 is a comprehensive system for training neural network acoustic models. It provides mechanisms for implementing stochastic gradient descent (SGD), handling different objective functions, and supporting various network architectures including feed-forward DNNs, RNNs, LSTMs, and chain models. This page describes the core components of the training framework and how they work together to train neural network models.

For information about neural network components, see [Neural Network Components](#3.1). For computation graph optimization, see [Computation Graph and Optimization](#3.2).

## Core Components

The nnet3 training framework consists of several key components that work together to implement neural network training:

```mermaid
classDiagram
    class Component {
        <<interface>>
        +Propagate()
        +Backprop()
        +Properties()
        +Read()/Write()
    }
    
    class UpdatableComponent {
        <<interface>>
        +Scale()
        +Add()
        +LearningRate()
        +SetAsGradient()
        +DotProduct()
    }
    
    class NnetTrainer {
        -Nnet* nnet_
        -Nnet* delta_nnet_
        -NnetComputation* computation_
        -NnetOptimizeOptions optimize_config_
        -NnetComputeOptions compute_config_
        +Train()
        +ProcessMinibatch()
        +PrintMaxChangeStats()
    }
    
    class NnetChainTrainer {
        -Nnet* nnet_
        -Nnet* delta_nnet_
        -ChainObjectiveInfo objf_info_
        -NnetOptimizeOptions optimize_config_
        -NnetComputeOptions compute_config_
        +Train()
        +ProcessMinibatch()
    }
    
    Component <|-- UpdatableComponent
    NnetTrainer --> UpdatableComponent : updates
    NnetChainTrainer --> UpdatableComponent : updates
```

### Trainer Classes

The training framework provides different trainer classes for different training objectives:

1. **NnetTrainer**: Handles standard frame-level objectives like cross-entropy
2. **NnetChainTrainer**: Handles sequence-level objectives using the chain model

Both trainers implement the core SGD algorithm with enhancements like momentum, gradient clipping, and parameter shrinkage.

Sources: [src/nnet3/nnet-training.h:1-16](). [src/nnet3/nnet-training.cc:27-50](). [src/nnet3/nnet-chain-training.cc:27-38]().

### Component Interface

All neural network components implement the `Component` interface, which provides methods for forward and backward propagation:

```mermaid
classDiagram
    class Component {
        <<interface>>
        +Propagate()*
        +Backprop()*
        +Properties()*
        +Copy()*
        +InputDim()*
        +OutputDim()*
    }
    
    class UpdatableComponent {
        -BaseFloat learning_rate_
        -BaseFloat learning_rate_factor_
        -BaseFloat l2_regularize_
        -bool is_gradient_
        -BaseFloat max_change_
        +Scale()
        +Add()
        +SetLearningRate()
        +DotProduct()
    }
    
    class NonlinearComponent {
        -CuVector~BaseFloat~ value_sum_
        -CuVector~BaseFloat~ deriv_sum_
        -BaseFloat count_
        +StoreStats()
        +ZeroStats()
    }
    
    class AffineComponent {
        -CuMatrix~BaseFloat~ linear_params_
        -CuVector~BaseFloat~ bias_params_
        +Update()
        +SetParams()
    }
    
    Component <|-- UpdatableComponent
    Component <|-- NonlinearComponent
    UpdatableComponent <|-- AffineComponent
```

Components have properties that determine their behavior during training, such as:
- `kSimpleComponent`: Component that maps each row of input to each row of output
- `kUpdatableComponent`: Component with parameters that can be updated
- `kPropagateInPlace`: Component that can do propagation in-place
- `kBackpropNeedsInput`: Backprop operation needs access to forward-pass input
- `kBackpropNeedsOutput`: Backprop operation needs access to forward-pass output

Sources: [src/nnet3/nnet-component-itf.h:37-85](). [src/nnet3/nnet-component-itf.h:113-157](). [src/nnet3/nnet-simple-component.h:47-85]().

### Updatable Components

Components that have trainable parameters implement the `UpdatableComponent` interface, which provides methods for parameter updates:

- `Scale()`: Scale parameters by a constant
- `Add()`: Add parameters from another component
- `SetLearningRate()`: Set the learning rate for this component
- `SetAsGradient()`: Mark this component as a gradient (for model averaging)
- `DotProduct()`: Compute dot product with another component (for diagnostics)

For example, `AffineComponent` implements the `UpdatableComponent` interface for a fully connected layer.

Sources: [src/nnet3/nnet-component-itf.h:228-304](). [src/nnet3/nnet-simple-component.h:406-470]().

## Training Process

The neural network training process involves several steps:

```mermaid
flowchart TD
    subgraph "Initialization"
        Init["Initialize model\nfrom config or input model"]
        Cache["Read computation cache\nif provided"]
    end
    
    subgraph "Training Loop"
        GetEgs["Get minibatch of examples"]
        Forward["Forward propagation\nCompute objective"]
        Backward["Backward propagation\nCompute gradients"]
        Update["Update parameters\nApply learning rate, momentum"]
        Shrink["Apply parameter shrinkage\n(for RNNs)"]
        Diagnostics["Compute diagnostics\nEvery N iterations"]
        
        GetEgs --> Forward
        Forward --> Backward
        Backward --> Update
        Update --> Shrink
        Shrink --> Diagnostics
        Diagnostics --> GetEgs
    end
    
    subgraph "Model Combination"
        CombineModels["Combine models from\ndifferent iterations"]
        FinalModel["Produce final model"]
    end
    
    Init --> Cache
    Cache --> GetEgs
    Diagnostics -.-> CombineModels
    CombineModels --> FinalModel
```

### Initialization

The training process begins with initializing the neural network model, either from a configuration file or by loading a pre-trained model. The initialization process:

1. Sets up the neural network architecture
2. Initializes model parameters
3. Sets learning rates and other hyperparameters
4. Prepares computation graphs for efficient training

Sources: [egs/wsj/s5/steps/nnet3/train_rnn.py:282-304](). [egs/wsj/s5/steps/nnet3/train_dnn.py:249-266]().

### SGD Iterations

The core of the training process is running SGD iterations:

1. **Example selection**: Each iteration processes a mini-batch of examples
2. **Forward propagation**: Compute activations through the network
3. **Objective computation**: Calculate the loss function (e.g., cross-entropy)
4. **Backward propagation**: Compute gradients by backpropagating through the network
5. **Parameter updates**: Update model parameters using gradients, momentum, and learning rate
6. **Gradient clipping**: Limit the size of parameter updates to prevent instability
7. **Diagnostics**: Periodically compute objective value on held-out data

Sources: [src/nnet3/nnet-training.cc:133-193](). [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py:174-215]().

### Model Combination

At the end of training, models from different iterations may be combined to produce a better final model:

1. Average parameters across models (simple averaging)
2. Optimize combination weights to minimize objective on held-out data
3. Produce a final model with better generalization performance

Sources: [egs/wsj/s5/steps/nnet3/train_rnn.py:587-605](). [egs/wsj/s5/steps/nnet3/train_dnn.py:428-433]().

## Optimization Techniques

The training framework supports various optimization techniques to improve training speed and model performance:

### Momentum

Momentum helps accelerate SGD in relevant directions and dampens oscillations:

```
delta_params = momentum * prev_delta_params - learning_rate * gradient
parameters += delta_params
```

The momentum parameter (typically 0.9 for DNNs, 0.5 for RNNs) is specified in the training configuration.

Sources: [src/nnet3/nnet-training.cc:170-178](). [egs/wsj/s5/steps/nnet3/train_rnn.py:97-101]().

### Learning Rate Scheduling

Learning rates are scheduled to decrease over time:

1. Start with a higher initial learning rate
2. Gradually decrease the learning rate as training progresses
3. Final learning rate is typically much smaller than the initial rate

This helps converge to a better minimum by taking larger steps initially and smaller steps as we get closer to the minimum.

Sources: [egs/wsj/s5/steps/nnet3/train_dnn.py:141-148](). [egs/wsj/s5/steps/nnet3/train_rnn.py:97-101]().

### Shrinkage for RNNs

RNN training includes a unique step called "shrinkage":

1. Monitor the saturation of nonlinearities (sigmoid, tanh) in the network
2. If the saturation exceeds a threshold, scale parameters by a shrink factor (typically 0.99)
3. This helps prevent unstable gradient flow in recurrent connections

This is particularly important for preventing gradient instability in RNNs and LSTMs.

Sources: [egs/wsj/s5/steps/nnet3/train_rnn.py:102-118](). [src/nnet3/nnet-training.cc:180-185]().

### Backstitch Training

Backstitch is an advanced training technique that:

1. Takes a step in the opposite direction of the gradient
2. Then takes a larger step in the gradient direction
3. This helps improve generalization by encouraging the model to be robust to small perturbations

Backstitch is controlled by parameters like `backstitch_training_scale` and `backstitch_training_interval`.

Sources: [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py:144-147](). [egs/wsj/s5/steps/nnet3/train_dnn.py:380-384]().

## Objective Functions

The training framework supports different objective functions:

### Frame-level Objectives

Frame-level objectives compute losses for each frame independently:

1. **Cross-entropy**: Used for classification tasks, measures the difference between predicted and target distributions
2. **Mean Squared Error (MSE)**: Used for regression tasks, measures the squared difference between predictions and targets

These objectives are typically used for standard acoustic model training with frame-level alignments.

Sources: [src/nnet3/nnet-training.cc:133-193](). [egs/wsj/s5/steps/nnet3/train_dnn.py:380-384]().

### Sequence-level Objectives (Chain)

Sequence-level objectives optimize the model at the sequence level:

1. **Chain objective**: Implements lattice-free MMI, maximizing the probability of the correct sequence while minimizing the probability of all possible sequences
2. **Combines cross-entropy regularization**: Adds a cross-entropy term to the sequence objective for stabilization

Chain objectives generally lead to better performance but require more careful training.

Sources: [src/nnet3/nnet-chain-training.cc:78-113](). [egs/wsj/s5/steps/nnet3/chain/train.py:80-96]().

## Training Scripts

The nnet3 training framework provides different scripts for training different types of models:

### DNN Training

`train_dnn.py` handles training of feed-forward DNNs:
- Uses frame-level examples (each example typically contains 8 frames)
- Supports dropout and batch normalization
- Simpler training process without special handling of temporal dependencies

Sources: [egs/wsj/s5/steps/nnet3/train_dnn.py:167-193](). [egs/wsj/s5/steps/nnet3/train_dnn.py:380-384]().

### RNN Training

`train_rnn.py` handles training of RNNs, including LSTMs:
- Uses chunk-level examples (each example contains ~20 consecutive frames)
- Implements shrinkage to deal with saturation
- Handles truncated backpropagation through time
- Includes deriv-truncation to prevent gradient explosion

Sources: [egs/wsj/s5/steps/nnet3/train_rnn.py:224-270](). [egs/wsj/s5/steps/nnet3/train_rnn.py:127-134]().

### Chain Model Training

`train.py` in the chain directory handles training of chain models:
- Creates denominator graphs for sequence-level objectives
- Supports xent regularization to stabilize training
- Uses specialized example preparation for discriminative training

Sources: [egs/wsj/s5/steps/nnet3/chain/train.py:222-270](). [egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py:25-62]().

## Example Training Workflow

Here's a typical workflow for training a neural network model in Kaldi:

```mermaid
flowchart TB
    subgraph "Data Preparation"
        Alignments["Generate alignments\nusing existing model"]
        Features["Extract features\n(MFCC, PLP, Pitch)"]
        iVectors["Extract iVectors\n(if used)"]
    end
    
    subgraph "Network Initialization"
        Config["Create network config\n(e.g., TDNN, LSTM)"]
        Init["Initialize network\nfrom config"]
    end
    
    subgraph "Example Generation"
        GenEgs["Generate training examples\nwith appropriate context"]
        ShuffleEgs["Shuffle examples\nfor better convergence"]
    end
    
    subgraph "Training Loop"
        direction LR
        Train["Train network with SGD\n(multiple iterations)"]
        Diagnostics["Compute diagnostics\n(obj, accuracy)"]
        Validate["Validate on held-out data"]
        Combine["Combine models\nfrom different iterations"]
    end
    
    subgraph "Evaluation"
        Decode["Decode test data\nwith trained model"]
        WER["Compute Word Error Rate"]
    end
    
    Alignments --> GenEgs
    Features --> GenEgs
    iVectors --> GenEgs
    
    Config --> Init
    
    GenEgs --> ShuffleEgs
    ShuffleEgs --> Train
    
    Init --> Train
    Train --> Diagnostics
    Diagnostics --> Validate
    Validate --> Train
    Train --> Combine
    
    Combine --> Decode
    Decode --> WER
```

Sources: [egs/wsj/s5/steps/nnet3/train_dnn.py:249-442](). [egs/wsj/s5/steps/nnet3/train_rnn.py:274-610](). [egs/wsj/s5/steps/nnet3/chain/train.py:272-533]().

## Implementation Details

### Component Updates

The core of the training framework is the parameter update mechanism. For updatable components, the process works like this:

```mermaid
flowchart TD
    subgraph "Backpropagation"
        ComputeGrad["Compute gradients\nthrough backprop"]
        ClipGrad["Clip gradients if\nthey exceed threshold"]
    end
    
    subgraph "Parameter Update"
        Momentum["Apply momentum\nto previous update"]
        ScaleGrad["Scale gradient by\nlearning rate"]
        UpdateParams["Update component\nparameters"]
    end
    
    subgraph "Regularization"
        L2Reg["Apply L2 regularization\nif configured"]
        Shrinkage["Apply parameter shrinkage\n(for RNNs)"]
    end
    
    ComputeGrad --> ClipGrad
    ClipGrad --> Momentum
    Momentum --> ScaleGrad
    ScaleGrad --> UpdateParams
    UpdateParams --> L2Reg
    L2Reg --> Shrinkage
```

The actual update is implemented in `UpdatableComponent::Update()` and specialized for each component type.

Sources: [src/nnet3/nnet-component-itf.h:228-304](). [src/nnet3/nnet-training.cc:170-193](). [src/nnet3/nnet-simple-component.cc:476-487]().

### Trainer Implementation

The `NnetTrainer` class handles the core training loop:

1. `Train()`: Main entry point for training
2. `ProcessMinibatch()`: Processes one minibatch of examples
3. `ComputeObjectiveFunction()`: Computes the objective function
4. `ComputeGradient()`: Computes gradients for parameter updates
5. `UpdateParamsWithMaxChange()`: Updates parameters with gradient clipping

Similar methods exist in `NnetChainTrainer` for chain model training.

Sources: [src/nnet3/nnet-training.cc:133-193](). [src/nnet3/nnet-chain-training.cc:78-113]().

## Python Training Scripts

The Python training scripts coordinate the training process by:

1. Setting up the neural network configuration
2. Preparing examples for training
3. Launching training jobs in parallel
4. Combining models from different iterations
5. Computing diagnostics and monitoring progress

The scripts handle the various hyperparameters and configuration options, making it easier to train different types of models.

Sources: [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py:28-67](). [egs/wsj/s5/steps/libs/nnet3/train/common.py:107-152]().

In summary, the nnet3 training framework provides a flexible and powerful system for training different types of neural network acoustic models with various objective functions and optimization techniques.

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cudafeat/feature-online-cmvn-cuda.cu](src/cudafeat/feature-online-cmvn-cuda.cu)
- [src/cudamatrix/cu-allocator.cc](src/cudamatrix/cu-allocator.cc)
- [src/cudamatrix/cu-allocator.h](src/cudamatrix/cu-allocator.h)
- [src/cudamatrix/cu-array-test.cc](src/cudamatrix/cu-array-test.cc)
- [src/cudamatrix/cu-array.h](src/cudamatrix/cu-array.h)
- [src/cudamatrix/cu-block-matrix-test.cc](src/cudamatrix/cu-block-matrix-test.cc)
- [src/cudamatrix/cu-block-matrix.cc](src/cudamatrix/cu-block-matrix.cc)
- [src/cudamatrix/cu-common.cc](src/cudamatrix/cu-common.cc)
- [src/cudamatrix/cu-common.h](src/cudamatrix/cu-common.h)
- [src/cudamatrix/cu-compressed-matrix.cc](src/cudamatrix/cu-compressed-matrix.cc)
- [src/cudamatrix/cu-device-test.cc](src/cudamatrix/cu-device-test.cc)
- [src/cudamatrix/cu-device.cc](src/cudamatrix/cu-device.cc)
- [src/cudamatrix/cu-device.h](src/cudamatrix/cu-device.h)
- [src/cudamatrix/cu-kernels-ansi.h](src/cudamatrix/cu-kernels-ansi.h)
- [src/cudamatrix/cu-kernels.cu](src/cudamatrix/cu-kernels.cu)
- [src/cudamatrix/cu-kernels.h](src/cudamatrix/cu-kernels.h)
- [src/cudamatrix/cu-math-test.cc](src/cudamatrix/cu-math-test.cc)
- [src/cudamatrix/cu-math.cc](src/cudamatrix/cu-math.cc)
- [src/cudamatrix/cu-math.h](src/cudamatrix/cu-math.h)
- [src/cudamatrix/cu-matrix-inl.h](src/cudamatrix/cu-matrix-inl.h)
- [src/cudamatrix/cu-matrix-speed-test.cc](src/cudamatrix/cu-matrix-speed-test.cc)
- [src/cudamatrix/cu-matrix-test.cc](src/cudamatrix/cu-matrix-test.cc)
- [src/cudamatrix/cu-matrix.cc](src/cudamatrix/cu-matrix.cc)
- [src/cudamatrix/cu-matrix.h](src/cudamatrix/cu-matrix.h)
- [src/cudamatrix/cu-packed-matrix-test.cc](src/cudamatrix/cu-packed-matrix-test.cc)
- [src/cudamatrix/cu-packed-matrix.cc](src/cudamatrix/cu-packed-matrix.cc)
- [src/cudamatrix/cu-sp-matrix-speed-test.cc](src/cudamatrix/cu-sp-matrix-speed-test.cc)
- [src/cudamatrix/cu-sp-matrix-test.cc](src/cudamatrix/cu-sp-matrix-test.cc)
- [src/cudamatrix/cu-sp-matrix.cc](src/cudamatrix/cu-sp-matrix.cc)
- [src/cudamatrix/cu-sp-matrix.h](src/cudamatrix/cu-sp-matrix.h)
- [src/cudamatrix/cu-sparse-matrix.cc](src/cudamatrix/cu-sparse-matrix.cc)
- [src/cudamatrix/cu-tp-matrix-test.cc](src/cudamatrix/cu-tp-matrix-test.cc)
- [src/cudamatrix/cu-tp-matrix.cc](src/cudamatrix/cu-tp-matrix.cc)
- [src/cudamatrix/cu-tp-matrix.h](src/cudamatrix/cu-tp-matrix.h)
- [src/cudamatrix/cu-vector-speed-test.cc](src/cudamatrix/cu-vector-speed-test.cc)
- [src/cudamatrix/cu-vector-test.cc](src/cudamatrix/cu-vector-test.cc)
- [src/cudamatrix/cu-vector.cc](src/cudamatrix/cu-vector.cc)
- [src/cudamatrix/cu-vector.h](src/cudamatrix/cu-vector.h)
- [src/cudamatrix/cublas-wrappers.h](src/cudamatrix/cublas-wrappers.h)
- [src/hip/hipify.h](src/hip/hipify.h)
- [src/makefiles/hip_64bit.mk](src/makefiles/hip_64bit.mk)
- [src/matrix/cblas-wrappers.h](src/matrix/cblas-wrappers.h)
- [src/matrix/kaldi-matrix.cc](src/matrix/kaldi-matrix.cc)
- [src/matrix/kaldi-matrix.h](src/matrix/kaldi-matrix.h)
- [src/matrix/kaldi-vector.cc](src/matrix/kaldi-vector.cc)
- [src/matrix/kaldi-vector.h](src/matrix/kaldi-vector.h)
- [src/matrix/matrix-lib-test.cc](src/matrix/matrix-lib-test.cc)
- [src/matrix/optimization.cc](src/matrix/optimization.cc)
- [src/matrix/optimization.h](src/matrix/optimization.h)
- [src/matrix/packed-matrix.cc](src/matrix/packed-matrix.cc)
- [src/matrix/packed-matrix.h](src/matrix/packed-matrix.h)
- [src/matrix/qr.cc](src/matrix/qr.cc)
- [src/matrix/sp-matrix-inl.h](src/matrix/sp-matrix-inl.h)
- [src/matrix/sp-matrix.cc](src/matrix/sp-matrix.cc)
- [src/matrix/sp-matrix.h](src/matrix/sp-matrix.h)
- [src/matrix/tp-matrix.cc](src/matrix/tp-matrix.cc)
- [src/nnet2/nnet-component-test.cc](src/nnet2/nnet-component-test.cc)
- [src/nnet2/nnet-component.cc](src/nnet2/nnet-component.cc)
- [src/nnet2/nnet-component.h](src/nnet2/nnet-component.h)

</details>



This document provides an overview of the GPU acceleration infrastructure in Kaldi, which enables significant performance improvements for computationally intensive operations, particularly for neural network training and decoding. The GPU acceleration system in Kaldi primarily uses NVIDIA's CUDA platform, with support for HIP (AMD's Heterogeneous-Compute Interface for Portability) as well.

For information about specific neural network implementations that benefit from this acceleration, see [Neural Network Framework](#3).

## Architecture Overview

The GPU acceleration in Kaldi is built around several key components that work together to provide efficient GPU-based computation while maintaining compatibility with CPU-only environments.

```mermaid
flowchart TB
    subgraph "CUDA Memory Management"
        CuDevice["CuDevice Singleton"] --> CuAllocator["CuAllocator (Memory Cache)"]
        CuDevice --> ThreadLocal["Thread-Local CUDA Handles"]
        CuAllocator --> CudaMalloc["CUDA Memory Management"]
    end
    
    subgraph "Matrix Operations"
        CuMatrixBase["CuMatrixBase (Abstract Base)"]
        CuMatrix["CuMatrix"]
        CuVector["CuVector"]
        
        CuMatrixBase --> CuMatrix
        CuMatrixBase --> CuVector
        
        CuMatrix --> CUDAKernels["CUDA Kernels"]
        CuVector --> CUDAKernels
        
        CuMatrix --> CUBLASWrappers["cuBLAS API Wrappers"]
        CuMatrix --> CUSPARSEWrappers["cuSPARSE API Wrappers"]
    end
    
    subgraph "CPU Fallback"
        CPUMatrix["Matrix Operations"]
        CPUWrappers["BLAS Wrappers"]
        
        CPUMatrix --> CPUWrappers
    end
    
    CuDevice --> |"CUDA available?"| CuMatrix
    CuDevice -->|"No CUDA"| CPUMatrix
    NnetComponent["Neural Network Components"] --> CuMatrix
```

Sources:
- [src/cudamatrix/cu-device.cc]()
- [src/cudamatrix/cu-matrix.cc]()
- [src/cudamatrix/cu-kernels.cu]()
- [src/cudamatrix/cu-common.h]()

### Key Components

The GPU acceleration system consists of several primary components:

1. **CuDevice**: A singleton class that manages GPU device selection, initialization, and handles to CUDA libraries
2. **CuMatrix/CuVector**: GPU-accelerated matrix and vector classes 
3. **CUDA Kernels**: Custom CUDA implementations of matrix operations
4. **Memory Management**: Efficient allocation and caching of GPU memory
5. **Fallback Mechanism**: Automatic fallback to CPU implementations when GPU is unavailable

Sources:
- [src/cudamatrix/cu-device.h]()
- [src/cudamatrix/cu-matrix.h]()
- [src/cudamatrix/cu-kernels.h]()

## Device Management

The `CuDevice` class is responsible for managing the GPU device, including selection, initialization, and providing access to CUDA libraries.

```mermaid
classDiagram
    class CuDevice {
        -static int32 device_id_
        -static bool multi_threaded_
        -static unordered_map~string,double~ profile_map_
        -static int64 free_memory_at_startup_
        -static cudaDeviceProp properties_
        -thread_local static CuDevice this_thread_device_
        +static CuDevice& Instantiate()
        +bool Enabled()
        +void SelectGpuId(std::string use_gpu)
        +void AllowMultithreading()
        +void FinalizeActiveGpu()
        +cublasHandle_t GetCublasHandle()
        +cusparseHandle_t GetCusparseHandle()
        +curandGenerator_t GetCurandHandle()
        +void Free(void* ptr)
        +void* Malloc(size_t size)
        +void SynchronizeGpu()
        +void PrintProfile()
    }
```

Sources:
- [src/cudamatrix/cu-device.h:72-192]()
- [src/cudamatrix/cu-device.cc]()

### Device Selection

Device selection logic handles different scenarios:

- **"yes"**: Requires a GPU, will throw an error if none is available
- **"optional"**: Will use a GPU if available, falls back to CPU if not
- **"no"**: Explicitly runs on CPU
- **"wait"**: Will wait until a GPU becomes available

The selection process prioritizes GPUs with the most free memory to ensure optimal performance.

Sources:
- [src/cudamatrix/cu-device.cc:166-278]()

### Initialization Sequence

The initialization process:

1. Gets the number of available CUDA devices
2. Attempts to create a CUDA context for a selected device
3. Initializes handles for cuBLAS, cuSPARSE, cuRAND, and cuSOLVER (if available)
4. Sets up tensor cores if supported and requested
5. Seeds the random number generator
6. Logs information about the selected device

Sources:
- [src/cudamatrix/cu-device.cc:90-164]()
- [src/cudamatrix/cu-device.cc:281-354]()

## Matrix Operations

The GPU-accelerated matrix operations are implemented through the `CuMatrix` and `CuVector` classes, which provide GPU-accelerated versions of the CPU `Matrix` and `Vector` classes.

```mermaid
classDiagram
    class MatrixBase~Real~ {
        #Real* data_
        #MatrixIndexT num_rows_
        #MatrixIndexT num_cols_
        #MatrixIndexT stride_
    }
    
    class CuMatrixBase~Real~ {
        #Real* data_
        #MatrixIndexT num_rows_
        #MatrixIndexT num_cols_
        #MatrixIndexT stride_
        +void AddMatMat(...)
        +void CopyFromMat(...)
        +void AddDiagVecMat(...)
        +void Sigmoid(...)
        +void Tanh(...)
        +void Scale(Real value)
        +void SetZero()
    }
    
    class CuMatrix~Real~ {
        +CuMatrix()
        +CuMatrix(MatrixIndexT r, MatrixIndexT c)
        +void Resize(MatrixIndexT r, MatrixIndexT c)
        +void Destroy()
        +void Swap(CuMatrix<Real> *mat)
    }
    
    CuMatrixBase~Real~ <|-- CuMatrix~Real~
```

Sources:
- [src/cudamatrix/cu-matrix.h:79-1062]()
- [src/cudamatrix/cu-matrix.cc]()

### Operation Flow

When a matrix operation is called:

1. Check if CUDA is available and enabled
2. If yes, perform the operation on the GPU using CUDA kernels or cuBLAS calls
3. If no, fall back to the CPU implementation

Example for matrix multiplication from [src/cudamatrix/cu-matrix.cc]:

```cpp
template<typename Real>
void CuMatrixBase<Real>::AddMatMat(const Real alpha,
                                   const CuMatrixBase<Real>& A,
                                   MatrixTransposeType transA,
                                   const CuMatrixBase<Real>& B,
                                   MatrixTransposeType transB,
                                   const Real beta) {
#if HAVE_CUDA == 1
  if (CuDevice::Instantiate().Enabled()) {
    // GPU implementation using cublas
    // ...
  } else
#endif
  {
    // CPU implementation
    Mat().AddMatMat(alpha, A.Mat(), transA, B.Mat(), transB, beta);
  }
}
```

Sources:
- [src/cudamatrix/cu-matrix.cc:170-185]()
- [src/cudamatrix/cu-kernels.cu]()

### CUDA Kernels

Custom CUDA kernels implement operations not efficiently handled by standard CUDA libraries. These kernels are in the `cu-kernels.cu` file and wrapped by C++ template functions in `cu-kernels.h`.

The kernels implement functionality such as:
- Element-wise operations (add, scale, sigmoid, etc.)
- Specialized matrix operations (add diagonal, multiply by diagonal, etc.)
- Reduction operations (sum, trace, etc.)

Sources:
- [src/cudamatrix/cu-kernels.cu:50-1002]()
- [src/cudamatrix/cu-kernels.h:41-205]()

## Memory Management

Efficient memory management is critical for GPU performance. Kaldi uses a sophisticated memory management system with caching to reduce the overhead of frequent allocations.

### Memory Allocation

The `CuDevice` class provides methods for memory allocation:
- `Malloc`: Allocates memory on the GPU
- `MallocPitch`: Allocates pitched memory for 2D arrays
- `Free`: Frees allocated memory

These methods use a memory caching system to avoid frequent calls to `cudaMalloc` and `cudaFree`, which can be expensive.

Sources:
- [src/cudamatrix/cu-device.cc]()
- [src/cudamatrix/cu-allocator.cc]()

### Thread Safety

The GPU acceleration system in Kaldi is designed to be thread-safe, with each thread having its own CUDA stream and device context. This allows multiple threads to use the GPU concurrently.

```mermaid
flowchart TB
    MainThread["Main Application Thread"] --> Initialize["Initialize CuDevice"]
    Initialize --> SelectGPU["Select GPU Device"]
    
    subgraph "Thread 1"
        Thread1["Worker Thread 1"] --> Instance1["Get CuDevice Instance"]
        Instance1 --> Stream1["Use Thread-Local CUDA Stream"]
        Stream1 --> Operation1["Perform Matrix Operations"]
    end
    
    subgraph "Thread 2"
        Thread2["Worker Thread 2"] --> Instance2["Get CuDevice Instance"]
        Instance2 --> Stream2["Use Thread-Local CUDA Stream"]
        Stream2 --> Operation2["Perform Matrix Operations"]
    end
    
    SelectGPU --> Thread1
    SelectGPU --> Thread2
```

Sources:
- [src/cudamatrix/cu-device.h:634]()
- [src/cudamatrix/cu-device.cc:91-115]()

## Performance Profiling

Kaldi includes built-in profiling capabilities to help identify bottlenecks in GPU operations.

### Profiling Features

- `AccuProfile`: Records time spent in GPU operations
- `PrintProfile`: Outputs profiling information
- `PrintMemoryUsage`: Outputs GPU memory usage information

Example profiling output:
```
[cudevice profile]
AddMatMat   0.352s
Sigmoid     0.210s
Scale       0.088s
Total GPU time: 0.650s
```

Sources:
- [src/cudamatrix/cu-device.cc:527-577]()

## Integration with Neural Networks

The GPU acceleration system is particularly important for neural network training and decoding, which involve intensive matrix operations. The neural network components in Kaldi use `CuMatrix` and `CuVector` for their computations.

### Neural Network Component Integration

Neural network components use the GPU-accelerated matrix operations for:
- Forward propagation
- Backward propagation
- Parameter updates

This provides significant speedups for training and decoding neural networks.

Sources:
- [src/nnet2/nnet-component.h]()
- [src/nnet2/nnet-component.cc]()

## Advanced Features

### Tensor Core Support

For newer NVIDIA GPUs with Tensor Cores, Kaldi includes support for these accelerated operations:

```cpp
#if CUDA_VERSION >= 11000
    cublas_compute_type_ = CUBLAS_COMPUTE_32F;
    cublas_gemm_algo_ = CUBLAS_GEMM_DEFAULT;
    // Enable tensor cores in CUBLAS
    if ((properties_.major >= 8) && (device_options_.use_tf32_compute)) {
      // Use TF32 compute for Ampere Tensor Cores
      cublas_compute_type_ = CUBLAS_COMPUTE_32F_FAST_TF32;
      cublas_gemm_algo_ = CUBLAS_GEMM_DEFAULT_TENSOR_OP;
    }
    if (device_options_.use_tensor_cores) {
      // Use FP16 compute for pre-Ampere Tensor Cores
      cublas_compute_type_ = CUBLAS_COMPUTE_32F_FAST_16F;
      cublas_gemm_algo_ = CUBLAS_GEMM_DEFAULT_TENSOR_OP;
    }
#endif
```

Sources:
- [src/cudamatrix/cu-device.cc:310-324]()

### HIP Support

Kaldi includes support for AMD GPUs through the HIP platform, which allows the same code to run on both NVIDIA and AMD hardware. This is conditional on the __IS_HIP_COMPILE__ flag.

Sources:
- [src/cudamatrix/cu-common.h:34-42]()
- [src/cudamatrix/cu-device.cc:26-36]()

## Best Practices and Troubleshooting

### GPU Usage Best Practices

1. **Batch Processing**: Process data in batches to maximize GPU utilization
2. **Minimize Host-Device Transfers**: Avoid frequent transfers between CPU and GPU
3. **Use Appropriate Matrix Dimensions**: Dimensions that are multiples of warp size (32) often perform better
4. **Compute Exclusive Mode**: When possible, run in compute-exclusive mode for best performance

### Troubleshooting

Common issues and solutions:
- **No CUDA GPU detected**: Ensure CUDA drivers are installed and GPU is recognized
- **Out of memory errors**: Reduce batch sizes or model size
- **Performance issues**: Use profiling to identify bottlenecks

Sources:
- [src/cudamatrix/cu-device.cc:187-194]()
- [src/cudamatrix/cu-device.cc:249-255]()

## Conclusion

The GPU acceleration system in Kaldi provides significant performance improvements for computationally intensive operations, particularly for neural network training and decoding. It is designed to be flexible, thread-safe, and to gracefully fall back to CPU implementations when GPU is unavailable.

---

# Page: CUDA Matrix Operations

# CUDA Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cudamatrix/Makefile](src/cudamatrix/Makefile)
- [src/cudamatrix/cu-array-test.cc](src/cudamatrix/cu-array-test.cc)
- [src/cudamatrix/cu-array.h](src/cudamatrix/cu-array.h)
- [src/cudamatrix/cu-block-matrix-test.cc](src/cudamatrix/cu-block-matrix-test.cc)
- [src/cudamatrix/cu-device-test.cc](src/cudamatrix/cu-device-test.cc)
- [src/cudamatrix/cu-kernels-ansi.h](src/cudamatrix/cu-kernels-ansi.h)
- [src/cudamatrix/cu-kernels.cu](src/cudamatrix/cu-kernels.cu)
- [src/cudamatrix/cu-kernels.h](src/cudamatrix/cu-kernels.h)
- [src/cudamatrix/cu-math-test.cc](src/cudamatrix/cu-math-test.cc)
- [src/cudamatrix/cu-math.cc](src/cudamatrix/cu-math.cc)
- [src/cudamatrix/cu-math.h](src/cudamatrix/cu-math.h)
- [src/cudamatrix/cu-matrix-inl.h](src/cudamatrix/cu-matrix-inl.h)
- [src/cudamatrix/cu-matrix-speed-test.cc](src/cudamatrix/cu-matrix-speed-test.cc)
- [src/cudamatrix/cu-matrix-test.cc](src/cudamatrix/cu-matrix-test.cc)
- [src/cudamatrix/cu-matrix.cc](src/cudamatrix/cu-matrix.cc)
- [src/cudamatrix/cu-matrix.h](src/cudamatrix/cu-matrix.h)
- [src/cudamatrix/cu-packed-matrix-test.cc](src/cudamatrix/cu-packed-matrix-test.cc)
- [src/cudamatrix/cu-sp-matrix-speed-test.cc](src/cudamatrix/cu-sp-matrix-speed-test.cc)
- [src/cudamatrix/cu-sp-matrix-test.cc](src/cudamatrix/cu-sp-matrix-test.cc)
- [src/cudamatrix/cu-sp-matrix.h](src/cudamatrix/cu-sp-matrix.h)
- [src/cudamatrix/cu-tp-matrix-test.cc](src/cudamatrix/cu-tp-matrix-test.cc)
- [src/cudamatrix/cu-tp-matrix.h](src/cudamatrix/cu-tp-matrix.h)
- [src/cudamatrix/cu-vector-speed-test.cc](src/cudamatrix/cu-vector-speed-test.cc)
- [src/cudamatrix/cu-vector-test.cc](src/cudamatrix/cu-vector-test.cc)
- [src/cudamatrix/cu-vector.cc](src/cudamatrix/cu-vector.cc)
- [src/cudamatrix/cu-vector.h](src/cudamatrix/cu-vector.h)
- [src/matrix/cblas-wrappers.h](src/matrix/cblas-wrappers.h)
- [src/matrix/kaldi-matrix.cc](src/matrix/kaldi-matrix.cc)
- [src/matrix/kaldi-matrix.h](src/matrix/kaldi-matrix.h)
- [src/matrix/kaldi-vector.cc](src/matrix/kaldi-vector.cc)
- [src/matrix/kaldi-vector.h](src/matrix/kaldi-vector.h)
- [src/matrix/matrix-lib-test.cc](src/matrix/matrix-lib-test.cc)
- [src/matrix/optimization.cc](src/matrix/optimization.cc)
- [src/matrix/optimization.h](src/matrix/optimization.h)
- [src/matrix/packed-matrix.cc](src/matrix/packed-matrix.cc)
- [src/matrix/packed-matrix.h](src/matrix/packed-matrix.h)
- [src/matrix/qr.cc](src/matrix/qr.cc)
- [src/matrix/sp-matrix-inl.h](src/matrix/sp-matrix-inl.h)
- [src/matrix/sp-matrix.cc](src/matrix/sp-matrix.cc)
- [src/matrix/sp-matrix.h](src/matrix/sp-matrix.h)
- [src/matrix/tp-matrix.cc](src/matrix/tp-matrix.cc)
- [src/nnet/Makefile](src/nnet/Makefile)
- [src/nnet/nnet-activation.h](src/nnet/nnet-activation.h)
- [src/nnet/nnet-affine-transform.h](src/nnet/nnet-affine-transform.h)
- [src/nnet/nnet-average-pooling-component.h](src/nnet/nnet-average-pooling-component.h)
- [src/nnet/nnet-component-test.cc](src/nnet/nnet-component-test.cc)
- [src/nnet/nnet-component.cc](src/nnet/nnet-component.cc)
- [src/nnet/nnet-component.h](src/nnet/nnet-component.h)
- [src/nnet/nnet-convolutional-component.h](src/nnet/nnet-convolutional-component.h)
- [src/nnet/nnet-frame-pooling-component.h](src/nnet/nnet-frame-pooling-component.h)
- [src/nnet/nnet-linear-transform.h](src/nnet/nnet-linear-transform.h)
- [src/nnet/nnet-loss.cc](src/nnet/nnet-loss.cc)
- [src/nnet/nnet-loss.h](src/nnet/nnet-loss.h)
- [src/nnet/nnet-max-pooling-component.h](src/nnet/nnet-max-pooling-component.h)
- [src/nnet/nnet-nnet.cc](src/nnet/nnet-nnet.cc)
- [src/nnet/nnet-nnet.h](src/nnet/nnet-nnet.h)
- [src/nnet/nnet-parallel-component.h](src/nnet/nnet-parallel-component.h)
- [src/nnet/nnet-rbm.h](src/nnet/nnet-rbm.h)
- [src/nnet/nnet-sentence-averaging-component.h](src/nnet/nnet-sentence-averaging-component.h)
- [src/nnet/nnet-various.h](src/nnet/nnet-various.h)
- [src/nnet2/nnet-component-test.cc](src/nnet2/nnet-component-test.cc)
- [src/nnet2/nnet-component.cc](src/nnet2/nnet-component.cc)
- [src/nnet2/nnet-component.h](src/nnet2/nnet-component.h)
- [src/nnetbin/Makefile](src/nnetbin/Makefile)

</details>



This page documents the GPU-accelerated matrix operations system in Kaldi, which provides high-performance alternatives to CPU-based linear algebra operations. For information about overall GPU acceleration and device management, see [CUDA Device Management](#4.2).

## Purpose and Architecture

The CUDA Matrix Operations framework in Kaldi provides GPU-accelerated implementations of matrix and vector operations that are critical for neural network training and decoding. These operations follow the same interfaces as their CPU counterparts but execute on CUDA-enabled GPUs, significantly improving performance for computationally intensive tasks.

The system is designed with automatic fallback to CPU implementations when CUDA is not available, making Kaldi code portable across different hardware configurations.

```mermaid
flowchart TB
    subgraph "CUDA Matrix Operations"
        CuMatrixClasses["CuMatrix Classes
        (CuMatrix, CuVector, etc.)"]
        
        CuKernels["CUDA Kernels
        (Matrix primitives)"]
        
        WrapperFunctions["C++ Wrapper Functions"]
        
        BLAS["cuBLAS/hipBLAS
        Operations"]
    end
    
    CPUMatrix["CPU Matrix Classes
    (Matrix, Vector, etc.)"]
    
    NNet["Neural Network Components"]
    
    CuMatrixClasses --> WrapperFunctions
    WrapperFunctions --> CuKernels
    WrapperFunctions --> BLAS
    CuMatrixClasses -.fallback.-> CPUMatrix
    
    NNet --> CuMatrixClasses
```

Sources: [src/cudamatrix/cu-matrix.h](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.h), [src/cudamatrix/cu-kernels.cu](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-kernels.cu)

## Key Classes

The CUDA matrix operations are implemented through several key classes that mirror the CPU-based matrix classes:

| CUDA Class | CPU Counterpart | Purpose |
|------------|----------------|---------|
| `CuMatrixBase<Real>` | `MatrixBase<Real>` | Base class for matrix operations |
| `CuMatrix<Real>` | `Matrix<Real>` | Main matrix class with memory management |
| `CuVectorBase<Real>` | `VectorBase<Real>` | Base class for vector operations |
| `CuVector<Real>` | `Vector<Real>` | Main vector class with memory management |
| `CuSubMatrix<Real>` | `SubMatrix<Real>` | View of a portion of a matrix |
| `CuSubVector<Real>` | `SubVector<Real>` | View of a portion of a vector |
| `CuSpMatrix<Real>` | `SpMatrix<Real>` | Symmetric matrices |
| `CuTpMatrix<Real>` | `TpMatrix<Real>` | Triangular packed matrices |

Sources: [src/cudamatrix/cu-matrix.h:78-97](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.h#L78-L97), [src/cudamatrix/cu-vector.h](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-vector.h)

## Implementation Architecture

The CUDA matrix operations follow a layered architecture:

```mermaid
classDiagram
    class CuMatrixBase {
        +Data()
        +NumRows()
        +NumCols()
        +Stride()
        +AddMat()
        +CopyFromMat()
        +SetZero()
        ... and many more operations
    }
    
    class CuMatrix {
        +Resize()
        +Destroy()
        +Swap()
        +Read()
        +Write()
    }
    
    class MatrixBase {
        ... CPU matrix operations
    }
    
    class CUDA_Kernels {
        ... low-level CUDA operations
    }
    
    class cuBLAS {
        ... optimized BLAS operations
    }
    
    CuMatrix --|> CuMatrixBase : inherits
    CuMatrixBase ..> CUDA_Kernels : calls
    CuMatrixBase ..> cuBLAS : uses for
    CuMatrixBase ..> MatrixBase : fallback to
```

Sources: [src/cudamatrix/cu-matrix.h:78-97](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.h#L78-L97), [src/cudamatrix/cu-kernels.h](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-kernels.h)

## Matrix Operation Implementation

Matrix operations are implemented through several mechanisms:

1. **CUDA Kernels**: Custom CUDA kernels implemented in `cu-kernels.cu` for operations that are not well-suited to standard libraries or need specific optimizations.

2. **cuBLAS/hipBLAS Wrappers**: Wrappers around optimized BLAS libraries for standard operations like matrix multiplication, vector dot products, etc.

3. **CPU Fallback**: Every operation has a CPU fallback implementation that is used when CUDA is not available.

```mermaid
flowchart TD
    OperAPI["Operation API Call (e.g., AddMatMat)"]
    CUDACheck["Check if CUDA is available"]
    
    CUDAKernel["Launch CUDA Kernel or
    call cuBLAS/hipBLAS"]
    
    CPUFallback["Call CPU Matrix Implementation"]
    
    OperAPI --> CUDACheck
    CUDACheck -->|Yes| CUDAKernel
    CUDACheck -->|No| CPUFallback
```

Sources: [src/cudamatrix/cu-matrix.cc:650-670](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.cc#L650-L670)

## Key Matrix Operations

The CUDA matrix operations framework provides accelerated versions of numerous matrix operations. Here are some of the key operations:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| `AddMatMat` | `C = αA(^T)B(^T) + βC` | cuBLAS gemm |
| `Scale` | `A = αA` | Custom CUDA kernel |
| `AddMat` | `A = A + αB` | Custom CUDA kernel |
| `AddVecToCols` | `A = A + αb.1^T` | Custom CUDA kernel |
| `AddVecToRows` | `A = A + α1.b^T` | Custom CUDA kernel |
| `Sigmoid` | Element-wise sigmoid | Custom CUDA kernel |
| `Tanh` | Element-wise tanh | Custom CUDA kernel |
| `SoftMax` | Softmax by row | Custom CUDA kernel |
| `CopyFromMat` | Copy from matrix | Memory transfer |
| `SetZero` | Set all elements to zero | cudaMemset |

Sources: [src/cudamatrix/cu-matrix.h:487-515](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.h#L487-L515), [src/cudamatrix/cu-matrix.cc:537-557](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.cc#L537-L557)

## CUDA Kernel Organization

The CUDA kernels are organized in `cu-kernels.cu` and follow a templated pattern to support both float and double precision:

```mermaid
flowchart LR
    Template["Template<typename Real>
    __global__ kernel function"]
    
    FloatImpl["Instantiation for float"]
    DoubleImpl["Instantiation for double"]
    
    CppWrapper["C++ wrapper (cudaF_function, cudaD_function)"]
    
    Template --> FloatImpl
    Template --> DoubleImpl
    
    FloatImpl --> CppWrapper
    DoubleImpl --> CppWrapper
    
    CppWrapper --> EndUser["CuMatrix method calls wrapper"]
```

The `cu-kernels.cu` file contains over 100 CUDA kernel implementations for various matrix operations. The kernels are then wrapped in C++ functions that handle the launch configuration and are called by the higher-level matrix classes.

Sources: [src/cudamatrix/cu-kernels.cu:85-117](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-kernels.cu#L85-L117), [src/cudamatrix/cu-kernels-ansi.h:61-97](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-kernels-ansi.h#L61-L97)

## Memory Management

CUDA matrix operations handle GPU memory through the `CuDevice` class, which manages device initialization, memory allocation, and synchronization:

```mermaid
flowchart TD
    CuMatrix["CuMatrix::Resize()"]
    CuDevice["CuDevice::Instantiate()"]
    MallocPitch["CuDevice::MallocPitch()"]
    Malloc["CuDevice::Malloc()"]
    
    CuMatrix -->|"if CUDA enabled"| CuDevice
    CuDevice -->|"stride_type == kDefaultStride"| MallocPitch
    CuDevice -->|"stride_type == kStrideEqualNumCols"| Malloc
    
    CuMatrix -->|"if CUDA not enabled"| CPUAlloc["Allocate CPU memory"]
```

The memory management system handles both regular stride (where each row might have extra padding for alignment) and stride-equal-to-columns modes for different performance characteristics.

Sources: [src/cudamatrix/cu-matrix.cc:57-98](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.cc#L57-L98)

## Data Transfer

Data transfer between CPU and GPU memory is a critical aspect of the CUDA matrix operations:

```mermaid
flowchart TD
    CopyFromMat["CuMatrix::CopyFromMat()"]
    CheckGPU["Check if CUDA enabled"]
    
    subgraph "GPU Memory Transfer"
        cudaMemcpy2D["cudaMemcpy2D (CPU to GPU)"]
        CustomKernel["Custom kernel (for transpose or type conversion)"]
    end
    
    subgraph "CPU Fallback"
        CPUCopy["Call Matrix::CopyFromMat()"]
    end
    
    CopyFromMat --> CheckGPU
    CheckGPU -->|"Yes"| cuda_copy["Choose transfer method"]
    cuda_copy -->|"Direct copy possible"| cudaMemcpy2D
    cuda_copy -->|"Need transpose or convert"| CustomKernel
    
    CheckGPU -->|"No"| CPUCopy
```

Data transfer operations are optimized to minimize the overhead, using:
- Direct memory transfers when possible
- Custom kernels for cases requiring transformation
- Asynchronous transfers where appropriate

Sources: [src/cudamatrix/cu-matrix.cc:322-347](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.cc#L322-L347)

## Integration with Neural Networks

The CUDA matrix operations are extensively used in Kaldi's neural network components:

```mermaid
flowchart LR
    NNComponent["Neural Network Components"]
    
    subgraph "Forward Propagation"
        Propagate["Component::Propagate()"]
        MatrixOps["CuMatrix Operations"]
    end
    
    subgraph "Backward Propagation"
        Backprop["Component::Backpropagate()"]
        GradientOps["CuMatrix Gradient Operations"]
    end
    
    NNComponent --> Propagate
    Propagate --> MatrixOps
    
    NNComponent --> Backprop
    Backprop --> GradientOps
```

Neural network components like `SigmoidComponent`, `TanhComponent`, and `AffineComponent` use CUDA matrix operations for both forward and backward propagation, significantly accelerating training and inference.

Sources: [src/nnet2/nnet-component.h](https://github.com/kaldi-asr/kaldi/blob/master/src/nnet2/nnet-component.h), [src/nnet/nnet-component.h](https://github.com/kaldi-asr/kaldi/blob/master/src/nnet/nnet-component.h)

## Performance Considerations

Several techniques are employed to optimize the performance of CUDA matrix operations:

1. **Memory Layout**: Careful attention to memory layout and access patterns to maximize coalesced memory access.

2. **Block and Grid Sizes**: Different kernel configurations for different matrix sizes to optimize performance.

3. **Specialized Kernels**: Special implementations for common operation patterns, such as row/column operations.

4. **cuBLAS Integration**: Use of optimized BLAS libraries for standard operations like matrix multiplication.

5. **Streaming**: Support for CUDA streams to enable concurrent execution of operations.

The function `GetBlockSizesForSimpleMatrixOperation()` is used to determine optimal block and grid sizes for matrix operations based on the matrix dimensions.

Sources: [src/cudamatrix/cu-matrix.cc:257-262](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/cu-matrix.cc#L257-L262)

## Build System Integration

CUDA matrix operations are integrated into the Kaldi build system with conditional compilation based on CUDA availability:

```mermaid
flowchart TD
    Configure["./configure"]
    MakeSystem["Build System"]
    
    Configure -->|"--cuda-arch=..."| CUDAConfig["CUDA Configuration"]
    
    CUDAConfig --> MakeSystem
    MakeSystem -->|"HAVE_CUDA == 1"| BuildWithCUDA["Build with CUDA support"]
    MakeSystem -->|"HAVE_CUDA != 1"| BuildWithoutCUDA["Build with CPU fallback only"]
```

The build system handles:
- Detection of CUDA availability
- Setting appropriate compilation flags
- Building CUDA kernel files with NVCC
- Conditional compilation of CUDA-dependent code

Sources: [src/cudamatrix/Makefile](https://github.com/kaldi-asr/kaldi/blob/master/src/cudamatrix/Makefile)

## Conclusion

The CUDA Matrix Operations system provides a powerful framework for GPU-accelerated matrix operations in Kaldi. By mirroring the CPU-based matrix API while leveraging GPU acceleration, it enables seamless integration of high-performance computing into Kaldi's speech recognition pipeline.

The combination of custom CUDA kernels, optimized library integration, and careful memory management allows for significant performance improvements in computationally intensive tasks, particularly in neural network training and decoding.

---

# Page: CUDA Device Management

# CUDA Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cudafeat/feature-online-cmvn-cuda.cu](src/cudafeat/feature-online-cmvn-cuda.cu)
- [src/cudamatrix/cu-allocator.cc](src/cudamatrix/cu-allocator.cc)
- [src/cudamatrix/cu-allocator.h](src/cudamatrix/cu-allocator.h)
- [src/cudamatrix/cu-block-matrix.cc](src/cudamatrix/cu-block-matrix.cc)
- [src/cudamatrix/cu-common.cc](src/cudamatrix/cu-common.cc)
- [src/cudamatrix/cu-common.h](src/cudamatrix/cu-common.h)
- [src/cudamatrix/cu-compressed-matrix.cc](src/cudamatrix/cu-compressed-matrix.cc)
- [src/cudamatrix/cu-device.cc](src/cudamatrix/cu-device.cc)
- [src/cudamatrix/cu-device.h](src/cudamatrix/cu-device.h)
- [src/cudamatrix/cu-packed-matrix.cc](src/cudamatrix/cu-packed-matrix.cc)
- [src/cudamatrix/cu-sp-matrix.cc](src/cudamatrix/cu-sp-matrix.cc)
- [src/cudamatrix/cu-sparse-matrix.cc](src/cudamatrix/cu-sparse-matrix.cc)
- [src/cudamatrix/cu-tp-matrix.cc](src/cudamatrix/cu-tp-matrix.cc)
- [src/cudamatrix/cublas-wrappers.h](src/cudamatrix/cublas-wrappers.h)
- [src/hip/hipify.h](src/hip/hipify.h)
- [src/makefiles/hip_64bit.mk](src/makefiles/hip_64bit.mk)

</details>



The CUDA Device Management system in Kaldi provides a comprehensive framework for interacting with NVIDIA GPUs. This wiki page explains how Kaldi manages GPU devices, contexts, handles, and memory allocation. For information about CUDA matrix operations, see [CUDA Matrix Operations](#4.1).

## Overview

The CUDA Device Management system provides:

1. GPU device selection and initialization
2. Memory allocation and caching
3. Management of CUDA library handles (cuBLAS, cuSPARSE, cuRAND)
4. Multi-threading support
5. Error handling and performance profiling

At the core of this system is the `CuDevice` class which implements a singleton pattern with thread-local instances.

```mermaid
flowchart TD
    subgraph "Application Code"
        AppCode["Kaldi Application"]
    end

    subgraph "CUDA Device Management"
        CuDevice["CuDevice Singleton"]
        DeviceSelection["Device Selection"]
        MemoryAlloc["Memory Allocation"]
        ThreadSupport["Multi-thread Support"]
        Handles["CUDA Handles Management"]
        Profiling["Performance Profiling"]
        
        CuDevice --> DeviceSelection
        CuDevice --> MemoryAlloc
        CuDevice --> ThreadSupport
        CuDevice --> Handles
        CuDevice --> Profiling
    end

    subgraph "Memory Management"
        CuAllocator["CuMemoryAllocator"]
        MemoryCache["Memory Caching"]
        
        CuAllocator --> MemoryCache
    end

    subgraph "CUDA Libraries"
        cuBLAS["cuBLAS Library"]
        cuSPARSE["cuSPARSE Library"]
        cuRAND["cuRAND Library"]
        cuSOLVER["cuSOLVER Library"]
    end
    
    AppCode --> CuDevice
    MemoryAlloc --> CuAllocator
    Handles --> cuBLAS
    Handles --> cuSPARSE
    Handles --> cuRAND
    Handles --> cuSOLVER
```

Sources: [src/cudamatrix/cu-device.h:69-397](). [src/cudamatrix/cu-device.cc:56-662]().

## CuDevice Singleton Architecture

The `CuDevice` class uses a singleton pattern, ensuring there's only one instance of the class per thread. This design supports multi-threaded applications while maintaining simplicity.

```mermaid
classDiagram
    class CuDevice {
        -static thread_local CuDevice this_thread_device_
        -static int32 device_id_
        -static bool multi_threaded_
        -cublasHandle_t cublas_handle_
        -cusparseHandle_t cusparse_handle_
        -curandGenerator_t curand_handle_
        -cusolverDnHandle_t cusolverdn_handle_
        -bool initialized_
        +static CuDevice& Instantiate()
        +SelectGpuId(string use_gpu)
        +AllowMultithreading()
        +Malloc(size_t size)
        +Free(void* ptr)
        +GetCublasHandle()
        +PrintProfile()
    }
    
    class CuMemoryAllocator {
        -CuAllocatorOptions opts_
        -size_t allocated_memory_
        -size_t max_allocated_memory_
        +Malloc(size_t size)
        +MallocPitch(size_t row_bytes, size_t num_rows, size_t *pitch)
        +Free(void* ptr)
        +MallocLocking(size_t size)
        +FreeLocking(void* ptr)
    }
    
    CuDevice --> CuMemoryAllocator : uses
```

Sources: [src/cudamatrix/cu-device.h:95-397](). [src/cudamatrix/cu-device.cc:595-645]().

### Key Aspects of the Design

1. Thread-Local Instance: Each thread has its own instance of `CuDevice`, managed through a thread-local static variable
   ```cpp
   thread_local CuDevice CuDevice::this_thread_device_;
   ```

2. Shared Device State: While instances are thread-local, some state is shared across threads through static members
   ```cpp
   static int32 device_id_;
   static bool multi_threaded_;
   ```

3. Thread Safety: The class provides locking mechanisms when required for thread safety

Sources: [src/cudamatrix/cu-device.h:342-343](). [src/cudamatrix/cu-device.cc:634-645]().

## Device Selection and Initialization

The `CuDevice` class provides several methods for selecting and initializing a GPU.

### Device Selection Process

```mermaid
flowchart TD
    Start([Start]) --> UseGPU{"use_gpu option?"}
    UseGPU -->|"no"| CPU["Use CPU"]
    UseGPU -->|"yes/optional/wait"| CheckGPUs["Check available GPUs"]
    
    CheckGPUs --> GPUAvailable{"GPUs available?"}
    GPUAvailable -->|No| CheckOptional{"Optional mode?"}
    CheckOptional -->|Yes| CPU
    CheckOptional -->|No| Error["Error: No GPU available"]
    
    GPUAvailable -->|Yes| CheckExclusive{"Compute-exclusive mode?"}
    CheckExclusive -->|Yes| UseExclusiveGPU["Use exclusive GPU"]
    CheckExclusive -->|No| AutoSelect["Select GPU based on\nfree memory ratio"]
    
    UseExclusiveGPU --> FinalizeGPU["Finalize active GPU:\n1. Get device properties\n2. Create CUDA handles\n3. Initialize memory"]
    AutoSelect --> FinalizeGPU
    
    FinalizeGPU --> End([End])
```

Sources: [src/cudamatrix/cu-device.cc:166-278](). [src/cudamatrix/cu-device.cc:281-354]().

### Device Selection Methods

1. Explicit Selection: Using `--use-gpu=yes|no|optional|wait`
   - `yes`: Requires a GPU, fails if none available
   - `no`: Forces CPU usage
   - `optional`: Uses GPU if available, falls back to CPU
   - `wait`: Waits until a GPU becomes available

2. Automatic Selection: If multiple GPUs are available, selects based on:
   - Available memory
   - Device capability

3. Compute-Exclusive Mode Detection: Adapts behavior if GPUs are in compute-exclusive mode

Sources: [src/cudamatrix/cu-device.cc:166-278](). [src/cudamatrix/cu-device.cc:363-390]().

### Initialization Process

After selecting a GPU, initialization happens in stages:

1. `Initialize()`: Sets up thread-specific resources
2. `FinalizeActiveGpu()`: Sets up device-specific resources
3. Creation of CUDA library handles (cuBLAS, cuSPARSE, etc.)
4. Detection of device capabilities (double precision support, etc.)

Sources: [src/cudamatrix/cu-device.cc:90-164](). [src/cudamatrix/cu-device.cc:281-354]().

## Memory Management

Kaldi implements a custom memory management system to optimize GPU memory allocation and deallocation. Direct CUDA memory operations (`cudaMalloc`, `cudaFree`) are relatively slow, so Kaldi uses a caching allocator to improve performance.

```mermaid
flowchart TD
    subgraph "Application"
        AppCode["Kaldi Application"]
    end
    
    subgraph "CuDevice Memory Interface"
        Malloc["CuDevice::Malloc()"]
        MallocPitch["CuDevice::MallocPitch()"]
        Free["CuDevice::Free()"]
    end
    
    subgraph "Memory Allocator"
        Allocator["CuMemoryAllocator"]
        Cache["Memory Cache"]
        MallocInternal["MallocInternal()"]
        NewRegion["AllocateNewRegion()"]
        MallocFromSubregion["MallocFromSubregion()"]
    end
    
    subgraph "CUDA Runtime"
        CudaMalloc["cudaMalloc()"]
        CudaFree["cudaFree()"]
    end
    
    AppCode --> Malloc
    AppCode --> MallocPitch
    AppCode --> Free
    
    Malloc --> Allocator
    MallocPitch --> Allocator
    Free --> Allocator
    
    Allocator --> Cache
    Allocator --> MallocInternal
    MallocInternal --> Cache
    MallocInternal --> NewRegion
    MallocInternal --> MallocFromSubregion
    
    NewRegion --> CudaMalloc
    Cache --> CudaFree
```

Sources: [src/cudamatrix/cu-device.h:137-165](). [src/cudamatrix/cu-allocator.h:106-242](). [src/cudamatrix/cu-allocator.cc:54-240]().

### Memory Allocation Process

1. Application requests memory through `CuDevice::Malloc()` or `CuDevice::MallocPitch()`
2. If memory caching is disabled, calls native `cudaMalloc` directly
3. If memory caching is enabled:
   - Rounds up size to a multiple of 256 bytes for alignment
   - Searches for a suitable free block in the cache
   - If no suitable block exists, allocates a new memory region
   - Splits blocks as needed to minimize fragmentation

Sources: [src/cudamatrix/cu-device.h:137-165](). [src/cudamatrix/cu-allocator.cc:54-240](). [src/cudamatrix/cu-allocator.cc:141-250]().

### Memory Caching Strategy

The memory allocator implements several strategies to optimize memory usage:

1. **Memory Regions**: Allocates large chunks of memory from CUDA and subdivides them
2. **Sub-regions**: Divides memory regions into sub-regions for more efficient allocation
3. **Block Merging**: Merges adjacent free blocks to combat fragmentation
4. **Heuristic Allocation**: Allocates from blocks that minimize fragmentation

Sources: [src/cudamatrix/cu-allocator.cc:78-146](). [src/cudamatrix/cu-allocator.cc:254-318]().

### Thread Safety in Memory Management

Memory operations can be performed from multiple threads through locking variants:

```cpp
void* MallocLocking(size_t size);
void* MallocPitchLocking(size_t row_bytes, size_t num_rows, size_t *pitch);
void FreeLocking(void *ptr);
```

Sources: [src/cudamatrix/cu-allocator.h:173-188](). [src/cudamatrix/cu-device.h:137-165]().

## Multi-threading Support

Kaldi's CUDA infrastructure supports multi-threaded applications through careful design of the `CuDevice` class and memory management.

```mermaid
flowchart TD
    subgraph "Application Threads"
        MainThread["Main Thread"]
        Thread1["Worker Thread 1"]
        Thread2["Worker Thread 2"]
    end
    
    subgraph "Thread-Local CuDevice Instances"
        MainCuDevice["Main Thread CuDevice"]
        CuDevice1["Thread 1 CuDevice"]
        CuDevice2["Thread 2 CuDevice"]
    end
    
    subgraph "Shared GPU Resources"
        DeviceID["device_id_"]
        MultiThreaded["multi_threaded_"]
        ProfileData["Profile Data (with mutex)"]
    end
    
    subgraph "CUDA Runtime"
        CUDAContext["CUDA Context"]
        CUDAStream1["Per-thread CUDA Stream 1"]
        CUDAStream2["Per-thread CUDA Stream 2"]
    end
    
    MainThread --> MainCuDevice
    Thread1 --> CuDevice1
    Thread2 --> CuDevice2
    
    MainCuDevice --> DeviceID
    MainCuDevice --> MultiThreaded
    MainCuDevice --> ProfileData
    
    CuDevice1 --> DeviceID
    CuDevice1 --> MultiThreaded
    CuDevice1 --> ProfileData
    
    CuDevice2 --> DeviceID
    CuDevice2 --> MultiThreaded
    CuDevice2 --> ProfileData
    
    MainCuDevice --> CUDAContext
    CuDevice1 --> CUDAStream1
    CuDevice2 --> CUDAStream2
```

Sources: [src/cudamatrix/cu-device.h:207-212](). [src/cudamatrix/cu-device.cc:595-645](). [src/cudamatrix/cu-device.h:342-364]().

### Multi-threading Implementation

1. **Enabling Multi-threading Support**:
   Applications must call `CuDevice::Instantiate().AllowMultithreading()` before using GPU features from multiple threads.

2. **Thread-Local Instances**:
   Each thread gets its own `CuDevice` instance but shares the selected GPU device.

3. **Thread Synchronization**:
   - Mutex protection for profiling data
   - Memory allocator with locking variants for thread safety
   - GPU synchronization when needed through `SynchronizeGpu()`

Sources: [src/cudamatrix/cu-device.h:207-212](). [src/cudamatrix/cu-device.cc:526-545](). [src/cudamatrix/cu-device.h:433-455]().

### Per-Thread CUDA Streams

Kaldi compiles with `-DCUDA_API_PER_THREAD_DEFAULT_STREAM`, which provides each thread with its own CUDA stream, allowing concurrent operations from different threads.

```cpp
// Each thread gets its own CUDA stream because we compile with
// -DCUDA_API_PER_THREAD_DEFAULT_STREAM
CUBLAS_SAFE_CALL(cublasSetStream(cublas_handle_, cudaStreamPerThread));
```

Sources: [src/cudamatrix/cu-device.h:76-92](). [src/cudamatrix/cu-device.cc:118-119](). [src/cudamatrix/cu-device.cc:301-302]().

## CUDA Handle Management

The `CuDevice` class manages various CUDA library handles needed for high-performance GPU computing.

```mermaid
flowchart TD
    subgraph "CuDevice"
        Initialize["Initialize()"]
        FinalizeActiveGPU["FinalizeActiveGpu()"]
    end
    
    subgraph "CUDA Handles"
        cublas["cublas_handle_"]
        cusparse["cusparse_handle_"]
        curand["curand_handle_"]
        cusolver["cusolverdn_handle_"]
    end
    
    subgraph "Handle Accessors"
        GetCublasHandle["GetCublasHandle()"]
        GetCusparseHandle["GetCusparseHandle()"]
        GetCurandHandle["GetCurandHandle()"]
        GetCusolverDnHandle["GetCusolverDnHandle()"]
    end
    
    subgraph "Advanced Features"
        TensorCores["Tensor Cores Support"]
        TF32Compute["TF32 Compute Mode"]
    end
    
    Initialize --> cublas
    Initialize --> cusparse
    Initialize --> curand
    Initialize --> cusolver
    
    FinalizeActiveGPU --> cublas
    FinalizeActiveGPU --> cusparse
    FinalizeActiveGPU --> curand
    FinalizeActiveGPU --> cusolver
    FinalizeActiveGPU --> TensorCores
    FinalizeActiveGPU --> TF32Compute
    
    cublas --> GetCublasHandle
    cusparse --> GetCusparseHandle
    curand --> GetCurandHandle
    cusolver --> GetCusolverDnHandle
```

Sources: [src/cudamatrix/cu-device.h:108-127](). [src/cudamatrix/cu-device.cc:109-162](). [src/cudamatrix/cu-device.cc:298-343]().

### Handle Creation and Management

1. **Handle Creation**:
   - Created during `Initialize()` for thread-specific resources
   - Created during `FinalizeActiveGpu()` for the main thread

2. **Handle Configuration**:
   - Cublas: Set to use per-thread stream
   - CuSparse: Set to use per-thread stream
   - CuRand: Configured with seed and stream
   - CuSolver: Set to use per-thread stream (if CUDA version >= 9.1)

3. **Handle Cleanup**:
   - All handles are properly destroyed in the destructor

Sources: [src/cudamatrix/cu-device.cc:109-162](). [src/cudamatrix/cu-device.cc:298-343](). [src/cudamatrix/cu-device.cc:616-628]().

### Advanced GPU Features

The `CuDevice` class supports advanced GPU features:

1. **Tensor Cores Support**:
   - Can be enabled via `EnableTensorCores()`
   - Affects the computation type and algorithm used in cuBLAS

2. **TF32 Compute Mode**:
   - Available on Ampere GPUs (compute capability 8.0+)
   - Can be enabled via `EnableTf32Compute()`
   - Provides better performance while maintaining precision

Sources: [src/cudamatrix/cu-device.h:255-275](). [src/cudamatrix/cu-device.cc:310-331]().

## Performance Profiling and Error Handling

The `CuDevice` class provides mechanisms for profiling, performance tracking, and error handling.

### Profiling System

```mermaid
flowchart TD
    subgraph "Application Code"
        KaldiCode["Kaldi Algorithm"]
        CuTimer["CuTimer"]
    end
    
    subgraph "CuDevice Profiling"
        AccuProfile["AccuProfile()"]
        ProfileMap["profile_map_"]
        ProfileMutex["profile_mutex_"]
        PrintProfile["PrintProfile()"]
        PrintMemoryUsage["PrintMemoryUsage()"]
    end
    
    subgraph "Output"
        ProfileOutput["Profiling Output"]
        MemoryStats["Memory Statistics"]
    end
    
    KaldiCode --> CuTimer
    CuTimer --> AccuProfile
    AccuProfile --> ProfileMutex
    ProfileMutex --> ProfileMap
    
    PrintProfile --> ProfileMap
    PrintProfile --> ProfileOutput
    PrintMemoryUsage --> MemoryStats
```

Sources: [src/cudamatrix/cu-device.cc:526-577](). [src/cudamatrix/cu-device.h:192-206]().

### Profiling Implementation

1. **Time Measurement**:
   - `CuTimer` class for timing CUDA operations
   - `AccuProfile()` to accumulate timing information for each function

2. **Profile Data Collection**:
   - Thread-safe accumulation of time spent in each function
   - Synchronized with `cudaStreamSynchronize()` for accurate timing

3. **Profile Reporting**:
   - `PrintProfile()` outputs timing information sorted by duration
   - Shows functions consuming the most GPU time

Sources: [src/cudamatrix/cu-device.cc:526-577](). [src/cudamatrix/cu-device.h:400-407]().

### Error Handling

Kaldi provides comprehensive error handling for CUDA operations through macros defined in `cu-common.h`:

1. **Safe Call Macros**:
   - `CU_SAFE_CALL`: Checks CUDA runtime API calls
   - `CUBLAS_SAFE_CALL`: Checks cuBLAS API calls
   - `CUSPARSE_SAFE_CALL`: Checks cuSPARSE API calls
   - `CURAND_SAFE_CALL`: Checks cuRAND API calls

2. **Error Reporting**:
   - Detailed error messages including function name and error code
   - Helper functions like `cublasGetStatusStringK()` for readable error messages

Sources: [src/cudamatrix/cu-common.h:54-108](). [src/cudamatrix/cu-common.cc:103-206]().

## Health and Status Monitoring

The `CuDevice` class provides methods to monitor the health and status of the GPU device:

1. **Device Health Check**:
   - `CheckGpuHealth()` performs a simple matrix multiplication to verify device functionality

2. **Memory Usage Reporting**:
   - `PrintMemoryUsage()` reports current memory allocation statistics
   - `GetFreeGpuMemory()` retrieves and formats information about GPU memory usage

Sources: [src/cudamatrix/cu-device.cc:587-605](). [src/cudamatrix/cu-device.cc:547-576](). [src/cudamatrix/cu-allocator.cc:292-305]().

## CUDA Device Management API Reference

Here's a reference of the key methods provided by the `CuDevice` class:

| Method | Description |
|--------|-------------|
| `Instantiate()` | Returns a reference to the CuDevice instance for the current thread |
| `SelectGpuId(string use_gpu)` | Selects a GPU based on the provided option string |
| `Enabled()` | Returns true if a GPU is selected and available |
| `Malloc(size_t size)` | Allocates memory on the GPU |
| `MallocPitch(size_t row_bytes, size_t num_rows, size_t *pitch)` | Allocates pitched memory for 2D arrays |
| `Free(void *ptr)` | Frees GPU memory |
| `GetCublasHandle()` | Returns the cuBLAS handle for the current thread |
| `GetCusparseHandle()` | Returns the cuSPARSE handle for the current thread |
| `GetCurandHandle()` | Returns the cuRAND handle for the current thread |
| `GetCusolverDnHandle()` | Returns the cuSOLVER handle for the current thread |
| `AllowMultithreading()` | Enables multi-threading support |
| `DoublePrecisionSupported()` | Checks if the GPU supports double precision |
| `PrintProfile()` | Prints profiling information |
| `PrintMemoryUsage()` | Prints memory usage statistics |
| `EnableTensorCores(bool enable)` | Enables or disables tensor cores |
| `EnableTf32Compute(bool enable)` | Enables or disables TF32 compute mode |

Sources: [src/cudamatrix/cu-device.h:95-397]().

## Conclusion

The CUDA Device Management system in Kaldi provides a robust framework for utilizing GPU resources efficiently. It handles device selection, initialization, memory management, thread safety, and performance monitoring. Through this system, Kaldi optimizes GPU usage while providing a simple interface for the rest of the codebase.

The design choices, particularly the thread-local singleton pattern and custom memory allocator, help Kaldi achieve good performance in multi-threaded environments while minimizing the overhead of CUDA API calls.

---

# Page: Decoding System

# Decoding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TODO](src/TODO)
- [src/bin/Makefile](src/bin/Makefile)
- [src/decoder/Makefile](src/decoder/Makefile)
- [src/decoder/biglm-faster-decoder.h](src/decoder/biglm-faster-decoder.h)
- [src/decoder/decodable-matrix.cc](src/decoder/decodable-matrix.cc)
- [src/decoder/decoder-wrappers.cc](src/decoder/decoder-wrappers.cc)
- [src/decoder/decoder-wrappers.h](src/decoder/decoder-wrappers.h)
- [src/decoder/faster-decoder.cc](src/decoder/faster-decoder.cc)
- [src/decoder/faster-decoder.h](src/decoder/faster-decoder.h)
- [src/decoder/grammar-fst.cc](src/decoder/grammar-fst.cc)
- [src/decoder/grammar-fst.h](src/decoder/grammar-fst.h)
- [src/decoder/lattice-biglm-faster-decoder.h](src/decoder/lattice-biglm-faster-decoder.h)
- [src/decoder/lattice-faster-decoder.cc](src/decoder/lattice-faster-decoder.cc)
- [src/decoder/lattice-faster-decoder.h](src/decoder/lattice-faster-decoder.h)
- [src/decoder/lattice-faster-online-decoder.cc](src/decoder/lattice-faster-online-decoder.cc)
- [src/decoder/lattice-faster-online-decoder.h](src/decoder/lattice-faster-online-decoder.h)
- [src/decoder/lattice-incremental-decoder.cc](src/decoder/lattice-incremental-decoder.cc)
- [src/decoder/lattice-incremental-decoder.h](src/decoder/lattice-incremental-decoder.h)
- [src/decoder/lattice-incremental-online-decoder.cc](src/decoder/lattice-incremental-online-decoder.cc)
- [src/decoder/lattice-incremental-online-decoder.h](src/decoder/lattice-incremental-online-decoder.h)
- [src/decoder/lattice-simple-decoder.cc](src/decoder/lattice-simple-decoder.cc)
- [src/decoder/lattice-simple-decoder.h](src/decoder/lattice-simple-decoder.h)
- [src/decoder/simple-decoder.cc](src/decoder/simple-decoder.cc)
- [src/decoder/simple-decoder.h](src/decoder/simple-decoder.h)
- [src/doc/grammar.dox](src/doc/grammar.dox)
- [src/feat/Makefile](src/feat/Makefile)
- [src/featbin/Makefile](src/featbin/Makefile)
- [src/fgmmbin/Makefile](src/fgmmbin/Makefile)
- [src/fstbin/Makefile](src/fstbin/Makefile)
- [src/fstbin/make-grammar-fst.cc](src/fstbin/make-grammar-fst.cc)
- [src/fstext/Makefile](src/fstext/Makefile)
- [src/fstext/grammar-context-fst.h](src/fstext/grammar-context-fst.h)
- [src/gmm/Makefile](src/gmm/Makefile)
- [src/gmmbin/Makefile](src/gmmbin/Makefile)
- [src/gmmbin/gmm-latgen-simple.cc](src/gmmbin/gmm-latgen-simple.cc)
- [src/hmm/Makefile](src/hmm/Makefile)
- [src/lat/Makefile](src/lat/Makefile)
- [src/lat/lattice-functions.cc](src/lat/lattice-functions.cc)
- [src/lat/lattice-functions.h](src/lat/lattice-functions.h)
- [src/latbin/Makefile](src/latbin/Makefile)
- [src/latbin/nbest-to-prons.cc](src/latbin/nbest-to-prons.cc)
- [src/lm/Makefile](src/lm/Makefile)
- [src/nnet3bin/nnet3-latgen-grammar.cc](src/nnet3bin/nnet3-latgen-grammar.cc)
- [src/online2/online-nnet3-incremental-decoding.cc](src/online2/online-nnet3-incremental-decoding.cc)
- [src/transform/Makefile](src/transform/Makefile)
- [src/tree/Makefile](src/tree/Makefile)
- [src/util/Makefile](src/util/Makefile)
- [src/util/hash-list-inl.h](src/util/hash-list-inl.h)
- [src/util/hash-list.h](src/util/hash-list.h)

</details>



The Kaldi Decoding System is responsible for transforming acoustic scores (from acoustic models) combined with language model information (encoded in finite-state transducers) into word sequences or word lattices. This page explains the architecture, components, and operation of Kaldi's decoding system, which implements various search strategies based on weighted finite-state transducers (WFSTs).

For information about acoustic models, see the appropriate documentation in the Neural Network Framework (#3). For information about lattice processing after decoding, see the Lattice Generation page (#5.1).

## Core Architecture

The Kaldi decoding system is built on a token-passing algorithm with beam search that efficiently explores a weighted finite-state transducer (FST) representation of the search space. The system provides various decoder implementations with different trade-offs between speed, memory usage, and output richness.

```mermaid
flowchart TB
    subgraph "Decoder Input"
        AM["Acoustic Model"]
        FST["HCLG.fst"]
        Grammar["Optional Grammar FST"]
        Features["Feature Vectors"]
    end
    
    subgraph "Decoding System"
        direction LR
        DecoderClass["Decoder Class\n(LatticeFasterDecoder, etc.)"]
        TokenManagement["Token Management"]
        Pruning["Beam Pruning"]
        LatticeGeneration["Lattice Construction"]
    end
    
    subgraph "Decoder Output"
        BestPath["Best Path"]
        Lattice["Word Lattice"]
    end
    
    Features --> DecoderClass
    AM --> DecoderClass
    FST --> DecoderClass
    Grammar --> DecoderClass
    
    DecoderClass --> TokenManagement
    TokenManagement --> Pruning
    Pruning --> LatticeGeneration
    
    DecoderClass --> BestPath
    DecoderClass --> Lattice
```

Sources: [src/decoder/lattice-faster-decoder.h:226-241](), [src/decoder/lattice-faster-decoder.cc:86-98](), [src/decoder/grammar-fst.h:76-99]()

## Token Passing Algorithm

The decoder works by propagating "tokens" through the FST states. Each token represents a partial hypothesis and carries accumulated cost information. As the decoder processes each frame of input, tokens are extended, pruned, and merged to efficiently explore the search space.

```mermaid
flowchart LR
    subgraph "Token Structure"
        direction TB
        Tot["tot_cost: Total Cost"]
        Extra["extra_cost: Pruning Information"]
        Links["links: Forward Links"]
        Next["next: Next Token in List"]
        BP["backpointer: Previous Token"]
    end
    
    subgraph "Token Processing"
        direction TB
        Init["Initialize Tokens"]
        Emit["Process Emitting States\n(frame by frame)"]
        NonEmit["Process Nonemitting States\n(epsilon transitions)"]
        Prune["Prune Active Tokens"]
    end
    
    Init --> Emit
    Emit --> NonEmit
    NonEmit --> Prune
    Prune --> |"Next Frame"| Emit
```

Sources: [src/decoder/lattice-faster-decoder.h:142-176](), [src/decoder/lattice-faster-decoder.cc:623-628](), [src/decoder/lattice-faster-decoder.cc:722-748]()

## Main Decoder Implementations

Kaldi provides several decoder implementations, each suited for different use cases:

| Decoder Type | Class Name | Description | Key Features |
|--------------|------------|-------------|-------------|
| Simple | SimpleDecoder | Basic Viterbi decoder | Minimal memory usage, useful for debugging |
| Faster | FasterDecoder | Optimized Viterbi decoder | Better performance than SimpleDecoder |
| Lattice Simple | LatticeSimpleDecoder | Generates lattice output | Creates state-level lattices |
| Lattice Faster | LatticeFasterDecoder | Optimized lattice decoder | Main lattice-generating decoder |
| Lattice Faster Online | LatticeFasterOnlineDecoder | For streaming decoding | Produces lattices during streaming |
| Biglm Faster | BiglmFasterDecoder | Supports large LMs | On-the-fly LM composition |
| Lattice Biglm Faster | LatticeBiglmFasterDecoder | Combines lattice and large LM | Lattice output with dynamic LM |
| Lattice Incremental | LatticeIncrementalDecoder | For incremental decoding | Optimized for partial input updates |

Sources: [src/decoder/simple-decoder.h:36-37](), [src/decoder/faster-decoder.h:62-63](), [src/decoder/lattice-simple-decoder.h:72-76](), [src/decoder/lattice-faster-decoder.h:227-241](), [src/decoder/lattice-faster-online-decoder.h:43-46](), [src/decoder/biglm-faster-decoder.h:39-51](), [src/decoder/lattice-biglm-faster-decoder.h:39-48](), [src/decoder/lattice-incremental-decoder.h:20-23]()

## Decoding Process

The core decoding process follows this sequence of operations:

```mermaid
sequenceDiagram
    participant App as Application
    participant Decoder as LatticeFasterDecoder
    participant Decodable as DecodableInterface
    participant FST as HCLG.fst
    
    App->>Decoder: InitDecoding()
    Decoder->>FST: Access Start State
    Note over Decoder: Create initial token
    
    loop For each frame
        App->>Decoder: AdvanceDecoding(decodable)
        Decoder->>Decodable: Get acoustic scores
        Note over Decoder: ProcessEmitting()
        Decoder->>FST: Access arcs for each state
        Note over Decoder: Extend tokens with acoustic costs
        Note over Decoder: Prune tokens above beam
        Note over Decoder: ProcessNonemitting()
        Decoder->>FST: Follow epsilon transitions
        Note over Decoder: Prune tokens again
    end
    
    App->>Decoder: FinalizeDecoding()
    Note over Decoder: Final pruning
    
    App->>Decoder: GetBestPath() or GetRawLattice()
    Decoder-->>App: Return best path or lattice
```

Sources: [src/decoder/lattice-faster-decoder.cc:86-98](), [src/decoder/lattice-faster-decoder.cc:590-628](), [src/decoder/lattice-faster-decoder.cc:722-748](), [src/decoder/lattice-faster-decoder.cc:633-649]()

## Lattice Generation

Lattices are compact representations of multiple hypothesis paths. The decoder can output:

1. **Best Path** - The single most likely hypothesis
2. **Raw Lattice** - A state-level lattice representing the explored search space
3. **Compact Lattice** - A word-level determinized lattice (after post-processing)

```mermaid
flowchart LR
    subgraph "Lattice Generation"
        direction TB
        RawLattice["GetRawLattice()\nState-level lattice"]
        BestPath["GetBestPath()\nBest hypothesis"]
        DeterminizedLattice["GetLattice()\nCompact, determinized lattice"]
    end
    
    Tokens["Active Tokens"] --> RawLattice
    RawLattice --> BestPath
    RawLattice --> DeterminizedLattice
```

Sources: [src/decoder/lattice-faster-decoder.cc:102-109](), [src/decoder/lattice-faster-decoder.cc:114-197](), [src/decoder/lattice-faster-decoder.cc:203-224]()

## Token Management and Pruning

Token management is crucial for efficient decoding, as the number of active tokens directly impacts memory usage and computation time. Kaldi uses several pruning strategies:

```mermaid
flowchart TB
    subgraph "Pruning Strategies"
        direction LR
        Beam["Beam Pruning\nBasic threshold pruning"]
        Adaptive["Adaptive Beam\nAdjusts beam based on token distribution"]
        MaxActive["Max Active States\nLimits total number of active tokens"]
        MinActive["Min Active States\nEnsures minimum number of active tokens"]
    end
    
    subgraph "Token Structure"
        direction TB
        ActiveTokens["active_toks_\nFrame-indexed list of tokens"]
        HashList["toks_\nHash table for state lookup"]
    end
    
    Acoustic["Acoustic Scores"] --> |"Add to existing costs"| ActiveTokens
    ActiveTokens --> Beam
    ActiveTokens --> Adaptive
    ActiveTokens --> MaxActive
    ActiveTokens --> MinActive
    
    Beam --> |"Tokens within beam"| PrunedTokens["Pruned Token List"]
    Adaptive --> |"Dynamic threshold"| PrunedTokens
    MaxActive --> |"Limit number of tokens"| PrunedTokens
    MinActive --> |"Don't prune below minimum"| PrunedTokens
    
    PrunedTokens --> |"Store for next frame"| ActiveTokens
    PrunedTokens --> |"Update"| HashList
```

Sources: [src/decoder/lattice-faster-decoder.cc:514-542](), [src/decoder/lattice-faster-decoder.cc:652-719](), [src/decoder/lattice-faster-decoder.h:365-372]()

## Configuration Parameters

The decoder's behavior can be customized through several configuration parameters:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `beam` | Main beam width | Controls trade-off between speed and accuracy |
| `max_active` | Maximum active tokens | Limits memory usage |
| `min_active` | Minimum active tokens | Ensures search breadth |
| `lattice_beam` | Lattice generation beam | Controls lattice density |
| `determinize_lattice` | Whether to determinize | Produces cleaner output lattices |
| `beam_delta` | Pruning adjustment | Fine-tunes adaptive beam |
| `hash_ratio` | Hash table sizing | Memory vs. speed trade-off |
| `prune_interval` | Frames between pruning | Balances pruning overhead |

Sources: [src/decoder/lattice-faster-decoder.h:38-63](), [src/decoder/lattice-faster-decoder.h:74-104]()

## Grammar Integration

Kaldi supports integration with dynamic grammars through the `GrammarFst` class, allowing efficient composition of FSTs at decode time.

```mermaid
flowchart TB
    subgraph "Grammar FST Architecture"
        TopFst["Top-level FST"]
        UserFsts["User-defined FSTs"]
        GrammarFst["GrammarFst\nComposed representation"]
        
        TopFst --> GrammarFst
        UserFsts --> GrammarFst
        
        subgraph "FST Instance Management"
            Instances["FST Instances\nDynamically created"]
            ExpandedStates["Expanded States\nOn-demand"]
            
            GrammarFst --> Instances
            Instances --> ExpandedStates
        end
    end
    
    GrammarFst --> Decoder["Decoder"]
    Decoder --> Search["Token-based Search"]
```

Sources: [src/decoder/grammar-fst.h:76-99](), [src/decoder/grammar-fst.h:147-152](), [src/decoder/grammar-fst.cc:149-193]()

## Decodable Interface

Decoders access acoustic scores through the `DecodableInterface`, which abstracts away the details of acoustic model scoring:

```mermaid
classDiagram
    class DecodableInterface {
        <<interface>>
        +LogLikelihood(frame_idx, index) float
        +IsLastFrame(frame_idx) bool
        +NumFramesReady() int
        +NumIndices() int
    }
    
    class DecodableAmDiagGmm {
        +am_gmm
        +features
        +trans_model
    }
    
    class DecodableAmNnet {
        +am_nnet
        +trans_model
        +features
    }
    
    DecodableInterface <|-- DecodableAmDiagGmm
    DecodableInterface <|-- DecodableAmNnet
    
    DecodableInterface -- LatticeFasterDecoder : uses
```

Sources: [src/itf/decodable-itf.h](), [src/decoder/lattice-faster-decoder.cc:276](), [src/decoder/lattice-faster-decoder.cc:590-628]()

## Use in Kaldi Binaries

The decoding system is used in several Kaldi command-line tools:

| Binary | Main Decoder Used | Purpose |
|--------|-------------------|---------|
| `decode-faster` | FasterDecoder | Basic decoding |
| `gmm-decode-faster` | FasterDecoder | GMM-based decoding |
| `gmm-latgen-faster` | LatticeFasterDecoder | GMM-based lattice generation |
| `latgen-faster-mapped` | LatticeFasterDecoder | Language model rescoring with lattices |
| `gmm-decode-biglm-faster` | BiglmFasterDecoder | Decoding with large language models |
| `gmm-latgen-biglm-faster` | LatticeBiglmFasterDecoder | Large LM lattice generation |

Sources: [src/bin/Makefile:7-26](), [src/gmmbin/Makefile:7-29](), [src/latbin/Makefile:10-29]()

## Performance Considerations

For optimal decoding performance:

1. **Beam Size**: The `beam` parameter has the largest impact on the speed/accuracy trade-off
2. **Max Active Tokens**: Limiting `max_active` can prevent memory issues on large vocabularies
3. **Pruning Interval**: Adjusting `prune_interval` can reduce overhead on long utterances
4. **Hash Ratio**: Increasing `hash_ratio` may improve speed at the cost of memory

The optimal configuration depends on the specific task, vocabulary size, acoustic model complexity, and available hardware resources.

Sources: [src/decoder/lattice-faster-decoder.h:38-63](), [src/decoder/lattice-faster-decoder.cc:652-719]()

---

# Page: Lattice Generation

# Lattice Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decoder/biglm-faster-decoder.h](src/decoder/biglm-faster-decoder.h)
- [src/decoder/decodable-matrix.cc](src/decoder/decodable-matrix.cc)
- [src/decoder/decoder-wrappers.cc](src/decoder/decoder-wrappers.cc)
- [src/decoder/decoder-wrappers.h](src/decoder/decoder-wrappers.h)
- [src/decoder/faster-decoder.cc](src/decoder/faster-decoder.cc)
- [src/decoder/faster-decoder.h](src/decoder/faster-decoder.h)
- [src/decoder/grammar-fst.cc](src/decoder/grammar-fst.cc)
- [src/decoder/grammar-fst.h](src/decoder/grammar-fst.h)
- [src/decoder/lattice-biglm-faster-decoder.h](src/decoder/lattice-biglm-faster-decoder.h)
- [src/decoder/lattice-faster-decoder.cc](src/decoder/lattice-faster-decoder.cc)
- [src/decoder/lattice-faster-decoder.h](src/decoder/lattice-faster-decoder.h)
- [src/decoder/lattice-faster-online-decoder.cc](src/decoder/lattice-faster-online-decoder.cc)
- [src/decoder/lattice-faster-online-decoder.h](src/decoder/lattice-faster-online-decoder.h)
- [src/decoder/lattice-incremental-decoder.cc](src/decoder/lattice-incremental-decoder.cc)
- [src/decoder/lattice-incremental-decoder.h](src/decoder/lattice-incremental-decoder.h)
- [src/decoder/lattice-incremental-online-decoder.cc](src/decoder/lattice-incremental-online-decoder.cc)
- [src/decoder/lattice-incremental-online-decoder.h](src/decoder/lattice-incremental-online-decoder.h)
- [src/decoder/lattice-simple-decoder.cc](src/decoder/lattice-simple-decoder.cc)
- [src/decoder/lattice-simple-decoder.h](src/decoder/lattice-simple-decoder.h)
- [src/decoder/simple-decoder.cc](src/decoder/simple-decoder.cc)
- [src/decoder/simple-decoder.h](src/decoder/simple-decoder.h)
- [src/doc/grammar.dox](src/doc/grammar.dox)
- [src/fstbin/make-grammar-fst.cc](src/fstbin/make-grammar-fst.cc)
- [src/fstext/grammar-context-fst.h](src/fstext/grammar-context-fst.h)
- [src/gmmbin/gmm-latgen-simple.cc](src/gmmbin/gmm-latgen-simple.cc)
- [src/nnet3bin/nnet3-latgen-grammar.cc](src/nnet3bin/nnet3-latgen-grammar.cc)
- [src/online2/online-nnet3-incremental-decoding.cc](src/online2/online-nnet3-incremental-decoding.cc)
- [src/util/hash-list-inl.h](src/util/hash-list-inl.h)
- [src/util/hash-list.h](src/util/hash-list.h)

</details>



## Introduction

This page describes the lattice generation process in the Kaldi speech recognition toolkit. Lattices are compact representations of multiple alternative recognition hypotheses along with their acoustic and language model scores. They are crucial for advanced ASR applications such as confidence estimation, keyword search, and second-pass rescoring. 

For information about the decoding process in general, see [Decoding System](#5) and for details on grammar integration, see [Grammar Integration](#5.2).

## Overview of Lattice Generation

In Kaldi, lattices are generated during the decoding process, where the system explores multiple hypothesis paths through the search space. Rather than only keeping the single best path, lattice generation preserves a network of alternative hypotheses, each with associated scores.

```mermaid
flowchart TD
    subgraph "Lattice Generation Pipeline"
        direction LR
        Audio[("Audio\nSignal")] --> Features["Feature\nExtraction"]
        Features --> Decodable["Decodable\nInterface"]
        HCLG["HCLG.fst\n(Decoding Graph)"] --> Decoder["Lattice\nDecoder"]
        Decodable --> Decoder
        Decoder --> RawLattice["Raw\nLattice"]
        RawLattice --> Determinization["Lattice\nDeterminization"]
        Determinization --> FinalLattice["Final\nLattice"]
        RawLattice --> |"ShortestPath"| BestPath["Best Path\nTranscript"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.h:297-305](), [src/decoder/lattice-faster-decoder.cc:114-197]()

## Key Data Structures

Lattice generation relies on several key data structures that represent partial hypotheses and their relationships.

### Token

The `Token` class represents a partial decoding hypothesis up to a certain point and state in the FST:

```mermaid
classDiagram
    class Token {
        +BaseFloat tot_cost
        +BaseFloat extra_cost
        +ForwardLink* links
        +Token* next
        +Token* backpointer (for online decoder)
    }
    
    class ForwardLink {
        +Token* next_tok
        +Label ilabel
        +Label olabel
        +BaseFloat graph_cost
        +BaseFloat acoustic_cost
        +ForwardLink* next
    }
    
    Token "1" --> "0..*" ForwardLink : has
    ForwardLink --> Token : points to
```

Sources: [src/decoder/lattice-faster-decoder.h:117-177](), [src/decoder/lattice-faster-decoder.h:142-164]()

The `Token` class includes:
- `tot_cost`: Total cost (acoustic + graph) from the beginning of the utterance
- `extra_cost`: Used in pruning to represent the minimum cost difference between this path and the best path
- `links`: Points to a singly linked list of forward links to other tokens
- `next`: Used to form a linked list of tokens active on the same frame
- `backpointer`: Used in some decoder variants for quick best-path extraction

### ForwardLink

The `ForwardLink` structure connects tokens and represents transitions between states:
- `next_tok`: The destination token
- `ilabel` and `olabel`: Input and output labels on the arc
- `graph_cost`: Language model cost of the transition
- `acoustic_cost`: Acoustic cost of the transition
- `next`: Next in the singly linked list of forward links from a token

Sources: [src/decoder/lattice-faster-decoder.h:117-135]()

## Lattice Generation Process

### 1. Token Generation and Expansion

During decoding, tokens are created for each active state at each frame. The decoder maintains a set of active tokens for each frame:

```mermaid
flowchart LR
    subgraph "Token Expansion"
        direction TB
        Emitting["ProcessEmitting()"] --> |"Create new tokens"| NextTokens["Tokens on frame t+1"]
        Nonemitting["ProcessNonemitting()"] --> |"Expand via epsilon transitions"| SameFrameTokens["More tokens on frame t+1"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.cc:723-784](), [src/decoder/lattice-faster-decoder.cc:1014-1072]()

The process involves:
1. `ProcessEmitting()`: Process transitions with acoustic costs, creating tokens on the next frame
2. `ProcessNonemitting()`: Process epsilon transitions (no acoustic cost), creating more tokens on the same frame
3. Pruning: Remove unlikely tokens to keep the search space manageable

### 2. Building Forward Links

During token expansion, forward links are created to connect tokens. These links represent transitions in the decoding graph and store both graph and acoustic costs.

```mermaid
flowchart TD
    subgraph "Token Network"
        direction LR
        Tok1["Token\nState=1\nFrame=t"] --> |"ForwardLink\nilabel=a\nacoustic_cost=1.2\ngraph_cost=0.5"| Tok2["Token\nState=2\nFrame=t+1"]
        Tok1 --> |"ForwardLink\nilabel=b\nacoustic_cost=0.9\ngraph_cost=0.8"| Tok3["Token\nState=3\nFrame=t+1"]
        Tok2 --> |"ForwardLink\nilabel=c\nacoustic_cost=1.0\ngraph_cost=0.3"| Tok4["Token\nState=4\nFrame=t+2"]
        Tok3 --> |"ForwardLink\nilabel=d\nacoustic_cost=1.5\ngraph_cost=0.2"| Tok5["Token\nState=5\nFrame=t+2"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.cc:307-379]()

Forward links are pruned based on the lattice beam, which controls how many alternative paths are preserved in the lattice.

### 3. Converting to Raw Lattice

After decoding, the `GetRawLattice()` method converts the token network into a lattice FST:

```mermaid
flowchart LR
    subgraph "Raw Lattice Generation"
        direction TB
        TokenNetwork["Token Network"] --> CreateStates["Create states for each token"]
        CreateStates --> CreateArcs["Create arcs for each forward link"]
        CreateArcs --> SetStartFinal["Set start and final states"]
        SetStartFinal --> RawLattice["Raw Lattice"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.cc:114-197]()

The process involves:
1. Creating a state in the lattice for each token
2. Creating arcs in the lattice for each forward link
3. Setting the start state (corresponding to the initial token)
4. Setting final states (tokens in the final frame that can reach final states in the original FST)

### 4. Lattice Determinization and Output

The raw lattice can then be:
1. Determinized to produce a more compact lattice (`GetLattice()`)
2. Converted to the best path (`GetBestPath()`)

```mermaid
flowchart TD
    subgraph "Lattice Processing"
        direction LR
        RawLattice["Raw Lattice"] --> |"Determinize"| CompactLattice["Compact Lattice\n(Determinized)"]
        RawLattice --> |"ShortestPath"| BestPath["Best Path"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.cc:203-224](), [src/decoder/lattice-faster-decoder.cc:102-109]()

## Main Decoder Classes for Lattice Generation

Kaldi provides multiple decoder implementations for generating lattices:

```mermaid
classDiagram
    class LatticeFasterDecoderTpl {
        +Decode()
        +GetRawLattice()
        +GetLattice()
        +GetBestPath()
    }
    
    class LatticeFasterOnlineDecoderTpl {
        +BestPathEnd()
        +TraceBackBestPath()
        +GetRawLatticePruned()
    }
    
    class LatticeSimpleDecoder {
        +Decode()
        +GetRawLattice()
        +GetLattice()
        +GetBestPath()
    }
    
    class LatticeIncrementalDecoderTpl {
        +UpdateLatticeDeterminization()
        +Determinize()
    }
    
    LatticeFasterDecoderTpl <|-- LatticeFasterOnlineDecoderTpl
```

Sources: [src/decoder/lattice-faster-decoder.h:242-541](), [src/decoder/lattice-faster-online-decoder.h:54-138](), [src/decoder/lattice-simple-decoder.h:76-312](), [src/decoder/lattice-incremental-decoder.h:130-250]()

### LatticeFasterDecoder

The primary lattice-generating decoder in Kaldi, optimized for speed and memory efficiency:
- Templated on the FST type and token type
- Uses an efficient token-passing algorithm with pruning
- Provides methods for extracting raw and determinized lattices

Sources: [src/decoder/lattice-faster-decoder.h:227-243]()

### LatticeFasterOnlineDecoder

Extends `LatticeFasterDecoder` with functionality optimized for online (streaming) recognition:
- Adds efficient best-path extraction during decoding
- Uses backpointer tokens to quickly trace back the best path
- Supports pruned lattice generation for faster results

Sources: [src/decoder/lattice-faster-online-decoder.h:43-53](), [src/decoder/lattice-faster-online-decoder.cc:33-173]()

### LatticeSimpleDecoder

A simpler implementation of lattice generation:
- Easier to understand, primarily for didactic purposes
- Less optimized than `LatticeFasterDecoder`
- Useful for debugging more complex decoders

Sources: [src/decoder/lattice-simple-decoder.h:72-76]()

### LatticeIncrementalDecoder

A specialized decoder that performs lattice determinization incrementally during decoding:
- Reduces latency by spreading determinization work throughout the decoding process
- Useful for real-time applications with long utterances
- Avoids the latency spike that occurs when generating a lattice at the end of decoding

Sources: [src/decoder/lattice-incremental-decoder.h:33-45]()

## Key Methods for Lattice Generation

### GetRawLattice

Extracts a raw lattice from the token network:

```mermaid
flowchart TD
    subgraph "GetRawLattice Method"
        Start["Start"] --> CreateStateMap["Create mapping from tokens to states"]
        CreateStateMap --> SetStart["Set start state"]
        SetStart --> IterateTokens["Iterate through tokens by frame"]
        IterateTokens --> ForEachToken["For each token"]
        ForEachToken --> ForEachLink["For each forward link"]
        ForEachLink --> AddArc["Add arc to lattice"]
        ForEachLink --> BackToToken["Next forward link"]
        BackToToken --> ForEachLink
        ForEachToken --> NextToken["Next token"]
        NextToken --> ForEachToken
        IterateTokens --> SetFinal["Set final states/costs"]
        SetFinal --> End["Return lattice"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.cc:114-197]()

Key aspects:
- Creates a state in the output FST for each token
- Creates an arc for each forward link
- Applies cost offsets to maintain proper acoustic costs
- Sets final state probabilities based on the original FST's final states

### GetBestPath

Extracts the single best path from the raw lattice:

```mermaid
flowchart LR
    subgraph "GetBestPath Method"
        GetRawLat["GetRawLattice()"] --> ShortestPath["ShortestPath()"]
        ShortestPath --> BestPath["Best Path Lattice"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.cc:102-109]()

This method:
1. Calls `GetRawLattice()` to generate the raw lattice
2. Uses OpenFst's `ShortestPath()` function to extract the best path

### GetLattice (Determinized)

Produces a determinized compact lattice:

```mermaid
flowchart TD
    subgraph "GetLattice Method"
        GetRawLat["GetRawLattice()"] --> Invert["Invert()"]
        Invert --> ArcSort["ArcSort()"]
        ArcSort --> Determinize["DeterminizeLatticePruned()"]
        Determinize --> Connect["Connect()"]
        Connect --> CompactLattice["Compact Lattice"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.cc:203-224]()

This method:
1. Gets the raw lattice
2. Inverts it (swaps input and output labels)
3. Sorts arcs for more efficient determinization
4. Applies lattice determinization with pruning
5. Removes unreachable states

## Pruning in Lattice Generation

Several pruning mechanisms are employed to keep lattice generation efficient:

### Beam Pruning

Tokens and forward links are pruned based on beam parameters:
- `beam`: Controls the beam for token pruning during decoding
- `lattice_beam`: Controls the beam for forward link pruning (determines lattice density)

```mermaid
flowchart LR
    subgraph "Pruning Mechanisms"
        direction TB
        TokenPrune["Token Pruning\n(beam)"] --> |"Fewer active tokens"| DecodeSpeed["Faster Decoding"]
        LinkPrune["Forward Link Pruning\n(lattice_beam)"] --> |"Sparser lattice"| LatticeSize["Smaller Lattice"]
    end
```

Sources: [src/decoder/lattice-faster-decoder.h:38-73](), [src/decoder/lattice-faster-decoder.cc:307-379]()

### PruneForwardLinks

Prunes forward links based on their extra cost:
- Removes links with costs exceeding the lattice beam
- Updates token extra costs based on surviving links
- Helps control the density of the resulting lattice

Sources: [src/decoder/lattice-faster-decoder.cc:307-379]()

### PruneActiveTokens

Prunes active tokens to maintain a manageable search space:
- Keeps tokens within the beam of the best token
- Applies minimum and maximum active token constraints
- Helps balance between speed and accuracy

Sources: [src/decoder/lattice-faster-decoder.cc:514-542]()

## Conclusion

Lattice generation in Kaldi provides a powerful mechanism for representing multiple recognition hypotheses with their associated scores. The process builds on the token-passing decoding algorithm to create a network of tokens and links, which is then converted into a lattice FST. Various decoder implementations offer different trade-offs between simplicity, speed, and online operation, while pruning mechanisms help control the size and density of the resulting lattices.

The resulting lattices can be used for:
- N-best list generation
- Confidence score estimation
- Keyword search and spoken term detection
- Second-pass rescoring with more complex language models
- Speaker adaptation
- Minimum Bayes risk decoding

Understanding the lattice generation process is crucial for leveraging the full power of the Kaldi toolkit for advanced speech recognition applications.

---

# Page: Grammar Integration

# Grammar Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decoder/biglm-faster-decoder.h](src/decoder/biglm-faster-decoder.h)
- [src/decoder/decodable-matrix.cc](src/decoder/decodable-matrix.cc)
- [src/decoder/decoder-wrappers.cc](src/decoder/decoder-wrappers.cc)
- [src/decoder/decoder-wrappers.h](src/decoder/decoder-wrappers.h)
- [src/decoder/faster-decoder.cc](src/decoder/faster-decoder.cc)
- [src/decoder/faster-decoder.h](src/decoder/faster-decoder.h)
- [src/decoder/grammar-fst.cc](src/decoder/grammar-fst.cc)
- [src/decoder/grammar-fst.h](src/decoder/grammar-fst.h)
- [src/decoder/lattice-biglm-faster-decoder.h](src/decoder/lattice-biglm-faster-decoder.h)
- [src/decoder/lattice-faster-decoder.cc](src/decoder/lattice-faster-decoder.cc)
- [src/decoder/lattice-faster-decoder.h](src/decoder/lattice-faster-decoder.h)
- [src/decoder/lattice-faster-online-decoder.cc](src/decoder/lattice-faster-online-decoder.cc)
- [src/decoder/lattice-faster-online-decoder.h](src/decoder/lattice-faster-online-decoder.h)
- [src/decoder/lattice-incremental-decoder.cc](src/decoder/lattice-incremental-decoder.cc)
- [src/decoder/lattice-incremental-decoder.h](src/decoder/lattice-incremental-decoder.h)
- [src/decoder/lattice-incremental-online-decoder.cc](src/decoder/lattice-incremental-online-decoder.cc)
- [src/decoder/lattice-incremental-online-decoder.h](src/decoder/lattice-incremental-online-decoder.h)
- [src/decoder/lattice-simple-decoder.cc](src/decoder/lattice-simple-decoder.cc)
- [src/decoder/lattice-simple-decoder.h](src/decoder/lattice-simple-decoder.h)
- [src/decoder/simple-decoder.cc](src/decoder/simple-decoder.cc)
- [src/decoder/simple-decoder.h](src/decoder/simple-decoder.h)
- [src/doc/grammar.dox](src/doc/grammar.dox)
- [src/fstbin/make-grammar-fst.cc](src/fstbin/make-grammar-fst.cc)
- [src/fstext/grammar-context-fst.h](src/fstext/grammar-context-fst.h)
- [src/gmmbin/gmm-latgen-simple.cc](src/gmmbin/gmm-latgen-simple.cc)
- [src/nnet3bin/nnet3-latgen-grammar.cc](src/nnet3bin/nnet3-latgen-grammar.cc)
- [src/online2/online-nnet3-incremental-decoding.cc](src/online2/online-nnet3-incremental-decoding.cc)
- [src/util/hash-list-inl.h](src/util/hash-list-inl.h)
- [src/util/hash-list.h](src/util/hash-list.h)

</details>



This page details the Grammar Integration system in Kaldi, which allows for dynamic composition of grammar finite-state transducers (FSTs) during decoding. Unlike static FST composition at compile time, this approach enables the incorporation of grammars on-the-fly, which is particularly useful for applications that require dynamic vocabularies or rule sets. The system is specifically designed for left-biphone context models (including chain models), allowing efficient integration of user-defined grammars with pre-compiled HCLG components.

For information about general decoding mechanisms in Kaldi, see [Decoding System](#5) and [Lattice Generation](#5.1).

## Core Concepts

Grammar integration in Kaldi centers around the idea of splitting the usual HCLG transducer into pre-compiled components and dynamically stitched parts. This approach is inspired by OpenFst's `Replace()` operation but extends it with special handling for phonetic context.

Key features include:
- Support for on-the-fly grammar composition
- Efficient reuse of pre-compiled graph components
- Integration with the existing decoder infrastructure
- Limited to left-biphone models (which includes chain models)

```mermaid
graph TD
    subgraph "Grammar Integration Architecture"
        GrammarFst["GrammarFst"]
        TopFst["Top FST"]
        Nonterminals["User-defined Nonterminals"]
        Instances["FST Instances"]
        
        GrammarFst --> TopFst
        GrammarFst --> Nonterminals
        Nonterminals --> Instances
        
        Decoder["LatticeFasterDecoder"]
        Decoder -- "Uses" --> GrammarFst
    end
    
    Decodable["DecodableInterface"]
    Decodable --> Decoder
    
    Decoder --> Lattice["Output Lattice"]
```

Sources: [src/decoder/grammar-fst.h:100-467](), [src/decoder/grammar-fst.cc:27-447]()

## Grammar FST Implementation

The `GrammarFstTpl` class is the core component that implements grammar-based FSTs. It works by stitching together multiple FSTs at runtime, with support for recursive invocation through nonterminal symbols.

### Key Components

| Component | Description |
|-----------|-------------|
| `top_fst_` | The top-level FST of the grammar |
| `ifsts_` | A list of pairs (nonterminal-symbol, FST) |
| `nonterminal_map_` | Maps nonterminal symbols to their corresponding FST indices |
| `instances_` | FST instances created on demand for nonterminal references |
| `entry_arcs_` | Entry points into FSTs for different left-context phones |

Sources: [src/decoder/grammar-fst.h:110-333]()

### State Representation

The `GrammarFstTpl` uses a specialized state ID representation that combines FST instance ID and state ID within that instance:

```mermaid
graph LR
    subgraph "GrammarFst StateId"
        HighBits["Instance ID<br>(High 32 bits)"]
        LowBits["State ID<br>(Low 32 bits)"]
    end
```

This allows the decoder to track states across different FST instances while maintaining a single state ID space.

Sources: [src/decoder/grammar-fst.h:104-109](), [src/decoder/grammar-fst.h:184-193]()

## Nonterminal Symbols

Nonterminal symbols are special labels in the FSTs that indicate transitions to other FSTs. They are encoded with phonetic context information to maintain proper context across boundaries.

```mermaid
flowchart TD
    subgraph "Nonterminal Types"
        Begin["#nonterm_begin"]
        End["#nonterm_end"]
        Reenter["#nonterm_reenter"]
        UserDefined["#nonterm:user_defined"]
    end
    
    subgraph "Grammar FST Processing"
        State1["State in FST 1"] 
        State2["State in FST 2"]
        State1 -- "#nonterm:foo + context" --> State2
        State2 -- "#nonterm_end + context" --> State1
    end
```

Key nonterminal types:
- `#nonterm_begin`: Used at entry points of sub-FSTs
- `#nonterm_end`: Used to return from sub-FSTs
- `#nonterm_reenter`: Used for re-entering FSTs with different contexts
- `#nonterm:xxx`: User-defined nonterminals for custom grammar elements

Sources: [src/decoder/grammar-fst.cc:68-87](), [src/decoder/grammar-fst.cc:170-193]()

## Dynamic Expansion of States

When the decoder requests information about states in a `GrammarFst`, the FST dynamically expands states with nonterminal transitions:

```mermaid
sequenceDiagram
    participant Decoder as "LatticeFasterDecoder"
    participant GrammarFst as "GrammarFst"
    participant Instances as "FST Instances"
    
    Decoder->>GrammarFst: Request state expansion
    GrammarFst->>GrammarFst: Check if state has nonterminals
    
    alt Has user-defined nonterminal
        GrammarFst->>Instances: GetChildInstanceId()
        Instances-->>GrammarFst: Child FST instance
        GrammarFst->>GrammarFst: ExpandStateUserDefined()
    else Has #nonterm_end
        GrammarFst->>GrammarFst: ExpandStateEnd()
    end
    
    GrammarFst-->>Decoder: Return expanded state
```

The expansion process:
1. Analyzes the state to determine the nonterminal type
2. For user-defined nonterminals, creates or retrieves the target FST instance
3. For `#nonterm_end`, processes return transitions to parent FST
4. Combines arcs between FSTs with appropriate weight adjustments

Sources: [src/decoder/grammar-fst.cc:168-193](), [src/decoder/grammar-fst.cc:220-279](), [src/decoder/grammar-fst.cc:326-382]()

## Integration with Lattice Decoder

The `LatticeFasterDecoderTpl` class has been enhanced to work with `GrammarFst` through template specialization. This allows the decoder to handle the specialized state IDs and dynamic expansion of the grammar FST.

```mermaid
graph TD
    subgraph "Decoder Integration"
        LatticeFasterDecoder["LatticeFasterDecoder"]
        ArcIterator["ArcIterator<GrammarFst>"]
        Token["Token"]
        ForwardLink["ForwardLink"]
        
        LatticeFasterDecoder -- "uses" --> ArcIterator
        LatticeFasterDecoder -- "maintains" --> Token
        Token -- "contains" --> ForwardLink
    end
    
    GrammarFst["GrammarFst"]
    ArcIterator -- "iterates over" --> GrammarFst
```

The key integration points:
1. The decoder uses specialized arc iterators to handle GrammarFst states
2. Token management with additional context for grammar transitions
3. Special handling for final states and their associated costs

Sources: [src/decoder/lattice-faster-decoder.h:242-243](), [src/decoder/lattice-faster-decoder.cc:591-606]()

## Preparing FSTs for Grammar Integration

Before using FSTs with the grammar framework, they need to be prepared with the `PrepareForGrammarFst()` function. This function:

1. Ensures proper handling of nonterminal symbols
2. Optimizes states for efficient traversal
3. Ensures unique transitions for each left-context phone
4. Adds special final-probabilities to mark states with nonterminals

```mermaid
flowchart TD
    Start["FST"]
    Prepared["Grammar-ready FST"]
    
    Start --> A["Add/verify nonterminal markers"]
    A --> B["Input-determinize entry states"]
    B --> C["Fix arcs to final states"]
    C --> D["Add final probs to nonterminal states"]
    D --> Prepared
```

Sources: [src/decoder/grammar-fst.cc:542-586](), [src/decoder/grammar-fst.cc:612-635]()

## Creating a GrammarFst

The process of creating a `GrammarFst` involves:

1. Preparing a top-level FST
2. Preparing sub-FSTs for each nonterminal symbol
3. Setting up the nonterminal phones offset
4. Constructing the `GrammarFst` with the top FST and list of sub-FSTs

```mermaid
sequenceDiagram
    participant User
    participant PrepFunc as "PrepareForGrammarFst()"
    participant GrammarFst
    
    User->>PrepFunc: Prepare top-level FST
    User->>PrepFunc: Prepare sub-FSTs
    User->>GrammarFst: Construct with top FST and sub-FSTs
    GrammarFst->>GrammarFst: Init()
    GrammarFst->>GrammarFst: InitNonterminalMap()
    GrammarFst->>GrammarFst: InitEntryArcs(0)
    GrammarFst->>GrammarFst: InitInstances()
```

Sources: [src/decoder/grammar-fst.cc:27-51](), [src/decoder/grammar-fst.cc:384-407]()

## Usage with Decoder

To use a GrammarFst with the lattice decoder:

1. Create and prepare the top-level and sub-FSTs
2. Construct a GrammarFst with these FSTs
3. Initialize a LatticeFasterDecoder with the GrammarFst
4. Run decoding with your DecodableInterface implementation
5. Retrieve the resulting lattice

The decoder will handle the dynamic expansion of GrammarFst states during the decoding process, allowing for efficient composition of complex grammars at runtime.

Sources: [src/decoder/lattice-faster-decoder.h:227-241](), [src/nnet3bin/nnet3-latgen-grammar.cc]()

## Example Applications

Common use cases for grammar integration include:

- Voice command systems with dynamic command sets
- Contact list or vocabulary lookups that change frequently
- Interactive systems where grammar rules are generated on-the-fly
- Applications where compiling the entire HCLG graph would be prohibitively expensive

Sources: [src/doc/grammar.dox:23-43]()

## Limitations

The grammar integration framework has some important limitations:

1. Only works with left-biphone context models (including chain models)
2. Requires special preparation of FSTs before they can be used
3. May have higher computational overhead than static HCLG composition
4. Requires careful handling of nonterminal symbols and contexts

For cases with small, fixed grammars, direct compilation into the HCLG graph is usually simpler and more efficient.

Sources: [src/doc/grammar.dox:35-42]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/wsj/s5/steps/nnet3/chain/get_egs.sh](egs/wsj/s5/steps/nnet3/chain/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/get_egs.sh](egs/wsj/s5/steps/nnet3/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh](egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_targets.sh](egs/wsj/s5/steps/nnet3/get_egs_targets.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train.sh](egs/wsj/s5/steps/nnet3/tdnn/train.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh](egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh)
- [egs/wsj/s5/steps/online/prepare_online_decoding.sh](egs/wsj/s5/steps/online/prepare_online_decoding.sh)
- [src/chain/Makefile](src/chain/Makefile)
- [src/chain/chain-datastruct.h](src/chain/chain-datastruct.h)
- [src/chain/chain-den-graph.cc](src/chain/chain-den-graph.cc)
- [src/chain/chain-den-graph.h](src/chain/chain-den-graph.h)
- [src/chain/chain-denominator.cc](src/chain/chain-denominator.cc)
- [src/chain/chain-denominator.h](src/chain/chain-denominator.h)
- [src/chain/chain-kernels-ansi.h](src/chain/chain-kernels-ansi.h)
- [src/chain/chain-kernels.cu](src/chain/chain-kernels.cu)
- [src/chain/chain-numerator.cc](src/chain/chain-numerator.cc)
- [src/chain/chain-numerator.h](src/chain/chain-numerator.h)
- [src/chain/chain-supervision-test.cc](src/chain/chain-supervision-test.cc)
- [src/chain/chain-supervision.cc](src/chain/chain-supervision.cc)
- [src/chain/chain-supervision.h](src/chain/chain-supervision.h)
- [src/chain/chain-training.cc](src/chain/chain-training.cc)
- [src/chain/chain-training.h](src/chain/chain-training.h)
- [src/chainbin/Makefile](src/chainbin/Makefile)
- [src/chainbin/chain-make-num-fst-e2e.cc](src/chainbin/chain-make-num-fst-e2e.cc)
- [src/chainbin/nnet3-chain-get-egs.cc](src/chainbin/nnet3-chain-get-egs.cc)
- [src/cudamatrix/cu-sparse-matrix-test.cc](src/cudamatrix/cu-sparse-matrix-test.cc)
- [src/cudamatrix/cu-sparse-matrix.h](src/cudamatrix/cu-sparse-matrix.h)
- [src/feat/feature-common-inl.h](src/feat/feature-common-inl.h)
- [src/feat/feature-common.h](src/feat/feature-common.h)
- [src/feat/online-feature.cc](src/feat/online-feature.cc)
- [src/feat/online-feature.h](src/feat/online-feature.h)
- [src/feat/pitch-functions-test.cc](src/feat/pitch-functions-test.cc)
- [src/feat/pitch-functions.cc](src/feat/pitch-functions.cc)
- [src/feat/pitch-functions.h](src/feat/pitch-functions.h)
- [src/feat/resample-test.cc](src/feat/resample-test.cc)
- [src/feat/resample.cc](src/feat/resample.cc)
- [src/feat/resample.h](src/feat/resample.h)
- [src/featbin/compare-feats.cc](src/featbin/compare-feats.cc)
- [src/featbin/compute-and-process-kaldi-pitch-feats.cc](src/featbin/compute-and-process-kaldi-pitch-feats.cc)
- [src/featbin/compute-kaldi-pitch-feats.cc](src/featbin/compute-kaldi-pitch-feats.cc)
- [src/featbin/process-kaldi-pitch-feats.cc](src/featbin/process-kaldi-pitch-feats.cc)
- [src/itf/decodable-itf.h](src/itf/decodable-itf.h)
- [src/itf/online-feature-itf.h](src/itf/online-feature-itf.h)
- [src/matrix/Makefile](src/matrix/Makefile)
- [src/matrix/compressed-matrix.cc](src/matrix/compressed-matrix.cc)
- [src/matrix/compressed-matrix.h](src/matrix/compressed-matrix.h)
- [src/matrix/kaldi-matrix-inl.h](src/matrix/kaldi-matrix-inl.h)
- [src/matrix/matrix-common.h](src/matrix/matrix-common.h)
- [src/matrix/matrix-lib.h](src/matrix/matrix-lib.h)
- [src/matrix/sparse-matrix-test.cc](src/matrix/sparse-matrix-test.cc)
- [src/matrix/sparse-matrix.cc](src/matrix/sparse-matrix.cc)
- [src/matrix/sparse-matrix.h](src/matrix/sparse-matrix.h)
- [src/nnet3/nnet-chain-example.cc](src/nnet3/nnet-chain-example.cc)
- [src/nnet3/nnet-chain-example.h](src/nnet3/nnet-chain-example.h)
- [src/nnet3/nnet-discriminative-example.cc](src/nnet3/nnet-discriminative-example.cc)
- [src/nnet3/nnet-discriminative-example.h](src/nnet3/nnet-discriminative-example.h)
- [src/nnet3/nnet-example-test.cc](src/nnet3/nnet-example-test.cc)
- [src/nnet3/nnet-example-utils.cc](src/nnet3/nnet-example-utils.cc)
- [src/nnet3/nnet-example-utils.h](src/nnet3/nnet-example-utils.h)
- [src/nnet3/nnet-example.cc](src/nnet3/nnet-example.cc)
- [src/nnet3/nnet-example.h](src/nnet3/nnet-example.h)
- [src/nnet3bin/cuda-gpu-available.cc](src/nnet3bin/cuda-gpu-available.cc)
- [src/nnet3bin/nnet3-compute-batch.cc](src/nnet3bin/nnet3-compute-batch.cc)
- [src/nnet3bin/nnet3-discriminative-get-egs.cc](src/nnet3bin/nnet3-discriminative-get-egs.cc)
- [src/nnet3bin/nnet3-discriminative-merge-egs.cc](src/nnet3bin/nnet3-discriminative-merge-egs.cc)
- [src/nnet3bin/nnet3-get-egs-dense-targets.cc](src/nnet3bin/nnet3-get-egs-dense-targets.cc)
- [src/nnet3bin/nnet3-get-egs.cc](src/nnet3bin/nnet3-get-egs.cc)
- [src/nnet3bin/nnet3-latgen-faster-batch.cc](src/nnet3bin/nnet3-latgen-faster-batch.cc)
- [src/nnet3bin/nnet3-xvector-compute.cc](src/nnet3bin/nnet3-xvector-compute.cc)
- [src/online2/Makefile](src/online2/Makefile)
- [src/online2/online-endpoint.cc](src/online2/online-endpoint.cc)
- [src/online2/online-endpoint.h](src/online2/online-endpoint.h)
- [src/online2/online-feature-pipeline.cc](src/online2/online-feature-pipeline.cc)
- [src/online2/online-feature-pipeline.h](src/online2/online-feature-pipeline.h)
- [src/online2/online-gmm-decoding.cc](src/online2/online-gmm-decoding.cc)
- [src/online2/online-gmm-decoding.h](src/online2/online-gmm-decoding.h)
- [src/online2/online-nnet2-decoding.cc](src/online2/online-nnet2-decoding.cc)
- [src/online2/online-nnet2-decoding.h](src/online2/online-nnet2-decoding.h)
- [src/online2bin/Makefile](src/online2bin/Makefile)
- [src/online2bin/online2-wav-gmm-latgen-faster.cc](src/online2bin/online2-wav-gmm-latgen-faster.cc)

</details>



Feature extraction is a critical component of the Kaldi speech recognition toolkit that transforms raw audio waveforms into feature vectors suitable for acoustic modeling. This page documents the feature extraction framework in Kaldi, covering both standard spectral features (MFCC, PLP, Filterbank) and specialized features like pitch tracking. For information about online feature extraction in real-time ASR systems, see [Online Feature Extraction](#6.1).

## Feature Types and Components

Kaldi implements several standard speech feature extraction methods and provides a flexible architecture for processing them in both offline (batch) and online (streaming) modes.

```mermaid
graph TD
    A["Raw Audio"] --> B["Framing & Windowing"]
    B --> C["Feature Computation"]
    
    C --> D1["MFCC"]
    C --> D2["PLP"]
    C --> D3["Filterbank"]
    C --> D4["Pitch"]
    
    D1 --> E["Feature Processing"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    subgraph "Feature Processing"
        E1["CMVN (Mean/Variance Normalization)"]
        E2["Delta Features"]
        E3["Splicing/Context"]
    end
    
    E --> F["Feature Vectors for Model Training/Decoding"]
```

Sources:
- [src/feat/online-feature.h:126-186]()
- [src/feat/pitch-functions.h:41-54]()

### Core Feature Extraction Classes

The feature extraction system is designed around interfaces that enable both offline and online processing. Key classes include:

| Feature Type | Offline Computer | Online Extractor |
|--------------|------------------|------------------|
| MFCC | `MfccComputer` | `OnlineMfcc` |
| PLP | `PlpComputer` | `OnlinePlp` |
| Filterbank | `FbankComputer` | `OnlineFbank` |
| Pitch | N/A | `OnlinePitchFeature` |

These classes handle the computation of features from windowed frames of audio data. The online extractors are instantiations of the `OnlineGenericBaseFeature<C>` template class, where `C` is the corresponding computer class.

Sources:
- [src/feat/online-feature.h:77-156]()
- [src/feat/online-feature.h:158-160]()
- [src/feat/pitch-functions.h:300-325]()

## Feature Extraction Pipeline

The feature extraction pipeline consists of several stages that transform raw audio into feature vectors:

```mermaid
flowchart TD
    A["AcceptWaveform()"] --> B["Resampling (if necessary)"]
    B --> C["Feature frame extraction"]
    C --> D["Window function application"]
    D --> E["Feature computation (MFCC/PLP/etc.)"]
    E --> F["Features storage"]
    F --> G["GetFrame() access"]
```

During extraction, the system:
1. Accepts chunks of waveform data
2. Optionally resamples to the expected sampling rate
3. Extracts frames of the appropriate length with overlap
4. Applies a window function (e.g., Hamming window)
5. Computes the specific feature type
6. Stores features for later retrieval

Sources:
- [src/feat/online-feature.cc:130-186]()
- [src/feat/online-feature.cc:162-204]()

## Pitch Feature Extraction

Kaldi implements a specialized pitch tracking algorithm described in "A Pitch Extraction Algorithm Tuned for Automatic Speech Recognition" (Ghahremani et al., 2014). The pitch extraction provides both pitch estimates and probability-of-voicing (POV) measures.

```mermaid
graph TD
    A["Audio Input"] --> B["Resampling to target rate"]
    B --> C["Frame Extraction"]
    C --> D["NCCF Computation"]
    D --> E["Viterbi Pitch Tracking"]
    E --> F1["Pitch Estimation"]
    E --> F2["POV Estimation"]
    F1 --> G["Post-Processing"]
    F2 --> G
    G --> H["Pitch Features"]
    
    subgraph "Post-Processing Options"
        I1["Normalized log-pitch"]
        I2["Delta pitch"]
        I3["POV feature"]
        I4["Raw log-pitch"]
    end
```

The pitch extraction process involves:

1. **NCCF Computation**: Computing normalized cross-correlation at different time lags
2. **Viterbi Tracking**: Using dynamic programming to find the optimal pitch track
3. **Post-Processing**: Generating final features from raw pitch estimates

The `PitchExtractionOptions` struct controls the pitch extraction parameters, and `ProcessPitchOptions` controls how the raw pitch estimates are converted into final features.

Sources:
- [src/feat/pitch-functions.cc:102-122]()
- [src/feat/pitch-functions.cc:131-150]()
- [src/feat/pitch-functions.cc:157-167]()
- [src/feat/pitch-functions.h:42-210]()
- [src/feat/pitch-functions.h:212-290]()

### Key Pitch Extraction Components

The pitch extraction system includes several interacting components:

| Component | Purpose |
|-----------|---------|
| `OnlinePitchFeature` | Main interface for online pitch extraction |
| `OnlinePitchFeatureImpl` | Implementation class with internal state |
| `OnlineProcessPitch` | Post-processes raw pitch features |
| `PitchFrameInfo` | Stores frame-level pitch information |
| `NccfInfo` | Caches NCCF computations for efficient processing |

The output pitch features can include:
- Probability of voicing (POV)
- Normalized log-pitch
- Delta pitch
- Raw log-pitch

Sources:
- [src/feat/pitch-functions.cc:195-281]()
- [src/feat/pitch-functions.cc:574-713]()
- [src/feat/pitch-functions.h:300-408]()

## Online Feature Processing

The online feature extraction system is designed to process streaming audio in chunks, maintaining state between calls and producing features incrementally. This is crucial for real-time ASR applications.

```mermaid
classDiagram
    class OnlineFeatureInterface {
        <<interface>>
        +Dim()
        +IsLastFrame()
        +NumFramesReady()
        +GetFrame()
        +FrameShiftInSeconds()
    }
    
    class OnlineBaseFeature {
        <<interface>>
        +AcceptWaveform()
        +InputFinished()
    }
    
    class OnlineGenericBaseFeature~C~ {
        -C computer_
        -RecyclingVector features_
        -Vector waveform_remainder_
        +AcceptWaveform()
        +InputFinished()
        +ComputeFeatures()
    }
    
    class OnlineCmvn {
        -OnlineFeatureInterface* src_
        -OnlineCmvnOptions opts_
        +GetFrame()
    }
    
    OnlineFeatureInterface <|-- OnlineBaseFeature
    OnlineBaseFeature <|-- OnlineGenericBaseFeature
    OnlineFeatureInterface <|-- OnlineCmvn
    OnlineCmvn --> OnlineFeatureInterface : processes
    
    OnlineGenericBaseFeature <|-- OnlineMfcc
    OnlineGenericBaseFeature <|-- OnlinePlp
    OnlineGenericBaseFeature <|-- OnlineFbank
```

The `OnlineFeatureInterface` defines methods for accessing feature frames, while the `OnlineBaseFeature` interface adds methods for accepting new audio data. The `RecyclingVector` class efficiently manages memory for feature storage, allowing processing of unlimited-length audio without excessive memory usage.

Sources:
- [src/feat/online-feature.h:42-71]()
- [src/feat/online-feature.cc:26-37]()
- [src/feat/online-feature.h:77-156]()
- [src/feat/online-feature.cc:63-67]()

### CMVN in Online Mode

Cepstral Mean and Variance Normalization (CMVN) is an important technique for improving ASR robustness to different recording conditions. In online mode, CMVN must be applied incrementally, without seeing the entire utterance.

The `OnlineCmvn` class implements online CMVN by:
1. Using a sliding window of frames for statistics computation
2. Optionally leveraging global or speaker-specific statistics for initial frames
3. Supporting both mean and variance normalization

Sources:
- [src/feat/online-feature.h:203-408]()
- [src/feat/online-feature.cc:211-236]()
- [src/feat/online-feature.cc:238-249]()

## Configuration Options

The feature extraction system provides extensive configuration options to customize the behavior of different feature types:

### MFCC/PLP/Fbank Options

These features use common frame extraction options and type-specific spectral options.

### Pitch Extraction Options

`PitchExtractionOptions` provides detailed control over the pitch tracking algorithm:

| Parameter | Purpose |
|-----------|---------|
| `samp_freq` | Input sampling frequency |
| `frame_shift_ms` | Frame shift in milliseconds |
| `frame_length_ms` | Frame length in milliseconds |
| `min_f0` | Minimum F0 to search for (Hz) |
| `max_f0` | Maximum F0 to search for (Hz) |
| `soft_min_f0` | Soft minimum F0 constraint |
| `penalty_factor` | Cost factor for F0 changes |
| `nccf_ballast` | Helps ensure pitch continuity in unvoiced regions |
| `frame_subsampling_factor` | Lowering frame rate in pitch computation |

`ProcessPitchOptions` controls the post-processing of raw pitch features:

| Parameter | Purpose |
|-----------|---------|
| `pitch_scale` | Scaling factor for normalized log-pitch |
| `pov_scale` | Scaling factor for POV feature |
| `delta_pitch_scale` | Scaling for delta pitch feature |
| `normalization_left_context` | Left context for moving window normalization |
| `normalization_right_context` | Right context for moving window normalization |
| `add_pov_feature` | Whether to include POV in output |
| `add_normalized_log_pitch` | Whether to include normalized log-pitch |
| `add_delta_pitch` | Whether to include delta pitch |
| `add_raw_log_pitch` | Whether to include raw log-pitch |

Sources:
- [src/feat/pitch-functions.h:42-199]()
- [src/feat/pitch-functions.h:212-289]()

## Integration with Neural Network Training

The feature extraction system integrates with Kaldi's neural network training infrastructure through example generation scripts. These scripts:

1. Extract features from audio data
2. Apply CMVN and other processing
3. Create training examples for neural networks
4. Package examples in archives for efficient training

The example generation process is managed by scripts like `steps/nnet3/get_egs.sh` which coordinates the feature extraction and example creation pipeline.

Sources:
- [egs/wsj/s5/steps/nnet3/get_egs.sh:196-260]()
- [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:195-230]()

## Performance Considerations

The feature extraction system is designed with performance in mind:

1. **Memory Management**: `RecyclingVector` efficiently manages feature storage for long recordings
2. **Incremental Processing**: Online features process audio in chunks without requiring the entire utterance
3. **Reusable Computations**: Implementations cache intermediate results where possible
4. **Parallelization**: Feature extraction workload can be distributed across multiple jobs

Sources:
- [src/feat/online-feature.cc:26-37]()
- [src/feat/online-feature.cc:84-94]()
- [src/feat/pitch-functions.cc:556-561]()

## Feature Compression

For storage efficiency, Kaldi supports feature compression through the `CompressedMatrix` class. This allows features to be stored with reduced precision while maintaining adequate quality for ASR applications.

Compression options include:
- One-byte per element (suitable for speech features)
- Two-byte per element (higher precision)
- Various automatic range determination methods

Sources:
- [src/matrix/compressed-matrix.h:33-63]()
- [src/matrix/compressed-matrix.cc:26-42]()

---

# Page: Online Feature Extraction

# Online Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/wsj/s5/steps/online/prepare_online_decoding.sh](egs/wsj/s5/steps/online/prepare_online_decoding.sh)
- [src/feat/feature-common-inl.h](src/feat/feature-common-inl.h)
- [src/feat/feature-common.h](src/feat/feature-common.h)
- [src/feat/online-feature.cc](src/feat/online-feature.cc)
- [src/feat/online-feature.h](src/feat/online-feature.h)
- [src/feat/pitch-functions-test.cc](src/feat/pitch-functions-test.cc)
- [src/feat/pitch-functions.cc](src/feat/pitch-functions.cc)
- [src/feat/pitch-functions.h](src/feat/pitch-functions.h)
- [src/feat/resample-test.cc](src/feat/resample-test.cc)
- [src/feat/resample.cc](src/feat/resample.cc)
- [src/feat/resample.h](src/feat/resample.h)
- [src/featbin/compare-feats.cc](src/featbin/compare-feats.cc)
- [src/featbin/compute-and-process-kaldi-pitch-feats.cc](src/featbin/compute-and-process-kaldi-pitch-feats.cc)
- [src/featbin/compute-kaldi-pitch-feats.cc](src/featbin/compute-kaldi-pitch-feats.cc)
- [src/featbin/process-kaldi-pitch-feats.cc](src/featbin/process-kaldi-pitch-feats.cc)
- [src/itf/decodable-itf.h](src/itf/decodable-itf.h)
- [src/itf/online-feature-itf.h](src/itf/online-feature-itf.h)
- [src/online2/Makefile](src/online2/Makefile)
- [src/online2/online-endpoint.cc](src/online2/online-endpoint.cc)
- [src/online2/online-endpoint.h](src/online2/online-endpoint.h)
- [src/online2/online-feature-pipeline.cc](src/online2/online-feature-pipeline.cc)
- [src/online2/online-feature-pipeline.h](src/online2/online-feature-pipeline.h)
- [src/online2/online-gmm-decoding.cc](src/online2/online-gmm-decoding.cc)
- [src/online2/online-gmm-decoding.h](src/online2/online-gmm-decoding.h)
- [src/online2/online-nnet2-decoding.cc](src/online2/online-nnet2-decoding.cc)
- [src/online2/online-nnet2-decoding.h](src/online2/online-nnet2-decoding.h)
- [src/online2bin/Makefile](src/online2bin/Makefile)
- [src/online2bin/online2-wav-gmm-latgen-faster.cc](src/online2bin/online2-wav-gmm-latgen-faster.cc)

</details>



This document explains how Kaldi performs feature extraction in an online (streaming) fashion, where audio is processed incrementally as it becomes available rather than requiring the entire utterance at once. This is essential for real-time speech recognition applications where low latency is required. For information about general (offline) feature extraction, see [Feature Extraction](#6).

## Overview of Online Feature Extraction

Online feature extraction in Kaldi processes audio in chunks as they arrive, maintaining internal state between chunks to ensure continuity. This allows for real-time applications while producing features comparable to those generated in offline mode.

Key characteristics of online feature extraction:
- Processes audio incrementally with minimal latency
- Maintains state information between chunks of audio
- Provides access to features as soon as they're ready
- Supports various feature types (MFCC, PLP, filterbank)
- Handles feature transformations (CMVN, splicing, deltas, etc.)
- Integrates with online decoders for streaming ASR

Sources:
- [src/feat/online-feature.h]()
- [src/itf/online-feature-itf.h]()
- [src/online2/online-feature-pipeline.h]()

## Feature Extraction Interface

All online feature extractors in Kaldi implement the `OnlineFeatureInterface`, which defines the core methods for accessing features in a streaming fashion.

```mermaid
classDiagram
    class OnlineFeatureInterface {
        <<interface>>
        +Dim() int32
        +NumFramesReady() int32
        +IsLastFrame(frame) bool
        +GetFrame(frame, feat) void
    }
    
    OnlineFeatureInterface <|-- OnlineBaseFeature
    OnlineFeatureInterface <|-- OnlineCmvn
    OnlineFeatureInterface <|-- OnlineSpliceFrames
    OnlineFeatureInterface <|-- OnlineDeltaFeature
    OnlineFeatureInterface <|-- OnlineTransform
    OnlineFeatureInterface <|-- OnlinePitchFeature
    OnlineFeatureInterface <|-- OnlineProcessPitch
    OnlineFeatureInterface <|-- OnlineFeaturePipeline
    
    class OnlineBaseFeature {
        +AcceptWaveform(sampling_rate, waveform)
        +InputFinished()
    }
    
    OnlineBaseFeature <|-- OnlineMfcc
    OnlineBaseFeature <|-- OnlinePlp
    OnlineBaseFeature <|-- OnlineFbank
```

The interface provides methods to:
- Query feature dimensionality: `Dim()`
- Check how many frames are ready: `NumFramesReady()`
- Determine if a frame is the last one: `IsLastFrame(frame)`
- Retrieve a specific frame of features: `GetFrame(frame, feat)`

The base classes that implement this interface also provide methods to:
- Accept new audio data: `AcceptWaveform(sampling_rate, waveform)`
- Signal that no more audio will arrive: `InputFinished()`

Sources:
- [src/itf/online-feature-itf.h:29-133]()
- [src/feat/online-feature.h:77-156]()

## Basic Feature Types

Kaldi implements three main types of base features in an online manner:

1. **MFCC**: Mel-frequency cepstral coefficients
2. **PLP**: Perceptual linear prediction
3. **Filterbank**: Mel-scale filterbank features

These are implemented through the template class `OnlineGenericBaseFeature<C>` specialized for each feature type:

```mermaid
classDiagram
    class OnlineGenericBaseFeature~C~ {
        -C computer_
        -FeatureWindowFunction window_function_
        -RecyclingVector features_
        -bool input_finished_
        -int64 waveform_offset_
        -Vector~BaseFloat~ waveform_remainder_
        
        +AcceptWaveform(sampling_rate, waveform)
        +InputFinished()
        +GetFrame(frame, feat)
        +NumFramesReady()
        -ComputeFeatures()
    }
    
    OnlineGenericBaseFeature~MfccComputer~ --> OnlineMfcc
    OnlineGenericBaseFeature~PlpComputer~ --> OnlinePlp
    OnlineGenericBaseFeature~FbankComputer~ --> OnlineFbank
```

The core functionality includes:
- Accepting chunks of waveform data
- Buffering and managing frame boundaries between chunks
- Extracting features when enough audio samples are available
- Tracking state across chunk boundaries

The class maintains:
- A feature computer (MFCC, PLP, or filterbank)
- A window function
- A buffer of already-computed features
- A remainder of waveform samples for the next chunk
- Tracking of how many samples have been processed

Sources:
- [src/feat/online-feature.h:74-156]()
- [src/feat/online-feature.cc:63-204]()

## Online CMVN

Cepstral Mean and Variance Normalization (CMVN) is crucial for robust speech recognition. The `OnlineCmvn` class implements this in a streaming fashion:

```mermaid
classDiagram
    class OnlineCmvn {
        -OnlineCmvnOptions opts_
        -std::vector~int32~ skip_dims_
        -OnlineCmvnState orig_state_
        -Matrix~double~ frozen_state_
        -std::vector~Matrix~double~*~ cached_stats_modulo_
        -std::vector~std::pair~int32, Matrix~double~~~ cached_stats_ring_
        
        +GetFrame(frame, feat)
        +SetState(cmvn_state)
        +GetState(cur_frame, cmvn_state)
        +Freeze(cur_frame)
        -ComputeStatsForFrame(frame, stats)
        -CacheFrame(frame, stats)
    }
    
    class OnlineCmvnState {
        +Matrix~double~ speaker_cmvn_stats
        +Matrix~double~ global_cmvn_stats
        +Matrix~double~ frozen_state
    }
    
    OnlineCmvn --> OnlineCmvnState
```

The online CMVN:
- Maintains CMVN statistics over a sliding window
- Can use global and speaker-specific statistics
- Efficiently caches statistics to avoid redundant computation
- Allows freezing the normalization at a specific point
- Supports skipping normalization for specific dimensions

The `OnlineCmvnState` stores:
- Speaker-specific statistics from previous utterances
- Global statistics (for initialization)
- Optionally, a frozen state for consistent normalization

Sources:
- [src/feat/online-feature.h:203-295]()
- [src/feat/online-feature.h:295-443]()
- [src/feat/online-feature.cc:211-468]()

## Online Pitch Feature Extraction

Kaldi provides online pitch extraction through `OnlinePitchFeature` and `OnlineProcessPitch` classes. These extract pitch features (fundamental frequency) and probability of voicing, which can be appended to spectral features.

```mermaid
flowchart TD
    Audio["Audio Chunk"] --> Resample["Resample Signal"]
    Resample --> NCCF["Compute NCCF\n(Normalized Cross-Correlation Function)"]
    NCCF --> SelectLags["Select Log-Spaced Lags"]
    SelectLags --> Viterbi["Viterbi Tracking"]
    Viterbi --> Features["Pitch Features (NCCF, Pitch)"]
    Features --> PostProcess["Post-Processing\n- POV Feature\n- Normalized Pitch\n- Delta Pitch"]
    PostProcess --> FinalFeatures["Final Pitch Features"]
```

The online pitch extraction:
1. **Resamples** the input signal to a lower frequency
2. **Computes NCCF** (Normalized Cross-Correlation Function) for candidate pitch values
3. **Selects log-spaced lags** to evaluate pitch at
4. Uses **Viterbi tracking** to find the most likely pitch trajectory
5. **Post-processes** the raw pitch to produce usable features:
   - POV (Probability of Voicing)
   - Normalized log-pitch
   - Delta pitch

The pitch extraction manages internal state to ensure continuous and accurate pitch tracking across chunk boundaries.

Sources:
- [src/feat/pitch-functions.h:292-450]()
- [src/feat/pitch-functions.cc:194-584]()
- [src/feat/pitch-functions.cc:713-837]()

## Online Feature Pipeline

The `OnlineFeaturePipeline` class combines multiple feature processing stages into a complete pipeline. It manages the flow of features through various transformations.

```mermaid
flowchart TD
    Audio["Audio Chunks"] --> BaseFeature["Base Feature\n(MFCC/PLP/Fbank)"]
    BaseFeature --> CMVN["Online CMVN"]
    
    subgraph Optional ["Optional Processing"]
        Pitch["Pitch Extraction"] --> PitchProcess["Pitch Processing"]
        PitchProcess --> Append["Append to Base Features"]
        
        CMVN --> Delta["Delta Features"]
        CMVN --> Splice["Frame Splicing"]
        
        Delta --> LDA["Transform (LDA)"]
        Splice --> LDA
        
        LDA --> FMLLR["fMLLR Transform"]
    end
    
    CMVN --> Optional
    Append --> Optional
    
    Optional --> Decoder["Online Decoder"]
```

Key components and functionality:
- Manages lifecycle of all feature processors
- Allows configuration of which feature types and transformations to use
- Provides a unified interface to the decoder
- Coordinates the flow of data between components
- Maintains the necessary state for each component

Example configuration options:
- Feature type (MFCC, PLP, filterbank)
- Whether to add pitch features
- CMVN options (window size, speaker vs. global)
- Whether to add deltas or splice frames
- LDA and fMLLR transform options

Sources:
- [src/online2/online-feature-pipeline.h:157-274]()
- [src/online2/online-feature-pipeline.cc:104-220]()
- [src/online2/online-feature-pipeline.cc:223-284]()

## Usage in Online Recognition

The online feature extraction is integrated with decoders for streaming recognition. Here's how a typical online recognition system uses these features:

```mermaid
sequenceDiagram
    participant Audio as Audio Stream
    participant Pipeline as OnlineFeaturePipeline
    participant Decoder as Online Decoder
    
    Audio->>Pipeline: AcceptWaveform(chunk1)
    Pipeline->>Pipeline: Process chunk
    Decoder->>Pipeline: NumFramesReady()
    Pipeline->>Decoder: num_frames
    loop For each new frame
        Decoder->>Pipeline: GetFrame(frame_idx)
        Pipeline->>Decoder: feature_vector
        Decoder->>Decoder: AdvanceDecoding()
    end
    
    Audio->>Pipeline: AcceptWaveform(chunk2)
    Pipeline->>Pipeline: Process chunk
    Decoder->>Pipeline: NumFramesReady()
    Pipeline->>Decoder: num_frames
    loop For each new frame
        Decoder->>Pipeline: GetFrame(frame_idx)
        Pipeline->>Decoder: feature_vector
        Decoder->>Decoder: AdvanceDecoding()
    end
    
    Audio->>Pipeline: InputFinished()
    Pipeline->>Pipeline: Flush final frames
    Decoder->>Decoder: FinalizeDecoding()
    Decoder->>Decoder: GetLattice()
```

The key steps in online recognition:
1. Initialize the feature pipeline and decoder
2. Feed audio chunks into the feature pipeline as they arrive
3. Decode frames as they become available
4. Optionally check for endpoint detection
5. When audio is complete, finalize decoding and get results

Example application can be found in `online2-wav-gmm-latgen-faster`, which demonstrates how to use the online feature extraction with a GMM-based decoder.

Sources:
- [src/online2bin/online2-wav-gmm-latgen-faster.cc:159-221]()
- [src/online2/online-gmm-decoding.h:147-217]()
- [src/online2/online-endpoint.h:145-200]()

## Implementation Details

### Frame-by-Frame Processing

For online processing, Kaldi carefully manages frame boundaries and audio chunk processing to ensure seamless feature extraction:

1. **Audio buffering**: Maintains a buffer of audio samples between chunks
2. **Frame extraction**: Extracts complete frames once enough samples are available
3. **State preservation**: Keeps track of processed samples and frames
4. **Remainder management**: Handles partial frames at chunk boundaries

Key method: `ComputeFeatures()` in `OnlineGenericBaseFeature`:
```mermaid
flowchart TD
    Start["ComputeFeatures()"] --> CountFrames["Calculate how many frames can be computed"]
    CountFrames --> ExtractFrames["Extract frames from waveform"]
    ExtractFrames --> ComputeFeats["Compute features for each frame"]
    ComputeFeats --> StoreFeats["Store features in buffer"]
    StoreFeats --> TrimBuffer["Remove unnecessary samples from buffer"]
    TrimBuffer --> End["End"]
```

Sources:
- [src/feat/online-feature.cc:161-204]()
- [src/feat/online-feature.cc:130-159]()

### Pitch Tracking

The online pitch extraction uses a sophisticated algorithm with Viterbi tracking to maintain consistent pitch estimates across chunk boundaries:

1. **Downsampling**: Input audio is resampled to a lower frequency
2. **NCCF computation**: Normalized cross-correlation at various time lags
3. **Lag selection**: Evaluating pitch at log-spaced lag values
4. **Viterbi tracking**: Finding optimal pitch trajectory using dynamic programming
5. **Post-processing**: Converting raw pitch measures to usable features

The method maintains state between chunks using classes like `PitchFrameInfo` and careful buffer management to ensure pitch continuity.

Sources:
- [src/feat/pitch-functions.cc:195-548]()
- [src/feat/pitch-functions.cc:713-838]()

## Configuration Options

The online feature extraction can be configured with various options to control its behavior. Here are the key configuration classes and parameters:

### MFCC/PLP/Filterbank Options

- Frame length and shift
- Number of coefficients
- Frequency range
- Preemphasis coefficient
- Dithering and DC removal

### Pitch Extraction Options

- Min/max F0 values
- Frame length and shift
- NCCF ballast term
- Resampling parameters
- Penalty factor for pitch changes

### CMVN Options

- Window size for statistics
- Whether to normalize mean/variance
- Global vs. speaker statistics
- Dimensions to skip

### Feature Pipeline Options

```
feature_type: "mfcc", "plp", or "fbank"
add_pitch: true/false
cmvn_window: Size of sliding window (frames)
add_deltas: true/false
splice_feats: true/false
```

Sources:
- [src/feat/pitch-functions.h:42-210]()
- [src/feat/online-feature.h:203-252]()
- [src/online2/online-feature-pipeline.h:106-147]()

## Conclusion

Kaldi's online feature extraction provides a flexible and powerful framework for real-time speech processing. It maintains quality comparable to offline processing while allowing for incremental computation with low latency. The modular design allows for customization and combination of different feature types and transformations.

Key strengths:
- Modular and extensible design
- Support for various feature types 
- Efficient state management between chunks
- Integration with online decoders
- Configurability for different applications

This system powers Kaldi's real-time ASR capabilities, allowing applications like voice assistants, real-time transcription, and interactive spoken dialogue systems.

---

# Page: Training Recipes

# Training Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/ami/s5/cmd.sh](egs/ami/s5/cmd.sh)
- [egs/ami/s5b/README.txt](egs/ami/s5b/README.txt)
- [egs/ami/s5b/cmd.sh](egs/ami/s5b/cmd.sh)
- [egs/ami/s5b/conf/ami_beamformit.cfg](egs/ami/s5b/conf/ami_beamformit.cfg)
- [egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh](egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh)
- [egs/ami/s5b/run.sh](egs/ami/s5b/run.sh)
- [egs/ami/s5c/run.sh](egs/ami/s5c/run.sh)
- [egs/an4/s5/cmd.sh](egs/an4/s5/cmd.sh)
- [egs/rm/s5/cmd.sh](egs/rm/s5/cmd.sh)
- [egs/swbd/s5c/RESULTS](egs/swbd/s5c/RESULTS)
- [egs/swbd/s5c/cmd.sh](egs/swbd/s5c/cmd.sh)
- [egs/swbd/s5c/local/nnet3/compare_wer_general.sh](egs/swbd/s5c/local/nnet3/compare_wer_general.sh)
- [egs/swbd/s5c/local/nnet3/run_lstm.sh](egs/swbd/s5c/local/nnet3/run_lstm.sh)
- [egs/swbd/s5c/local/nnet3/run_tdnn.sh](egs/swbd/s5c/local/nnet3/run_tdnn.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_c.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_c.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d_disc.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d_disc.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_e.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_e.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1a.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1a.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1b.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1b.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1c.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1c.sh)
- [egs/tedlium/s5_r2/cmd.sh](egs/tedlium/s5_r2/cmd.sh)
- [egs/tedlium/s5_r2_wsj/cmd.sh](egs/tedlium/s5_r2_wsj/cmd.sh)
- [egs/timit/s5/cmd.sh](egs/timit/s5/cmd.sh)
- [egs/wsj/s5/RESULTS](egs/wsj/s5/RESULTS)
- [egs/wsj/s5/cmd.sh](egs/wsj/s5/cmd.sh)
- [egs/wsj/s5/run.sh](egs/wsj/s5/run.sh)
- [egs/wsj/s5/steps/libs/common.py](egs/wsj/s5/steps/libs/common.py)
- [egs/wsj/s5/steps/libs/nnet3/report/log_parse.py](egs/wsj/s5/steps/libs/nnet3/report/log_parse.py)
- [egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/common.py](egs/wsj/s5/steps/libs/nnet3/train/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py)
- [egs/wsj/s5/steps/nnet3/chain/train.py](egs/wsj/s5/steps/nnet3/chain/train.py)
- [egs/wsj/s5/steps/nnet3/components.py](egs/wsj/s5/steps/nnet3/components.py)
- [egs/wsj/s5/steps/nnet3/lstm/make_configs.py](egs/wsj/s5/steps/nnet3/lstm/make_configs.py)
- [egs/wsj/s5/steps/nnet3/lstm/train.sh](egs/wsj/s5/steps/nnet3/lstm/train.sh)
- [egs/wsj/s5/steps/nnet3/report/generate_plots.py](egs/wsj/s5/steps/nnet3/report/generate_plots.py)
- [egs/wsj/s5/steps/nnet3/tdnn/make_configs.py](egs/wsj/s5/steps/nnet3/tdnn/make_configs.py)
- [egs/wsj/s5/steps/nnet3/train_dnn.py](egs/wsj/s5/steps/nnet3/train_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_dnn.py](egs/wsj/s5/steps/nnet3/train_raw_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_rnn.py](egs/wsj/s5/steps/nnet3/train_raw_rnn.py)
- [egs/wsj/s5/steps/nnet3/train_rnn.py](egs/wsj/s5/steps/nnet3/train_rnn.py)
- [egs/wsj/s5/steps/nnet3/train_tdnn.sh](egs/wsj/s5/steps/nnet3/train_tdnn.sh)
- [egs/wsj/s5/utils/shuffle_list.pl](egs/wsj/s5/utils/shuffle_list.pl)

</details>



This page provides an overview of the training recipes in Kaldi, which are scripts that orchestrate the entire process of building speech recognition models. Training recipes handle tasks from data preparation through feature extraction, model initialization, training iterations, and finally model evaluation. For information about specific neural network architectures like TDNN or RNN, see the [Neural Network Framework](#3).

## Overview of Training Recipes

Kaldi training recipes are organized as shell scripts that implement complete workflows for building speech recognition systems. These recipes are typically found in the `egs/` (examples) directory, with subdirectories for different datasets such as Wall Street Journal (WSJ), Switchboard (SWBD), and others.

The main entry point for most recipes is the `run.sh` script in the dataset's directory (e.g., `egs/wsj/s5/run.sh`). This script calls more specialized scripts in the `steps/` directory to perform specific tasks in the training pipeline.

Sources: [egs/wsj/s5/run.sh:1-42](), [egs/wsj/s5/steps/nnet3/chain/train.py:1-20](), [egs/wsj/s5/steps/nnet3/train_rnn.py:1-20]()

## Recipe Structure and Execution Flow

Kaldi recipes are designed to be run in stages, allowing users to restart from specific points without redoing previous steps. This is controlled by the `stage` variable in most scripts.

### Typical Training Recipe Flow

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Feature Extraction"]
    B --> C["Initial GMM Training"]
    C --> D["Alignments Generation"]
    D --> E["Neural Network Training"]
    E --> F["Decoding & Evaluation"]
    
    subgraph "Preprocessing"
        A
        B
    end
    
    subgraph "GMM Steps"
        C
        D
    end
    
    subgraph "Neural Network Steps"
        E
        F
    end

    %% Control flow options
    G["Stage Controls"] -.-> A
    G -.-> B
    G -.-> C
    G -.-> D
    G -.-> E
    G -.-> F
```

The following is a simplified view of the main stages in a typical Kaldi recipe:

1. **Data Preparation**: Convert and organize raw data, prepare transcriptions
2. **Feature Extraction**: Extract MFCC, FBANK, or other features
3. **Initial GMM Training**: Train monophone and triphone GMM-HMM models
4. **Alignments Generation**: Generate frame-level alignments for neural network training
5. **Neural Network Training**: Train neural network models (TDNN, LSTM, etc.)
6. **Decoding & Evaluation**: Decode test data and evaluate model performance

Sources: [egs/wsj/s5/run.sh:30-86](), [egs/wsj/s5/run.sh:89-107](), [egs/wsj/s5/run.sh:109-149](), [egs/wsj/s5/run.sh:151-195](), [egs/wsj/s5/run.sh:197-248]()

### Example from WSJ Recipe

Here's an excerpt of stages from the WSJ recipe:

1. **Stage 0**: Data preparation and feature extraction
2. **Stage 1**: Monophone training
3. **Stage 2**: First triphone training (tri1)
4. **Stage 3**: LDA+MLLT training (tri2b)
5. **Stage 4**: SAT training (tri3b)
6. **Stage 5**: Pronunciation and silence probabilities estimation
7. **Stage 6**: SAT training with pronunciation probabilities (tri4b)
8. **Stage 7**: Chain model training

Sources: [egs/wsj/s5/run.sh:30-326]()

## Neural Network Training Process

Kaldi supports training various neural network architectures through specialized Python scripts and shell wrappers. The training process involves several important components:

### Training Process Components

```mermaid
flowchart TD
    A["Training Data\n(egs dir)"] --> B["Model Initialization"]
    B --> C["Training Iterations"]
    C --> D["Model Combination"]
    D --> E["Final Model"]
    
    subgraph "Training Iteration"
        F["Forward/Backward Pass"] --> G["Parameter Update"]
        G --> H["Diagnostics"]
        H --> I["Learning Rate Update"]
    end
    
    C -.-> F
    I -.-> C
    
    J["Training Options"] --> B
    J --> C
    K["Parallel Processing"] --> C
    L["GPU Acceleration"] --> C
```

The key components in neural network training are:

1. **Example (egs) Preparation**: Creating training examples with appropriate context
2. **Model Initialization**: Setting up the initial model structure
3. **Training Iterations**: Running multiple epochs of training with parameter updates
4. **Model Combination**: Combining models from different iterations for improved performance
5. **Diagnostics**: Computing validation set performance and other diagnostics

Sources: [steps/nnet3/train_dnn.py:168-366](), [steps/nnet3/train_rnn.py:223-296](), [steps/libs/nnet3/train/frame_level_objf/common.py:174-316]()

## Supported Neural Network Types

Kaldi training recipes support several types of neural networks, each with specialized training scripts:

### Neural Network Architectures in Kaldi

```mermaid
classDiagram
    class NeuralNetwork {
        <<interface>>
        +Propagate()
        +Backpropagate()
    }
    
    class TDNN {
        +SpliceIndexes
        +NonlinearType
    }
    
    class LSTM {
        +CellDim
        +RecurrentProjectionDim
        +NonRecurrentProjectionDim
        +ClippingThreshold
    }
    
    class RNN {
        +ChunkWidth
        +RecurrentConnections
    }
    
    class DNN {
        +FramesPerEg
        +NonlinearType
    }
    
    class ChainModel {
        +FrameSubsamplingFactor
        +XentRegularize
        +LeakyHMMCoefficient
    }
    
    NeuralNetwork <|-- TDNN
    NeuralNetwork <|-- LSTM
    NeuralNetwork <|-- RNN
    NeuralNetwork <|-- DNN
    NeuralNetwork <|-- ChainModel
```

1. **TDNN (Time Delay Neural Network)**
   - Trained using: `steps/nnet3/tdnn/train.sh` or `steps/nnet3/train_dnn.py`
   - Configuration: `steps/nnet3/tdnn/make_configs.py`
   - Features: Uses spliced input with different context at each layer

2. **LSTM (Long Short-Term Memory)**
   - Trained using: `steps/nnet3/lstm/train.sh` or `steps/nnet3/train_rnn.py`
   - Configuration: `steps/nnet3/lstm/make_configs.py`
   - Features: Support for recurrent and non-recurrent projections, clipping

3. **Chain Models**
   - Trained using: `steps/nnet3/chain/train.py`
   - Features: Frame subsampling, LF-MMI objective function, cross-entropy regularization

4. **Basic DNN**
   - Trained using: `steps/nnet3/train_dnn.py`
   - Features: Simple feedforward architecture with frame-level objectives

5. **RNN**
   - Trained using: `steps/nnet3/train_rnn.py`
   - Features: General RNN training with chunk-based processing

Sources: [steps/nnet3/tdnn/make_configs.py:1-50](), [steps/nnet3/lstm/train.sh:1-70](), [steps/nnet3/chain/train.py:38-111](), [steps/nnet3/train_dnn.py:38-97](), [steps/nnet3/train_rnn.py:38-133]()

## Training Scripts and Arguments

The neural network training scripts accept numerous arguments to control the training process. Common argument categories include:

### Main Training Script Arguments

| Category | Examples | Description |
|----------|----------|-------------|
| **Data Options** | `--feat-dir`, `--ali-dir`, `--lat-dir` | Directories for features, alignments, and lattices |
| **Neural Network Options** | `--splice-indexes`, `--xent-regularize`, `--relu-dim` | Parameters that define network architecture |
| **Training Options** | `--num-epochs`, `--initial-effective-lrate`, `--final-effective-lrate` | Control the training schedule |
| **Optimization Options** | `--momentum`, `--max-param-change`, `--proportional-shrink` | Control the optimization process |
| **Hardware Options** | `--use-gpu`, `--num-jobs-initial`, `--num-jobs-final` | Control hardware usage |
| **Diagnostic Options** | `--compute-per-dim-accuracy`, `--stage` | Control diagnostics and resuming |

Sources: [steps/nnet3/chain/train.py:38-111](), [steps/nnet3/train_rnn.py:38-63](), [steps/nnet3/train_dnn.py:55-97](), [steps/nnet3/lstm/train.sh:16-105]()

## Example Extraction and Training Iterations

The training process involves creating examples and running multiple iterations of training:

### Example Generation and Training

```mermaid
flowchart TD
    A["Raw Features"] --> B["Add Context/Splice Features"]
    B --> C["Create Chunks for RNNs"]
    C --> D["Create Example Archives"]
    D --> E["Training Iteration Loop"]
    
    subgraph "Example Generation"
        A
        B
        C
        D
    end
    
    subgraph "Training Loop"
        E --> F["Shuffle Examples"]
        F --> G["Create Minibatches"]
        G --> H["Forward/Backward Pass"]
        H --> I["Update Model Parameters"]
        I --> J["Next Iteration"]
        J --> E
    end
    
    K["iVector Features"] -.-> B
    L["Alignments/Lattices"] -.-> D
```

1. **Example Generation**:
   - Extract features with context for each frame
   - For RNNs, create chunks of frames
   - Store examples in archives for efficient access during training

2. **Training Iterations**:
   - Shuffle examples for each iteration
   - Create minibatches
   - Perform forward and backward passes
   - Update model parameters
   - Adjust learning rate according to schedule

Sources: [steps/nnet3/train_dnn.py:237-253](), [steps/nnet3/train_rnn.py:299-319](), [steps/libs/nnet3/train/frame_level_objf/common.py:174-222]()

## Chain Model Training

Chain models are a special type of neural network in Kaldi that use the lattice-free MMI (LF-MMI) objective function. They have some unique aspects in their training recipe:

### Chain Model Training Process

```mermaid
flowchart TD
    A["Feature Extraction"] --> B["Tree Building"]
    B --> C["Phone Language Model"]
    C --> D["Denominator FST"]
    D --> E["Example Generation"]
    E --> F["Neural Network Training"]
    
    subgraph "Chain-Specific Components"
        C
        D
    end
    
    G["Numerator Lattices"] --> E
    H["Frame Subsampling"] --> E
    I["Leaky HMM"] --> F
    J["Cross-Entropy Regularization"] --> F
```

Unique aspects of chain model training:

1. **Phone Language Model**:
   - Created using the `create_phone_lm` function
   - Used to build the denominator graph for LF-MMI training

2. **Denominator FST**:
   - Created using the `create_denominator_fst` function
   - Represents all possible phone sequences for the LF-MMI objective

3. **Frame Subsampling**:
   - Chain models typically use frame subsampling (e.g., factor of 3)
   - Reduces computational requirements and allows modeling longer contexts

4. **Example Generation**:
   - Uses the `generate_chain_egs` function
   - Creates examples with both numerator and denominator information

Sources: [steps/nnet3/chain/train.py:25-45](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:25-63](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:65-118]()

## Parallel Training and Hardware Usage

Kaldi training recipes support parallel training across multiple jobs and GPU acceleration:

### Parallel Processing Configuration

```mermaid
flowchart TD
    A["run.sh Script"] --> B["cmd.sh Configuration"]
    B --> C["Cluster/Queue Settings"]
    
    A --> D["Training Script"]
    D --> E["num_jobs_initial/num_jobs_final"]
    E --> F["Job Scheduling"]
    
    A --> G["Feature Extraction"]
    G --> H["Data Splitting"]
    H --> I["Parallel Feature Jobs"]
    
    D --> J["use_gpu Setting"]
    J --> K["GPU Jobs"]
    
    subgraph "Queue Options"
        B
        C
    end
    
    subgraph "Job Control"
        E
        F
        J
        K
    end
```

Key aspects of parallel processing:

1. **Job Control**:
   - `num_jobs_initial` and `num_jobs_final` control the number of parallel jobs
   - Jobs typically increase throughout training to speed up later iterations

2. **Queue Configuration**:
   - `cmd.sh` defines queue submission commands (e.g., `queue.pl`, `slurm.pl`)
   - Can be adjusted based on the compute environment

3. **GPU Usage**:
   - Controlled by the `use_gpu` parameter
   - Training scripts detect CUDA availability and configure accordingly

Sources: [egs/wsj/s5/cmd.sh:1-10](), [steps/nnet3/train_dnn.py:129-164](), [steps/nnet3/train_rnn.py:184-218](), [egs/rm/s5/cmd.sh:1-5](), [egs/swbd/s5c/cmd.sh:1-1]()

## Results and Evaluation

Training recipes include methods for evaluating and visualizing model performance:

### Evaluation and Reporting

```mermaid
flowchart TD
    A["Train Neural Network"] --> B["Compute Objective Function"]
    B --> C["Generate Progress Reports"]
    C --> D["Plot Learning Curves"]
    
    A --> E["Decode Test Sets"]
    E --> F["Score Outputs"]
    F --> G["Calculate WER"]
    
    H["Log Parser"] --> C
    H --> D
    
    subgraph "Training Diagnostics"
        B
        C
        D
    end
    
    subgraph "Performance Evaluation"
        E
        F
        G
    end
```

Key aspects of evaluation:

1. **Training Diagnostics**:
   - Training and validation set objective function values
   - Learning curves and saturation measurements
   - Parameter update statistics

2. **Decoding and Scoring**:
   - Word error rate (WER) on test sets
   - Different language models and rescoring methods
   - Results typically stored in RESULTS files

3. **Visualization**:
   - The `steps/nnet3/report/generate_plots.py` script creates visualizations
   - Plots show learning curves, model convergence, and performance

Sources: [steps/nnet3/report/generate_plots.py:1-40](), [egs/wsj/s5/RESULTS:1-14](), [egs/swbd/s5c/RESULTS:1-42]()

## Common Training Recipe Patterns

Several patterns are common across different training recipes in Kaldi:

1. **Stage-Based Execution**: All recipes use a stage variable to allow resuming from specific points

2. **Progressive Model Complexity**: Recipes start with simple models (monophone) and progress to more complex ones (triphone, neural networks)

3. **Parameter Averaging**: Models are often averaged across iterations for improved performance

4. **Learning Rate Scheduling**: Learning rates are typically scheduled to decrease over the course of training

5. **Data Subsets**: Initial training stages often use subsets of data before expanding to the full dataset

Sources: [egs/wsj/s5/run.sh:30-86](), [steps/libs/nnet3/train/common.py:276-307](), [steps/nnet3/train_dnn.py:320-341]()

## Customizing Training Recipes

To customize a training recipe for your own data:

1. **Copy an Example Recipe**: Start with a recipe for a similar dataset/task

2. **Modify Data Paths**: Update data directories and paths

3. **Adjust Model Parameters**: Modify neural network architecture, learning rates, etc.

4. **Tune Training Options**: Adjust number of epochs, batch sizes, etc.

5. **Adapt Compute Resources**: Modify number of jobs and GPU usage for your environment

6. **Run in Stages**: Execute the script in stages, checking results at each stage

Sources: [egs/wsj/s5/run.sh:1-30](), [egs/swbd/s5c/local/nnet3/run_lstm.sh:1-63](), [egs/swbd/s5c/local/nnet3/run_tdnn.sh:1-12]()

## Conclusion

Kaldi training recipes provide a comprehensive framework for building speech recognition systems from data preparation through model training and evaluation. The modular design allows users to customize recipes for different datasets and experiment with various neural network architectures. Understanding the structure and components of these recipes is essential for effective use of the Kaldi toolkit.

---

# Page: Chain Model Training

# Chain Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/wsj/s5/steps/libs/common.py](egs/wsj/s5/steps/libs/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/common.py](egs/wsj/s5/steps/libs/nnet3/train/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py)
- [egs/wsj/s5/steps/nnet3/chain/get_egs.sh](egs/wsj/s5/steps/nnet3/chain/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/chain/train.py](egs/wsj/s5/steps/nnet3/chain/train.py)
- [egs/wsj/s5/steps/nnet3/get_egs.sh](egs/wsj/s5/steps/nnet3/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh](egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_targets.sh](egs/wsj/s5/steps/nnet3/get_egs_targets.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train.sh](egs/wsj/s5/steps/nnet3/tdnn/train.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh](egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh)
- [egs/wsj/s5/steps/nnet3/train_dnn.py](egs/wsj/s5/steps/nnet3/train_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_dnn.py](egs/wsj/s5/steps/nnet3/train_raw_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_rnn.py](egs/wsj/s5/steps/nnet3/train_raw_rnn.py)
- [egs/wsj/s5/steps/nnet3/train_rnn.py](egs/wsj/s5/steps/nnet3/train_rnn.py)
- [src/chain/Makefile](src/chain/Makefile)
- [src/chain/chain-datastruct.h](src/chain/chain-datastruct.h)
- [src/chain/chain-den-graph.cc](src/chain/chain-den-graph.cc)
- [src/chain/chain-den-graph.h](src/chain/chain-den-graph.h)
- [src/chain/chain-denominator.cc](src/chain/chain-denominator.cc)
- [src/chain/chain-denominator.h](src/chain/chain-denominator.h)
- [src/chain/chain-kernels-ansi.h](src/chain/chain-kernels-ansi.h)
- [src/chain/chain-kernels.cu](src/chain/chain-kernels.cu)
- [src/chain/chain-numerator.cc](src/chain/chain-numerator.cc)
- [src/chain/chain-numerator.h](src/chain/chain-numerator.h)
- [src/chain/chain-supervision-test.cc](src/chain/chain-supervision-test.cc)
- [src/chain/chain-supervision.cc](src/chain/chain-supervision.cc)
- [src/chain/chain-supervision.h](src/chain/chain-supervision.h)
- [src/chain/chain-training.cc](src/chain/chain-training.cc)
- [src/chain/chain-training.h](src/chain/chain-training.h)
- [src/chainbin/Makefile](src/chainbin/Makefile)
- [src/chainbin/chain-make-num-fst-e2e.cc](src/chainbin/chain-make-num-fst-e2e.cc)
- [src/chainbin/nnet3-chain-get-egs.cc](src/chainbin/nnet3-chain-get-egs.cc)
- [src/cudamatrix/cu-sparse-matrix-test.cc](src/cudamatrix/cu-sparse-matrix-test.cc)
- [src/cudamatrix/cu-sparse-matrix.h](src/cudamatrix/cu-sparse-matrix.h)
- [src/matrix/Makefile](src/matrix/Makefile)
- [src/matrix/compressed-matrix.cc](src/matrix/compressed-matrix.cc)
- [src/matrix/compressed-matrix.h](src/matrix/compressed-matrix.h)
- [src/matrix/kaldi-matrix-inl.h](src/matrix/kaldi-matrix-inl.h)
- [src/matrix/matrix-common.h](src/matrix/matrix-common.h)
- [src/matrix/matrix-lib.h](src/matrix/matrix-lib.h)
- [src/matrix/sparse-matrix-test.cc](src/matrix/sparse-matrix-test.cc)
- [src/matrix/sparse-matrix.cc](src/matrix/sparse-matrix.cc)
- [src/matrix/sparse-matrix.h](src/matrix/sparse-matrix.h)
- [src/nnet3/nnet-chain-example.cc](src/nnet3/nnet-chain-example.cc)
- [src/nnet3/nnet-chain-example.h](src/nnet3/nnet-chain-example.h)
- [src/nnet3/nnet-discriminative-example.cc](src/nnet3/nnet-discriminative-example.cc)
- [src/nnet3/nnet-discriminative-example.h](src/nnet3/nnet-discriminative-example.h)
- [src/nnet3/nnet-example-test.cc](src/nnet3/nnet-example-test.cc)
- [src/nnet3/nnet-example-utils.cc](src/nnet3/nnet-example-utils.cc)
- [src/nnet3/nnet-example-utils.h](src/nnet3/nnet-example-utils.h)
- [src/nnet3/nnet-example.cc](src/nnet3/nnet-example.cc)
- [src/nnet3/nnet-example.h](src/nnet3/nnet-example.h)
- [src/nnet3bin/cuda-gpu-available.cc](src/nnet3bin/cuda-gpu-available.cc)
- [src/nnet3bin/nnet3-compute-batch.cc](src/nnet3bin/nnet3-compute-batch.cc)
- [src/nnet3bin/nnet3-discriminative-get-egs.cc](src/nnet3bin/nnet3-discriminative-get-egs.cc)
- [src/nnet3bin/nnet3-discriminative-merge-egs.cc](src/nnet3bin/nnet3-discriminative-merge-egs.cc)
- [src/nnet3bin/nnet3-get-egs-dense-targets.cc](src/nnet3bin/nnet3-get-egs-dense-targets.cc)
- [src/nnet3bin/nnet3-get-egs.cc](src/nnet3bin/nnet3-get-egs.cc)
- [src/nnet3bin/nnet3-latgen-faster-batch.cc](src/nnet3bin/nnet3-latgen-faster-batch.cc)
- [src/nnet3bin/nnet3-xvector-compute.cc](src/nnet3bin/nnet3-xvector-compute.cc)

</details>



Chain model training is a method for training neural network acoustic models in Kaldi using the Lattice-Free MMI (LF-MMI) objective function. This page explains the core concepts, implementation details, and workflow for training chain models, which represent a state-of-the-art approach to acoustic modeling in ASR systems.

For general neural network training information, see [Neural Network Framework](#3). For specific configurations of different network architectures like TDNNs or LSTMs, see [LSTM and RNN Training](#7.2).

## Overview of Chain Models

Chain models are neural network acoustic models trained with the lattice-free maximum mutual information (LF-MMI) criterion. Unlike traditional GMM-HMM systems or standard DNN-HMM hybrids, chain models:

1. Use a frame subsampling approach where the neural network outputs frames at a lower rate than the input features
2. Train with a discriminative objective function without generating lattices for each utterance
3. Employ specialized graph representations for both numerator and denominator terms in the objective function
4. Use a "leaky HMM" topology for improved robustness

The most distinctive aspect of chain models is the discriminative LF-MMI objective function that maximizes the probability of the correct transcription while minimizing the probability of all possible transcriptions.

Sources: [steps/nnet3/chain/train.py:27-35](), [src/chain/chain-supervision.cc:82-87]()

## The LF-MMI Objective Function

The LF-MMI objective function is a lattice-free version of the MMI criterion, mathematically expressed as:

```
LF-MMI = log(P(correct transcript | acoustic features)) - log(P(all possible transcripts | acoustic features))
```

Where:
- The first term (numerator) represents the probability of the correct transcription
- The second term (denominator) represents the probability of all possible transcriptions

Unlike traditional MMI, LF-MMI doesn't require generating lattices for each utterance. Instead, it uses:
1. A compact "denominator graph" that represents all possible phone sequences
2. A "numerator graph" derived from the training transcript alignments

This approach significantly reduces the computational cost and allows for efficient training.

Sources: [src/chain/chain-denominator.cc:27-67](), [src/chain/chain-supervision.cc:82-112]()

## Chain Model Training Architecture

```mermaid
flowchart TB
    subgraph "Training Data Preparation"
        Audio["Audio Files"] --> Features["Feature Extraction\n(MFCC/PLP/Fbank)"]
        Text["Transcripts"] --> Align["Forced Alignment"]
        Features --> iVectors["iVector Extraction\n(Optional)"]
        
        Features --> ChainEgs["Chain Examples\n(get_egs.sh)"]
        iVectors --> ChainEgs
        Align --> ChainEgs
        DenGraph --> ChainEgs
    end
    
    subgraph "Graph Construction"
        TreeDir["Tree Directory\n(Decision Tree)"] --> TransModel["Transition Model"]
        TransModel --> PhoneLM["Phone Language Model\ncreate_phone_lm()"]
        PhoneLM --> DenGraph["Denominator Graph\ncreate_denominator_fst()"]
    end
    
    subgraph "Neural Network Training"
        ChainEgs --> BatchFormation["Batch Formation"]
        BatchFormation --> ForwardPass["Forward Propagation"]
        ForwardPass --> NumComp["Numerator Computation"]
        ForwardPass --> DenComp["Denominator Computation\n(chain-denominator.cc)"]
        
        NumComp --> ObjFun["Objective Function\n(LF-MMI)"]
        DenComp --> ObjFun
        
        ObjFun --> Gradients["Gradient Computation"]
        Gradients --> Backprop["Backpropagation"]
        Backprop --> Update["Parameter Update"]
        Update -->|Next Iteration| BatchFormation
    end
    
    Update --> ModelCombine["Model Combination\n(combine_models())"]
    ModelCombine --> FinalModel["Final Chain Model"]
```

Sources: [steps/nnet3/chain/train.py:272-647](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:25-120]()

## Key Components of Chain Model Training

### 1. Denominator Graph

The denominator graph is a compact finite state transducer (FST) that represents all possible phone sequences according to a phone language model. It is created through:

1. Estimating a phone n-gram language model from alignments
2. Converting this model to an FST representation
3. Constructing a specialized HMM graph for efficient computation

The denominator graph is used in computing the denominator term of the LF-MMI objective, which represents the probability of all possible transcriptions.

Sources: [steps/nnet3/chain/train.py:346-348](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:52-62]()

### 2. Chain Examples

Chain examples are the training data units that contain:

- Input features with appropriate context
- Supervision information in a specialized format
- Frame-level alignments with tolerances for timing variations
- Information for frame subsampling

The examples are generated using the `steps/nnet3/chain/get_egs.sh` script, which:
1. Extracts chunks of frames from utterances
2. Creates supervision from alignments or lattices
3. Applies frame subsampling
4. Stores examples in a compressed format

Sources: [steps/nnet3/chain/get_egs.sh:1-102](), [steps/nnet3/chain/train.py:381-408]()

### 3. Frame Subsampling

Chain models operate at a lower frame rate than the input features, typically with a factor of 3 (processing every 3rd frame). This reduces computational costs and allows the model to capture longer temporal contexts efficiently.

Two important parameters control this:
- `frame_subsampling_factor`: Controls how much to subsample the output frames
- `alignment_subsampling_factor`: Controls the corresponding subsampling of alignments

Sources: [steps/nnet3/chain/train.py:98-106](), [steps/nnet3/chain/get_egs.sh:27-30]()

## Chain Model Training Process

The training process consists of several stages:

### 1. Preparation Stage

```mermaid
flowchart LR
    subgraph "Preparation Stage"
        direction TB
        A["Create Phone LM\n<create_phone_lm()>"] --> B["Create Denominator FST\n<create_denominator_fst()>"]
        B --> C["Generate Chain Examples\n<generate_chain_egs()>"]
        C --> D["Compute Preconditioning Matrix\n(if needed)"]
        D --> E["Prepare Initial Acoustic Model"]
    end
```

1. **Create Phone Language Model** (`create_phone_lm()`):
   - Estimates an n-gram phone language model from alignments
   - Used to construct the denominator graph

2. **Create Denominator FST** (`create_denominator_fst()`):
   - Converts the phone language model to an FST
   - Creates a specialized HMM graph for efficient computation

3. **Generate Chain Examples** (`generate_chain_egs()`):
   - Extracts examples with appropriate context
   - Creates supervision information
   - Applies frame subsampling

4. **Initialize Model**:
   - Set up the neural network architecture
   - Initialize model parameters

Sources: [steps/nnet3/chain/train.py:340-359](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:25-62]()

### 2. Training Stage

```mermaid
flowchart TB
    subgraph "Training Iteration"
        direction TB
        A["Get Current Learning Rate"] --> B["Get Current Number of Jobs"]
        B --> C["Train New Models\n<train_new_models()>"]
        C --> D["Average Model Parameters\n<get_average_nnet_model()>"]
        D --> E["Compute Diagnostics"]
    end
    Training["Start Training Loop"] -->|"for iter in range(num_iters)"| A
    E -->|"Next Iteration"| Training
    E ---->|"Training Complete"| Finalization["Finalization Stage"]
```

The main training loop iterates for a specified number of iterations, with each iteration:

1. **Computing the learning rate** for the current iteration
2. **Determining the number of parallel jobs** to use
3. **Training new models** in parallel with the current parameters
4. **Averaging the parameters** across the parallel jobs
5. **Computing diagnostic measures** on validation data

Sources: [steps/nnet3/chain/train.py:487-588](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:121-297]()

### 3. Finalization Stage

The finalization stage includes:

1. **Model Combination**: Combining models from different iterations (if specified)
2. **Computing Final Diagnostics**: Evaluating the final model on validation data
3. **Cleaning Up**: Removing intermediate files and finalizing the model

Sources: [steps/nnet3/chain/train.py:590-626]()

## Important Parameters in Chain Training

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `frame-subsampling-factor` | Factor by which frame rate is reduced | 3 | Higher values reduce computation but may affect accuracy |
| `xent-regularize` | Weight for cross-entropy regularization | 0.0 | Helps stabilize training and improve generalization |
| `l2-regularize` | Weight for L2 regularization | 0.0 | Controls model complexity and prevents overfitting |
| `leaky-hmm-coefficient` | Controls leaky HMM transitions | 0.00001 | Improves robustness to misalignments |
| `deriv-truncate-margin` | Controls backpropagation through time for RNNs | None | Important for recurrent networks to prevent gradient issues |

Sources: [steps/nnet3/chain/train.py:71-110](), [src/chain/chain-denominator.cc:51-57]()

## Example Command and Workflow

A typical chain model training workflow includes:

1. **Feature extraction** (MFCC, FBANK, etc.)
2. **Alignment generation** using a GMM-HMM system
3. **Tree building** and transition model creation
4. **Neural network configuration** (defining the architecture)
5. **Chain model training** using the `steps/nnet3/chain/train.py` script

A typical command might look like:

```bash
python steps/nnet3/chain/train.py \
  --stage=-4 \
  --feat-dir=data/train \
  --tree-dir=exp/chain/tree \
  --lat-dir=exp/tri3_lats \
  --dir=exp/chain/tdnn1 \
  --num-epochs=4 \
  --frames-per-iter=1500000 \
  --xent-regularize=0.1 \
  --frame-subsampling-factor=3 \
  --final-effective-lrate=0.00005
```

Sources: [steps/nnet3/chain/train.py:39-195]()

## Integration with GPU Acceleration

Chain model training can leverage GPU acceleration for improved training speed. This is controlled by parameters like:

- `--use-gpu`: Controls whether to use GPU for training (options: yes, no, wait)
- `--parallel-train-opts`: Options for parallel training with GPUs

The chain training code includes GPU-optimized implementations of critical components, particularly in the denominator computation, which is one of the most computationally intensive parts of training.

Sources: [steps/nnet3/chain/train.py:241-265](), [src/chain/chain-kernels.cu:1-98]()

## Comparison with Other Training Methods

| Feature | Chain LF-MMI Training | Standard CE DNN Training | RNN-T Training |
|---------|----------------------|-------------------------|---------------|
| Objective Function | Lattice-Free MMI (discriminative) | Cross-Entropy (frame-level) | Sequence-level |
| Example Generation | Chunks with phone-level supervision | Frame-level alignments | Whole sequences |
| Frame Rate | Subsampled (typically by 3) | Full frame rate | Usually subsampled |
| Model Integration | HMM-based decoding | HMM-based decoding | End-to-end |
| Language Model | Integrated with acoustic model during training | Separate from acoustic model | Integrated implicitly |

Sources: [steps/nnet3/chain/train.py:7-11](), [steps/nnet3/train_dnn.py:7-10]()

## Best Practices and Recommendations

1. **Data Preparation**:
   - Use high-quality alignments for generating supervision
   - Include speed perturbation for data augmentation
   - Consider using i-vectors for speaker adaptation

2. **Training Configuration**:
   - Start with a frame subsampling factor of 3
   - Use cross-entropy regularization (typically 0.1)
   - For RNNs, use a deriv-truncate-margin appropriate for your architecture

3. **Model Architecture**:
   - TDNN (Time Delay Neural Network) architectures work well with chain models
   - For RNNs, ensure proper context settings for effective training

4. **Optimization**:
   - Start with a reasonable effective learning rate (e.g., 0.001)
   - Decrease learning rate over epochs
   - Consider model averaging for improved stability

Sources: [steps/nnet3/chain/train.py:121-149](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:150-175]()

## Debugging and Diagnostics

During training, diagnostics are computed regularly, including:

1. **Log Probability**: The objective function value on training and validation data
2. **Frame Accuracy**: For models with cross-entropy regularization
3. **Parameter Changes**: Monitoring the magnitude of parameter updates

These diagnostics are stored in log files and can be visualized using Kaldi's reporting tools.

Sources: [steps/nnet3/chain/train.py:223-235](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:379-435]()

## Conclusion

Chain model training represents a significant advancement in acoustic modeling for speech recognition. By combining discriminative training with efficient implementation techniques like frame subsampling and the lattice-free formulation, it provides state-of-the-art performance while being computationally tractable.

Understanding the key components and workflow of chain model training is essential for effectively using and extending this approach in speech recognition systems built with Kaldi.

---

# Page: LSTM and RNN Training

# LSTM and RNN Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/swbd/s5c/RESULTS](egs/swbd/s5c/RESULTS)
- [egs/swbd/s5c/local/nnet3/compare_wer_general.sh](egs/swbd/s5c/local/nnet3/compare_wer_general.sh)
- [egs/swbd/s5c/local/nnet3/run_lstm.sh](egs/swbd/s5c/local/nnet3/run_lstm.sh)
- [egs/swbd/s5c/local/nnet3/run_tdnn.sh](egs/swbd/s5c/local/nnet3/run_tdnn.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_c.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_c.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d_disc.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d_disc.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_e.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_e.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1a.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1a.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1b.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1b.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1c.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1c.sh)
- [egs/wsj/s5/steps/libs/nnet3/report/log_parse.py](egs/wsj/s5/steps/libs/nnet3/report/log_parse.py)
- [egs/wsj/s5/steps/nnet3/components.py](egs/wsj/s5/steps/nnet3/components.py)
- [egs/wsj/s5/steps/nnet3/lstm/make_configs.py](egs/wsj/s5/steps/nnet3/lstm/make_configs.py)
- [egs/wsj/s5/steps/nnet3/lstm/train.sh](egs/wsj/s5/steps/nnet3/lstm/train.sh)
- [egs/wsj/s5/steps/nnet3/report/generate_plots.py](egs/wsj/s5/steps/nnet3/report/generate_plots.py)
- [egs/wsj/s5/steps/nnet3/tdnn/make_configs.py](egs/wsj/s5/steps/nnet3/tdnn/make_configs.py)
- [egs/wsj/s5/steps/nnet3/train_tdnn.sh](egs/wsj/s5/steps/nnet3/train_tdnn.sh)

</details>



This document describes how to train Long Short-Term Memory (LSTM) and Recurrent Neural Network (RNN) models in Kaldi. It covers the configuration, training procedures, and best practices for building effective recurrent models for automatic speech recognition (ASR). For Time-Delay Neural Network (TDNN) training, see [TDNN Training](#7.1).

## Introduction to RNNs in Kaldi

Recurrent Neural Networks (RNNs), particularly LSTMs, are powerful models for sequential data like speech because they can capture long-term dependencies. In Kaldi, the implementation of LSTMs includes special features designed for efficient speech recognition, such as projection layers, cell clipping, and special training procedures.

Kaldi provides a framework for training both:
- Unidirectional LSTMs - process sequences in one direction
- Bidirectional LSTMs - process sequences in both forward and backward directions

Sources: [egs/swbd/s5c/local/nnet3/run_lstm.sh:1-21](), [egs/wsj/s5/steps/nnet3/lstm/make_configs.py:1-20]()

## LSTM Architecture in Kaldi

Kaldi's LSTM implementation follows the standard LSTM architecture with some modifications for efficiency and performance. 

```mermaid
graph TD
    subgraph "LSTM Layer Structure"
        Input[/"Input Features"/] --> SpliceLayer["Splicing Layer"]
        SpliceLayer --> LSTM["LSTM Layer"]
        
        subgraph "LSTM Cell"
            InputGate["Input Gate\ni_t_sigmoid"]
            ForgetGate["Forget Gate\nf_t_sigmoid"]
            CellInput["Cell Input\nc_t_tanh"]
            OutputGate["Output Gate\no_t_sigmoid"]
            CellMemory["Cell Memory\nm_t_tanh"]
            
            InputGate --> CellMemory
            ForgetGate --> CellMemory
            CellInput --> CellMemory
            CellMemory --> OutputGate
        end
        
        LSTM --> Projection["Projection Layer\n(recurrent & non-recurrent)"]
        Projection --> Output[/"Output Layer"/]
    end
```

Key components of the LSTM architecture include:

1. **Cell Dimension**: The internal dimension of the LSTM cell
2. **Hidden Dimension**: Dimension of fully-connected layers
3. **Projection Dimensions**:
   - **Recurrent Projection**: Dimension for recurrent connections
   - **Non-recurrent Projection**: Dimension for feed-forward connections
4. **Clipping Threshold**: To prevent exploding gradients
5. **Delay Configuration**: Controls how timesteps connect between layers

Sources: [egs/wsj/s5/steps/nnet3/lstm/train.sh:54-78](), [egs/wsj/s5/steps/libs/nnet3/report/log_parse.py:19-35](), [egs/wsj/s5/steps/nnet3/components.py:624-696]()

### Bidirectional LSTM Architecture

In a bidirectional LSTM setup, Kaldi runs two LSTMs in parallel - one processing the sequence forward and one backward:

```mermaid
graph TD
    Input[/"Input Features"/] --> Splice["Splice Layer"]
    
    Splice --> ForwardLSTM["Forward LSTM\nDelay: -1"]
    Splice --> BackwardLSTM["Backward LSTM\nDelay: 1"]
    
    ForwardLSTM --> Concat["Concatenation Layer"]
    BackwardLSTM --> Concat
    
    Concat --> Projection["Projection Layer"]
    Projection --> Output[/"Output Layer"/]
```

As shown in the RESULTS file, bidirectional LSTMs typically achieve better performance than unidirectional ones but at the cost of greater computational complexity and delayed outputs.

Sources: [egs/swbd/s5c/RESULTS:137-153](), [egs/wsj/s5/steps/nnet3/components.py:698-771]()

## LSTM Training Workflow

The training process for LSTMs in Kaldi involves several stages:

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Feature Extraction\n(MFCC/Filterbank)"]
    B --> C["iVector Extraction\n(Optional)"]
    C --> D["Configuration Generation\n(make_configs.py)"]
    D --> E["Model Initialization"]
    E --> F["Training Loop\n(train_rnn.py)"]
    F --> G["Model Combination"]
    G --> H["Final Model"]
    
    F --> I["Periodic Diagnostics\nAccuracy/Loss Plots"]
    I --> F
```

The key scripts involved are:
- `steps/nnet3/lstm/make_configs.py` - Creates network configurations
- `steps/nnet3/train_rnn.py` - The newer training script (replacing the deprecated `train.sh`)

Sources: [egs/swbd/s5c/local/nnet3/run_lstm.sh:84-139](), [egs/wsj/s5/steps/nnet3/lstm/train.sh:1-17]()

## Key Configuration Parameters

The following parameters are critical for LSTM training:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `num_lstm_layers` | Number of stacked LSTM layers | 3 |
| `cell_dim` | Dimension of LSTM cell | 1024 |
| `hidden_dim` | Dimension of fully-connected hidden layers | 1024 |
| `recurrent_projection_dim` | Dimension of recurrent projection | 256 |
| `non_recurrent_projection_dim` | Dimension of non-recurrent projection | 256 |
| `clipping_threshold` | Maximum value for gradient clipping | 30 |
| `lstm_delay` | Delay configuration for recurrent connections | "-1 -2 -3" (unidirectional) or "[-1,1] [-2,2] [-3,3]" (bidirectional) |
| `label_delay` | Offset between input and target labels | 5 |
| `chunk_width` | Number of frames in each training chunk | 20 |
| `chunk_left_context` | Left context frames for chunks | 40 |
| `chunk_right_context` | Right context frames for chunks | 0 |

Sources: [egs/swbd/s5c/local/nnet3/run_lstm.sh:25-37](), [egs/wsj/s5/steps/nnet3/lstm/make_configs.py:62-103]()

## Training Parameters

These parameters control the training process:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `num_epochs` | Number of training epochs | 8 |
| `initial_effective_lrate` | Initial learning rate | 0.0003 |
| `final_effective_lrate` | Final learning rate | 0.00003 |
| `num_jobs_initial` | Initial number of parallel jobs | 3 |
| `num_jobs_final` | Final number of parallel jobs | 15 |
| `momentum` | Momentum for optimization | 0.5 |
| `num_chunk_per_minibatch` | Chunks per minibatch | 100 |
| `samples_per_iter` | Samples processed per iteration | 20000 |

Sources: [egs/swbd/s5c/local/nnet3/run_lstm.sh:39-49](), [egs/wsj/s5/steps/nnet3/lstm/train.sh:17-38]()

## Creating Network Configurations

The `make_configs.py` script generates the necessary configuration files for an LSTM network. It creates:

1. `init.config` - Initial network configuration
2. `layer*.config` - Configurations for each layer of the network
3. `final.config` - Final network configuration

The script takes various parameters like feature dimension, number of targets, and LSTM-specific parameters to generate these configurations.

Example command:
```bash
steps/nnet3/lstm/make_configs.py \
  --feat-dir data/train_data \
  --ivector-dir exp/nnet3/ivectors_train \
  --ali-dir exp/tri4_ali \
  --num-lstm-layers 3 \
  --splice-indexes "-2,-1,0,1,2 0 0" \
  --cell-dim 1024 \
  --hidden-dim 1024 \
  --recurrent-projection-dim 256 \
  --non-recurrent-projection-dim 256 \
  --label-delay 5 \
  --lstm-delay "-1 -2 -3" \
  $dir/configs
```

Sources: [egs/wsj/s5/steps/nnet3/lstm/make_configs.py:232-334](), [egs/swbd/s5c/local/nnet3/run_lstm.sh:91-104]()

## Training Process Details

The training process for LSTMs in Kaldi follows these steps:

1. **Data Chunking**: Instead of processing entire sequences, data is split into chunks with specified context.
2. **Forward Propagation**: Computing activations through the network
3. **Backward Propagation**: Computing gradients with backpropagation through time (BPTT)
4. **Parameter Update**: Updating weights using optimization techniques
5. **Diagnostic Evaluation**: Periodically evaluating performance on validation data

Training dynamics are controlled through:
- Learning rate scheduling from `initial_effective_lrate` to `final_effective_lrate`
- Gradient clipping to prevent exploding gradients
- Self-repair mechanisms to address saturated nonlinearities
- Momentum-based optimization

Sources: [egs/wsj/s5/steps/nnet3/lstm/train.sh:476-649](), [egs/swbd/s5c/local/nnet3/run_lstm.sh:114-139]()

## Performance Monitoring and Visualization

Kaldi provides tools for monitoring LSTM training and performance:

```mermaid
graph LR
    A[Training Logs] --> B["log_parse.py\nParse Statistics"]
    B --> C["generate_plots.py\nCreate Visualizations"]
    C --> D["Accuracy/Loss Plots"]
    C --> E["Component Statistics\n(Gates, Gradients)"]
    C --> F["PDF Report"]
```

Key visualizations include:
- Training and validation accuracy over time
- Learning curves
- Internal LSTM gate statistics (input gate, forget gate, cell, output gate)
- Gradient statistics

The plots help identify issues like:
- Vanishing/exploding gradients
- Saturated nonlinearities
- Overfitting
- Learning rate issues

Sources: [egs/wsj/s5/steps/nnet3/report/generate_plots.py:142-282](), [egs/wsj/s5/steps/libs/nnet3/report/log_parse.py:148-212]()

## Performance Results

LSTMs in Kaldi achieve strong performance on benchmark tasks like Switchboard. From the RESULTS file, here are some key numbers:

| Model | eval2000 WER (%) | Switchboard WER (%) | CallHome WER (%) |
|-------|------------------|---------------------|------------------|
| Standard LSTM | 16.5 | 11.6 | 21.3 |
| Bidirectional LSTM | 14.9 | 10.2 | 19.4 |
| TDNN (for comparison) | 17.1 | 11.6 | 22.5 |

These results demonstrate that bidirectional LSTMs typically outperform unidirectional LSTMs and TDNNs, particularly on the Switchboard subset.

Sources: [egs/swbd/s5c/RESULTS:124-161]()

## Migration from train.sh to train_rnn.py

Kaldi has evolved its LSTM training approach. The older script-based approach (`train.sh`) has been deprecated in favor of a Python-based approach (`train_rnn.py`).

The new approach offers several advantages:
- More flexible configuration options
- Better integration with the Kaldi codebase
- Improved performance and stability
- Easier debugging and visualization
- More efficient parallelization

If you see a comment like "THIS SCRIPT IS DEPRECATED" at the top of a file, consider using the recommended replacement.

Sources: [egs/wsj/s5/steps/nnet3/lstm/train.sh:1-4](), [egs/swbd/s5c/local/nnet3/run_lstm.sh:114-139]()

## Common Issues and Best Practices

When training LSTM models in Kaldi, consider the following best practices:

1. **Data Preparation**:
   - Use speed perturbation for better robustness
   - Consider volume perturbation and reverberation for noisy environments
   - Use appropriate feature normalization (CMVN)

2. **Architecture**:
   - Start with 3 LSTM layers for most tasks
   - For bidirectional LSTMs, set appropriate chunk contexts
   - Balance cell dimension and projection dimensions based on available data

3. **Training**:
   - Use an appropriate learning rate schedule
   - Monitor component statistics to detect issues
   - Use gradient clipping to prevent exploding gradients
   - Consider label delay to improve alignment between input and targets

4. **Tuning**:
   - Experiment with different LSTM delays
   - Try both unidirectional and bidirectional architectures
   - Adjust chunk width and context based on the temporal dynamics of your data

Sources: [egs/swbd/s5c/local/nnet3/run_lstm.sh:39-49](), [egs/swbd/s5c/RESULTS:124-161]()

## Comparison with Other Neural Network Architectures

In Kaldi, LSTMs are one of several neural network architectures available:

1. **LSTM vs. TDNN**:
   - LSTMs capture long-term dependencies better
   - TDNNs are generally faster to train
   - LSTMs typically achieve better performance on most tasks
   - Hybrid approaches (TDNN-LSTM) can combine advantages of both

2. **Unidirectional vs. Bidirectional LSTM**:
   - Bidirectional LSTMs generally achieve better accuracy
   - Unidirectional LSTMs have lower latency for real-time applications
   - Bidirectional LSTMs require more memory and computation

The choice between these architectures depends on your specific requirements for accuracy, speed, and latency.

Sources: [egs/swbd/s5c/RESULTS:174-185](), [egs/swbd/s5c/RESULTS:137-161]()

---

# Page: Example Generation

# Example Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/wsj/s5/steps/nnet3/chain/get_egs.sh](egs/wsj/s5/steps/nnet3/chain/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/get_egs.sh](egs/wsj/s5/steps/nnet3/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh](egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_targets.sh](egs/wsj/s5/steps/nnet3/get_egs_targets.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train.sh](egs/wsj/s5/steps/nnet3/tdnn/train.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh](egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh)
- [src/chain/Makefile](src/chain/Makefile)
- [src/chain/chain-datastruct.h](src/chain/chain-datastruct.h)
- [src/chain/chain-den-graph.cc](src/chain/chain-den-graph.cc)
- [src/chain/chain-den-graph.h](src/chain/chain-den-graph.h)
- [src/chain/chain-denominator.cc](src/chain/chain-denominator.cc)
- [src/chain/chain-denominator.h](src/chain/chain-denominator.h)
- [src/chain/chain-kernels-ansi.h](src/chain/chain-kernels-ansi.h)
- [src/chain/chain-kernels.cu](src/chain/chain-kernels.cu)
- [src/chain/chain-numerator.cc](src/chain/chain-numerator.cc)
- [src/chain/chain-numerator.h](src/chain/chain-numerator.h)
- [src/chain/chain-supervision-test.cc](src/chain/chain-supervision-test.cc)
- [src/chain/chain-supervision.cc](src/chain/chain-supervision.cc)
- [src/chain/chain-supervision.h](src/chain/chain-supervision.h)
- [src/chain/chain-training.cc](src/chain/chain-training.cc)
- [src/chain/chain-training.h](src/chain/chain-training.h)
- [src/chainbin/Makefile](src/chainbin/Makefile)
- [src/chainbin/chain-make-num-fst-e2e.cc](src/chainbin/chain-make-num-fst-e2e.cc)
- [src/chainbin/nnet3-chain-get-egs.cc](src/chainbin/nnet3-chain-get-egs.cc)
- [src/cudamatrix/cu-sparse-matrix-test.cc](src/cudamatrix/cu-sparse-matrix-test.cc)
- [src/cudamatrix/cu-sparse-matrix.h](src/cudamatrix/cu-sparse-matrix.h)
- [src/matrix/Makefile](src/matrix/Makefile)
- [src/matrix/compressed-matrix.cc](src/matrix/compressed-matrix.cc)
- [src/matrix/compressed-matrix.h](src/matrix/compressed-matrix.h)
- [src/matrix/kaldi-matrix-inl.h](src/matrix/kaldi-matrix-inl.h)
- [src/matrix/matrix-common.h](src/matrix/matrix-common.h)
- [src/matrix/matrix-lib.h](src/matrix/matrix-lib.h)
- [src/matrix/sparse-matrix-test.cc](src/matrix/sparse-matrix-test.cc)
- [src/matrix/sparse-matrix.cc](src/matrix/sparse-matrix.cc)
- [src/matrix/sparse-matrix.h](src/matrix/sparse-matrix.h)
- [src/nnet3/nnet-chain-example.cc](src/nnet3/nnet-chain-example.cc)
- [src/nnet3/nnet-chain-example.h](src/nnet3/nnet-chain-example.h)
- [src/nnet3/nnet-discriminative-example.cc](src/nnet3/nnet-discriminative-example.cc)
- [src/nnet3/nnet-discriminative-example.h](src/nnet3/nnet-discriminative-example.h)
- [src/nnet3/nnet-example-test.cc](src/nnet3/nnet-example-test.cc)
- [src/nnet3/nnet-example-utils.cc](src/nnet3/nnet-example-utils.cc)
- [src/nnet3/nnet-example-utils.h](src/nnet3/nnet-example-utils.h)
- [src/nnet3/nnet-example.cc](src/nnet3/nnet-example.cc)
- [src/nnet3/nnet-example.h](src/nnet3/nnet-example.h)
- [src/nnet3bin/cuda-gpu-available.cc](src/nnet3bin/cuda-gpu-available.cc)
- [src/nnet3bin/nnet3-compute-batch.cc](src/nnet3bin/nnet3-compute-batch.cc)
- [src/nnet3bin/nnet3-discriminative-get-egs.cc](src/nnet3bin/nnet3-discriminative-get-egs.cc)
- [src/nnet3bin/nnet3-discriminative-merge-egs.cc](src/nnet3bin/nnet3-discriminative-merge-egs.cc)
- [src/nnet3bin/nnet3-get-egs-dense-targets.cc](src/nnet3bin/nnet3-get-egs-dense-targets.cc)
- [src/nnet3bin/nnet3-get-egs.cc](src/nnet3bin/nnet3-get-egs.cc)
- [src/nnet3bin/nnet3-latgen-faster-batch.cc](src/nnet3bin/nnet3-latgen-faster-batch.cc)
- [src/nnet3bin/nnet3-xvector-compute.cc](src/nnet3bin/nnet3-xvector-compute.cc)

</details>



This page documents the example generation process in Kaldi ASR training, focusing on how speech data is converted into training examples ("egs") for neural network training. Example generation is a critical preprocessing step that transforms raw features and alignments/lattices into a format optimized for efficient neural network training.

## Overview of Example Generation

Example generation in Kaldi involves creating compact, shuffled, and compressed training samples that contain features, labels, and contextual information needed to train acoustic models. The process differs slightly between traditional `nnet3` training and `chain` model training, but follows the same general pattern.

```mermaid
flowchart TD
    subgraph "Example Generation Process"
        AF["Audio Features"] --> FE["Feature Extraction/CMVN"]
        AL["Alignments/Lattices"] --> SP["Supervision Preparation"]
        FE --> EG["Example Generation"]
        SP --> EG
        IV["iVectors (optional)"] -.-> EG
        EG --> EC["Example Compression"]
        EC --> ES["Example Storage & Shuffling"]
        ES --> Training["Neural Network Training"]
    end
```

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:1-85](), [egs/wsj/s5/steps/nnet3/get_egs.sh:1-59]()

## Example Structure and Storage

A neural network training example in Kaldi contains the following components:

1. **Input features**: Acoustic features (e.g., MFCC, PLP) with added context frames
2. **Supervision information**: Targets for the neural network (e.g., pdf-ids, FSTs for chain models)
3. **Context frames**: Additional frames surrounding the current frame to provide temporal context
4. **Optional components**: iVectors for speaker adaptation, frame weights, etc.

Examples are typically stored in compressed format to save disk space, with multiple examples packed into archives for efficient access during training.

```mermaid
classDiagram
    class NnetExample {
        +vector~NnetIo~ io
        +Read()
        +Write()
    }
    
    class NnetIo {
        +string name
        +vector~Index~ indexes
        +GeneralMatrix features
    }
    
    class NnetChainExample {
        +vector~NnetIo~ io
        +vector~NnetChainSupervision~ outputs
    }
    
    class NnetChainSupervision {
        +string name
        +chain::Supervision supervision
        +CuVectorBase<BaseFloat>* deriv_weights
    }
    
    NnetExample "1" *-- "many" NnetIo : contains
    NnetChainExample --|> NnetExample : extends
    NnetChainExample "1" *-- "many" NnetChainSupervision : contains
```

Sources: [src/nnet3/nnet-example.h](), [src/nnet3/nnet-chain-example.h]()

## The Example Generation Process

### 1. Data Preparation and Splitting

The first step is to split the dataset into training, validation, and diagnostic subsets:

```bash
# Validation set selection
awk '{print $1}' $data/utt2spk | utils/shuffle_list.pl | head -$num_utts_subset > $dir/valid_uttlist

# Training diagnostic subset selection
awk '{print $1}' $data/utt2spk | utils/filter_scp.pl --exclude $dir/valid_uttlist | 
    utils/shuffle_list.pl | head -$num_utts_subset > $dir/train_subset_uttlist
```

This creates lists of utterances for validation and diagnostics. The code includes special handling for augmented data to ensure all versions of the same utterance go to the same subset.

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:158-183](), [egs/wsj/s5/steps/nnet3/get_egs.sh:125-142]()

### 2. Feature Extraction and Processing

Features are extracted and normalized using CMVN (Cepstral Mean and Variance Normalization), with either offline or online normalization:

```mermaid
flowchart LR
    subgraph "Feature Processing"
        Raw["Raw Features"] --> Filter["Filter by Utterance Lists"]
        Filter --> CMVN["Apply CMVN"]
        iVectors["iVectors (optional)"] -.-> Combined["Combined Features"]
        CMVN --> Combined
    end
```

For online CMVN:
```bash
feats="ark,s,cs:utils/filter_scp.pl --exclude $dir/valid_uttlist $sdata/JOB/feats.scp | 
    apply-cmvn-online $cmvn_opts --spk2utt=ark:$sdata/JOB/spk2utt $dir/global_cmvn.stats scp:- ark:- |"
```

For offline CMVN:
```bash
feats="ark,s,cs:utils/filter_scp.pl --exclude $dir/valid_uttlist $sdata/JOB/feats.scp | 
    apply-cmvn $cmvn_opts --utt2spk=ark:$sdata/JOB/utt2spk scp:$sdata/JOB/cmvn.scp scp:- ark:- |"
```

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:197-229](), [egs/wsj/s5/steps/nnet3/get_egs.sh:146-179]()

### 3. Supervision Preparation

The supervision information differs between nnet3 and chain models:

#### Regular nnet3 supervision
For regular nnet3 training, supervision is derived from alignments:
```bash
ark,s,cs:filter_scp.pl $sdata/JOB/utt2spk $dir/ali.scp | 
    ali-to-pdf $alidir/final.mdl scp:- ark:- | 
    ali-to-post ark:- ark:- |
```

This converts alignments to pdf-ids and then to posteriors.

#### Chain model supervision
For chain models, supervision is derived from lattices:
```bash
lattice-align-phones --replace-output-symbols=true $latdir/final.mdl "$lats_rspecifier" ark:- |
    chain-get-supervision $chain_supervision_all_opts $chaindir/tree $chaindir/0.trans_mdl ark:- ark:-
```

This aligns phones to lattices and creates chain supervision in the form of FSTs.

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:442-450](), [egs/wsj/s5/steps/nnet3/get_egs.sh:358-362]()

### 4. Example Generation

The actual example generation combines features and supervision with context:

```mermaid
flowchart TD
    subgraph "Example Generation"
        Features["Processed Features"] --> Add["Add Context Frames"]
        Supervision["Prepared Supervision"] --> EG["nnet3-[chain]-get-egs"]
        Add --> EG
        iVectors["iVectors (optional)"] -.-> EG
        EG --> Examples["Raw Examples"]
    end
```

For chain models:
```bash
nnet3-chain-get-egs $ivector_opts --srand=$srand $egs_opts 
    --num-frames-overlap=$frames_overlap_per_eg $trans_mdl_opt 
    "$feats" ark,s,cs:- ark:-
```

For regular nnet3:
```bash
nnet3-get-egs --num-pdfs=$num_pdfs --frame-subsampling-factor=$frame_subsampling_factor 
    $ivector_opts $egs_opts "$feats" 
    "ark,s,cs:supervision_pipeline" ark:-
```

Parameters:
- `--left-context`: Number of frames to add on the left
- `--right-context`: Number of frames to add on the right
- `--frames-per-eg`: Number of frames per example
- `--frame-subsampling-factor`: Ratio between input and output frame rates

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:307-310](), [src/chainbin/nnet3-chain-get-egs.cc:87-100]()

### 5. Example Compression and Organization

Examples are compressed to save disk space:

```bash
# Example compression is specified with --compress=$compress
egs_opts="--left-context=$left_context --right-context=$right_context --compress=$compress --num-frames=$frames_per_eg"
```

Kaldi offers multiple compression methods:
- `kOneByteWithColHeaders`: One byte per element with column headers, designed for speech features
- `kTwoByte`: Two bytes per element
- `kOneByte`: One byte per element

The compression is implemented in the `CompressedMatrix` class, which selects an appropriate compression method based on the data distribution.

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:308](), [src/matrix/compressed-matrix.cc:56-126]()

### 6. Example Shuffling and Storage

Examples are shuffled to avoid sequence bias during training:

```mermaid
flowchart LR
    subgraph "Example Shuffling and Storage"
        Raw["Raw Examples"] --> Copy["nnet3-chain-copy-egs (random)"]
        Copy --> Intermediate["Intermediate Archives"]
        Intermediate --> Normalize["nnet3-chain-normalize-egs"]
        Normalize --> Shuffle["nnet3-chain-shuffle-egs"]
        Shuffle --> Final["Final Archives"]
    end
```

For chain models:
```bash
nnet3-chain-normalize-egs --normalization-fst-scale=$normalization_fst_scale 
    $chaindir/normalization.fst "ark:cat $egs_list|" ark:- |
    nnet3-chain-shuffle-egs --srand=$[JOB+$srand] ark:- $output_archive
```

For regular nnet3:
```bash
nnet3-shuffle-egs --srand=$[JOB+$srand] "ark:cat $egs_list|" $output_archive
```

The chain model includes an additional normalization step using an FST.

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:468-485](), [egs/wsj/s5/steps/nnet3/get_egs.sh:375-382]()

## Key Differences Between Chain and Regular Nnet3

| Feature | Chain Model | Regular Nnet3 |
|---------|-------------|--------------|
| Supervision | FSTs from lattices | Posteriors from alignments |
| Commands | `nnet3-chain-get-egs` | `nnet3-get-egs` |
| Normalization | Uses normalization FST | No normalization step |
| Frame overlap | Supports frame overlap | No explicit frame overlap |
| LM scale | Supports LM scale in lattices | N/A |

Sources: [egs/wsj/s5/steps/nnet3/chain/get_egs.sh](), [egs/wsj/s5/steps/nnet3/get_egs.sh]()

## Implementation Details

### Chain Example Generation

The chain example generation is implemented in `nnet3-chain-get-egs` ([src/chainbin/nnet3-chain-get-egs.cc]()). The main processing happens in the `ProcessFile` function:

```cpp
static bool ProcessFile(const TransitionModel *trans_mdl,
                        const fst::StdVectorFst &normalization_fst,
                        const GeneralMatrix &feats,
                        const MatrixBase<BaseFloat> *ivector_feats,
                        int32 ivector_period,
                        const chain::Supervision &supervision,
                        const VectorBase<BaseFloat> *deriv_weights,
                        int32 supervision_length_tolerance,
                        const std::string &utt_id,
                        bool compress, bool long_key,
                        UtteranceSplitter *utt_splitter,
                        NnetChainExampleWriter *example_writer)
```

This function:
1. Checks that feature dimensions match
2. Splits utterances into chunks
3. Creates examples with context frames
4. Applies optional compression
5. Writes the examples to the output archive

Sources: [src/chainbin/nnet3-chain-get-egs.cc:89-329]()

### Regular Nnet3 Example Generation

Regular nnet3 example generation is implemented in `nnet3-get-egs` ([src/nnet3bin/nnet3-get-egs.cc]()). The main processing happens in another `ProcessFile` function:

```cpp
static bool ProcessFile(const GeneralMatrix &feats,
                        const MatrixBase<BaseFloat> *ivector_feats,
                        int32 ivector_period,
                        const Posterior &pdf_post,
                        const std::string &utt_id,
                        bool compress,
                        int32 num_pdfs,
                        int32 length_tolerance,
                        UtteranceSplitter *utt_splitter,
                        NnetExampleWriter *example_writer)
```

This function follows a similar pattern to the chain version but with different supervision handling.

Sources: [src/nnet3bin/nnet3-get-egs.cc:33-149]()

### Matrix Compression

Matrix compression is implemented in the `CompressedMatrix` class ([src/matrix/compressed-matrix.cc]()), which supports multiple compression methods:

```cpp
template<typename Real>
void CompressedMatrix::CopyFromMat(
    const MatrixBase<Real> &mat, CompressionMethod method) {
  // ...
  
  GlobalHeader global_header;
  ComputeGlobalHeader(mat, method, &global_header);
  
  // ...
  
  DataFormat format = static_cast<DataFormat>(global_header.format);
  if (format == kOneByteWithColHeaders) {
    // Special compression for speech features
  } else if (format == kTwoByte) {
    // Two-byte compression
  } else {
    KALDI_ASSERT(format == kOneByte);
    // One-byte compression
  }
}
```

Sources: [src/matrix/compressed-matrix.cc:129-186]()

## Example Merging and Batch Formation

During training, examples are merged into batches for efficient processing:

```cpp
void MergeExamples(const std::vector<NnetExample> &src,
                   bool compress,
                   NnetExample *merged_eg) {
  KALDI_ASSERT(!src.empty());
  std::vector<std::string> io_names;
  GetIoNames(src, &io_names);
  // the sizes are the total number of Indexes we have across all examples.
  std::vector<int32> io_sizes;
  GetIoSizes(src, io_names, &io_sizes);
  MergeIo(src, io_names, io_sizes, compress, merged_eg);
}
```

This merges multiple examples into a single example for batch training, preserving the temporal structure of each individual example.

Sources: [src/nnet3/nnet-example-utils.cc:174-184]()

## Conclusion

Example generation is a crucial preprocessing step in Kaldi's neural network training pipeline. It creates compact, efficient training examples from raw features and supervision, handling context correctly and applying compression to save disk space. The example generation process differs slightly between chain and regular nnet3 models, but the overall principles are the same.

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/ami/s5/cmd.sh](egs/ami/s5/cmd.sh)
- [egs/ami/s5b/README.txt](egs/ami/s5b/README.txt)
- [egs/ami/s5b/cmd.sh](egs/ami/s5b/cmd.sh)
- [egs/ami/s5b/conf/ami_beamformit.cfg](egs/ami/s5b/conf/ami_beamformit.cfg)
- [egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh](egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh)
- [egs/ami/s5b/run.sh](egs/ami/s5b/run.sh)
- [egs/ami/s5c/run.sh](egs/ami/s5c/run.sh)
- [egs/an4/s5/cmd.sh](egs/an4/s5/cmd.sh)
- [egs/librispeech/s5/local/score.sh](egs/librispeech/s5/local/score.sh)
- [egs/rm/s5/cmd.sh](egs/rm/s5/cmd.sh)
- [egs/swbd/s5c/cmd.sh](egs/swbd/s5c/cmd.sh)
- [egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh](egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh)
- [egs/tedlium/s5_r2/cmd.sh](egs/tedlium/s5_r2/cmd.sh)
- [egs/tedlium/s5_r2_wsj/cmd.sh](egs/tedlium/s5_r2_wsj/cmd.sh)
- [egs/timit/s5/cmd.sh](egs/timit/s5/cmd.sh)
- [egs/wsj/s5/RESULTS](egs/wsj/s5/RESULTS)
- [egs/wsj/s5/cmd.sh](egs/wsj/s5/cmd.sh)
- [egs/wsj/s5/run.sh](egs/wsj/s5/run.sh)
- [egs/wsj/s5/steps/dict/train_g2p.sh](egs/wsj/s5/steps/dict/train_g2p.sh)
- [egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py](egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py)
- [egs/wsj/s5/steps/lmrescore.sh](egs/wsj/s5/steps/lmrescore.sh)
- [egs/wsj/s5/steps/nnet3/get_saturation.pl](egs/wsj/s5/steps/nnet3/get_saturation.pl)
- [egs/wsj/s5/steps/oracle_wer.sh](egs/wsj/s5/steps/oracle_wer.sh)
- [egs/wsj/s5/steps/word_align_lattices.sh](egs/wsj/s5/steps/word_align_lattices.sh)
- [egs/wsj/s5/utils/combine_data.sh](egs/wsj/s5/utils/combine_data.sh)
- [egs/wsj/s5/utils/convert_slf.pl](egs/wsj/s5/utils/convert_slf.pl)
- [egs/wsj/s5/utils/copy_data_dir.sh](egs/wsj/s5/utils/copy_data_dir.sh)
- [egs/wsj/s5/utils/create_data_link.pl](egs/wsj/s5/utils/create_data_link.pl)
- [egs/wsj/s5/utils/create_split_dir.pl](egs/wsj/s5/utils/create_split_dir.pl)
- [egs/wsj/s5/utils/data/get_frame_shift.sh](egs/wsj/s5/utils/data/get_frame_shift.sh)
- [egs/wsj/s5/utils/data/get_segments_for_data.sh](egs/wsj/s5/utils/data/get_segments_for_data.sh)
- [egs/wsj/s5/utils/data/get_utt2dur.sh](egs/wsj/s5/utils/data/get_utt2dur.sh)
- [egs/wsj/s5/utils/data/normalize_data_range.pl](egs/wsj/s5/utils/data/normalize_data_range.pl)
- [egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh](egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh)
- [egs/wsj/s5/utils/filter_scp.pl](egs/wsj/s5/utils/filter_scp.pl)
- [egs/wsj/s5/utils/filter_scps.pl](egs/wsj/s5/utils/filter_scps.pl)
- [egs/wsj/s5/utils/fix_data_dir.sh](egs/wsj/s5/utils/fix_data_dir.sh)
- [egs/wsj/s5/utils/lang/add_lex_disambig.pl](egs/wsj/s5/utils/lang/add_lex_disambig.pl)
- [egs/wsj/s5/utils/lang/check_g_properties.pl](egs/wsj/s5/utils/lang/check_g_properties.pl)
- [egs/wsj/s5/utils/lang/prepare_lang.sh](egs/wsj/s5/utils/lang/prepare_lang.sh)
- [egs/wsj/s5/utils/lang/validate_lang.pl](egs/wsj/s5/utils/lang/validate_lang.pl)
- [egs/wsj/s5/utils/mkgraph.sh](egs/wsj/s5/utils/mkgraph.sh)
- [egs/wsj/s5/utils/parallel/run.pl](egs/wsj/s5/utils/parallel/run.pl)
- [egs/wsj/s5/utils/perturb_data_dir_speed.sh](egs/wsj/s5/utils/perturb_data_dir_speed.sh)
- [egs/wsj/s5/utils/prepare_lang.sh](egs/wsj/s5/utils/prepare_lang.sh)
- [egs/wsj/s5/utils/shuffle_list.pl](egs/wsj/s5/utils/shuffle_list.pl)
- [egs/wsj/s5/utils/split_data.sh](egs/wsj/s5/utils/split_data.sh)
- [egs/wsj/s5/utils/split_scp.pl](egs/wsj/s5/utils/split_scp.pl)
- [egs/wsj/s5/utils/subset_data_dir.sh](egs/wsj/s5/utils/subset_data_dir.sh)
- [egs/wsj/s5/utils/validate_data_dir.sh](egs/wsj/s5/utils/validate_data_dir.sh)
- [egs/wsj/s5/utils/validate_dict_dir.pl](egs/wsj/s5/utils/validate_dict_dir.pl)
- [egs/wsj/s5/utils/validate_lang.pl](egs/wsj/s5/utils/validate_lang.pl)
- [egs/wsj/s5/utils/validate_text.pl](egs/wsj/s5/utils/validate_text.pl)
- [src/fstbin/fstaddselfloops.cc](src/fstbin/fstaddselfloops.cc)
- [src/latbin/lattice-depth-per-frame.cc](src/latbin/lattice-depth-per-frame.cc)
- [src/nnet3/nnet-combined-component.h](src/nnet3/nnet-combined-component.h)

</details>



## Introduction

Data preparation is a critical first step in the Kaldi Automatic Speech Recognition (ASR) system. It involves converting raw audio recordings and transcripts into standardized formats that the Kaldi training and decoding components can process. This page explains the data preparation process, directory structures, required files, and utilities provided by Kaldi for managing speech data.

For information about language model preparation, see [Language Model Preparation](#8.1). For information about audio data processing, see [Audio Data Processing](#8.2).

Sources: [egs/wsj/s5/run.sh:30-86]()

## Overview of Data Preparation Process

The data preparation process in Kaldi involves the following key steps:

```mermaid
flowchart TD
    RawData["Raw Data (Audio & Text)"] --> PrepData["Prepare Data\n(corpus specific)"]
    PrepData --> PrepDict["Prepare Dictionary"]
    PrepData --> CreateFiles["Create Standard Files\n(wav.scp, text, utt2spk, etc.)"]
    PrepDict --> PrepLang["Prepare Language\nData/Resources"]
    CreateFiles --> ExtractFeatures["Extract Features\n(MFCC, PLP, etc.)"]
    PrepLang --> FormatLM["Format Language Model"]
    ExtractFeatures --> ValidateData["Validate Data Directory"]
    FormatLM --> ValidateLang["Validate Language Directory"]
    ValidateData --> Ready["Ready for Training/Decoding"]
    ValidateLang --> Ready
```

Sources: [egs/wsj/s5/run.sh:30-86](), [egs/wsj/s5/utils/prepare_lang.sh:19-50]()

## Data Directory Structure

A Kaldi data directory (e.g., `data/train/`) contains standardized files that describe the speech data. These files have specific formats and naming conventions.

```mermaid
graph TD
    subgraph "Data Directory (data/train/)"
        wav_scp["wav.scp\n(Audio file locations)"]
        utt2spk["utt2spk\n(Utterance to speaker mapping)"]
        spk2utt["spk2utt\n(Speaker to utterances mapping)"]
        text["text\n(Transcriptions)"]
        segments["segments\n(Time alignments for utterances)"]
        feats_scp["feats.scp\n(Feature locations)"]
        cmvn_scp["cmvn.scp\n(CMVN statistics)"]
        utt2dur["utt2dur\n(Utterance durations)"]
        optionals["Other optional files\n(reco2file_and_channel, spk2gender, etc.)"]
    end
    
    utt2spk -- "Generated from" --> spk2utt
    segments -- "Optional, for long recordings" --> wav_scp
    wav_scp -- "Used to extract" --> feats_scp
    feats_scp -- "Used to compute" --> cmvn_scp
    wav_scp -- "Used to compute" --> utt2dur
    segments -- "Can be used to compute" --> utt2dur
```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:66-75](), [egs/wsj/s5/utils/validate_data_dir.sh:111-134]()

### Required Files

1. **utt2spk**: Maps utterance IDs to speaker IDs (required)
   ```
   utt_id1 spk_id1
   utt_id2 spk_id2
   ...
   ```

2. **spk2utt**: Maps speaker IDs to lists of utterance IDs (generated from utt2spk)
   ```
   spk_id1 utt_id1 utt_id2 ...
   spk_id2 utt_id3 utt_id4 ...
   ...
   ```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:66-75]()

### Common Data Files

1. **wav.scp**: Maps utterance or recording IDs to audio file locations
   ```
   utt_id1 /path/to/audio1.wav
   utt_id2 /path/to/audio2.wav
   ...
   ```
   or with command format:
   ```
   utt_id1 sox /path/to/audio1.wav -t wav - |
   ```

2. **text**: Contains transcriptions for each utterance
   ```
   utt_id1 word1 word2 word3 ...
   utt_id2 word1 word2 word3 ...
   ...
   ```

3. **segments**: Maps utterance IDs to segments within recordings (optional, for long recordings)
   ```
   utt_id1 recording_id1 start_time1 end_time1
   utt_id2 recording_id1 start_time2 end_time2
   ...
   ```

4. **feats.scp**: Maps utterance IDs to feature files (generated during feature extraction)
   ```
   utt_id1 /path/to/features1.ark:offset
   utt_id2 /path/to/features2.ark:offset
   ...
   ```

5. **cmvn.scp**: Contains locations of CMVN (Cepstral Mean and Variance Normalization) statistics
   ```
   spk_id1 /path/to/cmvn1.ark:offset
   spk_id2 /path/to/cmvn2.ark:offset
   ...
   ```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:110-191]()

### Optional Files

1. **spk2gender**: Maps speaker IDs to gender (m or f)
   ```
   spk_id1 m
   spk_id2 f
   ...
   ```

2. **utt2dur**: Contains utterance durations in seconds
   ```
   utt_id1 duration1
   utt_id2 duration2
   ...
   ```

3. **reco2dur**: Contains recording durations in seconds
   ```
   recording_id1 duration1
   recording_id2 duration2
   ...
   ```

4. **vad.scp**: Voice activity detection information
5. **reco2file_and_channel**: Used for scoring, maps recording IDs to file and channel
6. **utt2lang**: Maps utterances to languages (for multilingual systems)
7. **utt2uniq**: Maps utterances to unique identifiers (used when same audio might appear multiple times)

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:210-400]()

## Validating Data Directories

Kaldi provides utilities to validate data directories and language directories, ensuring that they have the correct format and consistent content.

### Data Directory Validation

```mermaid
flowchart TD
    Start["validate_data_dir.sh"] --> CheckFiles["Check required files\n(utt2spk, spk2utt)"]
    CheckFiles --> CheckFormats["Check file formats"]
    CheckFormats --> CheckConsistency["Check consistency between files"]
    CheckConsistency --> CheckSorted["Check files are sorted"]
    CheckSorted --> FixOrReport{"Issues found?"}
    FixOrReport -- "Yes" --> Report["Report errors"]
    FixOrReport -- "No" --> Valid["Data directory valid"]
    
    subgraph "Specific Checks"
        CheckUttIDs["Check utterance IDs match across files"]
        CheckSpkIDs["Check speaker IDs match across files"]
        CheckText["Check text format is valid"]
        CheckWav["Check wav.scp format"]
        CheckSegments["Check segments format"]
        CheckCMVN["Check CMVN stats match speakers"]
    end
    
    CheckConsistency --> CheckUttIDs
    CheckConsistency --> CheckSpkIDs
    CheckConsistency --> CheckText
    CheckConsistency --> CheckWav
    CheckConsistency --> CheckSegments
    CheckConsistency --> CheckCMVN
```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:93-165](), [egs/wsj/s5/utils/validate_data_dir.sh:276-303]()

### Language Directory Validation

```mermaid
flowchart TD
    Start["validate_lang.pl"] --> CheckPhones["Check phones.txt"]
    CheckPhones --> CheckWords["Check words.txt"]
    CheckWords --> CheckLexicon["Check lexicon"]
    CheckLexicon --> CheckDisjoint["Check disjoint phone sets"]
    CheckDisjoint --> CheckTopology["Check topology"]
    CheckTopology --> CheckFSTs["Check FSTs (L.fst, G.fst)"]
    CheckFSTs --> FixOrReport{"Issues found?"}
    FixOrReport -- "Yes" --> Report["Report errors"]
    FixOrReport -- "No" --> Valid["Language directory valid"]
    
    subgraph "Specific Checks"
        CheckSilence["Check silence phones"]
        CheckNonsilence["Check nonsilence phones"]
        CheckOptionalSilence["Check optional silence"]
        CheckDisambig["Check disambiguation symbols"]
        CheckBoundary["Check word boundary information"]
    end
    
    CheckDisjoint --> CheckSilence
    CheckDisjoint --> CheckNonsilence
    CheckDisjoint --> CheckOptionalSilence
    CheckDisjoint --> CheckDisambig
    CheckDisjoint --> CheckBoundary
```

Sources: [egs/wsj/s5/utils/validate_lang.pl:171-202](), [egs/wsj/s5/utils/validate_lang.pl:545-650]()

## Utilities for Data Manipulation

Kaldi provides several utility scripts for manipulating data directories. These can be useful for splitting data, combining data, and performing data augmentation.

### Common Data Manipulation Utilities

```mermaid
graph TD
    subgraph "Data Manipulation Utilities"
        subset["subset_data_dir.sh\nCreate subset of data"]
        combine["combine_data.sh\nCombine multiple data dirs"]
        split["split_data.sh\nSplit data for parallel processing"]
        perturb["perturb_data_dir_speed.sh\nCreate speed-perturbed data"]
        perturb3["perturb_data_dir_speed_3way.sh\n0.9, 1.0, 1.1 speed versions"]
        fix["fix_data_dir.sh\nFix inconsistencies in data dir"]
        copy["copy_data_dir.sh\nCopy data with prefix/suffix changes"]
        get_utt2dur["get_utt2dur.sh\nGenerate utterance durations"]
    end
    
    DataDir["Data Directory"] --> subset
    subset --> NewDataDir["New Data Directory"]
    
    DataDir1["Data Directory 1"] --> combine
    DataDir2["Data Directory 2"] --> combine
    combine --> CombinedDir["Combined Data Directory"]
    
    DataDir --> split
    split --> SplitDir1["Split Directory 1"]
    split --> SplitDir2["Split Directory 2"]
    
    DataDir --> perturb
    perturb --> PerturbedDir["Speed-perturbed Data"]
    
    DataDir --> fix
    fix --> FixedDir["Fixed Data Directory"]
```

Sources: [egs/wsj/s5/utils/subset_data_dir.sh:35-67](), [egs/wsj/s5/utils/combine_data.sh:22-47](), [egs/wsj/s5/utils/split_data.sh:18-24](), [egs/wsj/s5/utils/perturb_data_dir_speed.sh:22-29](), [egs/wsj/s5/utils/fix_data_dir.sh:8-26](), [egs/wsj/s5/utils/copy_data_dir.sh:19-26]()

### Creating Data Subsets

The `subset_data_dir.sh` script can create subsets of data in several ways:

1. Random selection
   ```bash
   utils/subset_data_dir.sh data/train 10000 data/train_10k
   ```

2. First N utterances
   ```bash
   utils/subset_data_dir.sh --first data/train 10000 data/train_10k_first
   ```

3. Shortest utterances
   ```bash
   utils/subset_data_dir.sh --shortest data/train 10000 data/train_10k_shortest
   ```

4. By speaker
   ```bash
   utils/subset_data_dir.sh --speakers 100 data/train data/train_100spk
   ```

5. N utterances per speaker
   ```bash
   utils/subset_data_dir.sh --per-spk data/train 10 data/train_10utt_per_spk
   ```

Sources: [egs/wsj/s5/utils/subset_data_dir.sh:35-67](), [egs/wsj/s5/run.sh:78-85]()

### Combining Data

The `combine_data.sh` script combines multiple data directories into one:

```bash
utils/combine_data.sh data/train_combined data/train_a data/train_b data/train_c
```

Sources: [egs/wsj/s5/utils/combine_data.sh:22-47]()

### Data Augmentation through Speed Perturbation

The `perturb_data_dir_speed.sh` script creates a speed-perturbed version of a data directory:

```bash
utils/perturb_data_dir_speed.sh 0.9 data/train data/train_sp0.9
```

For standard 3-way speed perturbation (0.9, 1.0, 1.1 speed factors):

```bash
utils/data/perturb_data_dir_speed_3way.sh data/train data/train_sp
```

Sources: [egs/wsj/s5/utils/perturb_data_dir_speed.sh:22-29](), [egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh:23-26]()

### Fixing Data Directories

If there are inconsistencies in a data directory (e.g., missing utterances in some files), you can fix it with:

```bash
utils/fix_data_dir.sh data/train
```

Sources: [egs/wsj/s5/utils/fix_data_dir.sh:16-26]()

## Dictionary and Language Preparation

The language preparation process involves creating the necessary files for representing phonetic and lexical information in Kaldi.

```mermaid
flowchart TD
    Dictionary["Dictionary Files\n(lexicon.txt, silence_phones.txt, etc.)"] --> PrepLang["prepare_lang.sh"]
    PrepLang --> LangDir["Language Directory\n(data/lang/)"]
    LMData["Language Model Data\n(ARPA, text corpus, etc.)"] --> FormatLM["Format Language Model"]
    FormatLM --> TestLangDir["Test Language Directory\n(data/lang_test_*)"]
    LangDir --> MkGraph["mkgraph.sh"]
    TestLangDir --> MkGraph
    AcousticModel["Acoustic Model\n(final.mdl, tree)"] --> MkGraph
    MkGraph --> HCLG["HCLG.fst\n(Decoding Graph)"]
```

Sources: [egs/wsj/s5/utils/prepare_lang.sh:19-50](), [egs/wsj/s5/utils/mkgraph.sh:10-20]()

### Dictionary Files

1. **lexicon.txt** or **lexiconp.txt**: Contains pronunciation dictionaries
   ```
   # lexicon.txt format
   word phone1 phone2 phone3 ...
   
   # lexiconp.txt format (with pronunciation probabilities)
   word prob phone1 phone2 phone3 ...
   ```

2. **silence_phones.txt**: Lists silence phones
   ```
   SIL
   SPN
   NSN
   ...
   ```

3. **nonsilence_phones.txt**: Lists nonsilence phones, with each line containing a "base phone" and its variants
   ```
   AA AA0 AA1 AA2
   AE AE0 AE1 AE2
   ...
   ```

4. **optional_silence.txt**: Contains the phone used for optional silence
   ```
   SIL
   ```

5. **extra_questions.txt** (optional): Additional questions for phonetic decision trees

Sources: [egs/wsj/s5/utils/prepare_lang.sh:19-50](), [egs/wsj/s5/utils/validate_dict_dir.pl:118-189]()

### Language Directory Structure

The language directory (e.g., `data/lang/`) created by `prepare_lang.sh` contains:

1. **phones.txt**: Maps phones to integers
2. **words.txt**: Maps words to integers
3. **phones/**: Directory containing various phone-related files
   - **phones/silence.txt**, **phones/nonsilence.txt**: Lists of phones
   - **phones/context_indep.txt**: Context-independent phones
   - **phones/disambig.txt**: Disambiguation symbols
   - **phones/word_boundary.txt**: Phone position information
4. **L.fst**: Lexicon FST
5. **L_disambig.fst**: Lexicon FST with disambiguation symbols
6. **oov.txt**: Out-of-vocabulary word
7. **topo**: HMM topology

Sources: [egs/wsj/s5/utils/prepare_lang.sh:316-330](), [egs/wsj/s5/utils/validate_lang.pl:138-170]()

## Examples from the WSJ Recipe

The Wall Street Journal (WSJ) recipe in Kaldi demonstrates a complete data preparation pipeline, which can serve as a reference for other datasets.

```bash
# Data preparation
local/wsj_data_prep.sh $wsj0/??-{?,??}.? $wsj1/??-{?,??}.?

# Dictionary preparation
local/wsj_prepare_dict.sh --dict-suffix "_nosp"

# Language preparation
utils/prepare_lang.sh data/local/dict_nosp \
                     "<SPOKEN_NOISE>" data/local/lang_tmp_nosp data/lang_nosp

# Data formatting
local/wsj_format_data.sh --lang-suffix "_nosp"

# Feature extraction
for x in test_eval92 test_eval93 test_dev93 train_si284; do
  steps/make_mfcc.sh --cmd "$train_cmd" --nj 20 data/$x
  steps/compute_cmvn_stats.sh data/$x
done

# Creating data subsets
utils/subset_data_dir.sh --first data/train_si284 7138 data/train_si84
utils/subset_data_dir.sh --shortest data/train_si84 2000 data/train_si84_2kshort
utils/subset_data_dir.sh data/train_si84 3500 data/train_si84_half
```

Sources: [egs/wsj/s5/run.sh:30-86]()

## Common Issues and Solutions

1. **Inconsistent utterance IDs**: Files in the data directory might have different sets of utterance IDs. Use `utils/fix_data_dir.sh` to fix this.

2. **Unsorted files**: Kaldi requires certain files to be sorted by their first field. Using `sort -k1,1` can sort these files properly.

3. **Missing features**: If feature extraction fails for some utterances, there will be inconsistencies between `feats.scp` and other files. Run `utils/fix_data_dir.sh` to remove problematic utterances.

4. **Channel information problems**: For scoring, `reco2file_and_channel` should use "A" or "B" for channel indicators (not "1" or "2").

5. **CMVN statistics missing**: If CMVN statistics are missing for some speakers, those speakers will be removed from the data. Check `steps/compute_cmvn_stats.sh` logs for failures.

6. **Invalid audio formats**: If `wav.scp` points to non-wav files or uses invalid commands, feature extraction might fail. Use `sox` to convert audio if needed.

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:178-204](), [egs/wsj/s5/utils/validate_data_dir.sh:284-318]()

## Conclusion

Data preparation is a crucial first step in the Kaldi workflow. Having correctly formatted data directories ensures smooth operation of the subsequent training and decoding steps. Kaldi provides a rich set of utilities for manipulating, validating, and fixing data directories, making it easier to work with various speech corpora.

The general pattern is:
1. Prepare corpus-specific data
2. Create standard Kaldi data files (utt2spk, wav.scp, text, etc.)
3. Prepare dictionary and language files
4. Extract features
5. Validate and fix any inconsistencies
6. Create subsets if needed for multi-stage training

Following these steps will create well-formed data directories ready for ASR system training and testing.

---

# Page: Language Model Preparation

# Language Model Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/librispeech/s5/local/score.sh](egs/librispeech/s5/local/score.sh)
- [egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh](egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh)
- [egs/wsj/s5/steps/dict/train_g2p.sh](egs/wsj/s5/steps/dict/train_g2p.sh)
- [egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py](egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py)
- [egs/wsj/s5/steps/lmrescore.sh](egs/wsj/s5/steps/lmrescore.sh)
- [egs/wsj/s5/steps/nnet3/get_saturation.pl](egs/wsj/s5/steps/nnet3/get_saturation.pl)
- [egs/wsj/s5/steps/oracle_wer.sh](egs/wsj/s5/steps/oracle_wer.sh)
- [egs/wsj/s5/steps/word_align_lattices.sh](egs/wsj/s5/steps/word_align_lattices.sh)
- [egs/wsj/s5/utils/combine_data.sh](egs/wsj/s5/utils/combine_data.sh)
- [egs/wsj/s5/utils/convert_slf.pl](egs/wsj/s5/utils/convert_slf.pl)
- [egs/wsj/s5/utils/copy_data_dir.sh](egs/wsj/s5/utils/copy_data_dir.sh)
- [egs/wsj/s5/utils/create_data_link.pl](egs/wsj/s5/utils/create_data_link.pl)
- [egs/wsj/s5/utils/create_split_dir.pl](egs/wsj/s5/utils/create_split_dir.pl)
- [egs/wsj/s5/utils/data/get_frame_shift.sh](egs/wsj/s5/utils/data/get_frame_shift.sh)
- [egs/wsj/s5/utils/data/get_segments_for_data.sh](egs/wsj/s5/utils/data/get_segments_for_data.sh)
- [egs/wsj/s5/utils/data/get_utt2dur.sh](egs/wsj/s5/utils/data/get_utt2dur.sh)
- [egs/wsj/s5/utils/data/normalize_data_range.pl](egs/wsj/s5/utils/data/normalize_data_range.pl)
- [egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh](egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh)
- [egs/wsj/s5/utils/filter_scp.pl](egs/wsj/s5/utils/filter_scp.pl)
- [egs/wsj/s5/utils/filter_scps.pl](egs/wsj/s5/utils/filter_scps.pl)
- [egs/wsj/s5/utils/fix_data_dir.sh](egs/wsj/s5/utils/fix_data_dir.sh)
- [egs/wsj/s5/utils/lang/add_lex_disambig.pl](egs/wsj/s5/utils/lang/add_lex_disambig.pl)
- [egs/wsj/s5/utils/lang/check_g_properties.pl](egs/wsj/s5/utils/lang/check_g_properties.pl)
- [egs/wsj/s5/utils/lang/prepare_lang.sh](egs/wsj/s5/utils/lang/prepare_lang.sh)
- [egs/wsj/s5/utils/lang/validate_lang.pl](egs/wsj/s5/utils/lang/validate_lang.pl)
- [egs/wsj/s5/utils/mkgraph.sh](egs/wsj/s5/utils/mkgraph.sh)
- [egs/wsj/s5/utils/parallel/run.pl](egs/wsj/s5/utils/parallel/run.pl)
- [egs/wsj/s5/utils/perturb_data_dir_speed.sh](egs/wsj/s5/utils/perturb_data_dir_speed.sh)
- [egs/wsj/s5/utils/prepare_lang.sh](egs/wsj/s5/utils/prepare_lang.sh)
- [egs/wsj/s5/utils/split_data.sh](egs/wsj/s5/utils/split_data.sh)
- [egs/wsj/s5/utils/split_scp.pl](egs/wsj/s5/utils/split_scp.pl)
- [egs/wsj/s5/utils/subset_data_dir.sh](egs/wsj/s5/utils/subset_data_dir.sh)
- [egs/wsj/s5/utils/validate_data_dir.sh](egs/wsj/s5/utils/validate_data_dir.sh)
- [egs/wsj/s5/utils/validate_dict_dir.pl](egs/wsj/s5/utils/validate_dict_dir.pl)
- [egs/wsj/s5/utils/validate_lang.pl](egs/wsj/s5/utils/validate_lang.pl)
- [egs/wsj/s5/utils/validate_text.pl](egs/wsj/s5/utils/validate_text.pl)
- [src/fstbin/fstaddselfloops.cc](src/fstbin/fstaddselfloops.cc)
- [src/latbin/lattice-depth-per-frame.cc](src/latbin/lattice-depth-per-frame.cc)
- [src/nnet3/nnet-combined-component.h](src/nnet3/nnet-combined-component.h)

</details>



This page documents the language model preparation process for Kaldi ASR systems. It covers how to prepare, validate, and use language models for speech recognition tasks. This is a critical step in the ASR pipeline that sets up the required files for the language component of your recognizer.

For information about audio data preparation, see [Audio Data Processing](#8.2). For general data preparation, see [Data Preparation](#8).

## Purpose and Overview

Language model preparation in Kaldi involves creating and organizing a set of files that define the language structure for speech recognition. These files include:

- Lexicon (pronunciation dictionary) 
- Phone sets (silence, non-silence)
- Language model (typically in FST format)
- Word symbols and other configuration files

The process converts these resources into formats that Kaldi can use efficiently during training and decoding.

Sources: [utils/prepare_lang.sh:1-101](), [utils/validate_lang.pl:1-50]()

## Language Directory Structure

The language directory (typically `data/lang/`) contains standardized files needed for ASR training and decoding. This directory is created by `prepare_lang.sh` and should follow a specific structure.

### Key Components

```
data/lang/
├── L.fst                # Lexicon FST
├── L_disambig.fst       # Lexicon FST with disambiguation symbols
├── oov.int              # Integer representation of the OOV symbol
├── oov.txt              # Out-of-vocabulary word representation
├── phones/              # Phone-related files
│   ├── context_indep.{txt,int,csl}   # Context-independent phones
│   ├── disambig.{txt,int,csl}        # Disambiguation symbols
│   ├── extra_questions.{txt,int}     # Extra questions for tree building
│   ├── nonsilence.{txt,int,csl}      # Non-silence phones
│   ├── optional_silence.{txt,int,csl}# Optional silence phone
│   ├── roots.{txt,int}               # Root phones for decision tree
│   ├── sets.{txt,int}                # Phone sets
│   ├── silence.{txt,int,csl}         # Silence phones
│   └── word_boundary.{txt,int}       # Word boundary information
├── phones.txt           # Phone symbol table
├── topo                 # Topology file for HMM
└── words.txt            # Word symbol table
```

Sources: [utils/prepare_lang.sh:100-170](), [utils/validate_lang.pl:118-202]()

## Language Model Preparation Workflow

The following diagram illustrates the language model preparation workflow:

```mermaid
flowchart TD
    subgraph "Input Resources"
        lexicon["Lexicon (lexicon.txt)"]
        silphones["Silence Phones (silence_phones.txt)"]
        nonsilphones["Non-silence Phones (nonsilence_phones.txt)"]
        optsilence["Optional Silence (optional_silence.txt)"]
        extra["Extra Questions (extra_questions.txt)"]
    end

    subgraph "Processing Steps"
        validate_dict["validate_dict_dir.pl\nValidate dictionary directory"]
        prepare_lang["prepare_lang.sh\nPrepare language files"]
        validate_lang["validate_lang.pl\nValidate language directory"]
    end

    subgraph "Output Resources"
        lang_dir["data/lang/\nLanguage directory"]
        L_fst["L.fst\nLexicon FST"]
        L_disambig_fst["L_disambig.fst\nLexicon FST with disambig"]
        phones_dir["phones/\nPhone-related files"]
        words_txt["words.txt\nWord symbol table"]
        phones_txt["phones.txt\nPhone symbol table"]
    end

    lexicon --> validate_dict
    silphones --> validate_dict
    nonsilphones --> validate_dict
    optsilence --> validate_dict
    extra --> validate_dict

    validate_dict --> prepare_lang
    prepare_lang --> lang_dir
    lang_dir --> validate_lang

    lang_dir --> L_fst
    lang_dir --> L_disambig_fst
    lang_dir --> phones_dir
    lang_dir --> words_txt
    lang_dir --> phones_txt
```

Sources: [utils/prepare_lang.sh:108-140](), [utils/prepare_lang.sh:221-257](), [utils/validate_dict_dir.pl:104-128]()

## Dictionary Directory Preparation

Before preparing the language directory, you need to create a dictionary directory (typically `data/local/dict/`) with the following files:

1. `lexicon.txt`: Maps words to their phonetic pronunciations
2. `silence_phones.txt`: List of silence phones
3. `nonsilence_phones.txt`: List of non-silence phones
4. `optional_silence.txt`: Single phone used for optional silence
5. `extra_questions.txt` (optional): Additional phonetic questions for decision tree building

### Lexicon Format

The lexicon file maps words to their pronunciations. Each line contains a word followed by its pronunciation as a sequence of phones:

```
word phone1 phone2 phone3 ...
```

A word can have multiple pronunciations (one per line):

```
hello HH AH L OW
hello HH EH L OW
```

### Phone Sets

The phone sets define the phonetic inventory of your system:

1. `silence_phones.txt`: Each line contains a silence phone or noise phone
2. `nonsilence_phones.txt`: Each line contains a group of phones that share the same "base phone" but differ in stress or tone
3. `optional_silence.txt`: Contains a single phone (usually "SIL") that represents optional silence

Sources: [utils/validate_dict_dir.pl:118-189](), [utils/prepare_lang.sh:80-101]()

## Running Language Preparation

### Step 1: Validate Dictionary Directory

Use `validate_dict_dir.pl` to check your dictionary directory for any issues:

```bash
utils/validate_dict_dir.pl data/local/dict
```

This script checks for:
- Missing required files
- Proper formatting of each file
- Consistency between phonetic inventories
- Duplicate entries
- Disallowed phone formats

Sources: [utils/validate_dict_dir.pl:104-530]()

### Step 2: Prepare Language Directory

Use `prepare_lang.sh` to create the language directory:

```bash
utils/prepare_lang.sh data/local/dict <oov-symbol> data/local/lang data/lang
```

Parameters:
- `data/local/dict`: Source dictionary directory
- `<oov-symbol>`: Symbol to represent out-of-vocabulary words (e.g., `<UNK>`)
- `data/local/lang`: Temporary directory for intermediate files
- `data/lang`: Output language directory

The script performs these key operations:
1. Validates the dictionary directory
2. Creates position-dependent phones (adding _B, _E, _I, _S suffixes)
3. Creates the lexicon FST (L.fst)
4. Adds disambiguation symbols
5. Creates phone and word symbol tables

Sources: [utils/prepare_lang.sh:77-475]()

### Step 3: Validate Language Directory

Use `validate_lang.pl` to check the generated language directory:

```bash
utils/validate_lang.pl data/lang
```

This script verifies:
- Existence of all required files
- Consistency between files
- Proper formatting
- Determinizability of FSTs
- Other language model properties

Sources: [utils/validate_lang.pl:131-320](), [utils/validate_lang.pl:456-550]()

## Creating the HCLG Decoding Graph

After preparing the language directory, you can create the HCLG decoding graph using `mkgraph.sh` which combines:

- H: HMM definitions
- C: Context-dependency
- L: Lexicon (pronunciation dictionary)
- G: Grammar (language model)

```mermaid
flowchart LR
    subgraph "Input Resources"
        lang["data/lang/\nLanguage directory"]
        model["model/\nAcoustic model directory"]
        G["G.fst\nLanguage model FST"]
    end

    subgraph "Processing Steps"
        compose_LG["Compose L_disambig.fst and G.fst"]
        minimize_LG["Minimize and determinize LG"]
        compose_CLG["Compose context-dependency with LG"]
        compose_HCLG["Add HMM transitions"]
    end

    subgraph "Output Resources"
        HCLG["HCLG.fst\nDecoding graph"]
        words["words.txt\nWord symbol table"]
        phones["phones.txt\nPhone symbol table"]
    end

    lang --> L["L_disambig.fst\nLexicon FST"]
    L --> compose_LG
    G --> compose_LG
    compose_LG --> LG["LG.fst"]
    LG --> minimize_LG
    minimize_LG --> LG_min["LG.fst (minimized)"]
    
    model --> tree["tree\nDecision tree"]
    model --> hmm["final.mdl\nTransition model"]
    
    LG_min --> compose_CLG
    tree --> compose_CLG
    compose_CLG --> CLG["CLG.fst"]
    
    CLG --> compose_HCLG
    hmm --> compose_HCLG
    compose_HCLG --> HCLG
    
    lang --> words
    lang --> phones
```

The command to create the decoding graph:

```bash
utils/mkgraph.sh data/lang model/dir graph/dir
```

Parameters:
- `data/lang`: Language directory
- `model/dir`: Directory containing the acoustic model
- `graph/dir`: Output directory for the graph

Sources: [utils/mkgraph.sh:1-44](), [utils/mkgraph.sh:94-113](), [utils/mkgraph.sh:125-167]()

## Language Model Rescoring

After decoding, you can improve results by rescoring lattices with a better language model:

```bash
steps/lmrescore.sh [options] <old-lang-dir> <new-lang-dir> <data-dir> <input-decode-dir> <output-decode-dir>
```

This replaces the original language model scores with scores from a new language model.

Sources: [steps/lmrescore.sh:1-44](), [steps/lmrescore.sh:75-95]()

## Validation Checks and Common Issues

The language preparation process includes many validation steps to catch errors early. Common issues include:

### Dictionary Validation Issues

- Missing required files
- Duplicate entries in lexicon
- Phones in lexicon not in phone lists
- Improperly formatted phones
- Inconsistent stress markings

Sources: [utils/validate_dict_dir.pl:118-267](), [utils/validate_dict_dir.pl:426-520]()

### Language Directory Validation Issues

- Missing files
- Inconsistent phone definitions
- Non-determinizable FSTs
- Improper word boundary information
- Issues with disambiguation symbols

Sources: [utils/validate_lang.pl:172-205](), [utils/validate_lang.pl:350-547](), [utils/validate_lang.pl:824-969]()

## Performance Considerations

- **Storage**: The HCLG graph can be large. Use `utils/create_split_dir.pl` to distribute across filesystems.
- **Memory**: Creating large graphs requires significant memory. Use machines with sufficient RAM.
- **Speed**: Graph creation is compute-intensive; consider breaking the process into smaller steps.

Sources: [utils/create_split_dir.pl:1-35](), [utils/create_data_link.pl:1-30]()

## Complete Language Model Preparation Process

The diagram below shows the complete language model preparation process from dictionary to decoding graph:

```mermaid
flowchart TD
    subgraph "Dictionary Preparation"
        dict_dir["data/local/dict/\nDictionary directory"]
        lexicon["lexicon.txt"]
        silphones["silence_phones.txt"]
        nonsilphones["nonsilence_phones.txt"]
        optsilence["optional_silence.txt"]
        extquest["extra_questions.txt"]
        
        lexicon --> dict_dir
        silphones --> dict_dir
        nonsilphones --> dict_dir
        optsilence --> dict_dir
        extquest --> dict_dir
    end
    
    validate_dict["utils/validate_dict_dir.pl"]
    dict_dir --> validate_dict
    
    subgraph "Language Preparation"
        prepare_lang["utils/prepare_lang.sh"]
        validate_dict -- "if successful" --> prepare_lang
        tmp_lang["data/local/lang/\nIntermediate files"]
        lang_dir["data/lang/\nLanguage directory"]
        
        prepare_lang --> tmp_lang
        tmp_lang --> lang_dir
    end
    
    validate_lang["utils/validate_lang.pl"]
    lang_dir --> validate_lang
    
    subgraph "Grammar Integration"
        G_fst["G.fst\nLanguage model FST"]
        lang_test["data/lang_test/\nTest lang directory"]
        
        G_fst --> lang_test
        lang_dir -- "copy + add G.fst" --> lang_test
    end
    
    subgraph "Decoding Graph Creation"
        mkgraph["utils/mkgraph.sh"]
        validate_lang -- "if successful" --> mkgraph
        model_dir["model/dir/\nAcoustic model"]
        graph_dir["graph/dir/\nDecoding graph"]
        
        model_dir --> mkgraph
        lang_test --> mkgraph
        mkgraph --> graph_dir
    end
    
    subgraph "Decoding & Rescoring"
        decode["Decoder"]
        lmrescore["steps/lmrescore.sh"]
        better_lm["Better language model"]
        
        graph_dir --> decode
        decode -- "lattices" --> lmrescore
        better_lm --> lmrescore
        lmrescore --> final_output["Improved results"]
    end
```

Sources: [utils/prepare_lang.sh:77-530](), [utils/mkgraph.sh:16-167](), [steps/lmrescore.sh:16-95]()

## Using Data Augmentation with Language Models

When using data augmentation techniques such as speed perturbation, you need to ensure compatibility with your language model:

```bash
utils/data/perturb_data_dir_speed_3way.sh data/train data/train_sp
```

This creates speed-perturbed versions of your data while maintaining proper alignment with language model resources.

Sources: [utils/data/perturb_data_dir_speed_3way.sh:10-40](), [utils/perturb_data_dir_speed.sh:17-45]()

## Troubleshooting Tips

1. **Missing files**: Ensure all required files exist in your dictionary directory.
2. **Format issues**: Verify proper formatting using validation scripts before proceeding.
3. **Determinization failures**: Often caused by cycles with epsilon transitions in G.fst.
4. **Memory problems**: When creating graphs for large vocabularies, use machines with ample RAM.
5. **Path issues**: Ensure your `path.sh` properly sets up the environment.

Use the validation scripts at each step to catch and fix problems early:

```bash
utils/validate_dict_dir.pl data/local/dict
utils/validate_lang.pl data/lang
```

Sources: [utils/validate_lang.pl:967-1076](), [utils/validate_dict_dir.pl:522-530](), [utils/mkgraph.sh:155-165]()

---

# Page: Audio Data Processing

# Audio Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/ami/s5/cmd.sh](egs/ami/s5/cmd.sh)
- [egs/ami/s5b/README.txt](egs/ami/s5b/README.txt)
- [egs/ami/s5b/cmd.sh](egs/ami/s5b/cmd.sh)
- [egs/ami/s5b/conf/ami_beamformit.cfg](egs/ami/s5b/conf/ami_beamformit.cfg)
- [egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh](egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh)
- [egs/ami/s5b/run.sh](egs/ami/s5b/run.sh)
- [egs/ami/s5c/run.sh](egs/ami/s5c/run.sh)
- [egs/an4/s5/cmd.sh](egs/an4/s5/cmd.sh)
- [egs/librispeech/s5/local/score.sh](egs/librispeech/s5/local/score.sh)
- [egs/rm/s5/cmd.sh](egs/rm/s5/cmd.sh)
- [egs/swbd/s5c/cmd.sh](egs/swbd/s5c/cmd.sh)
- [egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh](egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh)
- [egs/tedlium/s5_r2/cmd.sh](egs/tedlium/s5_r2/cmd.sh)
- [egs/tedlium/s5_r2_wsj/cmd.sh](egs/tedlium/s5_r2_wsj/cmd.sh)
- [egs/timit/s5/cmd.sh](egs/timit/s5/cmd.sh)
- [egs/wsj/s5/RESULTS](egs/wsj/s5/RESULTS)
- [egs/wsj/s5/cmd.sh](egs/wsj/s5/cmd.sh)
- [egs/wsj/s5/run.sh](egs/wsj/s5/run.sh)
- [egs/wsj/s5/steps/dict/train_g2p.sh](egs/wsj/s5/steps/dict/train_g2p.sh)
- [egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py](egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py)
- [egs/wsj/s5/steps/lmrescore.sh](egs/wsj/s5/steps/lmrescore.sh)
- [egs/wsj/s5/steps/nnet3/get_saturation.pl](egs/wsj/s5/steps/nnet3/get_saturation.pl)
- [egs/wsj/s5/steps/oracle_wer.sh](egs/wsj/s5/steps/oracle_wer.sh)
- [egs/wsj/s5/steps/word_align_lattices.sh](egs/wsj/s5/steps/word_align_lattices.sh)
- [egs/wsj/s5/utils/combine_data.sh](egs/wsj/s5/utils/combine_data.sh)
- [egs/wsj/s5/utils/convert_slf.pl](egs/wsj/s5/utils/convert_slf.pl)
- [egs/wsj/s5/utils/copy_data_dir.sh](egs/wsj/s5/utils/copy_data_dir.sh)
- [egs/wsj/s5/utils/create_data_link.pl](egs/wsj/s5/utils/create_data_link.pl)
- [egs/wsj/s5/utils/create_split_dir.pl](egs/wsj/s5/utils/create_split_dir.pl)
- [egs/wsj/s5/utils/data/get_frame_shift.sh](egs/wsj/s5/utils/data/get_frame_shift.sh)
- [egs/wsj/s5/utils/data/get_segments_for_data.sh](egs/wsj/s5/utils/data/get_segments_for_data.sh)
- [egs/wsj/s5/utils/data/get_utt2dur.sh](egs/wsj/s5/utils/data/get_utt2dur.sh)
- [egs/wsj/s5/utils/data/normalize_data_range.pl](egs/wsj/s5/utils/data/normalize_data_range.pl)
- [egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh](egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh)
- [egs/wsj/s5/utils/filter_scp.pl](egs/wsj/s5/utils/filter_scp.pl)
- [egs/wsj/s5/utils/filter_scps.pl](egs/wsj/s5/utils/filter_scps.pl)
- [egs/wsj/s5/utils/fix_data_dir.sh](egs/wsj/s5/utils/fix_data_dir.sh)
- [egs/wsj/s5/utils/lang/add_lex_disambig.pl](egs/wsj/s5/utils/lang/add_lex_disambig.pl)
- [egs/wsj/s5/utils/lang/check_g_properties.pl](egs/wsj/s5/utils/lang/check_g_properties.pl)
- [egs/wsj/s5/utils/lang/prepare_lang.sh](egs/wsj/s5/utils/lang/prepare_lang.sh)
- [egs/wsj/s5/utils/lang/validate_lang.pl](egs/wsj/s5/utils/lang/validate_lang.pl)
- [egs/wsj/s5/utils/mkgraph.sh](egs/wsj/s5/utils/mkgraph.sh)
- [egs/wsj/s5/utils/parallel/run.pl](egs/wsj/s5/utils/parallel/run.pl)
- [egs/wsj/s5/utils/perturb_data_dir_speed.sh](egs/wsj/s5/utils/perturb_data_dir_speed.sh)
- [egs/wsj/s5/utils/prepare_lang.sh](egs/wsj/s5/utils/prepare_lang.sh)
- [egs/wsj/s5/utils/shuffle_list.pl](egs/wsj/s5/utils/shuffle_list.pl)
- [egs/wsj/s5/utils/split_data.sh](egs/wsj/s5/utils/split_data.sh)
- [egs/wsj/s5/utils/split_scp.pl](egs/wsj/s5/utils/split_scp.pl)
- [egs/wsj/s5/utils/subset_data_dir.sh](egs/wsj/s5/utils/subset_data_dir.sh)
- [egs/wsj/s5/utils/validate_data_dir.sh](egs/wsj/s5/utils/validate_data_dir.sh)
- [egs/wsj/s5/utils/validate_dict_dir.pl](egs/wsj/s5/utils/validate_dict_dir.pl)
- [egs/wsj/s5/utils/validate_lang.pl](egs/wsj/s5/utils/validate_lang.pl)
- [egs/wsj/s5/utils/validate_text.pl](egs/wsj/s5/utils/validate_text.pl)
- [src/fstbin/fstaddselfloops.cc](src/fstbin/fstaddselfloops.cc)
- [src/latbin/lattice-depth-per-frame.cc](src/latbin/lattice-depth-per-frame.cc)
- [src/nnet3/nnet-combined-component.h](src/nnet3/nnet-combined-component.h)

</details>



## Introduction

This page documents the audio data processing components in Kaldi ASR system. These components handle the management, preparation, and manipulation of audio data for training and testing speech recognition models. For information about feature extraction from audio data, see [Feature Extraction](#6).

Audio data processing in Kaldi focuses on preparing and organizing audio files and their corresponding metadata in a specific directory structure. It involves validating data directories, extracting information from audio files, and applying various transformations to the data.

Sources: [egs/wsj/s5/run.sh]()

## Data Directory Structure

In Kaldi, audio data is organized into data directories (e.g., `data/train/`) containing several key files that describe the audio data, speakers, and transcriptions.

### Key Files in Data Directories

| File | Description | Required? |
|------|-------------|-----------|
| `wav.scp` | Maps utterance IDs or recording IDs to audio file locations | Yes, if no `feats.scp` |
| `utt2spk` | Maps utterance IDs to speaker IDs | Yes |
| `spk2utt` | Maps speaker IDs to lists of utterance IDs | Generated from `utt2spk` |
| `text` | Transcriptions for each utterance | No, but needed for training |
| `segments` | Maps utterance IDs to recording IDs with start/end times | No, only if utterances are segments of recordings |
| `feats.scp` | Maps utterance IDs to feature files | Yes, if no `wav.scp` |
| `cmvn.scp` | Maps speaker IDs to CMVN statistics | No |
| `utt2dur` | Maps utterance IDs to durations | No, can be generated |
| `reco2dur` | Maps recording IDs to durations | No, can be generated |
| `utt2num_frames` | Maps utterance IDs to number of frames | No |
| `spk2gender` | Maps speaker IDs to gender | No |

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:66-87](), [egs/wsj/s5/utils/fix_data_dir.sh:56-62]()

### Example Data Directory Contents

Here's an example of what files in a data directory might contain:

```
# wav.scp
utterance_id1 /path/to/audio1.wav
utterance_id2 /path/to/audio2.wav

# utt2spk
utterance_id1 speaker1
utterance_id2 speaker1
utterance_id3 speaker2

# text
utterance_id1 this is the transcription for utterance one
utterance_id2 another transcription
```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:125-155](), [egs/wsj/s5/utils/validate_data_dir.sh:164-165]()

## Data Directory Validation and Fixing

Kaldi provides utilities to validate and fix issues in data directories to ensure they have the correct format and consistent content.

### Data Directory Validation

The script `validate_data_dir.sh` checks for:
- Required files (`utt2spk` and `spk2utt`)
- Consistency between files (same utterance IDs across files)
- Proper sorting of files
- Valid formats for each file

Sources: [egs/wsj/s5/utils/validate_data_dir.sh]()

### Data Directory Fixing

The script `fix_data_dir.sh` fixes common issues in data directories:
- Removes utterances not present in all required files
- Sorts files for efficiency
- Ensures consistency between `utt2spk` and `spk2utt`
- Removes duplicate entries

Sources: [egs/wsj/s5/utils/fix_data_dir.sh]()

## Audio Data Processing Workflow

### Basic Audio Processing Flow

```mermaid
flowchart TD
    Audio[Audio Files] --> |"collect paths"| WavScp["wav.scp (file paths)"]
    WavScp --> |"validate"| ValidateData["validate_data_dir.sh"]
    WavScp --> |"extract duration"| GetUtt2Dur["get_utt2dur.sh"]
    GetUtt2Dur --> Utt2Dur["utt2dur (durations)"]
    Audio --> |"speech/silence"| Segments["segments (time boundaries)"]
    Transcripts[Transcripts] --> |"normalize"| Text["text (transcriptions)"]
    SpeakerInfo[Speaker Information] --> Utt2Spk["utt2spk (speaker mapping)"]
    Utt2Spk --> |"generate"| Spk2Utt["spk2utt"]
    
    subgraph DataDir ["Data Directory"]
        WavScp
        Utt2Spk
        Spk2Utt
        Text
        Segments
        Utt2Dur
    end
    
    DataDir --> |"use in"| FeatureExtraction["Feature Extraction"]
    DataDir --> |"use in"| DataAugmentation["Data Augmentation"]
    DataDir --> |"split for parallel processing"| SplitData["split_data.sh"]
```

Sources: [egs/wsj/s5/run.sh:70-86](), [egs/wsj/s5/utils/data/get_utt2dur.sh]()

### Common Data Processing Operations

```mermaid
flowchart TD
    DataDir["Data Directory"] --> Validate["validate_data_dir.sh\n(Check consistency)"]
    DataDir --> Fix["fix_data_dir.sh\n(Fix inconsistencies)"]
    DataDir --> Subset["subset_data_dir.sh\n(Create smaller subset)"]
    DataDir --> Split["split_data.sh\n(Split for parallel processing)"]
    DataDir --> Combine["combine_data.sh\n(Merge multiple datasets)"]
    DataDir --> Perturb["perturb_data_dir_speed.sh\n(Speed perturbation)"]
    DataDir --> CopyWith["copy_data_dir.sh\n(Copy with prefix/suffix)"]
    
    subgraph DataManipulation ["Data Manipulation Utilities"]
        Validate
        Fix
        Subset
        Split
        Combine
        Perturb
        CopyWith
    end
    
    DataManipulation --> NewDataDir["Modified Data Directory"]
```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh](), [egs/wsj/s5/utils/fix_data_dir.sh](), [egs/wsj/s5/utils/subset_data_dir.sh](), [egs/wsj/s5/utils/split_data.sh](), [egs/wsj/s5/utils/combine_data.sh](), [egs/wsj/s5/utils/perturb_data_dir_speed.sh](), [egs/wsj/s5/utils/copy_data_dir.sh]()

## Data Subset Creation

Kaldi provides various methods to create subsets of data directories using `subset_data_dir.sh`:

| Option | Description |
|--------|-------------|
| Default | Randomly selects specified number of utterances |
| `--first` | Selects the first N utterances |
| `--last` | Selects the last N utterances |
| `--shortest` | Selects the N shortest utterances |
| `--speakers` | Selects enough speakers to get N utterances |
| `--per-spk` | Selects N utterances per speaker |
| `--spk-list` | Selects utterances from speakers in a list |
| `--utt-list` | Selects specific utterances from a list |

Example from WSJ recipe:
```
# Create subset with the shortest 2k utterances from si-84
utils/subset_data_dir.sh --shortest data/train_si84 2000 data/train_si84_2kshort

# Create subset with half of the data from si-84
utils/subset_data_dir.sh data/train_si84 3500 data/train_si84_half
```

Sources: [egs/wsj/s5/run.sh:79-85](), [egs/wsj/s5/utils/subset_data_dir.sh:35-50]()

## Data Augmentation with Speed Perturbation

Speed perturbation is a common data augmentation technique in Kaldi that creates time-stretched or compressed versions of audio to improve model robustness.

### Single Factor Speed Perturbation

The script `perturb_data_dir_speed.sh` creates a new data directory with speed-perturbed audio:

```mermaid
flowchart TD
    WavScp["wav.scp\n(original audio paths)"] --> ApplyMap["Apply mapping\n(add speed perturbation)"]
    Utt2Spk["utt2spk\n(original utterance to speaker mapping)"] --> UttMap["Apply utterance mapping\n(add prefix/suffix)"]
    SpkMap["Generate speaker mapping\n(add prefix)"] --> NewSpk2Utt["spk2utt\n(perturbed)"]
    
    ApplyMap --> |"Use sox for speed change"| NewWavScp["wav.scp\n(with speed commands)"]
    UttMap --> NewUtt2Spk["utt2spk\n(perturbed)"]
    NewUtt2Spk --> NewSpk2Utt
    
    Utt2Dur["utt2dur\n(original durations)"] --> |"Scale by factor"| NewUtt2Dur["utt2dur\n(adjusted durations)"]
    
    subgraph PerturbedData ["Speed Perturbed Data Directory"]
        NewWavScp
        NewUtt2Spk
        NewSpk2Utt
        NewUtt2Dur
    end
```

Example command:
```
utils/perturb_data_dir_speed.sh 0.9 data/train_si84 data/train_si84_sp0.9
```

Sources: [egs/wsj/s5/utils/perturb_data_dir_speed.sh]()

### Three-Way Speed Perturbation

The script `perturb_data_dir_speed_3way.sh` creates a combined data directory with original audio and two speed-perturbed versions (0.9x and 1.1x):

```
utils/data/perturb_data_dir_speed_3way.sh data/train_si84 data/train_si84_sp
```

This creates a directory with utterance IDs prefixed with `sp0.9-`, `sp1.0-`, and `sp1.1-` to indicate the speed factors.

Sources: [egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh]()

## Working with Audio Durations

Kaldi provides tools to extract and work with audio durations in data directories.

### Extracting Durations

The script `get_utt2dur.sh` extracts duration information from audio files and creates the `utt2dur` file:

```mermaid
flowchart TD
    WavScp["wav.scp"] --> CheckSegments{"segments\nfile exists?"}
    
    CheckSegments -->|"Yes"| ProcessSegments["Calculate durations\nfrom segments file"]
    CheckSegments -->|"No"| CheckHeaders["Try to get durations\nfrom audio headers"]
    
    ProcessSegments --> Utt2dur["utt2dur file\n(utterance durations)"]
    
    CheckHeaders -->|"Success"| Utt2dur
    CheckHeaders -->|"Failure"| ReadWavFiles["Read wav files\nusing wav-to-duration"]
    
    ReadWavFiles --> Utt2dur
```

Sources: [egs/wsj/s5/utils/data/get_utt2dur.sh:42-48](), [egs/wsj/s5/utils/data/get_utt2dur.sh:79-89]()

### Using Duration Information

Duration information can be used for:
- Selecting shorter utterances for initial training
- Balancing datasets
- Calculating speaking rate
- Computing feature statistics

## Combining and Splitting Data

### Combining Data Directories

The `combine_data.sh` script merges multiple data directories into a single directory:

```
utils/combine_data.sh data/train_combined data/train_si84 data/train_si284
```

This combines all files from both source directories, ensuring they're properly sorted and consistent.

Sources: [egs/wsj/s5/utils/combine_data.sh]()

### Splitting Data for Parallel Processing

The `split_data.sh` script divides a data directory into multiple parts for parallel processing:

```
utils/split_data.sh data/train 10
```

This creates subdirectories `data/train/split10/1` through `data/train/split10/10`.

Using the `--per-utt` flag splits by utterances; otherwise, it attempts to keep all utterances from the same speaker in the same split.

Sources: [egs/wsj/s5/utils/split_data.sh](), [egs/wsj/s5/utils/split_scp.pl]()

## Example Audio Data Processing Workflow

Here's a complete example from the WSJ recipe showing common audio data processing steps:

```mermaid
flowchart TD
    PrepData["Data Preparation\nwsj_data_prep.sh"] --> MakeDict["Dictionary Preparation\nwsj_prepare_dict.sh"]
    
    MakeDict --> PrepareLang["Language Preparation\nprepare_lang.sh"]
    
    PrepData --> FormatData["Format Data\nwsj_format_data.sh"]
    
    PrepData --> |"Raw audio paths"| MakeMFCC["Make MFCC features\nsteps/make_mfcc.sh"]
    MakeMFCC --> ComputeCMVN["Compute CMVN stats\nsteps/compute_cmvn_stats.sh"]
    
    ComputeCMVN --> Subset1["Create small subset\nsubset_data_dir.sh"]
    ComputeCMVN --> Subset2["Create half subset\nsubset_data_dir.sh"]
    
    Subset1 --> TrainMono["Train monophone model\nsteps/train_mono.sh"]
    
    subgraph AudioDataProcessing ["Audio Data Processing"]
        PrepData
        MakeMFCC
        ComputeCMVN
        Subset1
        Subset2
    end
    
    subgraph TextDataProcessing ["Text Data Processing"]
        MakeDict
        PrepareLang
        FormatData
    end
    
    AudioDataProcessing --> ASRTraining["ASR Model Training"]
    TextDataProcessing --> ASRTraining
```

Sources: [egs/wsj/s5/run.sh:30-86]()

## Practical Tips for Audio Data Processing

1. **Always validate data directories**: Use `utils/validate_data_dir.sh` to check your data directories before proceeding with experiments.

2. **Fix data directories when needed**: Run `utils/fix_data_dir.sh` if you encounter inconsistencies or issues with your data.

3. **Start with small subsets**: Begin your experiments with smaller subsets of data using `utils/subset_data_dir.sh --shortest` to debug your pipeline.

4. **Parallel processing**: Split large datasets with `utils/split_data.sh` to process them in parallel.

5. **Data augmentation**: Use speed perturbation for improved model robustness.

6. **Consistent utterance IDs**: Use meaningful utterance IDs that include speaker information to make debugging easier.

7. **Track data provenance**: When manipulating data, maintain clear naming schemes to identify the origin and transformations applied to each dataset.