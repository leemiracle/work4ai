<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/model-soups · page 2 Core Pipeline · fetched 2026-11-28 -->

# Core Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document covers the main execution pipeline orchestrated through `main.py`, which provides a unified command-line interface for the complete model soups workflow. The pipeline consists of five sequential steps: model downloading, individual model evaluation, uniform soup creation, greedy soup creation, and results visualization. For detailed information about model combination techniques, see [Model Combination Techniques](#3). For dataset management specifics, see [Dataset Management](#4).

## Command-Line Interface

The core pipeline is controlled through `main.py` with a comprehensive argument parser that supports both individual step execution and complete workflow runs.

### Primary Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--data-location` | string | `~/data` | Root directory for datasets |
| `--model-location` | string | `~/ssd/checkpoints/soups` | Directory for model storage |
| `--batch-size` | integer | 256 | Batch size for evaluation |
| `--workers` | integer | 8 | Number of data loading workers |

### Pipeline Control Flags

| Flag | Purpose | Output File |
|------|---------|-------------|
| `--download-models` | Download 72 pre-trained models | Model files in `--model-location` |
| `--eval-individual-models` | Evaluate each model individually | `individual_model_results.jsonl` |
| `--uniform-soup` | Create uniform average soup | `uniform_soup_results.jsonl` |
| `--greedy-soup` | Create performance-driven soup | `greedy_soup_results.jsonl` |
| `--plot` | Generate visualization | `figure.png` |

Sources: [main.py:17-56]()

## Pipeline Workflow

The core pipeline follows a strict sequential workflow where each step depends on previous steps' outputs or pre-computed results.

```mermaid
flowchart TD
    Start["main.py execution"]
    ParseArgs["parse_arguments()"]
    
    Step1["--download-models"]
    DownloadLoop["Download loop: i=0 to NUM_MODELS-1"]
    WgetDownload["wget.download() from GitHub releases"]
    
    Step2["--eval-individual-models"]
    LoadClip["clip.load('ViT-B/32')"]
    EvalLoop["Evaluation loop: j=0 to NUM_MODELS-1"]
    LoadState["torch.load(model_path)"]
    GetModel["get_model_from_sd()"]
    TestDatasets["Test on 7 datasets"]
    WriteIndiv["Write to individual_model_results.jsonl"]
    
    Step3["--uniform-soup"]
    UniformLoop["Model averaging loop"]
    CreateSoup["Weighted average: v * (1./NUM_MODELS)"]
    TestUniform["Test uniform soup on datasets"]
    WriteUniform["Write to uniform_soup_results.jsonl"]
    
    Step4["--greedy-soup"]
    ReadResults["pd.read_json(individual_model_results.jsonl)"]
    SortModels["Sort by ImageNet2p validation accuracy"]
    GreedyLoop["Greedy selection loop"]
    TestPotential["Test potential soup on ImageNet2p"]
    AddIfBetter["Add model if accuracy improves"]
    TestGreedy["Test final greedy soup"]
    WriteGreedy["Write to greedy_soup_results.jsonl"]
    
    Step5["--plot"]
    ReadAllResults["Read all three .jsonl files"]
    CalcOOD["Calculate OOD metric: avg of 5 datasets"]
    CreatePlot["plt.scatter() with different markers"]
    SaveFig["plt.savefig('figure.png')"]
    
    Start --> ParseArgs
    ParseArgs --> Step1
    Step1 --> DownloadLoop
    DownloadLoop --> WgetDownload
    
    ParseArgs --> Step2
    Step2 --> LoadClip
    LoadClip --> EvalLoop
    EvalLoop --> LoadState
    LoadState --> GetModel
    GetModel --> TestDatasets
    TestDatasets --> WriteIndiv
    
    ParseArgs --> Step3
    Step3 --> UniformLoop
    UniformLoop --> CreateSoup
    CreateSoup --> TestUniform
    TestUniform --> WriteUniform
    
    ParseArgs --> Step4
    Step4 --> ReadResults
    ReadResults --> SortModels
    SortModels --> GreedyLoop
    GreedyLoop --> TestPotential
    TestPotential --> AddIfBetter
    AddIfBetter --> TestGreedy
    TestGreedy --> WriteGreedy
    
    ParseArgs --> Step5
    Step5 --> ReadAllResults
    ReadAllResults --> CalcOOD
    CalcOOD --> CreatePlot
    CreatePlot --> SaveFig
```

Sources: [main.py:60-262](), [README.md:13-76]()

