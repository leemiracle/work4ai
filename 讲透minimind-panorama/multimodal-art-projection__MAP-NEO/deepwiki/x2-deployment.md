<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · extra page Deployment · fetched 2026-11-26 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/Dockerfile](Matrix/document-convert/Dockerfile)
- [Matrix/document-convert/requirements.txt](Matrix/document-convert/requirements.txt)

</details>



This document explains how to deploy and run the Document Conversion System using Docker. The deployment process focuses on setting up the necessary environment with all required dependencies to execute the document conversion pipeline efficiently. For details about the document conversion process itself, see [Document Conversion System](#2.2) and its related subsections like [Multi-thread Processing Pipeline](#2.2.1) and [OCR and Layout Analysis](#2.2.2).

## System Requirements

Before deploying the Document Conversion System, ensure your environment meets the following requirements:

- A CUDA-compatible GPU with at least 8GB of memory
- NVIDIA drivers supporting CUDA 11.2
- Docker installed with NVIDIA container toolkit
- Sufficient disk space (at least 20GB) for the Docker image and processed documents

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Deployment Architecture

The Document Conversion System is containerized using Docker to ensure consistent execution environment across different deployments. The container includes all necessary dependencies including PaddlePaddle, PyTorch, and various document processing libraries.

```mermaid
flowchart TD
    subgraph "Document Conversion System Docker Container"
        A["PaddlePaddle Base Image"] --> B["System Dependencies"]
        B --> C["Python Dependencies"]
        C --> D["PyTorch with CUDA"]
        D --> E["FastDeploy GPU"]
        
        F["Document Conversion Components"] --> G["multi_thread_process_to_doc.py"]
        F --> H["OCR and Layout Analysis"]
        F --> I["Format Conversion"]
        F --> J["LLM Post-Processing"]
    end
    
    K["Input Documents"] --> F
    F --> L["Processed Documents"]
```

The container runs on top of the PaddlePaddle base image with CUDA support, which provides the foundation for the OCR capabilities. Additional Python dependencies and PyTorch are installed to support various document processing tasks.

Sources: [Matrix/document-convert/Dockerfile:1-7](), [Matrix/document-convert/requirements.txt:1-38]()

## Docker Container Setup

### Dockerfile Overview

The Document Conversion System uses a Dockerfile that:
1. Starts from a PaddlePaddle GPU base image with CUDA 11.2 support
2. Sets up a workspace and copies the necessary files
3. Installs system dependencies for visual processing
4. Installs Python packages from requirements.txt
5. Configures PyTorch with CUDA support
6. Installs FastDeploy for accelerated inference

```mermaid
flowchart LR
    A["Dockerfile"] --> B["Base Image Selection"]
    B --> C["System Dependencies"]
    C --> D["Python Requirements"]
    D --> E["GPU Libraries"]
    E --> F["Final Container"]
```

Sources: [Matrix/document-convert/Dockerfile:1-7]()

### Building the Docker Image

To build the Docker image:

```bash
cd Matrix/document-convert
docker build -t document-convert .
```

This process may take several minutes as it installs all required dependencies.

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Running the Container

Once built, you can run the document conversion system with the following command:

```bash
docker run --gpus all -v /path/to/input/documents:/workspace/input \
-v /path/to/output:/workspace/output \
document-convert python multi_thread_process_to_doc.py \
--input_dir /workspace/input \
--output_dir /workspace/output
```

This command:
- Enables GPU access with `--gpus all`
- Mounts input and output directories from the host system
- Runs the multi-threaded document processing script

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Dependencies

The Document Conversion System relies on numerous libraries for document processing, OCR, and machine learning capabilities:

| Category | Key Dependencies |
|----------|------------------|
| Document Processing | PyMuPDF, python_docx, openpyxl |
| Image Processing | opencv_python, Pillow, Shapely |
| OCR & Layout | fastdeploy-gpu-python, cnstd |
| ML & Inference | torch, transformers, onnxruntime_gpu |
| LaTeX Support | timm, albumentations |
| API Integration | wenxin-api, dashscope |

Particularly important are the GPU-accelerated components that enable efficient document processing:
- CUDA 11.2 with cuDNN 8.2
- PyTorch 1.10.1 with CUDA support
- fastdeploy-gpu-python for accelerated inference

Sources: [Matrix/document-convert/requirements.txt:1-38]()

## Integration with Document Conversion Pipeline

The deployed Docker container provides the runtime environment for the entire document conversion pipeline, which consists of multiple stages as shown below:

```mermaid
flowchart TD
    A["Input Documents"] --> B["Document Conversion Container"]
    
    subgraph "Document Conversion Pipeline"
        B --> C["Layout Analysis"]
        C --> D["OCR Processing"]
        D --> E["Format Conversion"]
        E --> F["LLM Post-Processing"]
    end
    
    F --> G["Processed Output"]
```

The container orchestrates the execution of these components through the multi-threaded processing script, utilizing GPU acceleration where applicable.

Sources: [Matrix/document-convert/Dockerfile:1-7](), [Matrix/document-convert/requirements.txt:1-38]()

## Configuration Options

The document conversion pipeline can be configured through command-line arguments to the main processing script. Common configuration options include:

- Input and output directory paths
- Number of processing threads
- OCR model selection
- Post-processing options

Detailed configuration options can be found in the multi-thread processing script documentation in [Multi-thread Processing Pipeline](#2.2.1).

## Troubleshooting

### Common Issues

1. **GPU Memory Issues**: If you encounter GPU out-of-memory errors, try reducing batch sizes or processing fewer documents simultaneously.

2. **Missing Dependencies**: Ensure all dependencies are correctly installed. The requirements.txt file includes a comment about manually installing fastdeploy-gpu-python:
   ```
   # please also do the following
   # python -m pip install fastdeploy-gpu-python -f https://www.paddlepaddle.org.cn/whl/fastdeploy.html
   ```
   This is already handled by the Dockerfile but may be needed if you're running outside Docker.

3. **CUDA Compatibility**: Ensure your NVIDIA drivers are compatible with CUDA 11.2 as specified in the Dockerfile.

Sources: [Matrix/document-convert/requirements.txt:20-21]()

## Performance Considerations

The document conversion system is designed to leverage GPU acceleration for computationally intensive tasks such as OCR and layout analysis. For optimal performance:

- Use a GPU with sufficient memory (16GB+ recommended for processing large documents)
- Adjust thread count based on your CPU and memory availability
- Consider batch processing for large document collections

The multi-threaded architecture allows for efficient parallel processing of documents, significantly reducing overall conversion time compared to sequential processing.

---

