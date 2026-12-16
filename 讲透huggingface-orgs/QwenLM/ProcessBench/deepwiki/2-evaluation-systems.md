<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ProcessBench · page 2 Evaluation Systems · fetched 2026-11-18 -->

# Evaluation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/run_eval.py](code/run_eval.py)
- [code/run_eval_prm_rlhflow.py](code/run_eval_prm_rlhflow.py)

</details>



ProcessBench provides two distinct evaluation approaches for assessing mathematical reasoning capabilities: general LLM evaluation and specialized Process Reward Model (PRM) evaluation. This document covers the architecture, implementation, and usage patterns of both evaluation systems.

For detailed implementation specifics of individual evaluation methods, see [General LLM Evaluation](#2.1) and [Process Reward Model Evaluation](#2.2). For information about prompt templates used by these systems, see [Prompt Templates](#3).

## System Architecture

ProcessBench implements two complementary evaluation paradigms that address different aspects of mathematical reasoning assessment:

```mermaid
flowchart TB
    subgraph ProcessBench["ProcessBench Dataset"]
        DS[("Qwen/ProcessBench<br/>4 configs:<br/>gsm8k, math,<br/>olympiadbench, omnimath")]
        SCHEMA["Data Schema:<br/>id, generator, problem,<br/>steps, final_answer_correct, label"]
    end
    
    subgraph EvalChoice["Evaluation System Selection"]
        CHOICE{"Evaluation Approach"}
    end
    
    subgraph GeneralEval["General LLM Evaluation"]
        RUN_EVAL["run_eval.py"]
        VLLM_DIRECT["vLLM Direct Loading<br/>LLM(model_path)"]
        CRITIQUE_TEMPLATE["critique_template.txt"]
        EXTRACT_ANSWER["extract_answer()<br/>\\boxed{} pattern"]
        VOTING["Optional Voting<br/>Counter.most_common()"]
    end
    
    subgraph PRMEval["Process Reward Model Evaluation"]
        RUN_PRM["run_eval_prm_rlhflow.py"]
        OPENAI_CLIENT["OpenAI Client<br/>localhost:8000/v1"]
        STEP_BY_STEP["Step-by-step Processing<br/>single_process()"]
        BINARY_JUDGMENT["Binary +/- Judgment<br/>max_tokens=1"]
        EARLY_EXIT["Early Exit Logic<br/>Return step index"]
    end
    
    subgraph Output["Output Generation"]
        JSONL_FILES["{config}_error.jsonl<br/>{config}_correct.jsonl"]
        METRICS["Accuracy Metrics<br/>acc1, acc2, f1"]
    end
    
    DS --> SCHEMA
    SCHEMA --> CHOICE
    
    CHOICE -->|"Holistic Assessment"| RUN_EVAL
    CHOICE -->|"Process Assessment"| RUN_PRM
    
    RUN_EVAL --> VLLM_DIRECT
    RUN_EVAL --> CRITIQUE_TEMPLATE
    VLLM_DIRECT --> EXTRACT_ANSWER
    EXTRACT_ANSWER --> VOTING
    
    RUN_PRM --> OPENAI_CLIENT
    RUN_PRM --> STEP_BY_STEP
    STEP_BY_STEP --> BINARY_JUDGMENT
    BINARY_JUDGMENT --> EARLY_EXIT
    
    VOTING --> JSONL_FILES
    EARLY_EXIT --> JSONL_FILES
    JSONL_FILES --> METRICS
```

**Evaluation System Architecture Overview**
This diagram shows the two primary evaluation paths available in ProcessBench, each designed for different assessment objectives and model types.

*Sources: code/run_eval.py:1-135, code/run_eval_prm_rlhflow.py:1-86*

## Evaluation Approach Comparison

The two evaluation systems serve complementary purposes in mathematical reasoning assessment:

| Aspect | General LLM Evaluation | PRM Evaluation |
|--------|----------------------|----------------|
| **Primary Script** | `run_eval.py` | `run_eval_prm_rlhflow.py` |
| **Assessment Focus** | Holistic solution critique | Step-by-step process validation |
| **Model Requirements** | General instruction-following LLMs | Specialized Process Reward Models |
| **Inference Method** | Direct vLLM loading | vLLM server via OpenAI API |
| **Input Processing** | Complete solution as tagged paragraphs | Individual steps sequentially |
| **Output Format** | Generated critique text | Binary judgment (+/-) |
| **Answer Extraction** | `extract_answer()` with `\\boxed{}` pattern | Step index where error occurs |
| **Voting Support** | Yes, with `Counter.most_common()` | No (deterministic step evaluation) |
| **Parallelization** | Built into vLLM batch processing | `multiprocessing.Pool(32)` |
| **Early Termination** | No | Yes (stops at first negative judgment) |

*Sources: code/run_eval.py:40-41, code/run_eval_prm_rlhflow.py:50-54*

## Data Flow Architecture

```mermaid
flowchart LR
    subgraph Input["Input Data Processing"]
        LOAD_DS["load_dataset('Qwen/ProcessBench')"]
        PROBLEM["problem field"]
        STEPS["steps field"]
        LABEL["label field (-1 or step_index)"]
    end
    
    subgraph GeneralPath["General LLM Path"]
        PREPARE_INPUT["prepare_input_boxed()<br/>Tagged paragraphs"]
        APPLY_TEMPLATE["apply_chat_template()<br/>critique_template.txt"]
        VLLM_GENERATE["llm.generate()<br/>SamplingParams"]
        EXTRACT["extract_answer()<br/>re.findall(boxed_pattern)"]
    end
    
    subgraph PRMPath["PRM Path"]
        SINGLE_PROCESS["single_process()<br/>Iterative steps"]
        CHAT_COMPLETION["client.chat.completions.create<br/>max_tokens=1"]
        JUDGMENT_CHECK["judgment.startswith('+')<br/>Binary validation"]
        RETURN_INDEX["Return step_index or -1"]
    end
    
    subgraph OutputProcessing["Output Processing"]
        SPLIT_DATA["Split by label:<br/>error_data (label != -1)<br/>correct_data (label == -1)"]
        CALC_METRICS["Calculate metrics:<br/>acc1, acc2, f1"]
        WRITE_JSONL["Write JSONL files:<br/>{config}_error.jsonl<br/>{config}_correct.jsonl"]
    end
    
    LOAD_DS --> PROBLEM
    LOAD_DS --> STEPS  
    LOAD_DS --> LABEL
    
    PROBLEM --> PREPARE_INPUT
    STEPS --> PREPARE_INPUT
    PREPARE_INPUT --> APPLY_TEMPLATE
    APPLY_TEMPLATE --> VLLM_GENERATE
    VLLM_GENERATE --> EXTRACT
    
    PROBLEM --> SINGLE_PROCESS
    STEPS --> SINGLE_PROCESS
    SINGLE_PROCESS --> CHAT_COMPLETION
    CHAT_COMPLETION --> JUDGMENT_CHECK
    JUDGMENT_CHECK --> RETURN_INDEX
    
    EXTRACT --> SPLIT_DATA
    RETURN_INDEX --> SPLIT_DATA
    SPLIT_DATA --> CALC_METRICS
    SPLIT_DATA --> WRITE_JSONL
```

**Data Flow Through Evaluation Systems**
This diagram illustrates how input data is processed differently by each evaluation approach, from dataset loading through final output generation.

*Sources: code/run_eval.py:23-32, code/run_eval.py:79-81, code/run_eval_prm_rlhflow.py:35-54, code/run_eval_prm_rlhflow.py:70-82*

## Model Integration Patterns

```mermaid
flowchart TB
    subgraph ModelTypes["Model Type Requirements"]
        GENERAL_MODELS["General LLMs<br/>Qwen2.5-72B-Instruct<br/>QwQ models<br/>Qwen2.5-Math models"]
        PRM_MODELS["Process Reward Models<br/>RLHFlow/Llama3.1-8B-PRM-Mistral-Data<br/>Specialized binary classifiers"]
    end
    
    subgraph InferenceSetup["Inference Configuration"]
        VLLM_DIRECT["vLLM Direct<br/>LLM(model_path)<br/>tensor_parallel_size<br/>enable_prefix_caching"]
        VLLM_SERVER["vLLM Server<br/>vllm serve<br/>--port 8000<br/>--tensor-parallel-size 8"]
    end
    
    subgraph SamplingConfig["Sampling Parameters"]
        DETERMINISTIC["Deterministic<br/>temperature=0<br/>seed=42"]
        VOTING_PARAMS["Voting Mode<br/>temperature=0.7/1.0<br/>n=args.voting_n<br/>top_p=0.8/0.9"]
        PRM_PARAMS["PRM Specific<br/>temperature=0<br/>max_tokens=1<br/>Single token output"]
    end
    
    GENERAL_MODELS --> VLLM_DIRECT
    PRM_MODELS --> VLLM_SERVER
    
    VLLM_DIRECT --> DETERMINISTIC
    VLLM_DIRECT --> VOTING_PARAMS
    VLLM_SERVER --> PRM_PARAMS
```

**Model Integration Architecture**
This diagram shows how different model types are integrated with their corresponding inference configurations and sampling parameters.

*Sources: code/run_eval.py:50-67, code/run_eval_prm_rlhflow.py:29-32, code/run_eval_prm_rlhflow.py:43-49*

## Output Format and Metrics

Both evaluation systems produce standardized output formats that enable consistent comparison and analysis:

### Common Output Structure
- **Error Data**: Examples where `label != -1` (contains process errors)
- **Correct Data**: Examples where `label == -1` (no process errors)
- **File Format**: JSONL with separate files for error and correct cases
- **Metrics**: `acc1` (error accuracy), `acc2` (correct accuracy), `f1` (harmonic mean)

### System-Specific Fields

**General LLM Evaluation Output:**
```json
{
  "generated_critique": "...",
  "prediction": 2,
  "match": true
}
```

**PRM Evaluation Output:**
```json
{
  "prediction": 1,
  "match": false  
}
```

The `prediction` field contains:
- **General LLM**: Extracted step index from critique using `\\boxed{}` pattern
- **PRM**: Step index where first negative judgment occurred, or -1 if all steps positive

*Sources: code/run_eval.py:110-114, code/run_eval.py:127-130, code/run_eval_prm_rlhflow.py:64-68, code/run_eval_prm_rlhflow.py:79-82*

## Performance Considerations

### General LLM Evaluation
- **Memory Usage**: Controlled by `gpu_memory_utilization=0.95` and `swap_space=16`
- **Parallelization**: Built-in vLLM batch processing with `max_num_seqs=20`
- **Caching**: `enable_prefix_caching=True` for repeated prompt prefixes
- **Token Limits**: Adaptive `max_tokens` (32768 for QwQ models, 8192 for others)

### PRM Evaluation  
- **Process Parallelization**: `multiprocessing.Pool(32)` for concurrent example processing
- **Network Efficiency**: Single token generation (`max_tokens=1`) reduces latency
- **Early Termination**: Stops processing at first negative judgment, reducing computation
- **Server Architecture**: Leverages dedicated vLLM server for optimized PRM inference

*Sources: code/run_eval.py:50-56, code/run_eval.py:59-66, code/run_eval_prm_rlhflow.py:48-54, code/run_eval_prm_rlhflow.py:59-61*

---

