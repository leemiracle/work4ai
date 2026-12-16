<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 8 C++ Frontend Examples · fetched 2026-11-19 -->

# C++ Frontend Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_cpp.yml](.github/workflows/main_cpp.yml)
- [cpp/.clang-format](cpp/.clang-format)
- [cpp/autograd/CMakeLists.txt](cpp/autograd/CMakeLists.txt)
- [cpp/custom-dataset/CMakeLists.txt](cpp/custom-dataset/CMakeLists.txt)
- [cpp/dcgan/CMakeLists.txt](cpp/dcgan/CMakeLists.txt)
- [cpp/dcgan/README.md](cpp/dcgan/README.md)
- [cpp/dcgan/dcgan.cpp](cpp/dcgan/dcgan.cpp)
- [cpp/dcgan/display_samples.py](cpp/dcgan/display_samples.py)
- [cpp/mnist/CMakeLists.txt](cpp/mnist/CMakeLists.txt)
- [cpp/mnist/README.md](cpp/mnist/README.md)
- [cpp/mnist/mnist.cpp](cpp/mnist/mnist.cpp)
- [cpp/regression/CMakeLists.txt](cpp/regression/CMakeLists.txt)
- [cpp/tools/download_mnist.py](cpp/tools/download_mnist.py)
- [cpp/transfer-learning/CMakeLists.txt](cpp/transfer-learning/CMakeLists.txt)
- [run_cpp_examples.sh](run_cpp_examples.sh)

</details>



This page provides detailed documentation on the C++ frontend examples included in the PyTorch Examples repository. These examples demonstrate how to use PyTorch's C++ API (LibTorch) to define, train, and deploy machine learning models using C++ instead of Python.

## Overview

The PyTorch C++ frontend (LibTorch) allows users to build, train, and deploy models in C++ with an API that closely resembles the Python API. The examples in this section demonstrate various use cases including image classification, generative models, automatic differentiation, and custom dataset handling.

```mermaid
graph TD
    subgraph "C++_Frontend_Examples"
        CPP["C++ Examples"] --> MNIST["MNIST\nImage Classification"]
        CPP --> DCGAN["DCGAN\nGenerative Model"]
        CPP --> REGRESSION["Regression\nSimple Regression"]
        CPP --> AUTOGRAD["Autograd\nAutomatic Differentiation"]
        CPP --> CUSTOM["Custom Dataset\nData Loading"]
    end

    LIBTORCH["LibTorch C++ API"] --> CPP
    BUILD["CMake Build System"] --> CPP
    RUNNER["run_cpp_examples.sh\nIntegration Test"] --> CPP
    CPP --> CI["CI/CD Workflows"]
```

Sources: [run_cpp_examples.sh:1-184](), [.github/workflows/main_cpp.yml:1-56]()

## Example Categories

The repository contains five main C++ examples, each demonstrating different aspects of the PyTorch C++ API:

| Example | Description | Key Features |
|---------|-------------|--------------|
| MNIST | Digit classification | CNN model, training and evaluation loop |
| DCGAN | Generative adversarial network | Generator and discriminator networks, image generation |
| Regression | Linear regression | Simple neural network, basic optimization |
| Autograd | Automatic differentiation | Gradient computation, backpropagation |
| Custom Dataset | Data handling | Custom dataset loading, preprocessing with OpenCV |

Sources: [run_cpp_examples.sh:156-163]()

## Build System and Dependencies

The C++ examples use CMake as the build system and depend on LibTorch (the C++ distribution of PyTorch). Each example includes a `CMakeLists.txt` file that configures the build.

```mermaid
graph LR
    subgraph "Build_Process"
        LIBTORCH["LibTorch\nC++ API"] --> CMAKE["CMake\nBuild Configuration"]
        CMAKE --> MAKE["Make\nCompilation"]
        MAKE --> EXECUTABLE["Executable\n.cpp to Binary"]
    end
    
    subgraph "Dependencies"
        LIBTORCH
        OPENCV["OpenCV\nFor Image Processing"]
        ARGPARSE["argparse\nCommand Line Parser"]
    end
    
    EXECUTABLE --> RUN["Run Example"]
```

Sources: [cpp/mnist/CMakeLists.txt:1-31](), [cpp/dcgan/CMakeLists.txt:1-30](), [cpp/regression/CMakeLists.txt:1-22](), [cpp/autograd/CMakeLists.txt:1-22](), [cpp/custom-dataset/CMakeLists.txt:1-31]()

### Common CMake Configuration

Each example follows a similar CMake configuration pattern:

1. Set minimum CMake version and C++ standard (typically C++17)
2. Find the LibTorch package
3. Add executable target
4. Link against LibTorch libraries
5. Special handling for MSVC (Windows) to copy DLLs