## Pipeline Constants and Configuration

The pipeline operates with several key constants defined at the module level:

```python
NUM_MODELS = 72
INDIVIDUAL_MODEL_RESULTS_FILE = 'individual_model_results.jsonl'
UNIFORM_SOUP_RESULTS_FILE = 'uniform_soup_results.jsonl'
GREEDY_SOUP_RESULTS_FILE = 'greedy_soup_results.jsonl'
```

The system uses ViT-B/32 as the base CLIP model architecture and evaluates across seven datasets: `ImageNet2p`, `ImageNet`, `ImageNetV2`, `ImageNetSketch`, `ImageNetR`, `ObjectNet`, and `ImageNetA`.

Sources: [main.py:62-65](), [main.py:82](), [main.py:96]()

## Execution Modes

### Complete Pipeline Execution
```bash
python main.py --download-models --eval-individual-models --uniform-soup --greedy-soup --plot --data-location ~/data --model-location ~/models
```

### Selective Step Execution
Each step can be executed independently, allowing for flexible workflow management:
- Steps can be skipped if pre-computed results exist
- File regeneration occurs when steps are re-run
- Dependencies are enforced (e.g., model evaluation requires downloaded models)

### Result File Management
The pipeline implements automatic file cleanup and regeneration:

```mermaid
graph LR
    CheckExists["os.path.exists(results_file)"]
    RemoveFile["os.remove(results_file)"]
    ExecuteStep["Execute pipeline step"]
    WriteResults["Write new results"]
    
    CheckExists -->|"File exists"| RemoveFile
    CheckExists -->|"File missing"| ExecuteStep
    RemoveFile --> ExecuteStep
    ExecuteStep --> WriteResults
```

This pattern ensures clean results when re-running pipeline steps while preserving the ability to skip steps entirely by using pre-computed results.

Sources: [main.py:85-86](), [main.py:110-111](), [main.py:143-144](), [README.md:17-22]()

## Data Flow Between Pipeline Steps

The pipeline creates a directed flow of data through JSON Lines files and model checkpoint files:

```mermaid
flowchart LR
    subgraph Input["Input Sources"]
        GithubModels["GitHub Releases<br/>model_0.pt to model_71.pt"]
        Datasets["Dataset Files<br/>--data-location"]
    end
    
    subgraph Processing["Processing Steps"]
        Download["Model Download<br/>main.py:68-76"]
        IndivEval["Individual Evaluation<br/>main.py:84-106"] 
        UniformSoup["Uniform Soup<br/>main.py:109-138"]
        GreedySoup["Greedy Soup<br/>main.py:142-198"]
        Plotting["Result Plotting<br/>main.py:201-262"]
    end
    
    subgraph Output["Output Artifacts"]
        ModelFiles["model_0.pt to model_71.pt<br/>in --model-location"]
        IndivResults["individual_model_results.jsonl<br/>72 model evaluations"]
        UniformResults["uniform_soup_results.jsonl<br/>1 soup evaluation"]
        GreedyResults["greedy_soup_results.jsonl<br/>1 soup evaluation"]
        FigurePng["figure.png<br/>Performance visualization"]
    end
    
    GithubModels --> Download
    Download --> ModelFiles
    
    ModelFiles --> IndivEval
    Datasets --> IndivEval
    IndivEval --> IndivResults
    
    ModelFiles --> UniformSoup
    Datasets --> UniformSoup
    UniformSoup --> UniformResults
    
    ModelFiles --> GreedySoup
    Datasets --> GreedySoup
    IndivResults --> GreedySoup
    GreedySoup --> GreedyResults
    
    IndivResults --> Plotting
    UniformResults --> Plotting
    GreedyResults --> Plotting
    Plotting --> FigurePng
```

Sources: [main.py:78](), [main.py:96-102](), [main.py:128-134](), [main.py:148](), [main.py:202-213]()

## Error Handling and Validation

The pipeline includes basic validation mechanisms:

- **Model file existence**: `assert os.path.exists(model_path)` before loading [main.py:88](), [main.py:118]()
- **Directory creation**: Automatic creation of model storage directory if missing [main.py:69-70]()
- **Sequential dependencies**: Proper ordering ensures required files exist before dependent steps

The pipeline assumes successful completion of previous steps and relies on the pre-computed results files for optional execution paths, making it robust for incremental experimentation.

Sources: [main.py:88](), [main.py:118](), [main.py:69-70]()

---

