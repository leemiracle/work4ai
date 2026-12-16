<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/examples/longer_text_example.md](docs/examples/longer_text_example.md)
- [docs/examples/medication_examples.md](docs/examples/medication_examples.md)
- [examples/notebooks/romeo_juliet_extraction.ipynb](examples/notebooks/romeo_juliet_extraction.ipynb)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level introduction to setting up LangExtract, configuring your environment, and running your first structured extraction task. LangExtract is a Python library designed to extract structured data from unstructured text using large language models while maintaining strict source grounding [README.md:35-38]().

For detailed installation options, environment variables, and advanced configuration, see [Installation and API Keys](#2.1). For a complete end-to-end tutorial, see [First Extraction Walkthrough](#2.2).

---

## 2.1 Installation and API Keys

LangExtract requires Python 3.10+ and can be installed directly from PyPI or from source [pyproject.toml:25](). Cloud-backed models require an API key, which can be provided via parameters, environment variables (`LANGEXTRACT_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`), or a `.env` file loaded via `python-dotenv` [pyproject.toml:42]().

For complete installation instructions, optional dependency extras (`openai`, `dev`, `test`, `notebook`), Docker configurations, and credential setup hierarchies, see [Installation and API Keys](#2.1).

**Diagram: Natural Language Config to Model Provider Routing**

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N1["User API Keys & Model Choice (Gemini, OpenAI, Ollama)"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        C1["factory.create_model() [langextract/factory.py]"]
        C2["GeminiLanguageModel [langextract/providers/gemini.py]"]
        C3["OpenAILanguageModel [langextract/providers/openai.py]"]
        C4["OllamaLanguageModel [langextract/providers/ollama.py]"]
        C1 --> C2
        C1 --> C3
        C1 --> C4
    end
    N1 --> C1
```

Sources: [pyproject.toml:25](), [pyproject.toml:42](), [pyproject.toml:94-97]()

---

## 2.2 First Extraction Walkthrough

Once installed, structured extraction is performed via the high-level `lx.extract()` entry point [langextract/extraction.py:45-75](). Users define extraction goals using natural language prompts and few-shot examples encapsulated in `ExampleData` [langextract/core/data.py:175-181](), then process inputs to yield grounded `AnnotatedDocument` results.

For a step-by-step walkthrough covering `ExampleData` creation, running extractions, saving results to JSONL, and rendering interactive HTML visualizations, see [First Extraction Walkthrough](#2.2).

**Diagram: Natural Language Input to Grounded Extraction Pipeline**

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N2["Unstructured Source Text & Few-Shot Examples"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        E1["lx.extract() [langextract/extraction.py:45-75]"]
        E2["annotation.Annotator [langextract/annotation.py]"]
        E3["resolver.Resolver [langextract/resolver.py]"]
        E4["AnnotatedDocument [langextract/core/data.py:165-172]"]
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    N2 --> E1
```

Sources: [langextract/extraction.py:45-75](), [langextract/core/data.py:165-181](), [README.md:61-125]()

---

