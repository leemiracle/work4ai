<!-- source: DeepWiki mcp.deepwiki.com · repo patchy631/ai-engineering-hub · page 3 Model Comparison and Evaluation · fetched 2026-11-19 -->

# Model Comparison and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-model-comparison/.env.example](code-model-comparison/.env.example)
- [code-model-comparison/app.py](code-model-comparison/app.py)
- [code-model-comparison/code_evaluation_opik.py](code-model-comparison/code_evaluation_opik.py)
- [code-model-comparison/code_ingestion.py](code-model-comparison/code_ingestion.py)
- [code-model-comparison/model_service.py](code-model-comparison/model_service.py)
- [code-model-comparison/pyproject.toml](code-model-comparison/pyproject.toml)
- [code-model-comparison/uv.lock](code-model-comparison/uv.lock)
- [gpt-oss-vs-qwen3/app.py](gpt-oss-vs-qwen3/app.py)
- [gpt-oss-vs-qwen3/code_evaluation_opik.py](gpt-oss-vs-qwen3/code_evaluation_opik.py)
- [gpt-oss-vs-qwen3/model_service.py](gpt-oss-vs-qwen3/model_service.py)
- [gpt-oss-vs-qwen3/pyproject.toml](gpt-oss-vs-qwen3/pyproject.toml)
- [gpt-oss-vs-qwen3/test_system.py](gpt-oss-vs-qwen3/test_system.py)
- [gpt-oss-vs-qwen3/uv.lock](gpt-oss-vs-qwen3/uv.lock)

</details>



This document covers the model comparison and evaluation systems within the AI Engineering Hub repository. These systems provide interactive interfaces and automated evaluation frameworks for comparing different AI models across reasoning tasks and code generation capabilities.

The repository includes two primary comparison systems: GPT-OSS vs Qwen3 reasoning comparison and multi-model code generation comparison with GitHub repository context.

## Overview of Model Comparison Systems

The AI Engineering Hub includes specialized model comparison systems designed to benchmark and analyze the performance of language models across different domains:

1. **Reasoning Model Comparison** - Side-by-side comparison of reasoning capabilities between models
2. **Code Generation Model Comparison** - Evaluation of code generation quality with repository context
3. **Interactive Evaluation** - Real-time evaluation using Opik framework with detailed metrics
4. **Thinking Process Visualization** - Display of model reasoning chains and thought processes

### Model Comparison Architecture

```mermaid
graph TB
    subgraph "Model Comparison Systems"
        direction TB
        
        ReasoningComp["gpt-oss-vs-qwen3"]
        CodeComp["code-model-comparison"]
        
        subgraph "GPT-OSS vs Qwen3 System"
            ReasoningApp["app.py"]
            ReasoningModels["model_service.py"]
            ReasoningEval["code_evaluation_opik.py"]
        end
        
        subgraph "Code Generation System"
            CodeApp["app.py"]
            CodeModels["model_service.py"]  
            CodeIngestion["code_ingestion.py"]
            CodeEval["code_evaluation_opik.py"]
        end
        
        subgraph "External Services"
            OpenRouter["OpenRouter API"]
            OpikFramework["Opik Framework"]
            GitIngest["GitIngest"]
        end
        
        ReasoningComp --> ReasoningApp
        ReasoningComp --> ReasoningModels
        ReasoningComp --> ReasoningEval
        
        CodeComp --> CodeApp
        CodeComp --> CodeModels
        CodeComp --> CodeIngestion
        CodeComp --> CodeEval
        
        ReasoningModels --> OpenRouter
        CodeModels --> OpenRouter
        CodeIngestion --> GitIngest
        ReasoningEval --> OpikFramework
        CodeEval --> OpikFramework
    end
```

Sources:
- [gpt-oss-vs-qwen3/app.py]()
- [gpt-oss-vs-qwen3/model_service.py]()
- [code-model-comparison/app.py]()
- [code-model-comparison/model_service.py]()

