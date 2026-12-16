<!-- source: DeepWiki mcp.deepwiki.com · repo YILING0013/AI_NovelGenerator · page 7 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .github/CONTRIBUTING.md
- .github/ISSUE_TEMPLATE/code_issue.yml
- .github/ISSUE_TEMPLATE/opinion.yml
- LICENSE
- main.spec
- requirements.txt
- tooltips.py

</details>



This page provides comprehensive guidance for developers who want to set up their development environment, understand the codebase structure, and contribute to the AI Novel Generator project. For information about using the system as an end-user, see [Configuration](#6).

## Development Environment Setup

Setting up the development environment for AI Novel Generator requires installing Python and several dependencies for natural language processing, LLM integration, vector storage, and UI components.

### Prerequisites

- Python 3.8+
- Git
- A text editor or IDE (VSCode recommended)

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/YILING0013/AI_NovelGenerator.git
   cd AI_NovelGenerator
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # On Windows
   .venv\Scripts\activate
   # On macOS/Linux
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Dependencies Overview

The project requires several categories of dependencies:

| Category | Key Dependencies |
|----------|-----------------|
| Foundation | typing-extensions, setuptools, wheel |
| NLP | nltk, sentence-transformers, keybert |
| UI | customtkinter |
| Vector DB | chromadb |
| LangChain | langchain, langchain-core, langchain-openai, langchain-community |
| AI Models | openai, google-generativeai, azure-ai-inference |

Sources: [requirements.txt:1-71](), [main.spec:6-21]()

## Project Structure and Architecture

The AI Novel Generator uses a modular architecture with several distinct components that work together to generate novels.

### Development Architecture

```mermaid
flowchart TD
    subgraph "Development Components"
        DevEnv["Development Environment"]
        Testing["Testing Framework"]
        Building["Build System"]
        Packaging["Packaging"]
    end

    subgraph "Core System"
        NovelGen["Novel Generator Core"]
        LLMAdapt["LLM Adapters"]
        EmbedAdapt["Embedding Adapters"]
        VectorDB["Vector Database"]
        UI["User Interface"]
    end

    subgraph "Contribution Workflow"
        Issues["Issue Tracking"]
        PRs["Pull Requests"]
        CodeReview["Code Review"]
    end

    DevEnv --> NovelGen
    DevEnv --> LLMAdapt
    DevEnv --> EmbedAdapt
    DevEnv --> UI
    
    Building --> Packaging
    Packaging -- "PyInstaller" --> main.spec
    
    Issues --> PRs
    PRs --> CodeReview
    
    Testing -- "Validates" --> NovelGen
    Testing -- "Validates" --> LLMAdapt
    Testing -- "Validates" --> EmbedAdapt
    Testing -- "Validates" --> UI
```

Sources: [main.spec:1-72]()

### Extension Points

The system is designed to be extensible, particularly in the following areas:

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str) str
    }
    
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]) List[List[float]]
        +embed_query(query: str) List[float]
    }
    
    class LLMFactory {
        +create_llm_adapter(interface_format, params) BaseLLMAdapter
    }
    
    class EmbeddingFactory {
        +create_embedding_adapter(interface_format, params) BaseEmbeddingAdapter
    }
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- CustomAdapter
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- CustomEmbeddingAdapter
    
    LLMFactory --> BaseLLMAdapter: creates
    EmbeddingFactory --> BaseEmbeddingAdapter: creates
    
    note for CustomAdapter "Extension Point for New LLMs"
    note for CustomEmbeddingAdapter "Extension Point for New Embeddings"
