<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · page 3 Training & Inference · fetched 2026-12-02 -->

# Training & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRAINING.md](docs/TRAINING.md)

</details>



This page provides a high-level overview of LoRA Supervised Fine-Tuning (SFT) on Together AI and the decision inference client. The training pipeline adapts base models like `Qwen/Qwen3.5-4B` for constrained multiple-choice decisions, while the inference client validates outputs and extracts logprobs.

For specific implementation details, refer to the child pages:
- [Launching Fine-Tuning Jobs](#3.1)
- [Decision Inference Client](#3.2)

---

## 3.1 Launching Fine-Tuning Jobs

Supervised fine-tuning is driven by the training script which configures LoRA parameters, uploads training and dev files, polls for processing readiness, and initiates training jobs via the Together Python SDK and `tg` CLI [docs/TRAINING.md:3-24](). 

The training configuration targets LoRA SFT on all linear modules, utilizing completion-only loss where prompts are already rendered using the chat template and completions contain the target answer letter and EOS [docs/TRAINING.md:3-19](). Once jobs finish, models are deployed via the CLI to managed hardware endpoints [docs/TRAINING.md:69-76]().

```mermaid
graph TD
    A["User CLI Command"] -->|"uv run python examples/train_together.py"| B["examples/train_together.py"]
    B -->|"Uploads Files & Polls"| C["Together AI API"]
    C -->|"fine_tuning.create"| D["Training Job"]
    D -->|"Model Output Name"| E["tg CLI endpoints create"]
    E -->|"Managed Endpoint"| F["TOGETHER_MODEL Endpoint"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Training orchestration flow bridging the CLI interface to Together AI SDK entities.*

Sources: `docs/TRAINING.md:1-48`

For details, see [Launching Fine-Tuning Jobs](#3.1).

---

## 3.2 Decision Inference Client

After deploying a fine-tuned model endpoint and setting `TOGETHER_MODEL` (or `JEV_MODEL`), predictions are queried using the decision inference client [docs/TRAINING.md:78-88](). 

The client processes input payloads (such as charge disputes or sentiment tasks), queries the endpoint, parses the returned single-letter option, and maps it to a semantic key alongside logprobs [docs/TRAINING.md:81-87](). 

```mermaid
graph TD
    A["Payload JSON File"] -->|"examples/decide.py"| B["Together Endpoint"]
    B -->|"Single Letter & Logprobs"| C["examples/decide.py parser"]
    C -->|"Mapped Semantic Key"| D["Terminal JSON Output"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Inference execution path mapping payload files through `examples/decide.py` to structured JSON output.*

Sources: `docs/TRAINING.md:81-88`

For details, see [Decision Inference Client](#3.2).

---