## Core Evaluation Components

The evaluation systems are built around several key components that work together to provide comprehensive assessment of model performance across reasoning and code generation tasks.

### Opik Integration for Evaluation

Both comparison systems leverage the Opik framework for tracking and assessing LLM performance. Opik provides structured evaluation with detailed metrics and reasoning analysis.

### Evaluation Metrics

The evaluation systems use specialized metrics tailored to their respective domains:

#### Reasoning Evaluation Metrics

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Logical Reasoning | Assesses coherence and validity of logical steps | `logical_reasoning_metric` in `GEval` |
| Factual Accuracy | Evaluates correctness of factual claims | `factual_accuracy_metric` in `GEval` |
| Coherence | Measures structure and clarity of response | `coherence_metric` in `GEval` |
| Depth of Analysis | Assesses thoroughness and insight | `depth_of_analysis_metric` in `GEval` |

#### Code Generation Evaluation Metrics

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Correctness | Functional correctness and completeness | `correctness_metric` in `GEval` |
| Readability | Code formatting, naming, and documentation | `readability_metric` in `GEval` |
| Best Practices | Error handling, security, and modularity | `best_practices_metric` in `GEval` |

Sources:
- [gpt-oss-vs-qwen3/code_evaluation_opik.py:44-70]()
- [code-model-comparison/code_evaluation_opik.py:44-63]()

## GPT-OSS vs Qwen3 Reasoning Comparison

This system provides a comprehensive framework for comparing reasoning capabilities between GPT-OSS and Qwen3 models. The evaluation uses OpenRouter for model access and includes thinking process visualization.

### System Architecture and Components

GPT-OSS vs Qwen3 Reasoning System Architecture

```mermaid
graph TD
    subgraph "gpt-oss-vs-qwen3 System"
        StreamlitApp["app.py (Streamlit Interface)"]
        ModelService["model_service.py"]
        EvaluationService["code_evaluation_opik.py"]
        
        subgraph "Available Models"
            GPToss20B["GPT-oss-20B"]
            Qwen3Thinking["Qwen3-Thinking"] 
            GPToss120B["GPT-oss-120B"]
        end
        
        subgraph "Core Functions"
            GetModelResponse["get_model_response_async()"]
            GetParallelResponses["get_parallel_responses()"]
            EvaluateReasoning["evaluate_reasoning()"]
        end
        
        subgraph "External Services"
            OpenRouterAPI["OpenRouter API"]
            OpikGEval["Opik GEval Framework"]
        end
        
        StreamlitApp --> ModelService
        StreamlitApp --> EvaluationService
        
        ModelService --> GetModelResponse
        ModelService --> GetParallelResponses
        ModelService --> OpenRouterAPI
        
        EvaluationService --> EvaluateReasoning
        EvaluationService --> OpikGEval
        
        GetModelResponse --> GPToss20B
        GetModelResponse --> Qwen3Thinking
        GetModelResponse --> GPToss120B
    end
```

Sources:
- [gpt-oss-vs-qwen3/app.py:6-8]()
- [gpt-oss-vs-qwen3/model_service.py:7-11]()
- [gpt-oss-vs-qwen3/code_evaluation_opik.py:4]()

### Implementation Details

The GPT-OSS vs Qwen3 reasoning comparison system includes the following components:

1. **Available Models**: The system supports multiple reasoning models through OpenRouter:
   ```python
   AVAILABLE_MODELS = {
       "GPT-oss-20B": "openrouter/openai/gpt-oss-20b",
       "Qwen3-Thinking": "openrouter/qwen/qwen3-235b-a22b-thinking-2507", 
       "GPT-oss-120B": "openrouter/openai/gpt-oss-120b",
   }
   ```

2. **Core Functions**:
   - `get_model_response_async()`: Handles asynchronous model requests with reasoning tokens
   - `get_parallel_responses()`: Enables side-by-side comparison of two models
   - `evaluate_reasoning()`: Implements comprehensive reasoning evaluation