```

Sources: Based on high-level system architecture diagrams

## Contribution Guidelines

The AI Novel Generator is an open-source project that welcomes contributions. The project follows specific guidelines for submitting issues and pull requests.

### Issue Reporting

There are two primary templates for creating issues:

1. **Code Issues**: For reporting bugs, runtime errors, or logical defects in the code.
   - Use the code issue template for compiler errors, runtime exceptions, or logical flaws.
   - Include reproduction steps, environment information, and relevant logs.

2. **Opinions/Enhancements**: For suggesting new features, optimizations, or improvements.
   - Use the opinion template for feature requests, refactoring suggestions, or performance enhancements.
   - Clearly explain why the feature is needed and provide references if available.

```mermaid
flowchart TD
    Issue["Need to Report Issue"]
    
    subgraph "Issue Type Decision"
        CodeIssue["Code Bug/Error?"]
        Enhancement["Feature/Enhancement?"]
    end
    
    subgraph "Code Issue Process"
        DescribeBug["Describe Bug"]
        ReproSteps["Reproduction Steps"]
        EnvInfo["Environment Info"]
        Logs["Error Logs"]
    end
    
    subgraph "Enhancement Process"
        DescribeFeature["Describe Feature"]
        JustifyNeed["Justify Need"]
        References["Add References"]
    end
    
    Issue --> CodeIssue
    Issue --> Enhancement
    
    CodeIssue -- "Yes" --> DescribeBug
    DescribeBug --> ReproSteps
    ReproSteps --> EnvInfo
    EnvInfo --> Logs
    
    Enhancement -- "Yes" --> DescribeFeature
    DescribeFeature --> JustifyNeed
    JustifyNeed --> References
```

Sources: [.github/CONTRIBUTING.md:7-21](), [.github/ISSUE_TEMPLATE/code_issue.yml:1-61](), [.github/ISSUE_TEMPLATE/opinion.yml:1-49]()

### Pull Request Process

When contributing code to the project, follow these steps:

1. **Fork the Repository**: Create your own fork to make your changes.
2. **Follow Code Style**: Maintain consistent coding style with the rest of the project.
3. **Update Documentation**: If your changes affect functionality, update relevant documentation.
4. **Describe Changes**: Provide a clear description of what your PR addresses.

All code contributions should adhere to the project's license (GNU Affero General Public License v3).

Sources: [.github/CONTRIBUTING.md:40-54](), [LICENSE:1-662]()

## Building and Packaging

The project uses PyInstaller to create standalone executables for distribution.

### Build Configuration

The main build configuration is defined in `main.spec`, which specifies:

- Hidden imports for dependencies
- Data files to include
- Binary dependencies
- Output executable name and properties

To build the application:

```bash
pyinstaller main.spec
```

This will create a distributable package in the `dist` directory that includes all necessary dependencies.

### Key Build Parameters

| Parameter | Purpose |
|-----------|---------|
| hiddenimports | Required Python modules that PyInstaller can't detect automatically |
| datas | Additional non-Python files to include |
| name | Output executable name (includes version number) |
| debug | Whether to include debug information |
| icon | Application icon file |

Sources: [main.spec:1-72]()

## Extending the System

The AI Novel Generator is designed to be extensible, particularly in its integration with different LLM and embedding models.

### Adding New LLM Adapters

To add support for a new language model:

1. Create a new adapter class that inherits from `BaseLLMAdapter`
2. Implement the required methods, especially `invoke()`
3. Register the adapter with the `LLMFactory`

### Adding New Embedding Adapters

Similarly, to add support for a new embedding model:

1. Create a new adapter class that inherits from `BaseEmbeddingAdapter`
2. Implement `embed_documents()` and `embed_query()` methods
3. Register the adapter with the `EmbeddingFactory`

### User Interface Enhancements

If modifying the UI, be aware of the tooltip system which provides guidance text for users. The tooltips are defined in `tooltips.py`.

Example tooltip format:
```python
"component_id": "Tooltip text explaining the component's purpose and usage."
```

Sources: [tooltips.py:1-37]()

## Development Best Practices

When developing for the AI Novel Generator, consider these best practices:

1. **Modular Design**: Keep components loosely coupled to maintain the system's extensibility.
2. **Error Handling**: Implement proper error handling, especially for LLM API calls which may fail.
3. **State Management**: Be careful with state management in the generation process to maintain consistency.
4. **Prompt Engineering**: When modifying prompt templates, test thoroughly to ensure they produce appropriate results.
5. **Resource Efficiency**: Pay attention to token usage and embedding storage efficiency.

## Troubleshooting Common Development Issues

| Issue | Possible Solution |
|-------|------------------|
| Dependencies not found | Ensure your virtual environment is activated and all dependencies are installed |
| UI not displaying correctly | Check CustomTkinter installation and version compatibility |
| LLM API errors | Verify API keys and network connectivity; check rate limits |
| Vector database issues | Check ChromaDB installation and permissions for the storage directory |
| Build errors | Ensure all hidden dependencies are included in the main.spec file |