<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 3 Leaderboard System · fetched 2026-11-28 -->

# Leaderboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_leaderboard.yml](.github/workflows/update_leaderboard.yml)
- [docs/format_export_leaderboards.py](docs/format_export_leaderboards.py)
- [docs/format_sample_sheets.py](docs/format_sample_sheets.py)
- [docs/index.html](docs/index.html)
- [results/airoboros-33b/model_outputs.json](results/airoboros-33b/model_outputs.json)
- [results/airoboros-65b/model_outputs.json](results/airoboros-65b/model_outputs.json)
- [results/gemma-2-9b-it-DPO/model_outputs.json](results/gemma-2-9b-it-DPO/model_outputs.json)
- [results/gemma-2-9b-it-DPO/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/gemma-2-9b-it-DPO/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/gemma-2-9b-it-SimPO/model_outputs.json](results/gemma-2-9b-it-SimPO/model_outputs.json)
- [results/gemma-2-9b-it-SimPO/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/gemma-2-9b-it-SimPO/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/phi-2-sft/model_outputs.json](results/phi-2-sft/model_outputs.json)
- [src/alpaca_eval/constants.py](src/alpaca_eval/constants.py)
- [src/alpaca_eval/leaderboards/data_AlpacaEval/alpaca_eval_gpt4_leaderboard.csv](src/alpaca_eval/leaderboards/data_AlpacaEval/alpaca_eval_gpt4_leaderboard.csv)
- [src/alpaca_eval/leaderboards/data_AlpacaEval/claude_leaderboard.csv](src/alpaca_eval/leaderboards/data_AlpacaEval/claude_leaderboard.csv)
- [src/alpaca_eval/models_configs/causallm-14b/configs.yaml](src/alpaca_eval/models_configs/causallm-14b/configs.yaml)
- [src/alpaca_eval/models_configs/causallm-14b/prompt.txt](src/alpaca_eval/models_configs/causallm-14b/prompt.txt)

</details>



The Leaderboard System in AlpacaEval provides a framework for ranking and displaying language model performance based on evaluation results. It processes annotation data, calculates metrics (including standard win rates and length-controlled win rates), and maintains both CSV files and a web interface for exploring comparison results.

