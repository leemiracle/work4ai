<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 9 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_digit_completion.yml](.github/workflows/e2e_digit_completion.yml)
- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [.github/workflows/ray_test.yml](.github/workflows/ray_test.yml)
- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)
- [tests/model/test_transformer.py](tests/model/test_transformer.py)
- [verl/models/llama/megatron/modeling_llama_megatron.py](verl/models/llama/megatron/modeling_llama_megatron.py)
- [verl/utils/megatron/tensor_parallel.py](verl/utils/megatron/tensor_parallel.py)
- [verl/utils/torch_functional.py](verl/utils/torch_functional.py)

</details>



This guide provides essential information for developers contributing to the TinyZero project. It covers development environment setup, testing practices, code style guidelines, and continuous integration workflows. TinyZero is a reproduction of DeepSeek R1 Zero capabilities using the veRL framework for countdown and mathematical reasoning tasks. For detailed information about the architecture and components of TinyZero, see [Core Training System](#3) and [Distributed Training Strategies](#4).

## Development Environment Setup

To contribute to TinyZero, you'll need to set up a proper development environment with the following components.

```mermaid
flowchart TD
    subgraph "Development Environment"
        Python["Python 3.x"] --> PyTorch["PyTorch 2.x"]
        PyTorch --> FlashAttention["Flash Attention 2.x"]
        Python --> Ray["Ray 2.10+"]
        Python --> VLLM["VLLM 0.6.3+"]
        Python --> Transformers["Transformers Library"]
        Python --> TensorDict["TensorDict"]
        Python --> DevTools["Development Tools"]
        DevTools --> YAPF["YAPF Formatter"]
        DevTools --> Pytest["Pytest"]
    end
```

Sources: `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/yapf_format.yml`

### Prerequisites

1. Python 3.x (CI uses Python 3.12)
2. CUDA-compatible GPU environment (CUDA 12.4 recommended)
3. Git

### Installation for Development

Clone the repository and install in development mode:

```bash
git clone https://github.com/Jiayi-Pan/TinyZero
cd TinyZero
pip install -e .[test]
```

This installs the package in development mode with testing dependencies. For Flash Attention support, you may need to install it separately:

```bash
pip install flash-attn --no-build-isolation
```

The CI environment uses a Docker container with all dependencies pre-installed:

```
verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
```

## Code Structure

TinyZero organizes its codebase into several key components focusing on reinforcement learning for language models, particularly through a distributed training framework.

```mermaid
flowchart TD
    subgraph "TinyZero Code Structure"
        verl["verl/"] --> models["models/"]
        verl --> utils["utils/"]
        verl --> ray["ray/"]
        verl --> ppo["ppo/"]
        verl --> trainer["trainer/"]
        
        models --> llama["llama/"]
        models --> mistral["mistral/"]
        
        llama --> megatron["megatron/modeling_llama_megatron.py"]
        
        utils --> torch_f["torch_functional.py"]
        utils --> megatron_utils["megatron/"]
        
        megatron_utils --> tensor_p["tensor_parallel.py"]
        megatron_utils --> sequence_p["sequence_parallel.py"]
        
        tests["tests/"] --> e2e["e2e/"]
        tests --> model_tests["model/"]
        tests --> ray_tests["ray/"]
    end
```

Sources: `verl/utils/torch_functional.py`, `verl/models/llama/megatron/modeling_llama_megatron.py`, `verl/utils/megatron/tensor_parallel.py`

## Testing Framework

TinyZero has a comprehensive testing infrastructure using pytest with various levels of testing from unit tests to end-to-end training workflows.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        pytest["Pytest"] --> unit["Unit Tests"]
        pytest --> model["Model Tests"]
        pytest --> ray["Ray Tests"]
        pytest --> e2e["End-to-End Tests"]
        
        unit --> utils_test["Utils Tests"]
        unit --> torch_func["torch_functional Tests"]
        
        model --> transformer_test["test_transformer.py"]
        model --> rmpad["RmPad Optimization Tests"]
        model --> flash_attn["Flash Attention Tests"]
        
        ray --> worker["Worker Tests"]
        ray --> resource["Resource Management Tests"]
        
        e2e --> gsm8k["GSM8k Tests"]
        e2e --> digit["Digit Completion Tests"]
        
        gsm8k --> func_rm["Function RM Tests"]
        gsm8k --> model_rm["Model RM Tests"]
        gsm8k --> ulysses["Ulysses SP Tests"]
        gsm8k --> seq_balance["Sequence Balancing Tests"]
        
        digit --> ray_trainer["Ray Trainer Tests"]
    end
```

Sources: `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/model.yml`, `.github/workflows/ray_test.yml`, `tests/model/test_transformer.py`

### Running Tests

To run the tests, use the following commands:

#### Unit and Model Tests

```bash
# Run model tests
pytest -s tests/model/test_transformer.py

# Run Ray-specific tests
cd tests/ray
pytest -s -x --ignore=test_check_worker_alive.py --ignore=test_rvdz.py .
```

#### End-to-End Tests

For end-to-end tests, TinyZero provides several bash scripts in the `tests/e2e/` directory:

```bash
# Prepare test datasets (for GSM8k tests)
python examples/data_preprocess/gsm8k.py

# Run GSM8k tests with function reward model
bash tests/e2e/run_qwen_gsm8k_function_rm.sh

# Run GSM8k tests with model reward model
bash tests/e2e/run_qwen_gsm8k_model_rm.sh

# Run GSM8k tests with sequence balancing
bash tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh

# Run digit completion test
bash tests/e2e/run_ray_trainer.sh
```

End-to-end tests verify the complete training pipelines and require significant computational resources (typically 8 GPUs on L20 instances).

## Model Testing

TinyZero includes specific tests for the transformer models to ensure they function correctly with various configurations and optimizations.

```mermaid
flowchart TD
    subgraph "Model Testing Flow"
        start["Start Test"] --> config["Create Test Configurations"]
        config --> init["Initialize Model with Flash Attention"]
        init --> inputs["Create Test Inputs with Random Masks"]
        inputs --> rmpad["Apply RmPad Optimization"]
        rmpad --> forward["Run Forward Pass"]
        forward --> logits["Compute Logits"]
        logits --> pad["Pad Results Back"]
        pad --> verify["Verify Against Non-RmPad Version"]
        verify --> next{"More Configs?"}
        next -- "Yes" --> config
        next -- "No" --> end["End Test"]
    end
```

Sources: `tests/model/test_transformer.py`

The model testing suite tests various model architectures (LLaMA, Mistral, Gemma, Qwen2) with Flash Attention integration and right-matrix padding (rmpad) optimization. The tests verify that:

1. Models with RmPad optimization produce the same results as standard models
2. Flash Attention 2 integration works correctly
3. Log probability computation is accurate with and without padding
4. Value models (critic) produce correct outputs

```mermaid
classDiagram
    class test_hf_casual_models {
        +create_random_mask()
        +compute_position_id_with_mask()
        +unpad_input()
        +log_probs_from_logits_all_rmpad()
        +masked_mean()
    }
    
    class test_hf_value_models {
        +create_random_mask()
        +compute_position_id_with_mask()
        +unpad_input()
        +pad_input()
        +masked_mean()
    }
```

Sources: `tests/model/test_transformer.py`

## Code Style and Formatting

TinyZero uses YAPF for code formatting to maintain consistent coding style across the project. The formatting style is defined in `.style.yapf`.

### Running YAPF

To check code formatting without making changes:

```bash
yapf -r -vv -d --style=./.style.yapf verl tests examples
```

To format your code in-place:

```bash
yapf -r -i --style=./.style.yapf verl tests examples
```

The CI pipeline includes a YAPF check that will fail if code is not properly formatted:

```mermaid
flowchart LR
    subgraph "YAPF Workflow"
        pr["Pull Request"] --> checkout["Checkout Code"]
        checkout --> setup["Setup Python 3.12"]
        setup --> install["Install YAPF"]
        install --> check["Run YAPF Check"]
        check -- "Passes" --> success["PR Ready for Review"]
        check -- "Fails" --> fail["Format Code and Update PR"]
    end
```

Sources: `.github/workflows/yapf_format.yml`

## Continuous Integration

TinyZero uses GitHub Actions for continuous integration. The following workflows are defined:

| Workflow | Purpose | Trigger | Environment |
|----------|---------|---------|-------------|
| `yapf_format.yml` | Check code formatting | PRs with Python changes | Ubuntu |
| `e2e_gsm8k.yml` | Test GSM8k training | PRs with Python changes | GPU (L20-1) |
| `e2e_digit_completion.yml` | Test digit completion | PRs with Python changes | GPU (L20-0) |
| `model.yml` | Test model implementation | PRs with Python changes | GPU (L20-1) |
| `ray_test.yml` | Test Ray components | PRs with Python changes | GPU (L20-0) |

Sources: `.github/workflows/yapf_format.yml`, `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/model.yml`, `.github/workflows/ray_test.yml`

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        pr["Pull Request"] --> yapf["YAPF Check"]
        pr --> tests["Run Tests"]
        
        tests --> ray_test["Ray Tests"]
        tests --> model_test["Model Tests"]
        tests --> e2e_tests["End-to-End Tests"]
        
        e2e_tests --> gsm8k["GSM8k Training"]
        gsm8k --> func_rm["Function RM"]
        gsm8k --> model_rm["Model RM"]
        gsm8k --> no_rmpad["No RmPad Tests"]
        gsm8k --> ulysses["Ulysses SP Tests"]
        gsm8k --> seq_balance["Sequence Balancing"]
        
        e2e_tests --> digit["Digit Completion"]
        
        yapf -- "Pass" --> merge_ready["Ready for Review"]
        ray_test -- "Pass" --> merge_ready
        model_test -- "Pass" --> merge_ready
        e2e_tests -- "Pass" --> merge_ready
    end
```

Sources: `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/model.yml`, `.github/workflows/ray_test.yml`

Each workflow runs in a containerized environment with all dependencies pre-installed. The GSM8k workflow is particularly comprehensive, testing multiple configurations:

1. Function reward model with and without RmPad
2. Model reward model with and without RmPad
3. Ulysses sequence parallelism (SP=2)
4. Dynamic batch size with sequence balancing

## Model Implementation and Testing

TinyZero includes optimized model implementations with support for distributed training strategies like Megatron-style tensor parallelism.

### Key Model Components

```mermaid
classDiagram
    class ParallelLlamaModel {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList
        +norm: ParallelLlamaRMSNorm
        +_prepare_decoder_attention_mask()
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaForCausalLM {
        +model: ParallelLlamaModel
        +lm_head: ColumnParallelLinear
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaModelRmPad {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList
        +norm: ParallelLlamaRMSNorm
        +forward(input_ids, position_ids, indices, cu_seqlens, max_seqlen_in_batch)
    }
    
    class ParallelLlamaForCausalLMRmPad {
        +model: ParallelLlamaModelRmPad
        +lm_head: ColumnParallelLinear
        +_init_head()
        +_forward_head(hidden_states)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaForValueRmPad {
        +_init_head()
        +_forward_head(hidden_states)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaModelRmPadPP {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList
        +norm: ParallelLlamaRMSNorm
        +set_input_tensor(input_tensor)
        +forward(input_ids, position_ids, indices, cu_seqlens, max_seqlen_in_batch)
    }
    
    class ParallelLlamaForCausalLMRmPadPP {
        +model: ParallelLlamaModelRmPadPP
        +lm_head: ColumnParallelLinear
        +set_input_tensor(input_tensor)
        +_init_head()
        +_forward_head(hidden_states)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    ParallelLlamaForCausalLM --> ParallelLlamaModel
    ParallelLlamaForCausalLMRmPad --> ParallelLlamaModelRmPad
    ParallelLlamaForValueRmPad --|> ParallelLlamaForCausalLMRmPad
    ParallelLlamaForCausalLMRmPadPP --> ParallelLlamaModelRmPadPP
    ParallelLlamaForValueRmPadPP --|> ParallelLlamaForCausalLMRmPadPP
```

Sources: `verl/models/llama/megatron/modeling_llama_megatron.py`

The model implementations include optimizations like:

1. **Remove Padding (RmPad)**: Optimizing computation by removing padding tokens using `unpad_input` and `pad_input` from Flash Attention
2. **Tensor Parallelism (TP)**: Distributing model layers across multiple GPUs using `VocabParallelEmbedding` and `ColumnParallelLinear`
3. **Sequence Parallelism (SP)**: Parallelizing across the sequence dimension with `scatter_to_sequence_parallel_region` and `gather_from_sequence_parallel_region`
4. **Pipeline Parallelism (PP)**: Splitting the model across multiple GPUs in a pipeline with `set_input_tensor` for communication

### Testing Model Components

The model testing framework verifies:

1. Correctness of forward pass outputs with and without RmPad optimization
2. Compatibility with Flash Attention 2
3. Proper handling of attention masks and position IDs
4. Logit computation with and without padding
5. Log probability computation accuracy

```mermaid
flowchart TD
    subgraph "Model Test Components"
        config["Test Configs<br/>LlamaConfig<br/>MistralConfig<br/>GemmaConfig<br/>Qwen2Config"]
        
        causal["test_hf_casual_models()"]
        value["test_hf_value_models()"]
        
        causal --> create_mask["create_random_mask()"]
        causal --> position_id["compute_position_id_with_mask()"]
        causal --> unpad["unpad_input()"]
        causal --> logits_rmpad["model(input_ids_rmpad)"]
        causal --> logits_orig["model(input_ids, attention_mask)"]
        causal --> log_probs["log_probs_from_logits_all_rmpad()"]
        causal --> verify["torch.testing.assert_close()"]
        
        value --> create_mask
        value --> position_id
        value --> unpad
        value --> value_rmpad["model(input_ids_rmpad)"]
        value --> value_orig["model(input_ids, attention_mask)"]
        value --> pad["pad_input()"]
        value --> verify
    end
```

Sources: `tests/model/test_transformer.py`

## Tensor Operations

TinyZero includes custom PyTorch tensor operations for efficient training, particularly for removing padding and computing probabilities.

```mermaid
classDiagram
    class torch_functional {
        +logprobs_from_logits(logits, labels)
        +logprobs_from_logits_flash_attn(logits, labels)
        +logprobs_from_logits_naive(logits, labels)
        +masked_sum(values, mask, axis)
        +masked_mean(values, mask, axis)
        +masked_var(values, mask, unbiased)
        +masked_whiten(values, mask, shift_mean)
        +get_eos_mask(response_id, eos_token)
        +log_probs_from_logits_response(input_ids, logits, response_length)
        +log_probs_from_logits_response_rmpad(input_ids, attention_mask, logits_rmpad, response_length)
        +log_probs_from_logits_all_rmpad(input_ids_rmpad, logits_rmpad, indices, batch_size, seqlen, response_length)
        +get_cosine_schedule_with_warmup(optimizer, num_warmup_steps, num_training_steps)
        +get_constant_schedule_with_warmup(optimizer, num_warmup_steps)
    }
    
    class tensor_parallel {
        +update_kwargs_with_config(dictionary, config)
        +get_default_kwargs_for_model_parallel_config()
        +get_default_model_parallel_config()
        +get_common_default_kwargs_for_parallel_linear()
        +get_default_kwargs_for_column_parallel_linear()
        +get_default_kwargs_for_row_parallel_linear()
        +get_default_kwargs_for_parallel_embedding()
        +is_tensor_parallel_param(param)
        +vocab_parallel_entropy(vocab_parallel_logits)
        +vocab_parallel_log_probs_from_logits(logits, labels)
        +vocab_parallel_log_probs_from_logits_response_rmpad(input_ids, attention_mask, logits_rmpad, response_length)
        +vocab_parallel_compute_entropy_loss(logits, eos_mask)
    }
```

Sources: `verl/utils/torch_functional.py`, `verl/utils/megatron/tensor_parallel.py`

Key utility functions include:

- `logprobs_from_logits`: Compute log probabilities from logits, with optimized Flash Attention implementation when available
- `masked_mean`: Compute mean of tensor with masked values for accurate loss computation
- `masked_var`: Compute variance of tensor with masked values with optional Bessel correction
- `log_probs_from_logits_response_rmpad`: Compute response log probabilities with efficient padding removal
- `log_probs_from_logits_all_rmpad`: Compute log probabilities for all tokens with RmPad optimization
- `get_cosine_schedule_with_warmup`: Learning rate scheduling with warmup and cosine decay
- `vocab_parallel_entropy`: Compute entropy when logits are sharded across tensor parallel ranks
- `vocab_parallel_log_probs_from_logits`: Compute log probabilities with tensor-parallel distributed logits

These utilities are optimized for memory efficiency and compatibility with distributed training strategies including tensor parallelism and sequence parallelism.

## Performance Optimization

The codebase includes several performance optimizations for large-scale training:

```mermaid
flowchart TD
    subgraph "Performance Optimizations"
        rmpad["Remove Padding<br/>(RmPad)"] --> faster["Faster Computation"]
        rmpad --> less_waste["Eliminate Wasted Computation"]
        rmpad --> unpad["unpad_input/pad_input"]
        
        tp["Tensor Parallelism<br/>(TP)"] --> model_shard["Model Parameter Sharding"]
        model_shard --> reduced_mem["Reduced Memory Per GPU"]
        tp --> vocab_parallel["VocabParallelEmbedding"]
        tp --> column_parallel["ColumnParallelLinear"]
        
        sp["Sequence Parallelism<br/>(SP)"] --> seq_shard["Sequence Dimension Sharding"]
        seq_shard --> higher_bs["Higher Batch Size"]
        sp --> scatter["scatter_to_sequence_parallel_region"]
        sp --> gather["gather_from_sequence_parallel_region"]
        
        pp["Pipeline Parallelism<br/>(PP)"] --> layer_dist["Layer Distribution"]
        layer_dist --> bigger_models["Support for Bigger Models"]
        pp --> pp_ranks["Pipeline Model Parallel Ranks"]
        pp --> vpp["Virtual Pipeline Parallelism"]
        
        flash["Flash Attention 2"] --> efficient["Efficient Attention"]
        efficient --> less_mem["Lower Memory Usage"]
        flash --> flash_impl["flash_attn_varlen_func"]
    end
```

Sources: `verl/models/llama/megatron/modeling_llama_megatron.py`, `verl/utils/megatron/tensor_parallel.py`, `verl/utils/megatron/sequence_parallel.py`

The implementation includes specialized model variants for each optimization:

| Model Class | Optimizations | Purpose |
|-------------|--------------|---------|
| `ParallelLlamaForCausalLM` | Tensor Parallelism | Basic TP-only implementation |
| `ParallelLlamaForCausalLMRmPad` | TP + RmPad | Memory-efficient implementation |
| `ParallelLlamaForValueRmPad` | TP + RmPad for Critic | Value function estimation |
| `ParallelLlamaForCausalLMRmPadPP` | TP + RmPad + PP | Full distributed training |
| `ParallelLlamaForValueRmPadPP` | TP + RmPad + PP for Critic | Distributed value function |

Sources: `verl/models/llama/megatron/modeling_llama_megatron.py`

## Contributing Workflow

When contributing to TinyZero, follow these steps:

1. **Fork and clone** the repository
2. **Create a branch** for your feature or bugfix
3. **Implement your changes** following the code style guidelines
4. **Run tests** locally to ensure your changes don't break existing functionality
5. **Format your code** with YAPF
6. **Submit a pull request** with a clear description of the changes and their purpose
7. **Address review comments** and make necessary adjustments
8. Once approved, your changes will be **merged** into the main branch

---

