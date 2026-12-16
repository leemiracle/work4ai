<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 8 Developer's Guide · fetched 2026-11-12 -->

# Developer's Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide provides detailed technical information for developers who want to understand, modify, or contribute to the FinGPT codebase. It covers repository structure, development workflow, component architecture, and extension guidelines. 

For information about using FinGPT as an end user, see [Installation and Setup](#1.3). For specific components, refer to [FinGPT Sentiment Analysis](#3), [FinGPT Forecaster](#4), [Financial Report Analysis](#5), [FinGPT RAG](#6), or [FinGPT Benchmark](#7).

## Repository Structure

### Directory Organization

```mermaid
graph TD
    Root["Root Directory"] --> Setup["setup.py: Package configuration"]
    Root --> Requirements["requirements.txt: Primary dependencies"]
    Root --> License["LICENSE: MIT License"]
    Root --> Readme["README.md: Documentation"]
    Root --> Fingpt["fingpt/: Main code directory"]
    
    Fingpt --> SentimentDir["FinGPT_Sentiment_Analysis_v3/: Models and training"]
    Fingpt --> ForecasterDir["FinGPT_Forecaster/: Prediction system"]
    Fingpt --> RAGDir["FinGPT_RAG/: Retrieval augmentation"]
    Fingpt --> BenchmarkDir["FinGPT_Benchmark/: Evaluation framework"]
    Fingpt --> ReportsDir["FinancialReportAnalysis/: RAPTOR system"]
```

Sources: [README.md:75-102](), [setup.py:11-38]()

The repository follows a modular structure where each major functionality is contained in its own directory. The root directory contains configuration files, while the `fingpt/` directory holds all component implementations.

### Key Configuration Files

| File | Purpose |
|------|---------|
| `setup.py` | Python package configuration with metadata and dependencies |
| `requirements.txt` | Core dependencies (numpy, pandas, etc.) |
| `LICENSE` | MIT license governing usage and distribution |
| `README.md` | Project documentation and usage examples |

Sources: [setup.py:11-38](), [requirements.txt:1-10](), [LICENSE:1-21]()

## Development Environment Setup

### Prerequisites

- Python 3.6 or higher (3.8 recommended)
- Git version control
- CUDA-compatible GPU for training (not strictly required but highly recommended)
- For component-specific requirements, check the respective component directories

Sources: [setup.py:30-37](), [README.md:8]()

### Installation for Development

1. Clone the repository:
```bash
git clone https://github.com/AI4Finance-Foundation/FinGPT.git
cd FinGPT
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install in development mode:
```bash
pip install -e .
```

This installs FinGPT in editable mode, allowing code changes without reinstallation.

4. Install component-specific dependencies:
```bash
# For sentiment analysis
pip install transformers accelerate bitsandbytes datasets
# For forecaster
pip install torch pandas yfinance
```

Sources: [setup.py:11-37](), [requirements.txt:1-10]()

## Code Architecture

### FinGPT Layer Architecture

```mermaid
graph TD
    subgraph "FinGPT Framework Layers"
        DataSourceLayer["DataSourceLayer: Real-time collection"] --> 
        DataEngLayer["DataEngineering: Preprocessing"] -->
        LLMsLayer["LLMs: LoRA fine-tuning"] -->
        TaskLayer["Task: Benchmarking"] -->
        AppLayer["Application: User interfaces"]
    end
    
    subgraph "Code to Layer Mapping"
        DataCollectors["News API, Yahoo Finance"] -.-> DataSourceLayer
        Preprocessors["Tokenizers, Vectorizers"] -.-> DataEngLayer
        ModelAdapters["model_adapters.py"] -.-> LLMsLayer
        BenchmarkModule["benchmark.py"] -.-> TaskLayer
        UIComponents["gradio interfaces"] -.-> AppLayer
    end
```

Sources: [README.md:164-169](), [README.md:171-175]()

The five-layer architecture separates concerns from data acquisition to end-user applications, allowing modular development and optimization of each layer independently.

### Model Training Pipeline

```mermaid
flowchart TD
    subgraph "FinGPT Training Pipeline"
        DataCollection["data_collection.py: Raw data"] --> 
        Preprocessing["preprocessing.py: Clean text"] --> 
        Tokenization["tokenizer.py: Convert to tokens"] -->
        Instruction["instruction_template.py: Format prompts"] -->
        LoRATraining["train_lora.py: Fine-tuning"] -->
        Evaluation["evaluation.py: Performance metrics"] -->
        ModelExport["export_model.py: Save adapter weights"]
    end
    
    subgraph "Supporting Components"
        Config["config.py: Hyperparameters"] -.-> LoRATraining
        BaseModel["base_model_loader.py: Load foundation model"] -.-> LoRATraining
        PEFTLib["PEFT library functions"] -.-> LoRATraining
    end
```

Sources: [README.md:150-152](), [README.md:100-101]()

This pipeline represents the typical workflow for fine-tuning models in FinGPT. The Low-Rank Adaptation (LoRA) technique is central to the repository's approach as it enables efficient fine-tuning with minimal hardware requirements.

## Component Implementation Details

### FinGPT Sentiment Analysis (v3)

```mermaid
graph TD
    subgraph "SentimentAnalysis_Components"
        DataModule["data_module.py: Dataset handling"] -->
        ModelTraining["training_8bit/train_Llama2_13B.py: Main training script"]
        ModelTraining -->
        ModelInference["inference.py: Prediction logic"] -->
        BenchmarkEval["benchmark/benchmarks.py: Evaluation"]
        
        Tokenizer["tokenization_utils.py"] -.-> DataModule
        Config["training_config.py"] -.-> ModelTraining
        Quantization["quantization.py: 8-bit or 4-bit"] -.-> ModelTraining
    end
```

Sources: [README.md:75-102](), [README.md:87-91]()

The sentiment analysis component implements fine-tuned models for financial sentiment classification. It supports different model variants with performance optimizations:

- FinGPT v3.3: Llama2-13B base, optimized for RTX 3090 (8-bit precision)
- FinGPT v3.2: Llama2-7B base
- FinGPT v3.1: ChatGLM2-6B base

For 8-bit training, the system uses `bitsandbytes` library with LoRA adapters to make training possible on consumer GPUs.

Sources: [README.md:87-97]()

### FinGPT Forecaster

```mermaid
graph TD
    subgraph "Forecaster_Architecture"
        InputHandler["ticker_input.py: Symbol processing"] -->
        NewsRetriever["news_retriever.py: Historical news"] -->
        DataFormatter["data_formatter.py: Context preparation"] -->
        LLMPredictor["prediction_engine.py: LLM interface"] -->
        OutputFormatter["output_formatter.py: Result processing"]
    end
    
    subgraph "Data_Sources"
        YFinance["YFinance API"] -.-> NewsRetriever
        FinancialsAPI["Financials API"] -.-> DataFormatter
    end
    
    subgraph "Model_Components"
        Llama2Adapter["llama2_adapter.py"] -.-> LLMPredictor
        PromptTemplate["prompt_templates.py"] -.-> LLMPredictor
        LoRAWeights["fingpt-forecaster_dow30_llama2-7b_lora"] -.-> LLMPredictor
    end
```

Sources: [README.md:51-68](), [README.md:31-32]()

The Forecaster component predicts stock price movements by analyzing financial news and market data. It takes ticker symbols, date ranges, and configuration parameters as input and provides predictions with supporting analysis as output.

Key features include:
- Historical news retrieval for specified time periods
- Optional inclusion of financial fundamentals
- Structured prediction output with reasoning
- Support for Dow 30 companies with specialized model

Sources: [README.md:52-68]()

### FinGPT RAG System

```mermaid
graph TD
    subgraph "RAG_Implementation"
        Query["query_processor.py: Parse input"] -->
        Retriever["document_retriever.py: Find relevant docs"] -->
        ContextBuilder["context_builder.py: Prepare context"] -->
        Generator["llm_generator.py: Generate response"] -->
        ResponseProcessor["response_processor.py: Format output"]
    end
    
    subgraph "Knowledge_Base"
        Embeddings["embeddings_store.py"] -.-> Retriever
        VectorDB["vector_database.py"] -.-> Retriever
        DocumentStore["document_store.py"] -.-> Retriever
    end
    
    subgraph "LLM_Integration"
        ModelLoader["model_loader.py"] -.-> Generator
        PromptManager["prompt_manager.py"] -.-> Generator
    end
```

Sources: [README.md:177-181]()

The RAG system enhances LLM responses by retrieving relevant financial information before generation. This approach improves factual accuracy and up-to-date information in model outputs.

The implementation leverages vector databases for efficient similarity search of financial documents, news articles, and other reference materials.

### Benchmark Framework

```mermaid
graph TD
    subgraph "Benchmark_System"
        DataLoader["dataset_loader.py: Load financial datasets"] -->
        TaskFormatter["task_formatter.py: Format instructions"] -->
        ModelRunner["model_runner.py: Run inference"] -->
        MetricsCalculator["metrics_calculator.py: Compute scores"] -->
        ResultsAggregator["results_aggregator.py: Compile results"]
    end
    
    subgraph "Datasets"
        FPB["Financial Phrasebank"] -.-> DataLoader
        FiQA["FiQA-SA"] -.-> DataLoader
        TFNS["Twitter Financial News Sentiment"] -.-> DataLoader
        NWGI["News with GPT Instructions"] -.-> DataLoader
    end
    
    subgraph "Model_Registry"
        ModelRegistry["model_registry.py: Available models"] -.-> ModelRunner
        Llama2["llama2_adapter.py"] -.-> ModelRegistry
        Falcon["falcon_adapter.py"] -.-> ModelRegistry
        MPT["mpt_adapter.py"] -.-> ModelRegistry
        Bloom["bloom_adapter.py"] -.-> ModelRegistry
        ChatGLM2["chatglm2_adapter.py"] -.-> ModelRegistry
        Qwen["qwen_adapter.py"] -.-> ModelRegistry
    end
```

Sources: [README.md:109-138](), [README.md:211-217]()

The benchmark framework evaluates financial LLMs across multiple tasks and datasets. It standardizes the evaluation process with consistent metrics and allows fair comparison between models.

Key features:
- Support for multiple financial tasks (sentiment, relation extraction, etc.)
- Standardized instruction templates for each task
- Performance metrics calculation (F1, accuracy)
- Comparison of different base models and fine-tuning methods

Sources: [README.md:111-118](), [README.md:211-217]()

## Contributing to FinGPT

### Contribution Workflow

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a feature branch from `master`
4. Make changes following coding standards
5. Add tests for new functionality
6. Commit with descriptive messages
7. Push to your fork
8. Submit a pull request to the main repository

Sources: [README.md:219-221]()

### Code Style Guidelines

- Follow PEP 8 style guidelines for Python code
- Use meaningful variable and function names
- Add docstrings to all functions, classes, and modules
- Keep functions focused on a single responsibility
- Use type hints where appropriate

### Documentation Requirements

For new components or significant changes:
1. Update the component README with usage examples
2. Add docstrings to all public functions and classes
3. If adding a new model, include benchmark results
4. For major features, add a tutorial notebook

## Extending FinGPT

### Adding a New Base Model

To integrate a new base LLM into FinGPT:

1. Create an adapter class for the model that implements the standard interface
2. Add model configuration parameters
3. Implement LoRA fine-tuning support
4. Add the model to the benchmark framework
5. Document performance and resource requirements

Example adapter structure:
```python
class NewModelAdapter:
    def __init__(self, model_name, config):
        # Initialize model
        
    def prepare_for_training(self):
        # Setup for LoRA training
        
    def forward(self, inputs):
        # Model inference
        
    def save_adapter(self, path):
        # Save LoRA weights
```

Sources: [README.md:198-209](), [README.md:211-217]()

### Creating a New Task

To add a new financial NLP task:

1. Define the task specification and instruction templates
2. Prepare training and evaluation datasets
3. Implement evaluation metrics
4. Create fine-tuning script for the task
5. Add the task to the benchmark framework

Example instruction template structure:
```python
task_templates = {
    "new_task": {
        "instruction": "Perform financial task X on the following text: {input}",
        "input_formatter": lambda x: x["text"],
        "output_formatter": lambda x: process_output(x),
        "metrics": ["accuracy", "f1"]
    }
}
```

Sources: [README.md:121-137]()

### Implementing a Custom Application

To build a custom application using FinGPT components:

1. Select the appropriate FinGPT component(s)
2. Load the required model(s) and adapters
3. Implement the application-specific logic
4. Create an interface (API, web UI, etc.)
5. Document the application and its requirements

```python
# Example application structure
from fingpt.sentiment import SentimentAnalyzer
from fingpt.rag import RAGEnhancer

class FinancialAssistant:
    def __init__(self, sentiment_model, rag_config):
        self.sentiment_analyzer = SentimentAnalyzer(sentiment_model)
        self.rag_enhancer = RAGEnhancer(rag_config)
        
    def process_query(self, query):
        # Application logic
```

Sources: [README.md:51-68]()

## Testing and Optimization

### Benchmarking Models

All models should be evaluated using the FinGPT benchmark framework. The standard benchmark process includes:

1. Run the model on all standard datasets:
   - Financial Phrasebank (FPB)
   - FiQA Sentiment Analysis
   - Twitter Financial News Sentiment (TFNS)
   - News with GPT Instructions (NWGI)

2. Calculate and report performance metrics:
   - Weighted F1 score
   - Accuracy
   - Execution time
   - Resource usage

Sources: [README.md:85-97]()

### Resource Optimization

For efficient deployment on limited hardware:

1. Use 8-bit quantization for inference:
   ```python
   from bitsandbytes.nn import Linear8bitLt
   # Replace linear layers with 8-bit versions
   ```

2. Use LoRA adapters instead of full fine-tuning:
   ```python
   from peft import get_peft_model, LoraConfig
   config = LoraConfig(r=16, lora_alpha=32, target_modules=["q_proj", "v_proj"])
   model = get_peft_model(base_model, config)
   ```

3. Implement gradient checkpointing for training:
   ```python
   model.gradient_checkpointing_enable()
   ```

4. Use Flash Attention if available:
   ```python
   # Enable in model config
   config.use_flash_attention = True
   ```

Sources: [README.md:90-93]()

## Troubleshooting Common Issues

### Memory Errors During Training

If encountering CUDA out of memory errors:

1. Reduce batch size in training configuration
2. Implement gradient accumulation:
   ```python
   # In training loop
   loss = loss / gradient_accumulation_steps
   loss.backward()
   if (step + 1) % gradient_accumulation_steps == 0:
       optimizer.step()
       optimizer.zero_grad()
   ```
3. Use mixed precision training:
   ```python
   from torch.cuda.amp import autocast, GradScaler
   scaler = GradScaler()
   with autocast():
       outputs = model(inputs)
   ```
4. Try QLoRA (4-bit quantization with LoRA):
   ```python
   from peft import prepare_model_for_kbit_training
   model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
   ```

Sources: [README.md:90-91](), [README.md:92-93]()

### Model Performance Issues

If the model shows poor performance:

1. Check the instruction templates for consistency
2. Verify dataset quality and preprocessing
3. Adjust LoRA parameters (rank, alpha, dropout)
4. Try a different base model
5. Monitor training loss curves for signs of overfitting
6. Increase training data size or quality

## Conclusion

This developer's guide provides the technical foundation for understanding and extending the FinGPT codebase. By following the outlined architecture and best practices, developers can contribute effectively to the project or create custom applications using FinGPT components.

For implementation-specific details of each component, refer to the respective wiki pages and README files in the component directories.

---