For information about how models are evaluated to generate the data that feeds into the leaderboard, see the [Core Evaluation System](#2) and [Length-Controlled Win Rate System](#2.1).

## Leaderboard Data Structure

The leaderboard data is stored in CSV files with a standardized format. Each row represents a model's performance metrics against a baseline model (typically GPT-4 or text_davinci_003 depending on the AlpacaEval version).

### CSV Format

| Column | Description |
|--------|-------------|
| name | Model identifier |
| win_rate | Percentage of wins against baseline |
| standard_error | Statistical error margin for the win rate |
| n_wins | Count of wins over baseline |
| n_wins_base | Count of baseline wins |
| n_draws | Count of ties |
| n_total | Total number of comparisons |
| mode | Model category (minimal, verified, community, dev) |
| avg_length | Average output length in characters |
| length_controlled_winrate | Win rate adjusted for output length bias |

Example entries from the leaderboard data:

```
name,win_rate,standard_error,n_wins,n_wins_base,n_draws,n_total,mode,avg_length,length_controlled_winrate
gpt4_1106_preview,97.69900497512438,0.5104849118311993,783,16,5,804,minimal,2049,89.85849210429464
xwinlm-70b-v0.3,97.636815920398,0.5360407516038015,785,19,0,804,community,2113,94.01522563893708
mistral-medium,96.83229813664596,0.6145319996386234,779,25,1,805,minimal,1500,96.83229813664596,91.54314285144824
```

Sources:
- [src/alpaca_eval/leaderboards/data_AlpacaEval/alpaca_eval_gpt4_leaderboard.csv:1-104]()
- [src/alpaca_eval/constants.py:143-146]()

### Storage Locations

Leaderboard files are maintained in separate directories for different AlpacaEval versions:
- AlpacaEval 1: `src/alpaca_eval/leaderboards/data_AlpacaEval/`
- AlpacaEval 2: `src/alpaca_eval/leaderboards/data_AlpacaEval_2/`

The active version is controlled by the `IS_ALPACA_EVAL_2` constant in the constants file.

Sources:
- [src/alpaca_eval/constants.py:39-42]()
- [src/alpaca_eval/constants.py:143-145]()

## Leaderboard Generation Process

### Leaderboard Data Flow

```mermaid
flowchart TD
    A["Model Outputs (.json)"] --> B["Annotator System"]
    B --> C["Annotations (.json)"]
    C --> D["make_leaderboard CLI Command"]
    D --> E["Standard Win Rate Calculation"]
    D --> F["GLM Length-Controlled Win Rate"]
    E --> G["Leaderboard Generation"]
    F --> G
    G --> H["Leaderboard CSV Files"]
    H --> I["GitHub Action"]
    I --> J["Web Leaderboard UI"]
```

Sources:
- [src/alpaca_eval/constants.py:147-165]()
- [docs/format_export_leaderboards.py:1-70]()

### Metric Calculations

The system calculates two primary metrics:

1. **Standard Win Rate**:
   ```
   win_rate = (n_wins / (n_wins + n_wins_base + n_draws)) * 100
   ```
   This represents the percentage of comparisons where the model output was preferred over the baseline.

2. **Length-Controlled Win Rate**: Uses a Generalized Linear Model (GLM) to control for length bias in evaluation:
   - Extracts features from each comparison (including output length difference)
   - Trains a logistic regression model on these features
   - Predicts what the win rate would be if outputs had equal lengths
   - Provides a fairer comparison not biased toward longer outputs

Sources:
- [docs/format_export_leaderboards.py:49-66]()

## Leaderboard Categories

### Category Hierarchy

```mermaid
flowchart TD
    A["All Models"] --> B["Minimal Models"]
    A --> C["Verified Models"]
    A --> D["Community Models"]
    A --> E["Dev Models"]
    
    B --> C
    C --> D
    
    subgraph "Public Leaderboard"
        B["Minimal Models"]
        C["Verified Models"]
        D["Community Models"]
    end
    
    subgraph "Internal Only"
        E["Dev Models"]
    end
```

The modes hierarchy (from most restrictive to least) is defined in `ORDERED_LEADERBOARD_MODES`:

- **minimal**: Core baseline models (e.g., GPT-4, Claude-2) defined in `MINIMAL_MODELS_FOR_NEW_LEADERBOARD`
- **verified**: Models verified by the AlpacaEval team (includes minimal models)
- **community**: Models contributed by the broader research community (includes verified models)
- **dev**: Experimental models not included in public leaderboards

Sources:
- [src/alpaca_eval/constants.py:77]()
- [src/alpaca_eval/constants.py:48-59]()
- [src/alpaca_eval/constants.py:61-74]()
- [src/alpaca_eval/constants.py:198-212]()

## Web Interface

### Interface Components and Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface (index.html)"
    participant CSVs as "PRECOMPUTED_LEADERBOARDS"
    
    User->>UI: Visit leaderboard page
    UI->>CSVs: Request data (default: AlpacaEval 2)
    CSVs-->>UI: Return model data
    UI->>UI: Render table (default: verified filter)
    
    User->>UI: Toggle version (AE1/AE2)
    UI->>CSVs: Request new version data
    CSVs-->>UI: Return version data
    UI->>UI: Update leaderboard
    
    User->>UI: Change filter (verified/community)
    UI->>UI: Apply filter to visible rows
    
    User->>UI: Click model sample link
    UI->>User: Navigate to model outputs file
```

The web interface is implemented in `index.html` and provides:
- Toggle between AlpacaEval 1.0 and 2.0 versions
- Filtering by model category (community, verified)
- Display of both standard win rates and length-controlled win rates
- Links to model samples and source repositories

Sources:
- [docs/index.html:1-435]()
- [docs/index.html:296-428]()

## Automation Pipeline

### CI/CD Workflow

```mermaid
flowchart TD
    A["New Model Results Push to main"] -->|"Trigger if paths match"| B["update_leaderboard.yml Workflow"]
    B -->|"Run"| C["format_sample_sheets.py"]
    B -->|"Run"| D["format_export_leaderboards.py"]
    C -->|"Validate"| E["Model Outputs (.json)"]
    D -->|"Process"| F["get_is_extreme_changes()"]
    D -->|"Format"| G["Leaderboard CSVs"]
    E --> H["Git Commit Changes"]
    F --> G
    G --> H
    H -->|"Push"| I["Update Repository"]
```

The GitHub Action workflow in `update_leaderboard.yml`:
1. Triggers when changes are pushed to the main branch affecting leaderboard or results files
2. Runs validation scripts to ensure model outputs meet formatting requirements
3. Generates updated leaderboard CSVs with proper metrics
4. Exports formatted leaderboard files for the web interface
5. Commits and pushes these changes back to the repository

Sources:
- [.github/workflows/update_leaderboard.yml:1-46]()
- [docs/format_sample_sheets.py:1-77]()
- [docs/format_export_leaderboards.py:1-70]()

## Model Configuration Integration

### Config to Leaderboard Flow

```mermaid
flowchart LR
    A["Model Directory (e.g., causallm-14b)"] -->|"Contains"| B["configs.yaml"]
    B -->|"Defines"| C["prompt_template"]
    B -->|"Defines"| D["fn_completions"]
    B -->|"Defines"| E["pretty_name"]
    B -->|"Defines"| F["link"]
    
    G["format_export_leaderboards.py"] -->|"Reads"| B
    G -->|"Extracts"| E
    G -->|"Extracts"| F
    G -->|"Adds"| H["results/model_name/model_outputs.json links"]
    G -->|"Generates"| I["Leaderboard CSV with UI Metadata"]
```

Model configurations contain fields relevant to the leaderboard:
- `pretty_name`: Display name shown on the leaderboard
- `link`: URL to the model repository or documentation
- Output samples links are generated automatically from the results directory

Sources:
- [src/alpaca_eval/models_configs/causallm-14b/configs.yaml:1-15]()
- [docs/format_export_leaderboards.py:25-46]()

## Adding New Models

To add a new model to the leaderboard, contributors need to:

1. Create a model configuration in `src/alpaca_eval/models_configs/`
2. Generate model outputs for the evaluation set
3. Run evaluations against the baseline model
4. Submit a PR with the model config, outputs, and annotations

The GitHub Action will automatically update the leaderboard when the PR is merged. The repository maintains a set of `MINIMAL_MODELS_FOR_NEW_LEADERBOARD` as reference points for comparisons.

Sources:
- [src/alpaca_eval/constants.py:198-212]()
- [docs/index.html:254-265]()

## Quality Control Measures

The leaderboard system includes several quality control measures:

1. **Format validation**: The `format_sample_sheets.py` script ensures all model outputs follow the required format
2. **Extreme change detection**: The `get_is_extreme_changes()` function identifies suspicious differences between standard and length-controlled win rates
3. **Mode filtering**: Different visibility tiers (minimal, verified, community) provide graded confidence in model results
4. **Consistent baselines**: Each leaderboard version uses a consistent baseline model for comparisons

Sources:
- [docs/format_sample_sheets.py:30-41]()
- [docs/format_export_leaderboards.py:54-66]()

For more details on the evaluation methodologies behind the metrics, see [Length-Controlled Win Rate System](#2.1) and [Annotator System](#2.2).

---

