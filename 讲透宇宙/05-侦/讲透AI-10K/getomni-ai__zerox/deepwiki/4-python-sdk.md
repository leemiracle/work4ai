<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 4 Python SDK · fetched 2026-11-19 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)
- [poetry.lock](poetry.lock)
- [py_zerox/pyzerox/core/zerox.py](py_zerox/pyzerox/core/zerox.py)
- [py_zerox/pyzerox/processor/pdf.py](py_zerox/pyzerox/processor/pdf.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



The Python SDK for Zerox provides a powerful, flexible interface for OCR (Optical Character Recognition) and document processing using vision-capable Large Language Models. This document covers the installation, configuration, usage, and key features of the Python implementation of Zerox. For information about the Node.js implementation, see [Node.js SDK](#3).

## Overview

The Python SDK (`py-zerox`) enables you to convert various document formats to markdown by leveraging vision models from providers like OpenAI, Azure OpenAI, AWS Bedrock, Google Gemini, and others. The SDK follows a straightforward processing pipeline:

1. It takes an input file (PDF, image, etc.)
2. Converts the file to a series of images
3. Passes each image to a vision-capable LLM, requesting markdown output
4. Aggregates the responses and returns a structured result

```mermaid
flowchart TB
    subgraph "Python SDK Core Components"
        PyZerox["zerox function\n(py_zerox/pyzerox/core/zerox.py)"]
        PDFProcessor["PDF Processor\n(convert_pdf_to_images)"]
        ImageProc["Image Processing\n(process_page)"]
        LiteLLM["LiteLLM Integration\n(litellmmodel)"]
    end

    InputDoc["Input Document\n(PDF, Image)"] --> PyZerox
    PyZerox --> PDFProcessor
    PDFProcessor --> ImageProc
    ImageProc --> LiteLLM
    LiteLLM --> ModelProviders
    
    subgraph "Model Providers"
        ModelProviders["Multiple LLM Providers"]
        OpenAI["OpenAI"]
        Azure["Azure OpenAI"]
        Bedrock["AWS Bedrock"]
        Google["Google Gemini"]
        Vertex["Vertex AI"]
    end
    
    ModelProviders --- OpenAI
    ModelProviders --- Azure
    ModelProviders --- Bedrock
    ModelProviders --- Google
    ModelProviders --- Vertex
    
    LiteLLM --> Result["Markdown Result\n(ZeroxOutput)"]
```

Sources: [README.md:281-300](), [py_zerox/pyzerox/core/zerox.py:1-39]()

## Installation

### Prerequisites

The Python SDK requires:

1. **Python 3.11 or higher** - Required by the package dependencies
2. **Poppler** - Required for PDF to image conversion

#### Installing Poppler

PDF processing functionality requires the Poppler library to be installed on your system:

- **Ubuntu/Debian**: `sudo apt-get install poppler-utils`
- **macOS**: `brew install poppler`
- **Windows**: Download from [poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases/)

### Package Installation

Install the package from PyPI:

```bash
pip install py-zerox
```

Sources: [README.md:286-290](), [pyproject.toml:1-34](), [setup.cfg:1-33]()

## Core Architecture

The Python SDK implements an asynchronous processing pipeline for document conversion and LLM processing:

```mermaid
flowchart TD
    Client["Python Client"] -->|"async call"| ZeroxFunc["zerox()\n(async function)"]
    
    ZeroxFunc -->|"1. Download"| Download["download_file()"]
    Download --> LocalFile["Local File Path"]
    
    ZeroxFunc -->|"2. Convert"| PDFConv["convert_pdf_to_images()"]
    LocalFile --> PDFConv
    PDFConv --> Images["Image Files"]
    
    subgraph "Processing Strategy" 
        ZeroxFunc -->|"3. Check mode"| ProcessMode{"maintain_format?"}
        ProcessMode -->|"true (sequential)"| Sequential["process_page()"]
        ProcessMode -->|"false (parallel)"| Parallel["process_pages_in_batches()"]
    end
    
    Images --> Sequential
    Images --> Parallel
    
    Sequential --> VisionModel["Vision Model\n(litellmmodel)"]
    Parallel --> VisionModel
    
    VisionModel -->|"API calls"| LiteLLM["LiteLLM\n(Provider Abstraction)"]
    LiteLLM --> Models["LLM Providers\n(OpenAI, Azure, etc.)"]
    
    Models --> Markdown["Markdown Content"]
    Markdown --> ZeroxOutput["ZeroxOutput Result"]
    ZeroxOutput --> Client
```

Sources: [py_zerox/pyzerox/core/zerox.py:26-202](), [py_zerox/pyzerox/processor/pdf.py:1-108]()

### Main Function and Parameters

The primary function in the Python SDK is `zerox()`, an asynchronous function that orchestrates the entire document processing pipeline:

```python
async def zerox(
    cleanup: bool = True,
    concurrency: int = 10,
    file_path: Optional[str] = "",
    maintain_format: bool = False,
    model: str = "gpt-4o-mini",
    output_dir: Optional[str] = None,
    temp_dir: Optional[str] = None,
    custom_system_prompt: Optional[str] = None,
    select_pages: Optional[Union[int, Iterable[int]]] = None,
    **kwargs
) -> ZeroxOutput:
    # Implementation details...
```

Sources: [py_zerox/pyzerox/core/zerox.py:26-39](), [README.md:383-397]()

## Usage

### Basic Example

Here's a simple example of using the Python SDK:

```python
from pyzerox import zerox
import os
import asyncio

# Set up your OpenAI API key
os.environ["OPENAI_API_KEY"] = "your-api-key"

# Define main async entrypoint
async def main():
    file_path = "path/to/document.pdf"  # Can be local file or URL
    result = await zerox(file_path=file_path, model="gpt-4o-mini")
    return result

# Run the async function
result = asyncio.run(main())

# Print the markdown result
print(result)
```

Sources: [README.md:299-379]()

### Configuration Options

The Python SDK supports the following configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cleanup` | bool | `True` | Whether to clean up temporary files after processing |
| `concurrency` | int | `10` | Number of concurrent processes to run |
| `file_path` | str | `""` | Path or URL to the document file |
| `image_density` | int | `300` | DPI for image conversion |
| `image_height` | tuple | `(None, 1024)` | Size limits for converted images |
| `maintain_format` | bool | `False` | Whether to maintain format across pages |
| `model` | str | `"gpt-4o-mini"` | Model to use for OCR |
| `output_dir` | Optional[str] | `None` | Directory to save output markdown file |
| `temp_dir` | Optional[str] | `None` | Directory for temporary files |
| `custom_system_prompt` | Optional[str] | `None` | Custom system prompt for the LLM |
| `select_pages` | Optional[Union[int, Iterable[int]]] | `None` | Specific pages to process |

Sources: [README.md:383-423](), [py_zerox/pyzerox/core/zerox.py:26-39]()

## Model Provider Support

The Python SDK uses LiteLLM to integrate with multiple model providers:

```mermaid
flowchart LR
    subgraph "Python SDK"
        PyZerox["zerox()"]
        Litellm["litellmmodel Class"]
    end
    
    PyZerox --> Litellm
    
    Litellm -->|"Unified API"| Providers["Model Providers"]
    
    subgraph "Provider Configuration"
        OpenAI["OpenAI\nmodel='gpt-4o-mini'\nOPENAI_API_KEY"]
        Azure["Azure OpenAI\nmodel='azure/gpt-4o-mini'\nAZURE_API_KEY, AZURE_API_BASE"]
        Bedrock["AWS Bedrock\nmodel='claude-3-opus-20240229'\nANTHROPIC_API_KEY"]
        Google["Google Gemini\nmodel='gemini/gpt-4o-mini'\nGEMINI_API_KEY"]
        Vertex["Vertex AI\nmodel='vertex_ai/gemini-1.5-flash-001'\nVertex Credentials"]
    end
    
    Providers --- OpenAI
    Providers --- Azure
    Providers --- Bedrock
    Providers --- Google
    Providers --- Vertex
```

Sources: [README.md:319-394]()

To configure different model providers, you set the appropriate environment variables and specify the correct model name format:

### OpenAI

```python
model = "gpt-4o-mini"
os.environ["OPENAI_API_KEY"] = "your-api-key"
```

### Azure OpenAI

```python
model = "azure/gpt-4o-mini"  # Format: azure/<deployment_name>
os.environ["AZURE_API_KEY"] = "your-azure-api-key"
os.environ["AZURE_API_BASE"] = "https://example-endpoint.openai.azure.com"
os.environ["AZURE_API_VERSION"] = "2023-05-15"
```

### Google Gemini

```python
model = "gemini/gpt-4o-mini"  # Format: gemini/<model_name>
os.environ["GEMINI_API_KEY"] = "your-gemini-api-key"
```

### Anthropic Claude

```python
model = "claude-3-opus-20240229"
os.environ["ANTHROPIC_API_KEY"] = "your-anthropic-api-key"
```

Sources: [README.md:319-359]()

## Advanced Features

### Custom System Prompts

You can override the default system prompt used by the LLM:

```python
custom_system_prompt = "For the below PDF page, convert all content to markdown, highlighting any tables..."
result = await zerox(file_path=file_path, model=model, custom_system_prompt=custom_system_prompt)
```

Sources: [README.md:315-316](), [py_zerox/pyzerox/core/zerox.py:35-83]()

### Page Selection

Process only specific pages from a document:

```python
# Process a single page
select_pages = 5

# Process multiple specific pages
select_pages = [1, 3, 5, 7]

result = await zerox(file_path=file_path, model=model, select_pages=select_pages)
```

Sources: [README.md:363-366](), [py_zerox/pyzerox/core/zerox.py:85-95]()

### Maintaining Format

Enable format consistency across pages, which is particularly useful for documents with tables spanning multiple pages:

```python
result = await zerox(file_path=file_path, model=model, maintain_format=True)
```

When `maintain_format` is enabled, each page is processed sequentially and the output of the previous page is provided as context for the next page.

Sources: [README.md:407-408](), [py_zerox/pyzerox/core/zerox.py:138-150]()

## Output Structure

The SDK returns a `ZeroxOutput` object containing the processing results and metadata:

```python
class ZeroxOutput:
    completion_time: float  # Processing time in milliseconds
    file_name: str  # Base name of the processed file
    input_tokens: int  # Total number of input tokens used
    output_tokens: int  # Total number of output tokens generated
    pages: List[Page]  # List of Page objects with content
```

Each `Page` object contains:
- `content`: The markdown content for the page
- `content_length`: Length of the content
- `page`: The page number

Sources: [README.md:429-482](), [py_zerox/pyzerox/core/zerox.py:181-202]()

### Example Output

```python
ZeroxOutput(
    completion_time=9432.975,
    file_name='cs101',
    input_tokens=36877,
    output_tokens=515,
    pages=[
        Page(
            content='| Type    | Description                          | Wrapper Class |\n' +
                    '|---------|--------------------------------------|---------------|\n' +
                    '| byte    | 8-bit signed 2s complement integer   | Byte          |\n' +
                    '| short   | 16-bit signed 2s complement integer  | Short         |\n' +
                    # ... additional content
            content_length=2333,
            page=1
        )
    ]
)
```

Sources: [README.md:429-482]()

## Comparison with Node.js SDK

The Python SDK shares many features with the Node.js SDK but has some key differences:

| Feature | Python SDK | Node.js SDK |
|---------|-----------|-------------|
| PDF Processing | ✓ (requires poppler) | ✓ (requires graphicsmagick) |
| Image Processing | ✓ | ✓ |
| OpenAI Support | ✓ | ✓ |
| Azure OpenAI Support | ✓ | ✓ |
| AWS Bedrock Support | ✓ | ✓ |
| Google Gemini Support | ✓ | ✓ |
| Vertex AI Support | ✓ | ✗ |
| Data Extraction | ✗ | ✓ (`schema`) |
| Per-page Extraction | ✗ | ✓ (`extractPerPage`) |
| Custom System Prompts | ✓ (`custom_system_prompt`) | ✗ |
| Maintain Format Option | ✓ (`maintain_format`) | ✓ (`maintainFormat`) |
| Async API | ✓ | ✓ |
| Concurrent Processing | ✓ (`concurrency`) | ✓ (`concurrency`) |
| Temp Directory Management | ✓ (`temp_dir`) | ✓ (`tempDir`) |
| Page Selection | ✓ (`select_pages`) | ✓ (`pagesToConvertAsImages`) |
| Orientation Correction | ✗ | ✓ (`correctOrientation`) |
| Edge Trimming | ✗ | ✓ (`trimEdges`) |

Sources: [README.md:28-47]()

## Implementation Details

The Python SDK implementation follows a clear separation of concerns:

```mermaid
classDiagram
    class zerox {
        +async zerox(parameters) ZeroxOutput
    }
    
    class PDFProcessor {
        +convert_pdf_to_images()
        +process_page()
        +process_pages_in_batches()
        +create_selected_pages_pdf()
    }
    
    class litellmmodel {
        +system_prompt
        +completion()
    }
    
    class ZeroxOutput {
        +completion_time: float
        +file_name: str
        +input_tokens: int
        +output_tokens: int
        +pages: List[Page]
    }
    
    class Page {
        +content: str
        +content_length: int
        +page: int
    }
    
    zerox --> PDFProcessor: uses
    zerox --> litellmmodel: creates and uses
    zerox --> ZeroxOutput: returns
    ZeroxOutput o-- Page: contains
```

The main processing flow in the implementation:

1. Download the file if it's a URL
2. Create a subset PDF if specific pages are requested
3. Convert the PDF to images
4. Process images either sequentially (with `maintain_format=True`) or in parallel batches
5. Aggregate results and return a `ZeroxOutput` object

Sources: [py_zerox/pyzerox/core/zerox.py:67-202](), [py_zerox/pyzerox/processor/pdf.py:1-108]()

---

