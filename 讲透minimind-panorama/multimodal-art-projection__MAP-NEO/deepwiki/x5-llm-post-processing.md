<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · extra page LLM Post-Processing · fetched 2026-11-26 -->

# LLM Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/multi_thread_process_to_doc.py](Matrix/document-convert/multi_thread_process_to_doc.py)
- [Matrix/document-convert/tools/llm_post_process.py](Matrix/document-convert/tools/llm_post_process.py)

</details>



## Introduction and Purpose

The LLM Post-Processing component serves as the final refinement stage in the MAP-NEO document conversion pipeline. After documents undergo OCR, layout analysis, and content extraction, the resulting text often contains recognition errors, formatting issues, and structural problems. This component leverages Large Language Models to clean and improve the extracted text by:

1. Correcting OCR recognition errors (e.g., misrecognized characters)
2. Fixing formatting issues (improper line breaks, spaces)
3. Enhancing the semantic coherence of extracted text
4. Maintaining the original language and meaning

For information about the overall document conversion process, see [Document Conversion System](#2.2).

Sources: [Matrix/document-convert/tools/llm_post_process.py:8-38](), [Matrix/document-convert/multi_thread_process_to_doc.py:329-331]()

## Architecture and Integration

### System Architecture

```mermaid
graph TD
    A["DocumentConversionPipeline"] --> B["OCRProcessing"]
    B --> C["LayoutAnalysis"]
    C --> D["TextExtraction"]
    D --> E["PostProcessCheck"]
    E -->|"post_process=True"| F["AsyncLLMQueryHandler"]
    E -->|"post_process=False"| G["SkipLLMProcessing"]
    F --> H["thread_pool_executor_for_async"]
    H --> I["async_process_queries"]
    I --> J["async_query_openai"]
    J --> K["ExternalLLMAPI(qwen-long)"]
    K --> J
    J --> I
    I --> H
    H --> F
    F --> L["convert_info_md"]
    G --> L
```

The diagram shows how LLM Post-Processing is integrated into the document conversion pipeline. The integration occurs at line 329 in `multi_thread_process_to_doc.py`, where the system checks if post-processing is enabled before applying it to the extracted content.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:329-331](), [Matrix/document-convert/tools/llm_post_process.py:40-71]()

## Implementation Details

### AsyncLLMQueryHandler Class

The core implementation is the `AsyncLLMQueryHandler` class in `llm_post_process.py`:

```mermaid
classDiagram
    class AsyncLLMQueryHandler {
        -api_key: str
        -aclient: AsyncOpenAI
        +__init__(api_key)
        +async_query_openai(query, prompt, **kwargs): str
        +async_process_queries(queries, **kwargs): list
    }
    
    class thread_pool_executor_for_async {
        +function(async_func, *args, **kwargs): result
    }
    
    AsyncLLMQueryHandler --> thread_pool_executor_for_async: "uses for parallel processing"
```

Key methods of the `AsyncLLMQueryHandler` class:

1. `__init__`: Initializes the handler with an API key and sets up the AsyncOpenAI client
2. `async_query_openai`: Sends a single query to the external LLM API with a specified prompt
3. `async_process_queries`: Processes multiple queries in parallel using asyncio.gather

The handler uses AsyncOpenAI to interact with the "qwen-long" model through the DashScope API compatibility layer.

Sources: [Matrix/document-convert/tools/llm_post_process.py:40-78]()

### Prompts and Processing

The system defines three specialized prompts to guide the LLM's text improvement process:

| Prompt | Purpose | Code Location |
|--------|---------|---------------|
| `chinese_prompt` | For correcting Chinese text | [Matrix/document-convert/tools/llm_post_process.py:8-9]() |
| `english_prompt` | For correcting English text | [Matrix/document-convert/tools/llm_post_process.py:9-10]() |
| `pdf_convert_prompt` | For converting PDF content to Markdown | [Matrix/document-convert/tools/llm_post_process.py:12-38]() |

These prompts instruct the LLM to focus on specific correction tasks:
- Correcting OCR errors (spelling mistakes, grammatical errors)
- Fixing formatting issues (spaces, line breaks)
- Ensuring semantic coherence
- Preserving the original language and meaning

Sources: [Matrix/document-convert/tools/llm_post_process.py:8-38](), [Matrix/document-convert/tools/llm_post_process.py:45-70]()

### Integration in Document Conversion Pipeline

The LLM Post-Processing is integrated at the final stage of the document conversion pipeline:

```python
if post_process:
    handler = AsyncLLMQueryHandler()
    results = thread_pool_executor_for_async(handler.async_process_queries, all_res)
```

The `thread_pool_executor_for_async` function uses a ThreadPoolExecutor to run the asynchronous processing function in a separate thread, allowing the main thread to continue while waiting for API responses.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:329-331](), [Matrix/document-convert/tools/llm_post_process.py:98-101]()

## Data Flow Process

```mermaid
sequenceDiagram
    participant PDF as "PDFDocument"
    participant Process as "process_predict()"
    participant OCR as "OCR/LayoutProcessing"
    participant Handler as "AsyncLLMQueryHandler"
    participant LLM as "ExternalLLMAPI(qwen-long)"
    participant Output as "OutputGeneration"
    
    PDF->>Process: Input document
    Process->>OCR: Extract text and structure
    OCR->>Process: Return all_res (extracted content)
    alt post_process is True
        Process->>Handler: Initialize handler
        Process->>Handler: Pass all_res to thread_pool_executor_for_async
        Handler->>Handler: Process queries in parallel
        loop For each text segment
            Handler->>LLM: Send async_query_openai request
            LLM->>Handler: Return improved text
        end
        Handler->>Process: Return processed results
    end
    Process->>Output: Generate final document (convert_info_md)
```

This sequence diagram illustrates the complete data flow through the LLM Post-Processing system when enabled.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-333](), [Matrix/document-convert/tools/llm_post_process.py:72-78]()

## Configuration and Setup

The LLM Post-Processing can be enabled using the `--post-process` command-line argument when running the document conversion script:

```
python multi_thread_process_to_doc.py /path/to/documents --post-process
```

Requirements for successful operation:
1. Environment variables must be set:
   - `app_id`: Application ID for API authentication
   - `api_key`: API key for authentication

2. Validation process (lines 374-391 in `multi_thread_process_to_doc.py`):
   - Checks if both environment variables exist
   - If valid, enables post-processing with `init_app_id()`
   - If invalid, disables post-processing with a warning message

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:355](), [Matrix/document-convert/multi_thread_process_to_doc.py:374-391]()

## Example Use Case

Consider a document with a table and OCR-recognized text:

Original OCR text:
```
lntroduction to ML Algorithms
Algor1thm    Appl1cation    Advantage
Random F0rest    Class1fication    Handles non-l1near data
SVM    Regre ssion    Works w3ll with high dimensi0ns
```

After LLM Post-Processing:
```
Introduction to ML Algorithms

| Algorithm | Application | Advantage |
| --- | --- | --- |
| Random Forest | Classification | Handles non-linear data |
| SVM | Regression | Works well with high dimensions |
```

This example demonstrates how the LLM Post-Processing corrects OCR errors, improves formatting, and converts unstructured text to properly formatted Markdown.

Sources: [Matrix/document-convert/tools/llm_post_process.py:8-38]()

## Related Pages

- [Document Conversion System](#2.2)
- [OCR and Layout Analysis](#2.2.2)
- [Format Conversion](#2.2.3)

---

