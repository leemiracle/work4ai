<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page Reward Functions and Reward Models · fetched 2026-11-19 -->

# Reward Functions and Reward Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/GRPO/DeveloperGuide/gym_env.md](docs/source/Instruction/GRPO/DeveloperGuide/gym_env.md)
- [docs/source/Instruction/GRPO/DeveloperGuide/reward_function.md](docs/source/Instruction/GRPO/DeveloperGuide/reward_function.md)
- [docs/source/Instruction/GRPO/DeveloperGuide/reward_model.md](docs/source/Instruction/GRPO/DeveloperGuide/reward_model.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md](docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md](docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md](docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md)
- [examples/train/grpo/external/vllm_gym.sh](examples/train/grpo/external/vllm_gym.sh)
- [examples/train/grpo/internal/vllm_72b_4gpu.sh](examples/train/grpo/internal/vllm_72b_4gpu.sh)
- [examples/train/grpo/internal/vllm_lora_qwenvl72b.sh](examples/train/grpo/internal/vllm_lora_qwenvl72b.sh)
- [examples/train/grpo/internal/vllm_multi_turn.sh](examples/train/grpo/internal/vllm_multi_turn.sh)
- [examples/train/grpo/plugin/plugin.py](examples/train/grpo/plugin/plugin.py)
- [examples/train/grpo/plugin/run_external_reward_model.sh](examples/train/grpo/plugin/run_external_reward_model.sh)
- [swift/rewards/orm.py](swift/rewards/orm.py)
- [swift/rewards/rm_plugin.py](swift/rewards/rm_plugin.py)
- [swift/rollout/agent_loop.py](swift/rollout/agent_loop.py)
- [swift/rollout/multi_turn.py](swift/rollout/multi_turn.py)
- [tests/rollout/test_exact_token_io.py](tests/rollout/test_exact_token_io.py)
- [tests/utils/test_genrm_reward_scores.py](tests/utils/test_genrm_reward_scores.py)
- [tests/utils/test_math_orm_expressions.py](tests/utils/test_math_orm_expressions.py)
- [tests/utils/test_multiturn_length_rewards.py](tests/utils/test_multiturn_length_rewards.py)
- [tests/utils/test_rewards.py](tests/utils/test_rewards.py)
- [tests/utils/test_toolbench_reward.py](tests/utils/test_toolbench_reward.py)

</details>



## Purpose and Scope
This document details the reward architecture within the `modelscope/ms-swift` reinforcement learning framework (`swift/rewards`). It covers synchronous and asynchronous Outcome Reward Models (`ORM` and `AsyncORM`), built-in rule-based rewards (mathematical accuracy, output formatting, toolbench/ReAct parsing, and length-penalty functions like cosine and soft-overlong rewards), generative and discriminative reward model plugins (`rm_plugin`), and the mechanism for authoring custom reward functions via external plugins.

---

## 1. Outcome Reward Models (ORM) and AsyncORM Architecture

The core evaluation framework for reinforcement learning algorithms (such as GRPO) relies on outcome reward models that score generated text completions against dataset ground-truth columns. The base classes `ORM` and `AsyncORM` are defined in `[swift/rewards/orm.py:16-67]()`.

- **`ORM`**: Synchronous base class. Subclasses implement a synchronous `__call__(self, **kwargs) -> List[float]` method [[swift/rewards/orm.py:16-32]()]. Synchronous reward functions are executed sequentially by the trainer [].
- **`AsyncORM`**: Asynchronous base class designed for reward functions involving external I/O operations (such as HTTP API calls or database queries) [[swift/rewards/orm.py:34-60]()]. Async reward functions are executed concurrently using `asyncio.gather`, accelerating evaluation pipelines [].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        GRPOTrainer["score_completions"] --> CheckType{"Is AsyncORM?"}
        CheckType -- "No" --> SyncExec["ORM.__call__ (Sequential)"]
        CheckType -- "Yes" --> AsyncExec["AsyncORM.__call__ (asyncio.gather)"]
        SyncExec --> ReturnScores["List[float] Reward Scores"]
        AsyncExec --> ReturnScores
    end

    subsources ["Source Files"]
        S1["swift/rewards/orm.py:16-67"]
    end
