<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Browser Control with GRPO · fetched 2026-11-26 -->

# Browser Control with GRPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py](examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py)
- [examples/browser-control/.envrc](examples/browser-control/.envrc)
- [examples/browser-control/.python-version](examples/browser-control/.python-version)
- [examples/browser-control/Makefile](examples/browser-control/Makefile)
- [examples/browser-control/README.md](examples/browser-control/README.md)
- [examples/browser-control/configs/functiongemma_270m.yaml](examples/browser-control/configs/functiongemma_270m.yaml)
- [examples/browser-control/configs/lfm2_350m.yaml](examples/browser-control/configs/lfm2_350m.yaml)
- [examples/browser-control/configs/lfm2_350m_book_flight.yaml](examples/browser-control/configs/lfm2_350m_book_flight.yaml)
- [examples/browser-control/configs/lfm2_350m_debug.yaml](examples/browser-control/configs/lfm2_350m_debug.yaml)
- [examples/browser-control/configs/lfm2_350m_lora.yaml](examples/browser-control/configs/lfm2_350m_lora.yaml)
- [examples/browser-control/media/3_components.jpg](examples/browser-control/media/3_components.jpg)
- [examples/browser-control/src/browser_control/evaluate.py](examples/browser-control/src/browser_control/evaluate.py)
- [examples/car-maker-identification/src/car_maker_identification/evaluate.py](examples/car-maker-identification/src/car_maker_identification/evaluate.py)
- [examples/voice-chat/src/voice_chat/audio_example.py](examples/voice-chat/src/voice_chat/audio_example.py)

</details>



This page documents the implementation and fine-tuning workflow for training **LFM2-350M** to perform browser control tasks. Browser control is the ability of a language model to navigate websites by generating sequences of actions (clicks, typing, scrolling) based on a user-specified goal `[examples/browser-control/README.md:21-23]`.

This implementation utilizes **Group Relative Policy Optimization (GRPO)** to optimize the model's performance in a verifiable environment, specifically **BrowserGym** via the **OpenEnv** framework `[examples/browser-control/README.md:87-95]`.

## Architecture and Training Paradigm

Reinforcement Learning (RL) is preferred over Supervised Fine-Tuning (SFT) for browser control because task completion can be verified programmatically (e.g., via Playwright), providing sparse but reliable rewards `[examples/browser-control/README.md:51-62]`. LFM2-350M acts as the **policy**, observing the environment state and outputting text-based actions `[examples/browser-control/README.md:71-75]`.

### System Components

The training framework consists of three primary building blocks:
1.  **The Environment**: BrowserGym (via OpenEnv), providing benchmarks like Mini World of Bits++ (MiniWoB) `[examples/browser-control/README.md:87-100]`.
2.  **The Algorithm**: GRPO, which adjusts model parameters based on relative rewards across multiple rollouts for the same prompt `[examples/browser-control/README.md:114-125]`.
3.  **The Policy**: LFM2-350M, a compact and efficient model capable of processing the page Document Object Model (DOM) or accessibility tree `[examples/browser-control/README.md:13-13]`.

### Data Flow: Environment to Model

The following diagram illustrates how the model interacts with the browser environment during evaluation and training, mapping natural language objectives and accessibility trees to concrete code execution pathways.

**Browser Control Interaction Loop**
```mermaid
graph TD
    subgraph "Environment Space (BrowserGym/OpenEnv)"
        ENV["BrowserGymEnv"]
        DOM["DOM / Accessibility Tree"]
        SCREEN["Screenshot"]
    end

    subgraph "Code Entity Space (examples/browser-control/src/browser_control/evaluate.py)"
        EP["test_click_in_browsergym()"]
        PROMPT["make_user_prompt()"]
        PARSE["parse_action()"]
    end

    subgraph "Model Space"
        LFM["LFM2-350M"]
    end

    ENV -->|Observation| EP
    EP -->|Extract axtree_txt| PROMPT
    PROMPT -->|Formatted Text| LFM
    LFM -->|Generated Text| PARSE
    PARSE -->|Action String| EP
    EP -->|BrowserGymAction| ENV
```
Sources: `[examples/browser-control/src/browser_control/evaluate.py:57-113]`, `[examples/browser-control/src/browser_control/evaluate.py:1-1]`

## Implementation Details

