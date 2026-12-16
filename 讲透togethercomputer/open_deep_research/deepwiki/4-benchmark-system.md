<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open_deep_research · page 4 Benchmark System · fetched 2026-12-02 -->

# Benchmark System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)

</details>



This documentation covers the benchmark system included in the Open Deep Research repository. The benchmark system is designed to evaluate and compare the performance of different Language Model (LLM) configurations and research agents across standardized datasets. For information about the core research system, see [System Architecture](#3).

## System Purpose

The benchmark system provides a structured framework to:

1. Evaluate various LLM configurations against research-oriented tasks
2. Compare performance of different agent implementations 
3. Generate standardized metrics for objective comparison
4. Support reproducible evaluations of research capabilities

## Benchmark System Architecture

The benchmark system consists of several core components that work together to execute tests and analyze results.

```mermaid
graph TD
    subgraph "benchmark_system"
        scoring["scoring.py<br>(Benchmark Runner)"]
        summary["summary.py<br>(Results Aggregator)"]
        
        subgraph "agent_configurations"
            base_llm_configs["benchmark_configs/base_llm_*.yaml<br>(LLM Model Configs)"]
            langchain_configs["benchmark_configs/langchain_*.yaml<br>(Research Agent Configs)"]
        end
        
        subgraph "baseline_implementations"
            baselines["baselines/*.py<br>(Reference Implementations)"]
        end
        
        datasets["Benchmark Datasets<br>(e.g., together-search-bench)"]
        
        base_llm_configs --> scoring
        langchain_configs --> scoring
        baselines --> scoring
        datasets --> scoring
        scoring --> results["Results Storage"]
        results --> summary
        summary --> metrics["Performance Metrics"]
    end
    
    subgraph "external_services"
        together_api["Together AI API<br>(LLM Access)"]
        tavily_api["Tavily Search API<br>(Information Retrieval)"]
    end
    
    scoring --> together_api
    scoring --> tavily_api
```

Sources: [benchmark/README.md:1-19]()

## Benchmark Workflow

The benchmark system follows a structured workflow from configuration to results analysis:

```mermaid
flowchart LR
    config["Load Agent Configuration<br>(YAML Config File)"] --> dataset["Load Benchmark Dataset<br>(e.g., together-search-bench)"]
    dataset --> parallel["Initialize Parallel Workers<br>(--max-workers)"]
    parallel --> process["Process Benchmark Examples<br>(scoring.py)"]
    process --> store["Store Individual Results"]
    store --> summarize["Aggregate Results<br>(summary.py)"]
    summarize --> metrics["Generate Performance Metrics"]
    
    subgraph "For Each Test Example"
        process --> call["Make API Calls<br>(LLM/Search)"]
        call --> evaluate["Evaluate Response Quality"]
        evaluate --> record["Record Metrics"]
    end
```

Sources: [benchmark/README.md:3-11]()

## Configuration Options

The benchmark system is highly configurable through command-line parameters and configuration files.

### Command-Line Options

| Option | Description | Example |
|--------|-------------|---------|
| `--datasets` | Benchmark dataset to use | `together-search-bench` |
| `--limit` | Number of examples to process | `100` |
| `--agent-config` | Path to LLM configuration file | `../configs/base_llm_config.yaml` |
| `--max-workers` | Number of parallel workers | `10` |

Sources: [benchmark/README.md:14-18]()

### Agent Configurations

The system supports different types of agent configurations:

1. **Base LLM Configurations** - Simple prompting of language models without complex agents
2. **LangChain Deep Researcher Configurations** - Research-oriented agents using the LangChain framework

```mermaid
classDiagram
    class BenchmarkConfig {
        model_name: String
        model_provider: String
        temperature: Float
        max_tokens: Integer
        agent_type: String
        prompt_template: String
    }
    
    class BaseLLMConfig {
        simple_prompt: Bool
        system_message: String
    }
    
    class LangchainConfig {
        use_planner: Bool
        use_search: Bool
        research_depth: Integer
        custom_instructions: String
    }
    
    BenchmarkConfig <|-- BaseLLMConfig
    BenchmarkConfig <|-- LangchainConfig
```

Sources: [benchmark/README.md:20]()

## Running Benchmarks

The benchmarking process involves two main steps: running the benchmark tests and summarizing the results.

### Execution Process

1. Set the Python path to include the source directory:
   ```bash
   export PYTHONPATH=$PYTHONPATH:$(pwd)/../src
   ```

2. Run the benchmark with desired configuration:
   ```bash
   python scoring.py --datasets together-search-bench --agent-config ../configs/base_llm_config.yaml --max-workers 10
   ```

3. Generate a summary of the results:
   ```bash
   python summary.py
   ```

Sources: [benchmark/README.md:3-11]()

### Special Considerations

When running benchmarks with LangChain's Open-Deep-Research, the system replaces standard instructions with research-oriented instructions to ensure appropriate behavior:

Original instructions containing phrases like "Rules: The answer is usually very short" are replaced with "You must perform in-depth research to answer the question".

This modification is necessary because the default instructions would otherwise cause the research planner to avoid generating detailed research reports.

Sources: [benchmark/README.md:20]()

## Results and Metrics

The benchmark system generates standardized metrics that allow for objective comparison between different configurations:

```mermaid
graph TD
    subgraph "benchmark_results"
        raw["Raw Response Data"]
        metrics["Performance Metrics"]
        comparisons["Cross-Configuration Comparisons"]
    end
    
    subgraph "metrics_categories"
        accuracy["Response Accuracy"]
        completeness["Information Completeness"]
        relevance["Information Relevance"]
        efficiency["Processing Efficiency"]
    end
    
    raw --> metrics
    metrics --> comparisons
    
    metrics --> accuracy
    metrics --> completeness
    metrics --> relevance
    metrics --> efficiency
```

Sources: [benchmark/README.md:10-11]()

## Integration with Core System

The benchmark system complements the core Open Deep Research system by providing quantitative evaluation capabilities:

```mermaid
graph TD
    subgraph "open_deep_research_ecosystem"
        core["Core Research System<br>(Research Pipeline)"]
        benchmark["Benchmark System<br>(Evaluation Framework)"]
        configs["Configuration Files<br>(YAML)"]
    end
    
    configs --> core
    configs --> benchmark
    
    subgraph "shared_components"
        llm_access["LLM API Integration"]
        search_access["Search API Integration"]
    end
    
    core --> llm_access
    core --> search_access
    benchmark --> llm_access
    benchmark --> search_access
    
    benchmark --> insights["Performance Insights"]
    insights --> core
```

Sources: [benchmark/README.md:1-20]()

## Summary

The benchmark system provides a comprehensive framework for evaluating LLM and agent performance on research tasks. Through standardized datasets, configurable agents, and structured evaluation metrics, it enables objective comparison between different approaches to deep research capabilities.

The system's modular design allows for testing various configurations while maintaining consistency in evaluation methodology, making it a valuable tool for ongoing development and optimization of research agents.

---

