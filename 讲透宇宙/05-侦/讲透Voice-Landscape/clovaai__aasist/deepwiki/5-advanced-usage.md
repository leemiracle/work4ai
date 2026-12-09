<!-- source: DeepWiki mcp.deepwiki.com · repo clovaai/aasist · page 5 Advanced Usage · fetched 2026-12-09 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This guide covers advanced techniques and customization options for the AASIST audio anti-spoofing system. It provides detailed instructions on creating custom models, working with configuration files, and leveraging advanced training and evaluation features. For basic usage information, see [Basic Usage](#4.2).

## 1. Custom Model Creation

The AASIST framework supports the development of custom model architectures while leveraging the existing training and evaluation pipeline.

### Custom Model Development Process

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Step1["Create Model Class"] --> Step2["Define Architecture"]
        Step2 --> Step3["Create Config File"]
        Step3 --> Step4["Set 'architecture' Parameter"]
        Step4 --> Step5["Run Training"]
    end
    
    subgraph "Code Integration"
        ModelFile["models/your_model.py"] --- Step1
        ConfigFile["config/your_model.conf"] --- Step3
        MainFunc["get_model() function"] --- Step5
    end
```

### Creating a Custom Model

To implement a custom model:

1. Create a new Python file in the `models/` directory
2. Define a class named `Model` that takes a model configuration dictionary as input
3. Implement the required methods:
   - `__init__`: Initialize model components
   - `forward`: Define the forward pass (must return intermediate representation and final output)

Your model must follow this structure:

```
class Model(nn.Module):
    def __init__(self, model_config):
        super(Model, self).__init__()
        # Initialize model components based on model_config
        
    def forward(self, x, Freq_aug=False):
        # Process input x
        # Return intermediate representation and final output
        return hidden_representation, output
```

The model is loaded dynamically at runtime through the `get_model()` function in `main.py`. This function imports the module specified in the `architecture` parameter of your configuration file.

Sources: [main.py:212-220](), [README.md:69-80]()

## 2. Configuration System

AASIST uses JSON configuration files to control model architecture, training parameters, and evaluation settings.

### Configuration File Structure

```mermaid
flowchart TD
    subgraph "Configuration Components"
        ConfigFile["Configuration File (.conf)"] --> ModelConfig["model_config"]
        ConfigFile --> OptimConfig["optim_config"]
        ConfigFile --> GenConfig["General Parameters"]
        
        ModelConfig --> Architecture["architecture: model filename"]
        ModelConfig --> ModelParams["Model-specific parameters"]
        
        OptimConfig --> Optimizer["optimizer: adam/sgd"]
        OptimConfig --> LR["lr: learning rate"]
        OptimConfig --> Scheduler["scheduler: type"]
        
        GenConfig --> Track["track: LA/PA/DF"]
        GenConfig --> BatchSize["batch_size: int"]
        GenConfig --> Epochs["num_epochs: int"]
        GenConfig --> FreqAug["freq_aug: True/False"]
    end
    
    ConfigProcessing["main.py: config loading"] --- ConfigFile
```

### Available Configuration Parameters

#### General Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `track` | ASVspoof track (LA, PA, DF) | `"LA"` |
| `batch_size` | Training batch size | `32` |
| `num_epochs` | Number of training epochs | `100` |
| `freq_aug` | Enable frequency augmentation | `"True"` |
| `eval_all_best` | Evaluate on eval set when best dev model is found | `"True"` |
| `database_path` | Path to ASVspoof dataset | `"./data"` |
| `asv_score_path` | Path to ASV scores for t-DCF calculation | `"ASVspoof2019_LA_asv_scores/ASVspoof2019.LA.asv.eval.gi.trl.scores.txt"` |
| `eval_output` | Output file for evaluation scores | `"cm_score.txt"` |
| `model_path` | Path to pre-trained model (for evaluation) | `"./models/weights/best.pth"` |

#### Model Configuration

Parameters in `model_config` are architecture-specific. The only required parameter is `architecture`, which specifies the model file name (without the .py extension).

#### Optimizer Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `optimizer` | Optimizer type | `"adam"` |
| `lr` | Learning rate | `0.0001` |
| `scheduler` | Learning rate scheduler | `"cosine"` |
| `weight_decay` | Weight decay for regularization | `0.0001` |
| `amsgrad` | Use AMSGrad variant (for Adam) | `false` |

Sources: [main.py:39-49]()

## 3. Advanced Training Techniques

### Frequency Augmentation

AASIST supports frequency augmentation during training by setting `freq_aug` to `"True"` in the configuration file. This is passed to the model's forward function.

Example config setting:
```json
{
  "freq_aug": "True"
}
```

### Stochastic Weight Averaging (SWA)

The system implements Stochastic Weight Averaging to improve generalization performance. When a new best model is found during training, it is saved for SWA:

```mermaid
flowchart LR
    Training["Training Loop"] --> ValidateModel["Validate Model"]
    ValidateModel --> CheckBest["Check if Best Model"]
    CheckBest -->|"Yes"| SaveModel["Save Model Checkpoint"]
    SaveModel --> UpdateSWA["Add to SWA: optimizer_swa.update_swa()"]
    
    subgraph "Final Model"
        EndTraining["End of Training"] --> ApplySWA["Apply SWA: optimizer_swa.swap_swa_sgd()"]
        ApplySWA --> UpdateBN["Update BatchNorm: optimizer_swa.bn_update()"]
        UpdateBN --> FinalEval["Final Evaluation"]
    end
```

### Custom Loss Function

AASIST uses a weighted cross-entropy loss function with weights `[0.1, 0.9]` to handle the class imbalance between bonafide and spoofed samples:

```python
weight = torch.FloatTensor([0.1, 0.9]).to(device)
criterion = nn.CrossEntropyLoss(weight=weight)
```

Sources: [main.py:173-179](), [main.py:185-187](), [main.py:335-336]()

## 4. Advanced Evaluation Options

### Evaluation Only Mode

To evaluate a pre-trained model without training:

```bash
python main.py --eval --config ./config/your_model.conf
```

The model path is specified in the configuration file under the `model_path` parameter.

### Custom Evaluation Output

You can customize the evaluation output file by modifying the `eval_output` parameter in your configuration file.

### Performance Metrics

The system calculates two key metrics:
- Equal Error Rate (EER): The rate at which false acceptance equals false rejection
- Tandem Detection Cost Function (t-DCF): A metric that considers both ASV and spoofing countermeasure performance

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        ModelOutput["Model Output Scores"] --> ScoreFile["Score File (.txt)"]
        ASVScores["ASV Scores"] --> Calculator["calculate_tDCF_EER()"]
        ScoreFile --> Calculator
        Calculator --> Metrics["EER & min t-DCF"]
    end
```

Sources: [main.py:94-110](), [main.py:291-318]()

## 5. Multi-Model Experimentation

AASIST supports experimentation with multiple model architectures:

| Model | Description | Config File |
|-------|-------------|-------------|
| AASIST | Integrated Spectro-Temporal Graph Attention Network | `AASIST.conf` |
| AASIST-L | Lightweight version of AASIST | `AASIST-L.conf` |
| RawNet2 | End-to-end anti-spoofing model | `RawNet2_baseline.conf` |
| RawGAT-ST | Graph attention-based model | `RawGATST_baseline.conf` |

To organize multiple experiments, you can use the `--comment` argument to add descriptive tags to your experiment folders:

```bash
python main.py --config ./config/AASIST.conf --comment experiment1
```

This creates an output directory with the format: `{track}_{config}_{epochs}_{batch_size}_{comment}`

Sources: [README.md:30-51](), [main.py:67-73]()

## 6. Extending the System

### Custom Datasets

To use custom datasets, you can modify the `get_loader()` function in `main.py` or create your own dataset class by extending the existing dataset classes:

- `Dataset_ASVspoof2019_train` for training data
- `Dataset_ASVspoof2019_devNeval` for development and evaluation data

### Custom Evaluation Metrics

For custom evaluation metrics, you can modify the `calculate_tDCF_EER()` function in `evaluation.py` or add your own evaluation function.

### Experiment Reproducibility

To ensure reproducible experiments, use the `--seed` argument:

```bash
python main.py --config ./config/AASIST.conf --seed 1234
```

This sets the random seed for Python, NumPy, and PyTorch to ensure consistent results.

Sources: [main.py:223-288](), [main.py:375-378]()

## 7. Tensorboard Integration

The system automatically logs metrics to Tensorboard for visualization:

```mermaid
flowchart LR
    subgraph "Logging Process"
        Training["Training Loop"] --> LogLoss["Log Loss"]
        Validation["Validation"] --> LogEER["Log EER"]
        Validation --> LogTDCF["Log t-DCF"]
    end
    
    subgraph "Visualization"
        LogLoss --> Tensorboard["Tensorboard Writer"]
        LogEER --> Tensorboard
        LogTDCF --> Tensorboard
    end
```

To view the logs:
```bash
tensorboard --logdir=./exp_result
```

Sources: [main.py:76](), [main.py:143-145](), [main.py:180-181]()

---

