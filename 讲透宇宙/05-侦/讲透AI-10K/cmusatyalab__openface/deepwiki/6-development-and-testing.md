<!-- source: DeepWiki mcp.deepwiki.com · repo cmusatyalab/openface · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [demos/sphere.py](demos/sphere.py)
- [docs/demo-4-sphere.md](docs/demo-4-sphere.md)
- [docs/models-and-accuracies.md](docs/models-and-accuracies.md)
- [images/examples/longoria-cooper.jpg](images/examples/longoria-cooper.jpg)
- [models/get-models.sh](models/get-models.sh)
- [run-tests.sh](run-tests.sh)
- [tests/__init__.py](tests/__init__.py)
- [tests/openface_api_tests.py](tests/openface_api_tests.py)
- [tests/openface_batch_represent_tests.py](tests/openface_batch_represent_tests.py)
- [tests/openface_demo_tests.py](tests/openface_demo_tests.py)
- [tests/openface_neural_net_training_tests.py](tests/openface_neural_net_training_tests.py)

</details>



This page provides a comprehensive overview of the development process, testing infrastructure, and continuous integration setup for the OpenFace library. For information about training the neural network models, see [Training](#5), and for evaluation of model performance, see [Model Evaluation](#5.3).

## Development Environment and Setup

OpenFace uses Docker containers to ensure consistent development and testing environments. This approach minimizes "works on my machine" issues and simplifies the setup process.

### Local Development Setup

Development for OpenFace can be performed directly on your system or within a Docker container. For Docker-based development, you can use the following steps:

```bash
# Pull the official OpenFace Docker image
docker pull bamos/openface

# Run the container with your local OpenFace directory mounted
docker run -v /path/to/your/openface:/root/src/openface -it bamos/openface /bin/bash
```

Sources: [.travis.yml:14-15]()

## Testing Infrastructure

OpenFace has a comprehensive testing suite built with Python's nose framework. The tests verify various components of the system, including the core API, batch processing, neural network training, and demo applications.

### Testing Architecture 

The following diagram illustrates the testing architecture and how different test components interact with the system:

```mermaid
flowchart TD
    subgraph "OpenFace Testing Suite"
        RT["run-tests.sh"] --> NT["nosetests-2.7"]
        NT --> TESTS
    end

    subgraph "TESTS"
        API["openface_api_tests.py"]
        DEMO["openface_demo_tests.py"]
        BATCH["openface_batch_represent_tests.py"]
        TRAIN["openface_neural_net_training_tests.py"]
    end

    subgraph "OpenFace Components"
        ALIGN["AlignDlib"]
        NN["TorchNeuralNet"]
        MODEL["Pre-trained Models"]
        DEMO_APP["Demo Applications"]
    end

    API --> ALIGN
    API --> NN
    DEMO --> DEMO_APP
    BATCH --> ALIGN
    BATCH --> NN
    TRAIN --> ALIGN
    TRAIN --> NN

    MODEL --> NN
```

Sources: [run-tests.sh:7](), [tests/openface_api_tests.py:28-43](), [tests/openface_demo_tests.py:27-31](), [tests/openface_batch_represent_tests.py:31-36](), [tests/openface_neural_net_training_tests.py:29-33]()

### Test Components

OpenFace's test suite is composed of the following key components:

| Test File | Purpose | Components Tested |
|-----------|---------|-------------------|
| `openface_api_tests.py` | Tests the core OpenFace API | AlignDlib, TorchNeuralNet |
| `openface_demo_tests.py` | Tests demo applications | compare.py, classifier.py |
| `openface_batch_represent_tests.py` | Tests batch processing of images | align-dlib.py, batch-represent |
| `openface_neural_net_training_tests.py` | Tests neural network training | Training pipeline |

#### API Tests

API tests verify the core functionality of OpenFace, including face detection, alignment, and neural network embedding generation.

```python
# Example test verifying face detection and neural network processing
def test_pipeline():
    # Load image, detect face, align, and generate embedding
    # Verify expected outputs at each stage
```

Sources: [tests/openface_api_tests.py:46-69]()

#### Demo Tests

Demo tests verify that the demonstration applications work correctly, testing both the compare and classifier functionality.

```python
# Example test for the compare demo
def test_compare_demo():
    # Run compare.py on two images of the same person
    # Verify similarity score is within expected range
```

Sources: [tests/openface_demo_tests.py:31-40](), [tests/openface_demo_tests.py:42-52]()

#### Batch Representation Tests

These tests verify the pipeline for processing batches of images, including alignment and embedding generation.

```python
# Example batch representation test
def test_batch_represent():
    # Align a batch of images
    # Generate embeddings for the aligned images
    # Verify embeddings have expected properties
```

Sources: [tests/openface_batch_represent_tests.py:38-92]()

#### Neural Network Training Tests

These tests verify the neural network training pipeline, ensuring the training process works correctly and produces models with reasonable performance.

```python
# Example neural network training test
def test_dnn_training():
    # Align images for training
    # Train a network for a small number of epochs
    # Verify training loss decreases
```

Sources: [tests/openface_neural_net_training_tests.py:36-86]()

### Running Tests Locally

To run the OpenFace tests locally:

```bash
# From the root directory of the OpenFace repository
./run-tests.sh
```

This script uses `nosetests-2.7` to run all tests in the `tests` directory.

Sources: [run-tests.sh:1-7]()

## Continuous Integration/Deployment Pipeline

OpenFace uses Travis CI for continuous integration, automatically running tests on each commit to verify that changes don't break existing functionality.

### CI/CD Workflow

The following diagram illustrates the CI/CD workflow:

```mermaid
flowchart TD
    subgraph "GitHub"
        COMMIT["Commit to Repository"]
    end

    subgraph "Travis CI"
        SETUP["Setup Environment"]
        DOCKER["Pull Docker Image"]
        MODELS["Download Models"]
        TESTS["Run Tests"]
        REPORT["Generate Report"]
    end

    COMMIT --> SETUP
    SETUP --> DOCKER
    DOCKER --> MODELS
    MODELS --> TESTS
    TESTS --> REPORT

    MODELS --> |"get-models.sh"| GM_DLIB["Download dlib models"]
    MODELS --> |"get-models.sh"| GM_OF["Download OpenFace models"]
    MODELS --> |"download-lfw-subset.sh"| LFW["Download LFW subset"]
    MODELS --> |"Download"| NN4["nn4.v1.t7 model"]
```

Sources: [.travis.yml:16-30]()

### Travis CI Configuration

The Travis CI configuration specifies a Docker-based testing environment:

1. Pull the `bamos/openface` Docker image
2. Mount the OpenFace repository inside the container
3. Download required models using `get-models.sh`
4. Download the LFW subset dataset
5. Also download the `nn4.v1.t7` model specifically for tests
6. Install OpenFace
7. Run the tests using `run-tests.sh`

Sources: [.travis.yml:20-30]()

## Model Management

OpenFace relies on pre-trained models for face detection, landmark detection, and face recognition. The model management system handles downloading and verifying these models.

### Model Download Process

The following diagram illustrates the model download process:

```mermaid
flowchart TD
    START["get-models.sh"] --> CHECK_DLIB["Check for dlib models"]
    CHECK_DLIB -->|"Not found"| DL_DLIB["Download dlib models"]
    DL_DLIB --> VERIFY_DLIB["Verify checksums"]
    CHECK_DLIB -->|"Found"| CHECK_OF["Check for OpenFace models"]
    VERIFY_DLIB --> CHECK_OF

    CHECK_OF -->|"Not found"| DL_OF["Download OpenFace models"]
    DL_OF --> VERIFY_OF["Verify checksums"]
    CHECK_OF -->|"Found"| VERIFY_OF
    
    VERIFY_OF --> END["Complete"]
```

Sources: [models/get-models.sh:20-128]()

### Model Verification

The `get-models.sh` script verifies the integrity of downloaded models by checking their MD5 checksums:

| Model | MD5 Checksum |
|-------|--------------|
| shape_predictor_68_face_landmarks.dat | 73fde5e05226548677a050913eed4e04 |
| mmod_human_face_detector.dat | 8d2d36a0ab9adb57f4a866252fd9f047 |
| celeb-classifier.nn4.small2.v1.pkl | 199a2c0d32fd0f22f14ad2d248280475 |
| nn4.small2.v1.t7 | c95bfd8cc1adf05210e979ff623013b6 |
| nn4.small2.v1.pt | 8de23b5e35e49df171175d28847c67c4 |

Sources: [models/get-models.sh:80-128]()

## Model Conversion

OpenFace supports both Torch7 (`.t7`) and PyTorch (`.pt`) model formats. The repository includes pre-converted models for both frameworks. For development or custom models, conversion between formats may be necessary.

### Testing with Different Model Formats

The testing suite can verify functionality with both Torch and PyTorch model formats. For the core functionality tests, the Torch model format (`.t7`) is used:

```python
model = os.path.join(openfaceModelDir, 'nn4.small2.v1.t7')
imgDim = 96
```

Sources: [tests/openface_api_tests.py:39-40]()

### Model Formats and Performance

OpenFace provides models in both formats to support different deployment scenarios. The performance across model formats is tested and documented in the models and accuracies documentation.

| Model Format | Framework Support | Use Case |
|--------------|-------------------|----------|
| `.t7` | Torch7 | Legacy deployments, Lua-based applications |
| `.pt` | PyTorch | Modern deployments, Python-based applications |

Sources: [docs/models-and-accuracies.md:40-44]()

## Additional Development Tools

### Demo Visualization Tools

OpenFace includes development tools for visualizing model performance and embeddings. For example, the `sphere.py` demo application provides a real-time visualization of face embeddings in a three-dimensional space:

```python
def projectC(x, y, z):
    # Project 3D coordinates to 2D for visualization
    # ...
```

This tool is useful for developing and debugging the embedding functionality.

Sources: [demos/sphere.py:74-93](), [docs/demo-4-sphere.md:32-72]()

---