```

Sources: `[swift/rewards/orm.py:16-67]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:48-82]()`

---

## 2. Built-In Reward Functions

`swift/rewards/orm.py` provides several standard rule-based and heuristics-driven reward functions used in reasoning and tool-calling models [[swift/rewards/orm.py:69-165]()]:

1. **`MathAccuracy`**: Evaluates mathematical equivalence using the `math_verify` and `latex2sympy2_extended` packages [[swift/rewards/orm.py:69-120]()]. It parses `<answer>` XML tags or falls back to robust regex extraction to compare student responses with solution ground truths.
2. **`Format` and `ReActFormat`**: Validates strict structural adherence to system formatting rules, checking for `<answer>...</answer>` tags or ReAct Action/Action Input syntax [[swift/rewards/orm.py:123-139]()].
3. **`CosineReward`**: Implements length-dependent reward shaping based on answer correctness [[swift/rewards/orm.py:141-165]()]. Correct answers receive a decreasing reward as length increases to deter verbosity, while incorrect answers receive an increasing reward with length to encourage deeper chain-of-thought exploration [].
4. **`SoftOverlong`**: Applies a linear punishment interval once generation length approaches the configured maximum ceiling limits [].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        InputCompletions["completions, solution, response_token_ids"] --> MathAcc["MathAccuracy.__call__"]
        InputCompletions --> FormatCheck["Format.__call__"]
        InputCompletions --> Cosine["CosineReward.__call__"]
        Cosine --> CosFn["CosineReward.cosfn"]
    end

    subsources ["Source Files"]
        S1["swift/rewards/orm.py:69-165"]
    end
```

Sources: `[swift/rewards/orm.py:69-165]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:83-147]()`, `[tests/utils/test_multiturn_length_rewards.py:14-55]()`

---

## 3. Reward Model Plugins (`rm_plugin`)

The `swift/rewards/rm_plugin.py` module integrates external reward models into the training loop, supporting both discriminative classification models with value heads and LLM-as-a-judge generative reward models [[swift/rewards/rm_plugin.py:1-142]()].

- **`DefaultRMPlugin`**: Wraps classification reward models possessing a value head (output dimension 1). It encodes text inputs via the template, processes them through the model under `torch.inference_mode()`, and extracts logits[:, 0] as scalar rewards [[swift/rewards/rm_plugin.py:21-40]()].
- **`GenRMPlugin`**: Implements a generative LLM-as-a-judge reward model utilizing `TransformersEngine` for batch inference [[swift/rewards/rm_plugin.py:42-93]] alongside regex-based score extraction (`extract_reward`) [[swift/rewards/rm_plugin.py:123-142]()].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        PluginCall["GenRMPlugin.__call__"] --> Prep["GenRMPlugin.prepare_rm_inputs"]
        Prep --> Engine["TransformersEngine.infer"]
        Engine --> Extract["GenRMPlugin.extract_reward"]
        Extract --> Tensor["torch.tensor (Shape: N,)"]
    end

    subsources ["Source Files"]
        S1["swift/rewards/rm_plugin.py:21-142"]
    end
```

Sources: `[swift/rewards/rm_plugin.py:21-142]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:7-79]()`

---

## 4. Writing Custom Rewards and External Plugins

Users can define custom synchronous or asynchronous reward functions and inject them into training via external plugin scripts and the `--external_plugins` CLI argument [[examples/train/grpo/plugin/plugin.py:23-35]] [].

- **Plugin Registration**: Custom classes inherit from `ORM` or `AsyncORM`, implement `__call__`, and populate the global `orms` registry dictionary [[examples/train/grpo/plugin/plugin.py:23-91]()].
- **Accessing State & Dataset Columns**: Reward methods can accept dataset columns (e.g., `solution`, `nums`) and training metadata (`trainer_state`) explicitly as keyword arguments or via `kwargs.get(...)` [].
- **External Model Deployment**: For large reward models (e.g., 72B parameters), models can be served independently using `swift deploy` or `vllm serve`, and queried via standard OpenAI client SDKs inside custom reward functions [[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:82-142]()].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CustomClass["CountdownORM(ORM)"] --> Register["orms['external_countdown'] = CountdownORM"]
        Register --> CLI["--external_plugins plugin.py --reward_funcs external_countdown"]
        CLI --> Trainer["GRPOTrainer execution loop"]
    end

    subsources ["Source Files"]
        S1["examples/train/grpo/plugin/plugin.py:1-92"]
        S2["docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:1-47"]
    end
```

Sources: `[examples/train/grpo/plugin/plugin.py:1-92]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:1-47]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:1-142]()`

---