3. **Reasoning Token Support**: The system extracts and displays thinking processes:
   - Reasoning content extraction from model responses
   - Expandable thinking process display in Streamlit interface
   - Support for high-effort reasoning through API parameters

4. **Evaluation Metrics**: Four-dimensional reasoning assessment:
   - Logical reasoning consistency and validity
   - Factual accuracy of claims and information
   - Coherence of structure and clarity
   - Depth of analysis and thoroughness

Sources:
- [gpt-oss-vs-qwen3/model_service.py:7-11]()
- [gpt-oss-vs-qwen3/model_service.py:14-61]()
- [gpt-oss-vs-qwen3/model_service.py:63-72]()
- [gpt-oss-vs-qwen3/code_evaluation_opik.py:4-32]()

## Code Generation Model Comparison

This system provides a comprehensive framework for comparing code generation capabilities across multiple models with GitHub repository context ingestion and detailed evaluation metrics.

### Code Generation System Architecture

Code Generation Model Comparison System

```mermaid
graph TD
    subgraph "code-model-comparison System"
        StreamlitApp["app.py (Streamlit Interface)"]
        ModelService["model_service.py"] 
        CodeIngestion["code_ingestion.py"]
        CodeEvaluation["code_evaluation_opik.py"]
        
        subgraph "Available Models"
            ClaudeSonnet4["Claude Sonnet 4"]
            Qwen3Coder["Qwen3-Coder"]
            Gemini25Flash["Gemini 2.5 Flash"]
            GPT41["GPT-4.1"]
        end
        
        subgraph "Core Functions"
            GetModelResponseAsync["get_model_response_async()"]
            GetParallelResponses["get_parallel_responses()"] 
            IngestGitHubRepo["ingest_github_repo()"]
            EvaluateCode["evaluate_code()"]
        end
        
        subgraph "External Services"
            OpenRouterAPI["OpenRouter API"]
            GitIngestAPI["GitIngest API"]
            OpikGEval["Opik GEval Framework"]
        end
        
        StreamlitApp --> ModelService
        StreamlitApp --> CodeIngestion
        StreamlitApp --> CodeEvaluation
        
        ModelService --> GetModelResponseAsync
        ModelService --> GetParallelResponses
        ModelService --> OpenRouterAPI
        
        CodeIngestion --> IngestGitHubRepo
        CodeIngestion --> GitIngestAPI
        
        CodeEvaluation --> EvaluateCode
        CodeEvaluation --> OpikGEval
        
        GetModelResponseAsync --> ClaudeSonnet4
        GetModelResponseAsync --> Qwen3Coder
        GetModelResponseAsync --> Gemini25Flash
        GetModelResponseAsync --> GPT41
    end
```

Sources:
- [code-model-comparison/app.py:6-8]()
- [code-model-comparison/model_service.py:8-13]()
- [code-model-comparison/code_ingestion.py:4]()
- [code-model-comparison/code_evaluation_opik.py:4]()

### Implementation Details

The code generation comparison system includes the following components:

1. **Available Models**: The system supports multiple code generation models:
   ```python
   AVAILABLE_MODELS = {
       "Claude Sonnet 4": "openrouter/anthropic/claude-sonnet-4",
       "Qwen3-Coder": "openrouter/qwen/qwen3-coder", 
       "Gemini 2.5 Flash": "openrouter/google/gemini-2.5-flash",
       "GPT-4.1": "openrouter/openai/gpt-4.1",
   }
   ```

2. **GitHub Repository Integration**: Automated context ingestion:
   - `ingest_github_repo()`: Processes GitHub repositories using GitIngest
   - Repository structure and content analysis
   - Context preparation for code generation prompts

3. **Code Generation Process**:
   - Repository context injection into prompts
   - Adherence to existing code patterns and conventions
   - Parallel streaming responses from multiple models
   - Real-time code display with syntax highlighting