Example from regression CMakeLists.txt:
```
cmake_minimum_required(VERSION 3.5)
project(regression)
set(CMAKE_CXX_STANDARD 17)
find_package(Torch REQUIRED)
add_executable(${PROJECT_NAME} "regression.cpp")
target_link_libraries(${PROJECT_NAME} "${TORCH_LIBRARIES}")
```

Some examples like `custom-dataset` require additional dependencies like OpenCV:
```
find_package(OpenCV REQUIRED COMPONENTS core imgproc imgcodecs)
target_link_libraries(${PROJECT_NAME} "${OpenCV_LIBS}")
```

Sources: [cpp/regression/CMakeLists.txt:1-22](), [cpp/custom-dataset/CMakeLists.txt:1-31]()

## MNIST Example

The MNIST example demonstrates image classification with a convolutional neural network using the PyTorch C++ API.

```mermaid
graph TD
    subgraph "MNIST_Example_Architecture"
        DATA["MNIST Dataset\ntorch::data::datasets::MNIST"] --> LOADER["Data Loader"]
        LOADER --> MODEL["Neural Network\nNet Class"]
        MODEL --> TRAIN["Train Function"]
        MODEL --> TEST["Test Function"]
        TRAIN --> OPTIMIZER["SGD Optimizer"]
        OPTIMIZER --> MODEL
    end
    
    subgraph "Model_Structure"
        CONV1["Conv2d Layer 1"] --> POOL1["Max Pool"]
        POOL1 --> CONV2["Conv2d Layer 2"]
        CONV2 --> POOL2["Max Pool"]
        POOL2 --> FC1["Linear Layer 1"]
        FC1 --> DROPOUT["Dropout"]
        DROPOUT --> FC2["Linear Layer 2"]
        FC2 --> SOFTMAX["Log Softmax"]
    end
```

Key components:

1. **Model Definition**: A `Net` class that inherits from `torch::nn::Module`
2. **Training Loop**: The `train` function that handles batch processing, loss calculation, and optimization
3. **Evaluation**: The `test` function that evaluates model accuracy
4. **Data Loading**: Using `torch::data::datasets::MNIST` and transforms

Sources: [cpp/mnist/mnist.cpp:1-155](), [cpp/mnist/CMakeLists.txt:1-31]()

## DCGAN Example

The DCGAN example implements a Deep Convolutional Generative Adversarial Network for generating MNIST-like digit images.

```mermaid
graph TD
    subgraph "DCGAN_Architecture"
        NOISE["Noise Vector"] --> GENERATOR["DCGANGenerator"]
        GENERATOR --> FAKE["Fake Images"]
        FAKE --> DISCRIMINATOR["Discriminator"]
        REAL["Real MNIST Images"] --> DISCRIMINATOR
        DISCRIMINATOR --> LOSS["Loss Calculation"]
        LOSS --> UPDATE["Update Models"]
        UPDATE --> GENERATOR
        UPDATE --> DISCRIMINATOR
    end
    
    subgraph "Generator_Structure"
        CONV_T1["ConvTranspose2d 1"] --> BN1["BatchNorm2d 1"]
        BN1 --> RELU1["ReLU"]
        RELU1 --> CONV_T2["ConvTranspose2d 2"]
        CONV_T2 --> BN2["BatchNorm2d 2"]
        BN2 --> RELU2["ReLU"]
        RELU2 --> CONV_T3["ConvTranspose2d 3"]
        CONV_T3 --> BN3["BatchNorm2d 3"]
        BN3 --> RELU3["ReLU"]
        RELU3 --> CONV_T4["ConvTranspose2d 4"]
        CONV_T4 --> TANH["Tanh"]
    end
```

Key components:

1. **Generator**: The `DCGANGeneratorImpl` class that transforms noise into fake images
2. **Discriminator**: A sequential model that classifies images as real or fake
3. **Adversarial Training**: Alternating training of generator and discriminator
4. **Checkpointing**: Periodic saving of model state and generated samples

Sources: [cpp/dcgan/dcgan.cpp:1-218](), [cpp/dcgan/CMakeLists.txt:1-30](), [cpp/dcgan/README.md:1-67]()

## Common C++ API Patterns

Across the examples, several common patterns emerge for using the PyTorch C++ API:

### 1. Model Definition

Models are typically defined by creating a struct or class that inherits from `torch::nn::Module`:

```cpp
struct Net : torch::nn::Module {
  Net() : conv1(...), conv2(...), fc1(...), fc2(...) {
    register_module("conv1", conv1);
    register_module("conv2", conv2);
    // ...
  }
  
  torch::Tensor forward(torch::Tensor x) {
    x = torch::relu(torch::max_pool2d(conv1->forward(x), 2));
    // ...
    return x;
  }
  
  torch::nn::Conv2d conv1;
  torch::nn::Conv2d conv2;
  // ...
};
```

