<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 10 Evaluation and Quality Assurance · fetched 2026-11-19 -->

# Evaluation and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [all_rag_techniques/adaptive_retrieval.ipynb](all_rag_techniques/adaptive_retrieval.ipynb)
- [all_rag_techniques/contextual_compression.ipynb](all_rag_techniques/contextual_compression.ipynb)
- [evaluation/define_evaluation_metrics.ipynb](evaluation/define_evaluation_metrics.ipynb)
- [evaluation/evaluation_deep_eval.ipynb](evaluation/evaluation_deep_eval.ipynb)
- [evaluation/evaluation_grouse.ipynb](evaluation/evaluation_grouse.ipynb)
- [images/grouse.svg](images/grouse.svg)
- [images/substack_image.png](images/substack_image.png)

</details>



This document covers the comprehensive evaluation and quality assurance systems implemented in the RAG Techniques repository. It encompasses automated evaluation frameworks for assessing RAG system performance, testing infrastructure for code validation, and quality assurance guidelines for maintaining high standards across all implementations.

For information about specific RAG evaluation techniques and their implementations, see [GroUSE Evaluation Framework](#9.1). For details about contributing guidelines and development workflows, see [Contributing to RAG Techniques](#10).

## Evaluation Framework Architecture

The repository implements a multi-layered evaluation system that combines automated testing, specialized RAG evaluation metrics, and quality assurance processes to ensure reliability and effectiveness of all RAG techniques.

```mermaid
graph TB
    subgraph "Evaluation Systems"
        GROUSE["GroundedQAEvaluator"]
        DEEPEVAL["DeepEval Integration"]
        CUSTOM["Custom Evaluations"]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST["pytest Framework"]
        CONFTEST["conftest.py"]
        IMPORTS["test_imports.py"]
    end
    
    subgraph "Quality Assurance"
        CONTRIB["CONTRIBUTING.md"]
        CI["GitHub Actions"]
        STANDARDS["Code Standards"]
    end
    
    subgraph "RAG Techniques"
        NOTEBOOKS["Jupyter Notebooks"]
        SCRIPTS["Python Scripts"]
        HELPERS["helper_functions.py"]
    end
    
    GROUSE --> NOTEBOOKS
    GROUSE --> SCRIPTS
    PYTEST --> NOTEBOOKS
    PYTEST --> SCRIPTS
    CONFTEST --> PYTEST
    IMPORTS --> PYTEST
    CONTRIB --> STANDARDS
    CI --> PYTEST
    STANDARDS --> NOTEBOOKS
    STANDARDS --> SCRIPTS
```

**Sources:** [evaluation/evaluation_grouse.ipynb:1-784](), [tests/conftest.py:1-105](), [tests/test_imports.py:1-93](), [CONTRIBUTING.md:1-156]()

## GroUSE Evaluation Implementation

The GroUSE (Grounded Question Answering Evaluation) framework provides comprehensive assessment of RAG system outputs through six distinct metrics, implemented via the `GroundedQAEvaluator` class.

### Evaluation Metrics Flow

```mermaid
graph TD
    START["Input: Question + Answer + References"]
    
    subgraph "Primary Evaluations"
        RELEVANCY["AnswerRelevancyEvaluation"]
        COMPLETENESS["CompletenessEvaluation"]
        FAITHFULNESS["FaithfulnessEvaluation"]
        USEFULNESS["UsefulnessEvaluation"]
    end
    
    subgraph "Derived Metrics"
        POS_ACC["PositiveAcceptance"]
        NEG_REJ["NegativeRejection"]
    end
    
    subgraph "Decision Points"
        ADV_REF["adversarial_references_check"]
        ADV_ANS["adversarial_answer_check"]
        REL_INFO["related_information_check"]
    end
    
    START --> RELEVANCY
    START --> COMPLETENESS
    
    RELEVANCY --> ADV_ANS
    COMPLETENESS --> ADV_REF
    
    ADV_ANS --> FAITHFULNESS
    ADV_ANS --> USEFULNESS
    ADV_REF --> POS_ACC
    ADV_REF --> NEG_REJ
    
    USEFULNESS --> REL_INFO
    REL_INFO --> FAITHFULNESS
```

**Sources:** [evaluation/evaluation_grouse.ipynb:34-72](), [images/grouse.svg:1-6]()

### Core Evaluation Components

The GroUSE implementation utilizes several key classes and functions:

| Component | Purpose | Scale/Type |
|-----------|---------|------------|
| `GroundedQAEvaluator` | Main evaluation orchestrator | Class |
| `EvaluationSample` | Input data structure | Class |
| `answer_relevancy` | Relevance assessment | 1-5 scale |
| `completeness` | Information completeness | 1-5 scale |
| `faithfulness` | Factual accuracy | Binary (0/1) |
| `usefulness` | Additional info utility | Binary (0/1) |
| `positive_acceptance` | Response appropriateness | Percentage |
| `negative_rejection` | Refusal appropriateness | Percentage |

**Sources:** [evaluation/evaluation_grouse.ipynb:116-121](), [evaluation/evaluation_grouse.ipynb:195-212]()

### Custom Judge LLM Development

The framework supports creating custom evaluation models through prompt optimization and meta-evaluation:

```mermaid
graph LR
    subgraph "Prompt Templates"
        REL_PROMPT["relevancy_evaluation_prompt"]
        COMP_PROMPT["completeness_evaluation_prompt"]
        FAITH_PROMPT["faithfulness_evaluation_prompt"]
        USE_PROMPT["usefulness_evaluation_prompt"]
    end
    
    subgraph "Model Configuration"
        GPT4["GPT-4 (default)"]
        GPT4MINI["GPT-4o-mini (custom)"]
        CUSTOM_MODEL["Custom Model"]
    end
    
    subgraph "Meta-Evaluation"
        TRAIN_SET["GroUSE Training Set"]
        TEST_SET["GroUSE Test Set"]
        META_EVAL["meta_evaluate_pipeline"]
    end
    
    REL_PROMPT --> GPT4MINI
    COMP_PROMPT --> GPT4MINI
    FAITH_PROMPT --> GPT4MINI
    USE_PROMPT --> GPT4MINI
    
    GPT4MINI --> META_EVAL
    TRAIN_SET --> META_EVAL
    TEST_SET --> META_EVAL
```

**Sources:** [evaluation/evaluation_grouse.ipynb:401-649](), [evaluation/evaluation_grouse.ipynb:690-717]()

## Testing Infrastructure Implementation

The repository employs a comprehensive testing system built on pytest with specialized fixtures for RAG system validation.

### Test Configuration Architecture

```mermaid
graph TB
    subgraph "Pytest Configuration"
        CONFTEST["conftest.py"]
        FIXTURES["Test Fixtures"]
        OPTIONS["pytest_addoption"]
    end
    
    subgraph "Core Fixtures"
        LLM["llm() -> ChatOpenAI"]
        EMBEDDINGS["embeddings() -> OpenAIEmbeddings"]
        SPLITTER["text_splitter() -> CharacterTextSplitter"]
        VECTORSTORE["vector_store() -> FAISS"]
        RETRIEVER["retriever()"]
        PROMPT["basic_prompt() -> PromptTemplate"]
    end
    
    subgraph "Test Data"
        SAMPLE_TEXTS["sample_texts()"]
        NOTEBOOK_PATHS["notebook_paths()"]
        SCRIPT_PATHS["script_paths()"]
    end
    
    CONFTEST --> FIXTURES
    FIXTURES --> LLM
    FIXTURES --> EMBEDDINGS
    FIXTURES --> SPLITTER
    FIXTURES --> VECTORSTORE
    FIXTURES --> RETRIEVER
    FIXTURES --> PROMPT
    
    OPTIONS --> NOTEBOOK_PATHS
    OPTIONS --> SCRIPT_PATHS
    SAMPLE_TEXTS --> VECTORSTORE
```

**Sources:** [tests/conftest.py:53-105](), [tests/conftest.py:16-35](), [tests/conftest.py:37-51]()

### Import Validation System

The testing framework includes automated validation of import statements across all notebooks and scripts:

```mermaid
graph TD
    subgraph "Import Testing Functions"
        EXEC_NB["execute_imports_from_notebook"]
        EXEC_SCRIPT["execute_imports_from_script_files"]
        TEST_NB["test_notebook_imports"]
        TEST_SCRIPT["test_script_imports"]
    end
    
    subgraph "Validation Process"
        PATTERN["import_pattern (regex)"]
        NBFORMAT["nbformat.read"]
        FILE_CHECK["File existence & size validation"]
        EXEC["exec() statement execution"]
    end
    
    subgraph "Error Handling"
        ERROR_COLLECT["Error collection"]
        PYTEST_FAIL["pytest.fail()"]
        ERROR_MSG["Detailed error messages"]
    end
    
    TEST_NB --> EXEC_NB
    TEST_SCRIPT --> EXEC_SCRIPT
    
    EXEC_NB --> NBFORMAT
    EXEC_NB --> PATTERN
    EXEC_SCRIPT --> FILE_CHECK
    EXEC_SCRIPT --> PATTERN
    
    PATTERN --> EXEC
    EXEC --> ERROR_COLLECT
    ERROR_COLLECT --> PYTEST_FAIL
```

**Sources:** [tests/test_imports.py:8-41](), [tests/test_imports.py:42-71](), [tests/test_imports.py:73-93]()

## Quality Assurance Guidelines

The repository enforces comprehensive quality standards through structured guidelines and automated checks.

### Development Workflow Standards

| Requirement | Implementation | Validation |
|-------------|----------------|------------|
| **Fork and Branch** | Git workflow from `main` | Manual process |
| **Testing** | pytest execution | `test_imports.py` |
| **Style Adherence** | Coding conventions | Manual review |
| **Documentation** | Markdown standards | Contributing guidelines |
| **Import Validation** | All dependencies work | Automated testing |

**Sources:** [CONTRIBUTING.md:32-40](), [CONTRIBUTING.md:127-145]()

### Notebook Structure Requirements

```mermaid
graph TB
    subgraph "Required Structure"
        TITLE["Title and Overview"]
        EXPLANATION["Detailed Explanation"]
        VISUAL["Visual Representation (SVG)"]
        IMPLEMENTATION["Implementation"]
        EXAMPLE["Usage Example"]
        COMPARISON["Comparison with Basic RAG"]
        CONSIDERATIONS["Additional Considerations"]
        REFERENCES["References"]
    end
    
    subgraph "Visual Requirements"
        MERMAID["Mermaid syntax diagrams"]
        SVG_EXPORT["SVG export to images/"]
        MARKDOWN_DISPLAY["Markdown image display"]
    end
    
    subgraph "Code Requirements"
        CELL_DESCRIPTIONS["Markdown cell descriptions"]
        CLEAR_OUTPUTS["Clear unnecessary outputs"]
        CONSISTENT_FORMAT["Consistent formatting"]
        COMMENTS["Clear code comments"]
    end
    
    TITLE --> EXPLANATION
    EXPLANATION --> VISUAL
    VISUAL --> MERMAID
    MERMAID --> SVG_EXPORT
    SVG_EXPORT --> MARKDOWN_DISPLAY
    
    VISUAL --> IMPLEMENTATION
    IMPLEMENTATION --> CELL_DESCRIPTIONS
    IMPLEMENTATION --> CLEAR_OUTPUTS
    IMPLEMENTATION --> CONSISTENT_FORMAT
    IMPLEMENTATION --> COMMENTS
```

**Sources:** [CONTRIBUTING.md:94-126](), [CONTRIBUTING.md:102-115](), [CONTRIBUTING.md:127-145]()

### Repository Update Process

When adding new RAG techniques, contributors must follow a structured update process:

```mermaid
graph LR
    subgraph "File Creation"
        NOTEBOOK["Create notebook in all_rag_techniques/"]
        NAMING["Descriptive filename"]
    end
    
    subgraph "README Updates"
        LIST_UPDATE["Update techniques list"]
        TABLE_UPDATE["Update techniques table"]
        NUMBER_UPDATE["Update sequential numbering"]
    end
    
    subgraph "Validation"
        LINK_FORMAT["Colab link format validation"]
        CATEGORY_ASSIGN["Category assignment"]
        DESCRIPTION["Clear description"]
    end
    
    NOTEBOOK --> LIST_UPDATE
    NOTEBOOK --> TABLE_UPDATE
    
    LIST_UPDATE --> NUMBER_UPDATE
    TABLE_UPDATE --> NUMBER_UPDATE
    
    NUMBER_UPDATE --> LINK_FORMAT
    LINK_FORMAT --> CATEGORY_ASSIGN
    CATEGORY_ASSIGN --> DESCRIPTION
```

**Sources:** [CONTRIBUTING.md:41-93](), [CONTRIBUTING.md:46-74]()

## Continuous Integration Integration

The evaluation and quality assurance systems integrate with GitHub Actions for automated validation:

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        GITHUB_ACTIONS[".github/workflows/"]
        PULL_REQUEST["Pull Request Triggers"]
        AUTO_TEST["Automated Testing"]
    end
    
    subgraph "Test Execution"
        IMPORT_TESTS["Import Validation"]
        PYTEST_RUN["pytest Execution"]
        ERROR_REPORT["Error Reporting"]
    end
    
    subgraph "Quality Gates"
        ALL_IMPORTS["All imports successful"]
        NO_ERRORS["No test failures"]
        MERGE_READY["Merge approval"]
    end
    
    PULL_REQUEST --> AUTO_TEST
    AUTO_TEST --> IMPORT_TESTS
    IMPORT_TESTS --> PYTEST_RUN
    PYTEST_RUN --> ERROR_REPORT
    
    ERROR_REPORT --> ALL_IMPORTS
    ALL_IMPORTS --> NO_ERRORS
    NO_ERRORS --> MERGE_READY
```

**Sources:** [CONTRIBUTING.md:34-38](), [.gitignore:18-21]()

## Integration with External Services

The evaluation framework integrates with multiple external services for comprehensive assessment:

```mermaid
graph TB
    subgraph "LLM Providers"
        OPENAI["OpenAI API (GPT-4)"]
        ANTHROPIC["Anthropic (Claude)"]
        GROQ["Groq (Fast Inference)"]
    end
    
    subgraph "Evaluation Services"
        GROUSE_EVAL["GroUSE Framework"]
        DEEPEVAL["DeepEval Integration"]
        CUSTOM_METRICS["Custom Metric Implementations"]
    end
    
    subgraph "Testing Infrastructure"
        FAISS_TEST["FAISS Vector Store"]
        OPENAI_EMBED["OpenAI Embeddings"]
        LANGCHAIN_TEST["LangChain Components"]
    end
    
    OPENAI --> GROUSE_EVAL
    OPENAI --> OPENAI_EMBED
    ANTHROPIC --> CUSTOM_METRICS
    GROQ --> CUSTOM_METRICS
    
    GROUSE_EVAL --> DEEPEVAL
    OPENAI_EMBED --> FAISS_TEST
    FAISS_TEST --> LANGCHAIN_TEST
```

**Sources:** [tests/conftest.py:4-8](), [evaluation/evaluation_grouse.ipynb:112-121](), [evaluation/evaluation_grouse.ipynb:159-160]()

---