4. **Evaluation Framework**: Three-dimensional code assessment:
   - **Correctness**: Functional accuracy and completeness
   - **Readability**: Naming conventions, formatting, documentation
   - **Best Practices**: Error handling, security, efficiency, modularity

Sources:
- [code-model-comparison/model_service.py:8-13]()
- [code-model-comparison/code_ingestion.py:4-24]()
- [code-model-comparison/model_service.py:16-76]()
- [code-model-comparison/code_evaluation_opik.py:4-32]()

## Evaluation Process and Usage

### Setting Up an Evaluation

To set up an evaluation, follow these general steps:

1. Configure the evaluation environment:
   ```python
   import opik
   opik.configure(use_local=False)
   ```

2. Load the appropriate models:
   ```python
   # For Llama-4 vs DeepSeek-R1 evaluation
   workflow = RAGWorkflow(llm_choice="Llama 4")
   # Or for Simple RAG workflow
   workflow = RAGWorkflow(model_name="llama3.2")
   ```

3. Set up LlamaIndex callback handlers for tracing:
   ```python
   from opik.integrations.llama_index import LlamaIndexCallbackHandler
   opik_callback_handler = LlamaIndexCallbackHandler()
   Settings.callback_manager = CallbackManager([opik_callback_handler])
   ```

4. Ingest documents for the evaluation:
   ```python
   await workflow.ingest_documents("./data")
   ```

5. Run queries and evaluate results:
   ```python
   result = await workflow.query("How was DeepSeekR1 trained?")
   ```

Sources:
- [llama-4_vs_deepseek-r1/evaluation.ipynb:18-19]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:91-102]
- [simple-rag-workflow/workflow.ipynb:127-128]

### Running a Full Evaluation

For comprehensive evaluation with metrics:

1. Create or obtain an evaluation dataset:
   ```python
   client = Opik()
   dataset = client.get_or_create_dataset(name="Test dataset")
   ```

2. Define the evaluation task:
   ```python
   @track
   def my_llm_application(input: str) -> str:
       response = query_engine.query(input)
       return str(response)
   
   def evaluation_task(x):
       return {
           "output": my_llm_application(x['input'])
       }
   ```

3. Configure evaluation metrics:
   ```python
   hallucination_metric = Hallucination()
   answer_relevance_metric = AnswerRelevance()
   context_precision_metric = ContextPrecision()
   context_recall_metric = ContextRecall()
   ```

4. Run the evaluation:
   ```python
   evaluation = evaluate(
       dataset=dataset,
       task=evaluation_task,
       experiment_name=model_name,
       scoring_metrics=[hallucination_metric, answer_relevance_metric, 
                       context_precision_metric, context_recall_metric],
       experiment_config={
           "model": "gpt-3.5-turbo"
       }
   )
   ```

Sources:
- [llama-4_vs_deepseek-r1/evaluation.ipynb:160-164]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:213-224]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:232-243]

## Extending the Evaluation Systems

The evaluation systems are designed to be extensible, allowing for:

1. **Adding New Models**:
   - Update the model mapping dictionaries
   - Implement provider-specific adapters if needed

2. **Customizing Evaluation Metrics**:
   - Create new metric classes that extend Opik's base metrics
   - Register custom metrics with the evaluation framework

3. **Creating New Evaluation Workflows**:
   - Extend the RAGWorkflow class
   - Implement custom steps for specialized evaluation needs

4. **Adding New Datasets**:
   - Prepare datasets in the question-answer-context format
   - Load datasets into Opik or use custom loaders

Sources:
- [llama-4_vs_deepseek-r1/workflow.py:12-15]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:232-243]

## Conclusion

The evaluation systems in the AI Engineering Hub provide robust frameworks for assessing and comparing LLM and RAG system performance. By standardizing evaluation methodologies and metrics, these systems enable consistent benchmarking and analysis across different models and implementations. The modular design allows for easy extension and customization to meet specific evaluation needs.

---

