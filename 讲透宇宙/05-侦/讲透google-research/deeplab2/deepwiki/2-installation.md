<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deeplab2 · page 2 Installation · fetched 2026-11-24 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/projects/motion_deeplab.md](g3doc/projects/motion_deeplab.md)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/installation.md](g3doc/setup/installation.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)
- [model/post_processor/panoptic_deeplab.py](model/post_processor/panoptic_deeplab.py)

</details>



This document provides detailed instructions for installing DeepLab2, a TensorFlow library for deep labeling tasks including semantic segmentation, instance segmentation, panoptic segmentation, depth estimation, and video panoptic segmentation. For information about running DeepLab2 after installation, please see [Getting Started](#4).

## System Requirements

DeepLab2 has the following dependencies:

- Python 3
- TensorFlow 2.6
- Keras 2.6
- NumPy
- Pillow
- Matplotlib
- Cython
- Google Protobuf
- Orbit (from TensorFlow Models repository)
- pycocotools (for AP-Mask evaluation)

Sources: [g3doc/setup/installation.md:4-17]()

## Installation Process

The installation process consists of several steps as outlined below:

```mermaid
flowchart TD
    subgraph "Installation Workflow"
        A["Clone Repository"] --> B["Install TensorFlow"]
        B --> C["Install Protobuf"]
        C --> D["Install Other Libraries"]
        D --> E["Install Orbit"]
        E --> F["Install pycocotools"]
        F --> G["Add Libraries to PYTHONPATH"]
        G --> H["Compile Protocol Buffers"]
        H --> I["Compile Custom Ops (Optional)"]
        I --> J["Test Configuration"]
    end
```

### Clone the Repository

First, clone the DeepLab2 repository from GitHub:

```bash
mkdir YOUR_PROJECT_NAME
cd YOUR_PROJECT_NAME
git clone https://github.com/google-research/deeplab2.git
```

Sources: [g3doc/setup/installation.md:23-31]()

### Install TensorFlow

DeepLab2 requires TensorFlow 2.6 and Keras 2.6:

```bash
pip install tensorflow==2.6 keras==2.6
```

**Note**: You might need to install a different version of TensorFlow based on your system configuration. Refer to [TensorFlow's tested build configurations](https://www.tensorflow.org/install/source#tested_build_configurations) to find the appropriate version for your system.

Sources: [g3doc/setup/installation.md:35-45]()

### Install Protobuf

DeepLab2 uses Protocol Buffers for configuration. On Linux, you can install it with:

```bash
sudo apt-get install protobuf-compiler
```

Alternatively, you can download and install Protobuf from the [official repository](https://github.com/protocolbuffers/protobuf) for other platforms.

Sources: [g3doc/setup/installation.md:49-58]()

### Install Other Libraries

Install the remaining required Python libraries:

```bash
# Pillow
pip install pillow
# matplotlib
pip install matplotlib
# Cython
pip install cython
```

Sources: [g3doc/setup/installation.md:62-71]()

### Install Orbit

Orbit is a flexible, lightweight library for custom training loops in TensorFlow 2. To install it, clone the TensorFlow Models repository:

```bash
cd YOUR_PROJECT_NAME
git clone https://github.com/tensorflow/models.git
```

Sources: [g3doc/setup/installation.md:75-83]()

### Install pycocotools

pycocotools is required for instance segmentation evaluation:

```bash
cd YOUR_PROJECT_NAME
git clone https://github.com/cocodataset/cocoapi.git

# Compile cocoapi
cd YOUR_PROJECT_NAME/cocoapi/PythonAPI
make
cd YOUR_PROJECT_NAME
```

Sources: [g3doc/setup/installation.md:87-99]()

## Compilation and Configuration

After installing all the necessary dependencies, several additional steps are required to properly set up DeepLab2.

### Add Libraries to PYTHONPATH

To ensure Python can find all required libraries, add them to your PYTHONPATH:

```bash
# From YOUR_PROJECT_NAME directory:

# deeplab2
export PYTHONPATH=$PYTHONPATH:`pwd`
# orbit
export PYTHONPATH=$PYTHONPATH:PATH_TO_MODELS
# pycocotools
export PYTHONPATH=$PYTHONPATH:PATH_TO_cocoapi_PythonAPI
```

If you cloned both repositories under `YOUR_PROJECT_NAME`, you can use:

```bash
export PYTHONPATH=$PYTHONPATH:`pwd`:`pwd`/models:`pwd`/cocoapi/PythonAPI
```

Sources: [g3doc/setup/installation.md:111-130]()

### Compile Protocol Buffers

DeepLab2 uses Protocol Buffers to configure training and evaluation. To compile the proto files:

```bash
# If protobuf compiler is globally accessible
protoc deeplab2/*.proto --python_out=.

# Otherwise, specify the path to the protoc binary
PATH_TO_PROTOC deeplab2/*.proto --python_out=.
```

Sources: [g3doc/setup/installation.md:134-146]()

```mermaid
flowchart LR
    subgraph "DeepLab2 Components and Dependencies"
        A["DeepLab2 Core"] --> B["Protocol Buffers Config"]
        A --> C["TensorFlow Ops"]
        
        subgraph "External Dependencies"
            D["TensorFlow 2.6"]
            E["Keras 2.6"]
            F["Protobuf Compiler"]
            G["Orbit Library"]
            H["pycocotools"]
            I["Python Libraries"]
        end
        
        A --> D
        A --> E
        B --> F
        A --> G
        A --> H
        A --> I
        
        C --> J["Custom C++ Ops (Optional)"]
        J --> K["CUDA Support (Optional)"]
    end
```

### Compile Custom Ops (Optional)

DeepLab2 provides efficient implementation of merging operations in C++. This step is optional but recommended for better performance:

For CPU:
```bash
TF_CFLAGS=( $(python -c 'import tensorflow as tf; print(" ".join(tf.sysconfig.get_compile_flags()))') )
TF_LFLAGS=( $(python -c 'import tensorflow as tf; print(" ".join(tf.sysconfig.get_link_flags()))') )
OP_NAME='deeplab2/tensorflow_ops/kernels/merge_semantic_and_instance_maps_op'

g++ -std=c++14 -shared \
${OP_NAME}.cc ${OP_NAME}_kernel.cc -o ${OP_NAME}.so -fPIC ${TF_CFLAGS[@]} ${TF_LFLAGS[@]} -O2
```

For GPU support:
```bash
nvcc -std=c++14 -c -o ${OP_NAME}_kernel.cu.o ${OP_NAME}_kernel.cu.cc \
  ${TF_CFLAGS[@]} -D GOOGLE_CUDA=1 -x cu -Xcompiler -fPIC --expt-relaxed-constexpr

g++ -std=c++14 -shared -o ${OP_NAME}.so ${OP_NAME}.cc ${OP_NAME}_kernel.cc \
  ${OP_NAME}_kernel.cu.o ${TF_CFLAGS[@]} -fPIC -lcudart ${TF_LFLAGS[@]}
```

To test if the compilation was successful:
```bash
python deeplab2/tensorflow_ops/python/kernel_tests/merge_semantic_and_instance_maps_op_test.py
```

If you encounter issues with the custom ops, you can use pure TensorFlow implementation by setting `merge_semantic_and_instance_with_tf_op` to `false` in your configuration file.

Sources: [g3doc/setup/installation.md:150-187]()

### Test the Configuration

To verify that DeepLab2 is successfully installed and configured, run the following tests:

```bash
# Test for custom ops and protobuf
python deeplab2/model/deeplab_test.py

# Test for other packages (orbit, cocoapi, etc.)
python deeplab2/trainer/evaluator_test.py
```

Sources: [g3doc/setup/installation.md:191-200]()

### Quick Compilation Script (Linux Only)

For Linux users, DeepLab2 provides a shell script to quickly compile and test everything:

```bash
# For CPU
deeplab2/compile.sh

# For GPU
deeplab2/compile.sh gpu
```

Sources: [g3doc/setup/installation.md:204-213]()

## Troubleshooting

### Conda Installation Issues
Q: Can I use conda instead of pip?

A: The DeepLab2 team has experienced dependency issues with recent conda packages and currently does not provide support for installing DeepLab2 via conda.

Sources: [g3doc/setup/installation.md:217-221]()

### GCC Version Requirements
Q: How can I specify a specific nvcc to use a specific gcc version?

A: TensorFlow requires a gcc version < 9. If your default compiler has a higher version, you need to specify the path to gcc-7 or gcc-8 when compiling the custom GPU op:

```bash
nvcc -std=c++14 -c -o ${OP_NAME}_kernel.cu.o ${OP_NAME}_kernel.cu.cc \
${TF_CFLAGS[@]} -D GOOGLE_CUDA=1 -x cu -Xcompiler -fPIC -ccbin=/usr/bin/g++-7 \
--expt-relaxed-constexpr

g++-7 -std=c++14 -shared -o ${OP_NAME}.so ${OP_NAME}.cc ${OP_NAME}_kernel.cc \
${OP_NAME}_kernel.cu.o ${TF_CFLAGS[@]} -fPIC -lcudart ${TF_LFLAGS[@]}
```

Sources: [g3doc/setup/installation.md:227-243]()

### CUDA Headers Missing
Q: What if I get errors about missing CUDA headers?

A: You need to create a symbolic link to your CUDA installation:

1. Find your CUDA installation directory (e.g., `~/CUDA/gpus/cuda_11_0`).
2. Navigate to the directory where TensorFlow is installed (find it with `pip show tensorflow`).
3. Go to `tensorflow/include/third_party/gpus/` (create this directory if it doesn't exist).
4. Create a symlink to your CUDA directory:
   ```bash
   ln -s CUDA_DIR ./cuda
   ```

Sources: [g3doc/setup/installation.md:249-268]()

## Next Steps

After successfully installing DeepLab2, refer to [Getting Started](#4) for instructions on how to run and configure DeepLab2 models.

Sources: [g3doc/setup/getting_started.md:1-4](), [README.md:104-114]()

---

