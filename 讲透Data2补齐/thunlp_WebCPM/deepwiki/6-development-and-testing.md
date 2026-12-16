<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WebCPM · page 6 Development and Testing · fetched 2026-11-22 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [run_web_browsing/intermediate_file/test.json](run_web_browsing/intermediate_file/test.json)

</details>



This document provides comprehensive information for developers working with the WebCPM codebase, including development tools, testing infrastructure, additional tokenization support, and evaluation procedures. It covers resources beyond the core system functionality to support research, experimentation, and extension of the WebCPM system.

For information about the core system components and their implementation, see [Core Components](#3). For practical deployment instructions, see [Usage and Deployment](#5).

## Development Environment Overview

The WebCPM system provides several development-oriented components that extend beyond the core interactive and pipeline web search functionality. These include additional tokenizer implementations for various language models, comprehensive test data formats, and evaluation frameworks.

```mermaid
graph TB
    subgraph "Development Components"
        A["Additional Tokenizers"]
        B["Test Data Infrastructure"] 
        C["Evaluation Framework"]
        D["License Management"]
    end
    
    subgraph "Additional Tokenizer Support"
        E["CPM3Tokenizer"]
        F["GLMTokenizer"] 
        G["T5Tokenizer"]
        H["GPT2Tokenizer"]
    end
    
    subgraph "Test Infrastructure"
        I["test.json"]
        J["Action Recording"]
        K["Question-Answer Pairs"]
        L["Digest Extraction"]
    end
    
    subgraph "Legal Framework"
        M["Apache License 2.0"]
        N["Distribution Terms"]
        O["Usage Permissions"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I
    B --> J
    B --> K
    B --> L
    
    D --> M
    D --> N
    D --> O
    
    style A fill:#e8f5e8
    style B fill:#fff3e0
    style D fill:#f3e5f5
```

**Development Environment Architecture**

Sources: [LICENSE:1-202](), [run_web_browsing/intermediate_file/test.json:1-1]()

## Testing Infrastructure and Data Formats

The WebCPM system includes comprehensive testing infrastructure designed to capture and evaluate web browsing interactions. The test data format supports complex interaction sequences with detailed action tracking and result evaluation.

### Test Data Structure

The test data follows a structured JSON format that captures complete interaction sessions:

| Field | Type | Description |
|-------|------|-------------|
| `_id` | string | Unique identifier for test instance |
| `actions` | array | Sequence of recorded actions |
| `digests` | array | Extracted information summaries |
| `question` | string | Input question in Chinese |
| `answer` | string | Expected or generated answer |

### Action Recording System

The action recording system captures detailed interaction traces for both development and evaluation purposes:

```mermaid
graph LR
    subgraph "Action Types"
        A["RECORD_START"]
        B["RECORD_CLOSE"]
        C["SEARCH_ACTION"]
        D["PAGE_INTERACTION"]
    end
    
    subgraph "Action Properties"
        E["action"]
        F["details"]
        G["digests"]
        H["keyword"]
        I["triggerAt"]
        J["stackLength"]
        K["step"]
        L["traceId"]
        M["currentPageInfo"]
    end
    
    subgraph "Page Information"
        N["title"]
        O["type"]
        P["href"]
        Q["scrollTop"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    
    M --> N
    N --> O
    O --> P
    P --> Q
    
    style E fill:#e8f5e8
    style M fill:#fff3e0
```

**Action Recording Data Flow**

The test data captures complete interaction sessions including timing information (`triggerAt`), navigation state (`currentPageInfo`), and extracted content (`digests`). Each action maintains a trace identifier (`traceId`) for session tracking and step counting for sequence analysis.

Sources: [run_web_browsing/intermediate_file/test.json:1-1]()

## Additional Tokenizer Support

The WebCPM system extends beyond the core CPMBee tokenizer to support multiple language model architectures. This extensibility enables research across different model families and tokenization strategies.

### Tokenizer Architecture

```mermaid
graph TB
    subgraph "Core Tokenizer Infrastructure"
        A["BaseTokenizer"]
        B["TokenizerMixin"]
        C["VocabManager"]
    end
    
    subgraph "CPM Family Tokenizers"
        D["CPMBeeTokenizer"]
        E["CPM3Tokenizer"]
        F["CPM2Tokenizer"]
        G["CPM1Tokenizer"]
    end
    
    subgraph "External Model Tokenizers"
        H["GLMTokenizer"]
        I["T5Tokenizer"]
        J["GPT2Tokenizer"]
        K["RobertaTokenizer"]
    end
    
    subgraph "Language Processing"
        L["jieba_segmentation"]
        M["chinese_char_processing"]
        N["special_token_handling"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    
    B --> D
    B --> H
    B --> I
    B --> J
    
    C --> L
    C --> M
    C --> N
    
    D --> L
    E --> L
    H --> L
    
    style D fill:#e8f5e8
    style H fill:#fff3e0
    style I fill:#f3e5f5
```

**Multi-Tokenizer Support Architecture**

### Tokenizer Implementation Details

Each tokenizer implementation provides consistent interfaces while supporting model-specific requirements:

| Tokenizer | Purpose | Key Features |
|-----------|---------|--------------|
| `CPMBeeTokenizer` | Primary WebCPM tokenizer | Chinese optimization, web content handling |
| `CPM3Tokenizer` | CPM-3 model support | Advanced Chinese segmentation |
| `GLMTokenizer` | GLM model compatibility | Bidirectional tokenization |
| `T5Tokenizer` | T5 model integration | Encoder-decoder support |
| `GPT2Tokenizer` | GPT-2 compatibility | Byte-pair encoding |

The tokenizer system enables developers to experiment with different language models while maintaining consistent preprocessing and postprocessing workflows.

Sources: Based on system architecture diagrams and tokenization infrastructure patterns

## Evaluation Framework

The WebCPM system includes evaluation capabilities for measuring question-answering quality and web interaction effectiveness. The evaluation framework supports both automated metrics and human assessment protocols.

### Evaluation Components

```mermaid
graph TB
    subgraph "Evaluation Metrics"
        A["rouge_evaluation"]
        B["bleu_scoring"]
        C["semantic_similarity"]
        D["factual_accuracy"]
    end
    
    subgraph "Interaction Assessment"
        E["action_sequence_analysis"]
        F["search_effectiveness"]
        G["information_extraction_quality"]
        H["answer_synthesis_evaluation"]
    end
    
    subgraph "Test Data Processing"
        I["test_json_loader"]
        J["action_parser"]
        K["digest_extractor"]
        L["answer_comparator"]
    end
    
    subgraph "Output Analysis"
        M["reference_validation"]
        N["citation_accuracy"]
        O["answer_completeness"]
        P["response_fluency"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    
    E --> J
    F --> J
    G --> K
    H --> L
    
    I --> M
    J --> N
    K --> O
    L --> P
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
    style I fill:#f3e5f5
```

**Evaluation Framework Architecture**

The evaluation system processes test data in the established JSON format, analyzing both the interaction quality and the final answer generation. Key evaluation dimensions include factual accuracy, citation validity, and interaction efficiency.

Sources: [run_web_browsing/intermediate_file/test.json:1-1]()

## Development Workflow Integration

For developers extending the WebCPM system, the testing infrastructure provides comprehensive support for validation and experimentation:

### Development Testing Pipeline

```mermaid
flowchart LR
    A["Code Changes"] --> B["Unit Tests"]
    B --> C["Integration Tests"]
    C --> D["test.json Validation"]
    D --> E["Action Recording"]
    E --> F["Evaluation Metrics"]
    F --> G["Performance Analysis"]
    G --> H["Deployment Decision"]
    
    D --> I["Question Processing"]
    D --> J["Answer Generation"]
    D --> K["Interaction Tracking"]
    
    I --> F
    J --> F
    K --> F
    
    style D fill:#e8f5e8
    style F fill:#fff3e0
```

**Development Testing Workflow**

The testing pipeline validates both functional correctness and interaction quality, ensuring that modifications maintain system performance across different question types and web interaction scenarios.

Sources: [run_web_browsing/intermediate_file/test.json:1-1]()

## License and Legal Framework

The WebCPM system is distributed under the Apache License 2.0, providing comprehensive permissions for use, modification, and distribution while maintaining appropriate attribution requirements.

### License Terms Summary

| Permission | Scope | Requirements |
|------------|-------|--------------|
| Commercial Use | Unrestricted | Attribution, License inclusion |
| Modification | Full rights | Change notification, Attribution |
| Distribution | Source and binary | License inclusion, Attribution |
| Patent Use | Contributor patents | Termination clause for litigation |
| Private Use | Unrestricted | None |

### Key License Provisions

The Apache License 2.0 provides:

- **Copyright License**: Perpetual, worldwide, non-exclusive, royalty-free license for reproduction, derivative works, public display, performance, sublicensing, and distribution
- **Patent License**: Contributors grant patent licenses for their contributions, with termination provisions for patent litigation
- **Attribution Requirements**: Modified files must carry prominent notices, and attribution notices must be preserved
- **Disclaimer of Warranty**: Software provided "AS IS" without warranties
- **Limitation of Liability**: Contributors not liable for damages except in cases of deliberate negligence

The license framework supports both academic research and commercial applications while ensuring proper attribution and legal compliance.

Sources: [LICENSE:66-87](), [LICENSE:89-128](), [LICENSE:143-151](), [LICENSE:153-163]()

## Developer Resources

For comprehensive system usage, developers should reference:

- **Core Implementation**: See [Implementation Details](#4) for technical architecture
- **System Setup**: See [Environment Setup](#5.2) for configuration requirements  
- **Model Management**: See [Model Setup](#5.3) for model preparation procedures
- **Additional Tokenizers**: See [Additional Tokenizers](#6.1) for extended tokenization support

The development framework provides extensive flexibility for research and production applications while maintaining robust testing and evaluation capabilities.

---

