<!-- source: DeepWiki mcp.deepwiki.com · repo kaldi-asr/kaldi · page 2 Build System · fetched 2026-11-19 -->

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

