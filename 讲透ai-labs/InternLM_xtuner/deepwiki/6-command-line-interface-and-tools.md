<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 6 Command-Line Interface and Tools · fetched 2026-11-19 -->

# Command-Line Interface and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xtuner/configs/deepspeed/deepspeed_zero2.json](xtuner/configs/deepspeed/deepspeed_zero2.json)
- [xtuner/configs/deepspeed/deepspeed_zero2_offload.json](xtuner/configs/deepspeed/deepspeed_zero2_offload.json)
- [xtuner/configs/deepspeed/deepspeed_zero3.json](xtuner/configs/deepspeed/deepspeed_zero3.json)
- [xtuner/configs/deepspeed/deepspeed_zero3_offload.json](xtuner/configs/deepspeed/deepspeed_zero3_offload.json)
- [xtuner/entry_point.py](xtuner/entry_point.py)
- [xtuner/tools/check_custom_dataset.py](xtuner/tools/check_custom_dataset.py)
- [xtuner/tools/copy_cfg.py](xtuner/tools/copy_cfg.py)
- [xtuner/tools/list_cfg.py](xtuner/tools/list_cfg.py)
- [xtuner/tools/log_dataset.py](xtuner/tools/log_dataset.py)
- [xtuner/tools/test.py](xtuner/tools/test.py)
- [xtuner/tools/train.py](xtuner/tools/train.py)

</details>



XTuner provides a unified command-line interface via `xtuner.entry_point` for model training, testing, dataset verification, interactive chatting, and checkpoint conversions [xtuner/entry_point.py:1-25](). It acts as the primary dispatcher for both legacy MMEngine-based runners and modern training workflows.

For detailed documentation on specific sub-topics, see:
- [Training and Evaluation Commands](#6.1)
- [Interactive Chat Interface](#6.2)
- [Model Conversion and Management](#6.3)

---

## CLI Architecture and Dispatcher

The command-line tool parses user inputs of the format `xtuner MODE MODE_ARGS ARGS`, routing execution through `xtuner/entry_point.py` to dedicated tool modules [xtuner/entry_point.py:27-35](). 

```mermaid
graph TD
    CLI["CLI Command Space<br/>xtuner MODE ARGS"] --> Dispatcher["Dispatcher Router<br/>xtuner/entry_point.py"]
    
    Dispatcher -->|"list-cfg"| ListCfg["list_cfg()<br/>xtuner/tools/list_cfg.py"]
    Dispatcher -->|"copy-cfg"| CopyCfg["copy_cfg()<br/>xtuner/tools/copy_cfg.py"]
    Dispatcher -->|"train"| Train["train()<br/>xtuner/tools/train.py"]
    Dispatcher -->|"test"| Test["test()<br/>xtuner/tools/test.py"]
    Dispatcher -->|"log-dataset"| LogDataset["log_dataset()<br/>xtuner/tools/log_dataset.py"]
    Dispatcher -->|"check-custom-dataset"| CheckDataset["check_custom_dataset()<br/>xtuner/tools/check_custom_dataset.py"]
    Dispatcher -->|"convert pth_to_hf"| PthToHf["pth_to_hf()<br/>xtuner/tools/model_converters/pth_to_hf.py"]
    Dispatcher -->|"convert merge"| Merge["merge()<br/>xtuner/tools/model_converters/merge.py"]
    Dispatcher -->|"convert split"| Split["split()<br/>xtuner/tools/model_converters/split.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Association between CLI command strings (Natural Language Space) and execution targets (Code Entity Space).*

**Sources:** [xtuner/entry_point.py:13-25](), [xtuner/entry_point.py:138-213]()

---

## Training and Evaluation Commands

The `train` and `test` commands parse configurations using MMEngine's `Config.fromfile()`, set up model resources, validate hardware constraints via `check_cfg()`, and launch runners [xtuner/tools/train.py:141-162](), [xtuner/tools/test.py:74-100]().

```mermaid
graph TD
    UserTrain["User Command<br/>xtuner train CONFIG"] --> ParseArgs["parse_args()<br/>xtuner/tools/train.py:32-70"]
    ParseArgs --> LoadConfig["Config.fromfile()<br/>xtuner/tools/train.py:152"]
    LoadConfig --> CheckCfg["check_cfg()<br/>xtuner/tools/train.py:88-139"]
    CheckCfg --> InitRunner["Runner Building & Execution<br/>xtuner/tools/train.py:141-188"]
    
    UserTest["User Command<br/>xtuner test CONFIG"] --> ParseTestArgs["parse_args()<br/>xtuner/tools/test.py:16-45"]
    ParseTestArgs --> LoadTestConfig["Config.fromfile()<br/>xtuner/tools/test.py:74"]
    LoadTestConfig --> RunTest["RUNNERS.build() & runner.test()<br/>xtuner/tools/test.py:94-107"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution pipeline mapping from user training/testing commands to internal validation and runner instantiation.*

For details on configuration overrides, torchrun launching, and dataset logging, see [Training and Evaluation Commands](#6.1).

**Sources:** [xtuner/tools/train.py:32-188](), [xtuner/tools/test.py:16-111]()

---

## Dataset Management and Configuration Utilities

XTuner offers dedicated helper tools to inspect configs and datasets prior to distributed execution:
- **`list-cfg`**: Lists available config files with optional fuzzy matching patterns via `xtuner/tools/list_cfg.py` [xtuner/tools/list_cfg.py:8-26]().
- **`copy-cfg`**: Copies a predefined config into a local user workspace directory via `xtuner/tools/copy_cfg.py` [xtuner/tools/copy_cfg.py:12-30]().
- **`log-dataset`**: Instantiates a dataset and tokenizer to inspect decoded text, input IDs, and labels via `xtuner/tools/log_dataset.py` [xtuner/tools/log_dataset.py:23-52]().
- **`check-custom-dataset`**: Validates custom JSON structures, standard conversation formats, and packing behaviors via `xtuner/tools/check_custom_dataset.py` [xtuner/tools/check_custom_dataset.py:23-162]().

**Sources:** [xtuner/tools/list_cfg.py:1-30](), [xtuner/tools/copy_cfg.py:1-34](), [xtuner/tools/log_dataset.py:1-55](), [xtuner/tools/check_custom_dataset.py:1-166]()

---

## Interactive Chat Interface

The `xtuner chat` command provides real-time model inference support. It handles adapter loading, multimodal image-text inputs, streaming outputs via `TextStreamer`, and agentic execution plugins.

For details, see [Interactive Chat Interface](#6.2).

---

## Model Conversion and Management

Utilities under `xtuner/tools/model_converters/` manage checkpoints across formats:
- **`pth_to_hf`**: Translates MMEngine `.pth` state dicts to HuggingFace compatible structures [xtuner/entry_point.py:186-189]().
- **`merge`**: Collapses PEFT adapters into base model weights [xtuner/entry_point.py:192-195]().
- **`split`**: Shards oversized model files [xtuner/entry_point.py:198-201]().

For details, see [Model Conversion and Management](#6.3).

---