### Observation and Action Space
The model processes the environment state primarily through the **Accessibility Tree** (truncated to fit context limits) `[examples/browser-control/src/browser_control/evaluate.py:38-42]`. 

Actions are generated as single-line strings following the BrowserGym API:
*   `click(bid)`: Click element with specific ID.
*   `fill(bid, text)`: Input text into a field.
*   `noop()`: Do nothing.
*   `scroll(direction)`: Navigate the page.

### Configuration Management
Training and evaluation are driven by YAML configuration files. These define model parameters, environment URLs, and RL hyperparameters.

| Parameter | Description | Source |
| :--- | :--- | :--- |
| `model_name` | The base model (e.g., `LiquidAI/LFM2-350M`) | `[examples/browser-control/configs/lfm2_350m.yaml:9]()` |
| `system_prompt` | Instructions defining the action space and format | `[examples/browser-control/configs/lfm2_350m.yaml:11-30]()` |
| `num_generations` | Number of rollouts per prompt for GRPO | `[examples/browser-control/configs/lfm2_350m.yaml:46]()` |
| `vllm_mode` | Inference acceleration setting (e.g., `colocate`) | `[examples/browser-control/configs/lfm2_350m.yaml:51]()` |

Sources: `[examples/browser-control/configs/lfm2_350m.yaml:9]`, `[examples/browser-control/configs/lfm2_350m.yaml:11-30]`, `[examples/browser-control/configs/lfm2_350m.yaml:46]`, `[examples/browser-control/configs/lfm2_350m.yaml:51]`

### Key Functions

*   `make_user_prompt()`: Constructs the prompt using the current step number, goal, accessibility tree, and any previous action errors `[examples/browser-control/src/browser_control/evaluate.py:28-46]()`.
*   `parse_action()`: Extracts the first valid BrowserGym action from the model's text response `[examples/browser-control/src/browser_control/evaluate.py:17-27]()`.
*   `test_click_in_browsergym()`: The main evaluation loop that resets the environment and iterates through steps until the task is done or `max_steps` is reached `[examples/browser-control/src/browser_control/evaluate.py:57-113]()`.

Sources: `[examples/browser-control/src/browser_control/evaluate.py:28-46]`, `[examples/browser-control/src/browser_control/evaluate.py:17-27]`, `[examples/browser-control/src/browser_control/evaluate.py:57-113]`

## Training Workflow

The training is designed to run on **Modal** for serverless GPU compute, coordinated through local `Makefile` commands.

**Training Execution Flow**
```mermaid
graph LR
    subgraph "Execution Entrypoint"
        CMD["Makefile: fine-tune"]
    end

    subgraph "Serverless Infrastructure"
        MODAL["Modal App"]
        FT["src.browser_control.fine_tune"]
    end

    subgraph "RL Training Pipeline"
        GRPO["GRPO Reinforcement Learning"]
        BG["BrowserGym (Remote HF Space)"]
        LFM["LFM2-350M Model Weights"]
    end

    CMD -->|uv run modal| MODAL
    MODAL -->|Config| FT
    FT -->|Algorithm| GRPO
    GRPO -->|Environment Rollouts| BG
    BG -->|Rewards & Feedback| GRPO
    GRPO -->|Update Weights| LFM
```
Sources: `[examples/browser-control/Makefile:1-2]`, `[examples/browser-control/configs/lfm2_350m.yaml:33-53]`

### Training Modes
1.  **Full Fine-Tuning**: Updates all parameters of LFM2-350M for maximum performance `[examples/browser-control/configs/lfm2_350m.yaml:1-2]()`.
2.  **LoRA (Parameter Efficient)**: Uses Low-Rank Adaptation to train a subset of weights, reducing VRAM requirements `[examples/browser-control/README.md:17-17]()`.

Sources: `[examples/browser-control/configs/lfm2_350m.yaml:1-2]`, `[examples/browser-control/README.md:17-17]`

## Evaluation and Media
During evaluation, the system captures screenshots of each step to visualize the agent's trajectory. These are saved to a local media directory using `save_screenshot()` `[examples/browser-control/src/browser_control/evaluate.py:48-55]`.

Sources: `[examples/browser-control/src/browser_control/evaluate.py:48-55]`, `[examples/browser-control/README.md]`, `[examples/browser-control/configs/lfm2_350m.yaml]`

---