Alternatively, for simpler models, the `torch::nn::Sequential` API can be used:

```cpp
nn::Sequential create_discriminator() {
  return nn::Sequential(
    nn::Conv2d(...),
    nn::LeakyReLU(...),
    // ...
  );
}
```

### 2. Training Loop

The training loop follows a consistent pattern:

```cpp
// Set model to training mode
model.train();

// Iterate over batches
for (auto& batch : data_loader) {
  // Move data to device
  auto data = batch.data.to(device);
  auto targets = batch.target.to(device);
  
  // Zero gradients
  optimizer.zero_grad();
  
  // Forward pass
  auto output = model.forward(data);
  
  // Calculate loss
  auto loss = torch::loss_function(output, targets);
  
  // Backward pass
  loss.backward();
  
  // Update weights
  optimizer.step();
}
```

### 3. Device Management

Examples handle device selection (CPU/CUDA) with a common pattern:

```cpp
torch::Device device(torch::kCPU);
if (torch::cuda::is_available()) {
  device = torch::Device(torch::kCUDA);
  // Move model to GPU
  model->to(device);
}
```

Sources: [cpp/mnist/mnist.cpp:24-54](), [cpp/dcgan/dcgan.cpp:31-71](), [cpp/dcgan/dcgan.cpp:75-92]()

## Running the Examples

The repository includes a script `run_cpp_examples.sh` that automates the process of downloading LibTorch, building, and running all the C++ examples. This script is also used in the CI/CD pipeline to ensure examples continue to work.

```mermaid
graph TD
    START["Start run_cpp_examples.sh"] --> GET["get_libtorch\nDownload LibTorch"]
    GET --> EXAMPLES["Run C++ Examples"]
    
    EXAMPLES --> AUTOGRAD["autograd"]
    EXAMPLES --> CUSTOM["custom-dataset"]
    EXAMPLES --> REGRESSION["regression"]
    EXAMPLES --> DCGAN["dcgan"]
    EXAMPLES --> MNIST["mnist"]
    
    subgraph "Example_Build_And_Run"
        BUILD["mkdir build\ncmake\nmake"] --> RUN["Run Executable"]
    end
    
    AUTOGRAD --> BUILD
    CUSTOM --> BUILD
    REGRESSION --> BUILD
    DCGAN --> BUILD
    MNIST --> BUILD
    
    RUN --> CHECK["Check Success"]
    CHECK -->|Success| NEXT["Next Example"]
    CHECK -->|Failure| ERROR["Report Error"]
    
    NEXT --> CLEAN["clean\nRemove build files"]
    ERROR --> EXIT["Exit with Error"]
    CLEAN --> END["End"]
```

To run a specific example:

```bash
./run_cpp_examples.sh "mnist"
```

To run all examples:

```bash
./run_cpp_examples.sh "run_all"
```

Sources: [run_cpp_examples.sh:1-184](), [.github/workflows/main_cpp.yml:52-55]()

## CI/CD Integration

The C++ examples are integrated into the repository's CI/CD workflow via GitHub Actions. The workflow:

1. Sets up the environment with required dependencies
2. Installs CMake, g++, and other build tools
3. Installs OpenCV and argparse
4. Runs all C++ examples via `run_cpp_examples.sh`

This ensures that all C++ examples remain functional as the codebase evolves.

Sources: [.github/workflows/main_cpp.yml:1-56]()

## Building Your Own C++ Frontend Applications

To build your own applications using the PyTorch C++ API, follow these general steps:

1. Download LibTorch from the [PyTorch website](https://pytorch.org/get-started/locally/)
2. Set up a CMake project similar to the examples
3. Create your model by inheriting from `torch::nn::Module`
4. Implement the training and inference code
5. Build with CMake:

```bash
mkdir build
cd build
cmake -DCMAKE_PREFIX_PATH=/path/to/libtorch ..
make
```

The examples in this repository serve as templates that can be adapted for your specific use cases.

Sources: [cpp/mnist/README.md:1-36](), [cpp/dcgan/README.md:1-67]()

## Conclusion

The C++ frontend examples demonstrate how to use PyTorch's C++ API to define, train, and deploy machine learning models. While the Python API remains more common for model development and experimentation, the C++ API offers advantages for deployment, performance-critical applications, and integration with larger C++ codebases.

For more information about specific application domains and techniques, refer to the following related pages:
- [C++ Model Building and Training](#8.1)
- [C++ Distributed Training](#8.2)

---

