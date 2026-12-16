# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



FinBERT is a pre-trained NLP model designed for financial sentiment analysis. It builds upon the BERT (Bidirectional Encoder Representations from Transformers) architecture by further training it on financial texts, making it specialized for understanding and analyzing financial language and sentiment.

This overview provides a high-level introduction to the FinBERT system, including its architecture, components, workflow, and usage patterns. For detailed information about specific aspects of the system, please refer to the corresponding sections in this wiki.

## System Architecture

FinBERT consists of several key components built around the base BERT model:

**System Architecture and Code Mapping**

```mermaid
graph TD
    A["FinBERT System"] --> B["Base BERT Model\nfrom_pretrained()"]
    A --> C["FinBERT Language Model\nmodels/language_model/pytorch_model.bin"]
    A --> D["FinBERT Sentiment Model\nmodels/classifier_model/finbert-sentiment/pytorch_model.bin"]
    
    B --> C
    C --> D
    
    E["Data Processing\nscripts/datasets.py"] --> C
    E --> D
    
    F["Training Pipeline\nfinbert_training.ipynb"] --> C
    F --> D
    
    G["Inference Pipeline\npredict.py"] --> H["Flask Web Service\nmain.py"]
    D --> G
    
    I["Configuration\nconfig.json, Config class"] --> A
```

Sources: README.md

The system builds upon the base BERT model, which is further trained on financial texts to create the FinBERT language model. This language model is then fine-tuned for sentiment analysis tasks, creating the FinBERT sentiment model. The system includes data processing components, a training pipeline, and an inference pipeline that can be accessed through a Flask web service.

**Important Note**: FinBERT implementation relies on Hugging Face's `pytorch_pretrained_bert` library, which is an earlier version of the `transformers` library. There are plans to migrate the code to `transformers` in the future.

## Key Classes and Relationships

The FinBERT system is built around several key classes that handle different aspects of model training and inference:

**Key Class Relationships**

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: str
        +model_dir: str
        +learning_rate: float
        +train_batch_size: int
        +num_train_epochs: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
    }
    
    class FinBert {
        -config: Config
        -device: torch.device
        -tokenizer: BertTokenizer
        -processor: FinSentProcessor
        +prepare_model()
        +get_data()
        +create_the_model()
        +train()
        +evaluate()
    }
    
    class InputExample {
        +guid: str
        +text: str
        +label: str
        +agree: int
    }
    
    class InputFeatures {
        +input_ids: List[int]
        +attention_mask: List[int]
        +token_type_ids: List[int]
        +label_id: int
    }
    
    class DataProcessor {
        +_read_tsv()
    }
    
    class FinSentProcessor {
        +get_examples()
        +get_labels()
        +_create_examples()
    }
    
    Config --> FinBert : configures
    DataProcessor <|-- FinSentProcessor : inherits
    FinSentProcessor ..> InputExample : creates
    InputExample ..> InputFeatures : converted via convert_examples_to_features
    FinBert ..> FinSentProcessor : uses
```

Sources: README.md

These classes work together to handle the entire pipeline from data processing to model training and evaluation:
- The `Config` class provides parameters for the `FinBert` class
- The `FinBert` class orchestrates model creation, training, and evaluation
- The `FinSentProcessor` processes financial sentiment data
- The `InputExample` class represents individual data instances 
- The `InputFeatures` class holds tokenized and processed features for model input

## Data Flow

The following diagram illustrates the data flow through the FinBERT system:

**Data Flow**

```mermaid
flowchart LR
    A["Financial Text Data\nFinancialPhraseBank-v1.0/Sentences_50Agree.txt"] --> B["Data Preparation\nscripts/datasets.py"]
    B --> C["Training/Validation/Test Sets\ndata/sentiment_data/train.csv, validation.csv, test.csv"]
    
    C --> D["FinBERT Training\nfinbert_training.ipynb, FinBert.train()"]
    D --> E["Trained FinBERT Model\nmodels/classifier_model/finbert-sentiment/pytorch_model.bin"]
    
    F["New Financial Text\ntest.txt"] --> G["Prediction Pipeline\npredict.py"]
    E --> G
    G --> H["Sentiment Predictions\noutput/predictions.csv"]
```

Sources: README.md

The process begins with financial text data, which is prepared and split into training, validation, and test sets using `datasets.py`. The training data is used to train the FinBERT model via the `finbert_training.ipynb` notebook. Once trained, the model can be used for sentiment predictions through the `predict.py` script, which produces a CSV file with sentences, probabilities for three sentiment labels (positive, negative, neutral), predictions, and sentiment scores.

## Datasets

FinBERT uses two main datasets:

1. **Reuters TRC2**: Used for further pre-training the language model in the financial domain. This dataset is not publicly available but researchers can apply for access.

2. **Financial PhraseBank**: Used for fine-tuning the model for sentiment analysis. This dataset contains financial sentences annotated with sentiment labels.

## Usage

The FinBERT system can be used in multiple ways:

**Usage Workflow**

```mermaid
graph TD
    A["User/Client"] --> |"1. Install"| B["Conda Environment\nconda env create -f environment.yml"]
    B --> |"2. Download"| C["Pre-trained Models\nmodels/classifier_model/finbert-sentiment/pytorch_model.bin"]
    C --> |"3a. Use"| D["Jupyter Notebook\nfinbert_training.ipynb"]
    C --> |"3b. Use"| E["Command-line Scripts\npython predict.py --text_path test.txt"]
    C --> |"3c. Use"| F["Flask Web Service\npython main.py"]
    
    D --> |"4a. Train Custom Model"| G["Custom FinBERT Model\nmodels/classifier_model/your-model/pytorch_model.bin"]
    E --> |"4b. Predict Sentiment"| H["CSV Predictions\noutput/predictions.csv"]
    F --> |"4c. API Requests"| I["JSON Responses\n{text: ..., sentiment: ..., score: ...}"]
```

Sources: README.md

### Installation and Model Download

Pre-trained models are available from:
- Hugging Face model hub ([ProsusAI/finbert](https://huggingface.co/ProsusAI/finbert))
- Direct download links provided in the README

The models should be placed in appropriate directories with a copy of `config.json`.

### Training and Prediction

Training is done using the `finbert_training.ipynb` notebook with configurable parameters:

```python
config = Config(
    data_dir=cl_data_path,
    bert_model=bertmodel,
    num_train_epochs=4.0,
    model_dir=cl_path,
    max_seq_length=64,
    train_batch_size=32,
    learning_rate=2e-5,
    output_mode='classification',
    warm_up_proportion=0.2,
    local_rank=-1,
    discriminate=True,
    gradual_unfreeze=True
)
```

Predictions can be made using the `predict.py` script:

```bash
python predict.py --text_path test.txt --output_dir output/ --model_path models/classifier_model/finbert-sentiment
```

## Advanced Training Techniques

FinBERT employs two specialized training techniques:

1. **Discriminative Learning Rates** (`discriminate=True`): Applies different learning rates to different layers of the model, allowing the earlier layers (which capture more general features) to be updated more slowly than the later layers (which capture task-specific features).

2. **Gradual Unfreezing** (`gradual_unfreeze=True`): Progressively unfreezes layers during training, starting from the top (output) layers and moving towards the bottom (input) layers.

These techniques help prevent catastrophic forgetting during fine-tuning, preserving knowledge acquired during pre-training while adapting to the specific task of sentiment analysis.

## Further Information

For more detailed information about specific aspects of the FinBERT system, please refer to the following pages:

- [Installation and Setup](#1.1): Detailed instructions for installing and setting up FinBERT
- [Model Architecture](#2): In-depth explanation of the FinBERT model architecture
- [Data Processing](#3): Overview of data processing in FinBERT
- [Usage and Examples](#4): Detailed usage examples and scenarios
- [Developer Guide](#5): Information for developers working with the FinBERT codebase

Sources: README.md

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [environment.yml](environment.yml)

</details>



This page provides detailed instructions for installing and configuring FinBERT, a pre-trained NLP model for financial sentiment analysis. FinBERT requires specific dependencies and pre-trained models to function correctly. For general information about the system, see [Overview](#1).

## System Requirements and Dependencies

Before installing FinBERT, ensure you have:
- Python 3.7 or later
- Git (to clone the repository)
- Anaconda or Miniconda (recommended for environment management)
- Sufficient storage space for model files (~1GB)

### Installation Flow Diagram

```mermaid
flowchart TD
    A["Clone Repository: ProsusAI/finBERT"] --> B["Set Up Environment"]
    B --> C["Acquire Models"]
    C --> D["Verify Installation: predict.py"]
    
    subgraph "Environment Options"
        B1["conda env create -f environment.yml"]
        B2["docker build -t finbert ."]
        B3["Manual pip installation"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    
    subgraph "Model Acquisition"
        C1["Hugging Face Hub: ProsusAI/finbert"]
        C2["Direct Download: pytorch_model.bin files"]
    end
    
    C --> C1
    C --> C2
    
    D --> E1["Training: finbert_training.ipynb"]
    D --> E2["Prediction: predict.py"]
    D --> E3["Web Service: main.py Flask API"]
```

Sources: [README.md:13-32](), [Dockerfile:1-10]()

### Key Dependencies

The following table lists the essential dependencies required by FinBERT:

| Package | Version | Purpose |
|---------|---------|---------|
| Python | 3.7.3 | Runtime environment |
| PyTorch | 1.1.0 | Deep learning framework |
| transformers | 4.1.1 | BERT model implementation |
| pandas | 0.23.4 | Data manipulation |
| numpy | 1.16.3 | Numerical operations |
| nltk | latest | Natural language processing |
| scikit-learn | 0.21.2 | Machine learning utilities |
| Flask | latest | Web service (optional) |

Sources: [environment.yml:1-21](), [Dockerfile:3]()

## Environment Setup Options

FinBERT provides multiple approaches for environment setup. Choose the one that best fits your workflow.

### Option 1: Using Conda (Recommended)

The repository includes an `environment.yml` file that specifies all required dependencies:

1. Clone the repository:
   ```bash
   git clone https://github.com/ProsusAI/finBERT.git
   cd finBERT
   ```

2. Create and activate the Conda environment:
   ```bash
   conda env create -f environment.yml
   conda activate finbert
   ```

Sources: [README.md:13-19](), [environment.yml:1-21]()

### Option 2: Using Docker

For containerized deployment, use the provided Dockerfile:

1. Build the Docker image:
   ```bash
   docker build -t finbert .
   ```

2. Run the container:
   ```bash
   docker run -p 8080:8080 finbert
   ```

This starts the Flask web service on port 8080, making the FinBERT API accessible.

Sources: [Dockerfile:1-10]()

### Option 3: Manual Installation

If you prefer managing dependencies manually, install the required packages:

```bash
pip install torch==1.1.0 transformers==4.1.1 pandas==0.23.4 numpy==1.16.3 nltk tqdm jupyter scikit-learn==0.21.2 spacy==2.1.4 textblob joblib==0.13.2
```

Sources: [environment.yml:8-21]()

## System Component Architecture

The following diagram shows how the installed components relate to the code architecture:

```mermaid
classDiagram
    class EnvironmentComponents {
        +finbert conda_env
        +Dockerfile
        +environment.yml
    }
    
    class ModelFiles {
        +pytorch_model.bin
        +config.json
        +from_pretrained()
    }
    
    class CoreLibraries {
        +torch==1.1.0
        +transformers==4.1.1
        +pandas
        +nltk
    }
    
    class EntryPoints {
        +predict.py
        +finbert_training.ipynb
        +main.py Flask
    }
    
    EnvironmentComponents --> CoreLibraries : provides
    CoreLibraries --> ModelFiles : loads
    ModelFiles --> EntryPoints : used by
```

Sources: [README.md:13-32](), [environment.yml:1-21](), [Dockerfile:1-10]()

## Model Setup

FinBERT requires pre-trained models to function. You have two options for obtaining these models:

### Option 1: Using Hugging Face Model Hub (Recommended)

The FinBERT sentiment analysis model is available directly from Hugging Face:

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer

model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")
tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
```

Sources: [README.md:3](), [README.md:22-23]()

### Option 2: Manual Download

1. Create necessary directories for the models:
   ```bash
   mkdir -p models/language_model
   mkdir -p models/classifier_model/finbert-sentiment
   ```

2. Download the model files:
   - Language model: [pytorch_model.bin](https://prosus-public.s3-eu-west-1.amazonaws.com/finbert/language-model/pytorch_model.bin)
   - Sentiment model: [pytorch_model.bin](https://prosus-public.s3-eu-west-1.amazonaws.com/finbert/finbert-sentiment/pytorch_model.bin)

3. Follow the model setup workflow:
   - Place each downloaded model in its respective directory
   - Add a copy of `config.json` to each model directory
   - Load models using `.from_pretrained(<model directory name>)`

Sources: [README.md:24-32]()

### Model Directory Structure

The following diagram shows the expected directory structure for model files:

```mermaid
graph TD
    A["models/"] --> B["language_model/"]
    A --> C["classifier_model/"]
    C --> D["finbert-sentiment/"]
    
    B --> E["pytorch_model.bin"]
    B --> F["config.json"]
    
    D --> G["pytorch_model.bin"]
    D --> H["config.json"]
```

Sources: [README.md:28-32]()

## Installation Verification

To verify your installation is working correctly, run the prediction script on a sample text file:

```bash
python predict.py --text_path test.txt --output_dir output/ --model_path models/classifier_model/finbert-sentiment
```

This command:
1. Takes input from `test.txt`
2. Loads the model from the specified path
3. Outputs predictions to a CSV file in the `output/` directory

The output CSV contains:
- Original sentences
- Softmax probabilities for positive, negative, and neutral sentiments
- Predicted sentiment labels
- Sentiment scores (probability of positive - probability of negative)

If this command runs successfully, your installation is complete and functional.

Sources: [README.md:70-75]()

## Troubleshooting Common Issues

### Model Loading Errors
- Ensure model files are in the correct directories
- Verify that `config.json` is present in the model directory
- Check for compatible versions of the transformers library

### Environment Issues
- If using Conda and encountering problems, try updating Conda before creating the environment
- For Docker issues, ensure Docker is properly installed and has sufficient resources

### Import or Dependency Errors
- Make sure all required packages are installed with correct versions
- Activate the conda environment before running any scripts
- Check for conflicts between package versions

## Next Steps

Now that you have FinBERT installed and set up, you can:
- Learn about [Training](#4.1) custom models on your own financial text data
- Use FinBERT for [Prediction](#4.2) on financial documents
- Deploy the FinBERT [Web Service](#4.3) for API-based sentiment analysis

For more details on the model's architecture and components, see [Model Architecture](#2).

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING](CONTRIBUTING)
- [LICENSE](LICENSE)

</details>



This document provides detailed information about the licensing terms that govern the usage of FinBERT and guidelines for contributing to the project. For information about installing and setting up FinBERT, please refer to [Installation and Setup](#1.1).

## License

FinBERT is released under the Apache License 2.0, which is an open-source license that allows for free use, modification, and distribution of the software, with certain conditions.

### Apache License 2.0 Overview

The Apache License 2.0 provides the following key permissions and requirements:

| Permissions | Requirements | Limitations |
|-------------|--------------|-------------|
| Commercial use | License and copyright notice | Trademark use |
| Modification | State changes | Liability |
| Distribution | Retain notices | Warranty |
| Patent use | | |
| Private use | | |

### Key License Terms

- **Use and Distribution**: You can freely use, modify, and distribute FinBERT in source or binary form.
- **Patent Rights**: The license includes an express grant of patent rights from contributors.
- **No Warranty**: The software is provided "as is" without warranties or conditions.
- **Attribution**: You must retain all copyright, patent, trademark, and attribution notices.
- **Modified Files**: You must indicate any changes made to the files.

For the complete license text, see the [LICENSE]() file in the repository root.

Sources: [LICENSE:1-202]()

## Contributing to FinBERT

The FinBERT team welcomes contributions from the community. By contributing to FinBERT, you agree to abide by the terms of the Apache License 2.0.

### Contribution Process

```mermaid
flowchart TD
    A["Find an Issue/Feature to Work On"] --> B["Contact Project Maintainers"]
    B --> C["Discuss Implementation Approach"]
    C --> D["Implement Changes"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F -->|Changes Requested| D
    F -->|Approved| G["Merge into FinBERT"]
```

### Contacting Maintainers

Before submitting a contribution, it is recommended to contact the project maintainers to discuss the proposed changes:

- Dogu Araci: dogu.araci[at]naspers[dot]com
- Zulkuf Genc: zulkuf.genc[at]naspers[dot]com

This initial contact helps ensure that your contribution aligns with the project's goals and roadmap.

Sources: [CONTRIBUTING:1-3]()

### Reporting Bugs

If you discover a bug in the code or documentation, you can:

1. Submit an issue to the GitHub repository
2. Submit a pull request with a fix

When reporting bugs, please provide:
- A clear description of the bug
- Steps to reproduce the issue
- Expected vs. actual behavior
- Any relevant logs or screenshots

Sources: [CONTRIBUTING:5-7]()

## License and Contribution Relationship

```mermaid
graph TD
    A["FinBERT Codebase"] --- B["Apache License 2.0"]
    
    C["Contributors"] -->|"Submit Contributions"| D["Pull Requests"]
    D -->|"Review Process"| A
    
    E["Users"] -->|"Use Under License Terms"| A
    
    F["Derivative Works"] -->|"Must Comply with Apache 2.0"| B
    A -->|"Enables Creation of"| F
    
    B -->|"Governs"| G["Usage Rights"]
    B -->|"Governs"| H["Distribution Rights"]
    B -->|"Governs"| I["Modification Rights"]
    
    C -->|"Implicit Agreement to"| B
```

## Contribution Types

Contributors to FinBERT can help in various ways:

1. **Code Contributions**: Improving the model architecture, training pipeline, or inference methods
2. **Documentation**: Enhancing README files, inline comments, or other documentation
3. **Bug Reports**: Identifying and reporting issues in the codebase
4. **Feature Requests**: Suggesting new features or improvements
5. **Testing**: Helping ensure the reliability of the codebase

All contributions, regardless of type, should follow the process of contacting maintainers first, as specified in the contribution guidelines.

Sources: [CONTRIBUTING:1-7]()

## License Impact on FinBERT Usage

The Apache License 2.0 allows for broad usage of FinBERT in various contexts:

| Usage Scenario | Allowed Under License | Notes |
|----------------|------------------------|-------|
| Research projects | Yes | Include attribution |
| Commercial applications | Yes | Include attribution |
| Derivative models | Yes | State changes, include attribution |
| Closed-source products integrating FinBERT | Yes | Include attribution for FinBERT component |
| Redistributing modified versions | Yes | State changes, include attribution |

This permissive licensing approach supports the widespread adoption of FinBERT for financial sentiment analysis across academic and commercial applications.

Sources: [LICENSE:67-72](), [LICENSE:90-129]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [finbert/finbert.py](finbert/finbert.py)

</details>



This document provides a detailed technical explanation of the FinBERT model architecture. FinBERT is a domain-specific language model fine-tuned on financial text, built upon the BERT (Bidirectional Encoder Representations from Transformers) architecture. This page focuses on the core architecture components, the model structure, and the advanced fine-tuning techniques used in FinBERT. For information about using the model for predictions, see [Usage and Examples](#4).

## Base Architecture Overview

FinBERT uses the BERT base architecture with specific adaptations for financial domain tasks. The model follows the standard transformer-based architecture with bidirectional attention.

```mermaid
graph TD
    A["Input Financial Text"] --> B["BERT Tokenizer"]
    B --> C["Token Embeddings"]
    C --> D["Transformer Encoder"]
    
    subgraph "Transformer Encoder Stack"
        D --> E["Encoder Layer 1"]
        E --> F["Encoder Layer 2"]
        F --> G["..."]
        G --> H["Encoder Layer 12"]
    end
    
    H --> I["Pooler Layer"]
    I --> J["Classification Layer"]
    J --> K["Output (Sentiment Prediction)"]
```

Sources: [finbert/finbert.py:114-176]()/[config.json:1-13]()

## Core Components

### Configuration

The model uses the standard BERT base uncased configuration:

| Parameter | Value |
|-----------|-------|
| Hidden Size | 768 |
| Number of Hidden Layers | 12 |
| Number of Attention Heads | 12 |
| Intermediate Size | 3072 |
| Hidden Activation | GELU |
| Hidden Dropout Probability | 0.1 |
| Attention Dropout Probability | 0.1 |
| Max Position Embeddings | 512 |
| Vocabulary Size | 30522 |

Sources: [config.json:1-13]()

### Class Structure

The model implementation has two main classes:

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: BertModel
        +model_dir: str
        +max_seq_length: int
        +learning_rate: float
        +num_train_epochs: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
        +encoder_no: int
    }
    
    class FinBert {
        -config: Config
        -device: torch.device
        -tokenizer: AutoTokenizer
        -processor: Processor
        +prepare_model(label_list)
        +get_data(phase)
        +create_the_model()
        +train(train_examples, model)
        +evaluate(model, examples)
    }
    
    Config --> FinBert: used by
```

Sources: [finbert/finbert.py:23-111]()/[finbert/finbert.py:114-176]()

## Implementation Details

### Model Initialization

The FinBERT model initializes a pre-trained BERT model and configures it for financial sentiment analysis:

1. Loads the tokenizer from `bert-base-uncased` (line 21)
2. Configures the `FinSentProcessor` for handling financial sentiment data (line 171)
3. Prepares the model for either classification or regression (lines 137-139)

Sources: [finbert/finbert.py:123-176]()

### Advanced Fine-tuning Techniques

FinBERT implements two advanced fine-tuning techniques that enhance performance:

#### 1. Discriminative Learning Rates

Different layers in the model use different learning rates, with a descending pattern from top to bottom layers:

```mermaid
graph TD
    subgraph "Learning Rate Distribution"
        A["Classifier Layer"] --> |"Base LR"| B["Pooler Layer"]
        B --> |"Base LR"| C["Higher Encoder Layers"]
        C --> |"Decreased LR"| D["Middle Encoder Layers"]
        D --> |"Further Decreased LR"| E["Lower Encoder Layers"]
        E --> |"Lowest LR (Base/DFT_RATE^13)"| F["Embedding Layer"]
    end
```

Implementation details:
- Uses a discrimination rate (`dft_rate`) of 1.2
- Sets learning rate for layer i to: `lr / (dft_rate^(12-i))`
- Embedding layer gets the lowest rate: `lr / (dft_rate^13)`

Sources: [finbert/finbert.py:222-278]()

#### 2. Gradual Unfreezing

Layers are progressively unfrozen during training to allow careful adaptation of the model:

```mermaid
graph TD
    A["Training Process"] --> B["1. Freeze All Parameters"]
    B --> C["2. Unfreeze Top Layer"]
    C --> D["3. Gradually Unfreeze Lower Layers"]
    D --> E["4. Finally Unfreeze Embedding Layer"]
```

The code implements this by:
- Initially freezing all BERT parameters at the start of training
- Unfreezing encoder layers from top to bottom as training progresses
- Unfreezing the embedding layer last

Sources: [finbert/finbert.py:387-406]()

## Input-Output Flow

The data flow through the model follows this pattern:

```mermaid
flowchart LR
    A["Financial Text"] --> B["Tokenization"]
    B --> C["Convert to Features"]
    C --> D["Forward Pass Through Model"]
    D --> E["Logits"]
    
    subgraph "Forward Pass"
        F["Word Embeddings"] --> G["Attention Layers"]
        G --> H["Feed Forward Networks"]
        H --> I["Pooler"]
        I --> J["Classification Head"]
    end
    
    E --> K["Apply Softmax"]
    K --> L["Sentiment Prediction\n(Positive/Negative/Neutral)"]
```

Sources: [finbert/finbert.py:581-640]()

## Loss Function and Training

The model uses different loss functions depending on the task type:

- **Classification**: Cross-Entropy Loss with class weights (handles imbalanced datasets)
- **Regression**: Mean Squared Error Loss

During training, the process includes:
1. Preparing batches with input IDs, attention masks, and token type IDs
2. Forward pass through the model
3. Loss calculation based on output mode
4. Backward pass and optimizer step
5. Validation after each epoch

Sources: [finbert/finbert.py:347-496]()

## Prediction Pipeline

For inference, the model processes text through these steps:

1. Sentence tokenization using NLTK
2. BERT tokenization on each sentence
3. Forward pass through the model to get logits
4. Apply softmax to convert logits to probabilities
5. Calculate sentiment score as: `positive_probability - negative_probability`
6. Map prediction to sentiment label

Sources: [finbert/finbert.py:581-640]()

This architecture enables FinBERT to effectively capture financial sentiment in text, with the advanced fine-tuning techniques providing better adaptation to the financial domain compared to vanilla BERT models.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finbert/finbert.py](finbert/finbert.py)

</details>



This document provides a detailed explanation of the core components that power FinBERT, focusing on the primary classes and methods that enable financial sentiment analysis. It covers the configuration system, main implementation class, and the training, evaluation, and prediction workflows. For information about the overall model architecture, see [Model Architecture](#2).

## Component Overview

FinBERT's core implementation consists of two primary classes: `Config` and `FinBert`. These components work together to configure, train, and utilize the financial sentiment analysis capabilities of the model.

```mermaid
classDiagram
    class "Config" {
        +data_dir: str
        +bert_model: BertModel
        +model_dir: str
        +max_seq_length: int
        +train_batch_size: int
        +learning_rate: float
        +num_train_epochs: float
        +discriminate: bool
        +gradual_unfreeze: bool
        +output_mode: str
    }
    
    class "FinBert" {
        -config: Config
        -device: torch.device
        -tokenizer: AutoTokenizer
        -processor: FinSentProcessor
        +prepare_model(label_list)
        +get_data(phase)
        +create_the_model()
        +get_loader(examples, phase)
        +train(train_examples, model)
        +evaluate(model, examples)
    }
    
    class "InputExample" {
        +guid: str
        +text: str
        +label: str
        +agree: int
    }
    
    class "InputFeatures" {
        +input_ids: list
        +attention_mask: list
        +token_type_ids: list
        +label_id: int
    }
    
    class "predict()" {
        <<function>>
    }
    
    Config "1" --> "1" FinBert: configures
    FinBert --> InputExample: processes
    InputExample --> InputFeatures: converts to
    FinBert --> predict: provides model for
```

Sources: [finbert/finbert.py:23-113](), [finbert/finbert.py:114-578]()

## Configuration System

The `Config` class provides a comprehensive configuration system for controlling all aspects of FinBERT's behavior during training and inference. It allows the customization of model parameters, training settings, and advanced fine-tuning techniques.

### Key Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| data_dir | str | - | Path to training and evaluation datasets |
| bert_model | BertModel | - | The BERT model instance to be used |
| model_dir | str | - | Path where the resulting model will be saved |
| max_seq_length | int | 64 | Maximum sequence length for processing |
| train_batch_size | int | 32 | Batch size for training |
| learning_rate | float | 5e-5 | Learning rate for optimization |
| num_train_epochs | float | 10.0 | Number of training epochs |
| output_mode | str | 'classification' | 'classification' or 'regression' |
| discriminate | bool | True | Whether to apply discriminative fine-tuning |
| gradual_unfreeze | bool | True | Whether to gradually unfreeze layers during training |
| encoder_no | int | 12 | Number of encoder layers to fine-tune |

The configuration system is initialized with these parameters and then passed to the `FinBert` class to control its behavior.

Sources: [finbert/finbert.py:23-113]()

## The FinBert Class

The `FinBert` class is the central implementation of the FinBERT system. It handles all aspects of model preparation, training, evaluation, and provides the foundation for prediction functionality.

### Key Methods

```mermaid
graph TD
    A["FinBert.__init__(config)"] --> B["prepare_model(label_list)"]
    B --> C["get_data(phase)"]
    C --> D["create_the_model()"]
    D --> E["get_loader(examples, phase)"]
    
    F["train(train_examples, model)"] --> G["Model Training Loop"]
    G --> H["Validation"]
    H --> I["Save Best Model"]
    
    J["evaluate(model, examples)"] --> K["Model Evaluation"]
    K --> L["Return Evaluation Results"]
    
    M["predict(text, model, ...)"] --> N["Tokenize Sentences"]
    N --> O["Make Predictions"]
    O --> P["Return Results"]
```

Sources: [finbert/finbert.py:114-578]()

### Initialization and Model Preparation

The `FinBert` class is initialized with a `Config` object and provides methods to:

1. **Prepare the model** (`prepare_model`): Sets up the model with the appropriate processor, labels, tokenizer, and device configuration.
2. **Get data** (`get_data`): Loads training, validation, or test data and calculates class weights for balanced training.
3. **Create the model** (`create_the_model`): Instantiates the model architecture and sets up the optimizer with discriminative fine-tuning if specified.
4. **Get data loader** (`get_loader`): Creates data loaders for efficient batch processing during training and evaluation.

Sources: [finbert/finbert.py:119-345]()

## Training Process

The `train` method implements the training loop with several advanced techniques:

```mermaid
flowchart TD
    A["Training Loop Start"] --> B["Initialize Model"]
    B --> C["Get Training Data"]
    C --> D["Get Validation Data"]
    
    D --> E["For Each Epoch"]
    
    subgraph "Training"
        E --> F["Batch Processing"]
        F --> G{{"Gradual Unfreeze?"}}
        G -- "Yes" --> H["Unfreeze Layers Progressively"]
        G -- "No" --> I["Process All Layers"]
        H --> J["Forward Pass"]
        I --> J
        J --> K["Calculate Loss"]
        K --> L["Backward Pass"]
        L --> M["Update Parameters"]
    end
    
    M --> N["Validate Model"]
    N --> O{{"Improved?"}}
    O -- "Yes" --> P["Save Best Model"]
    O -- "No" --> Q["Continue"]
    
    P --> R["Next Epoch?"]
    Q --> R
    
    R -- "Yes" --> E
    R -- "No" --> S["Load Best Model"]
    S --> T["Save Final Model"]
```

Key features of the training process:

1. **Discriminative Fine-tuning**: Different learning rates are applied to different layers, with lower rates for lower layers. This is implemented in the `create_the_model` method by setting up optimizer groups with different learning rates.

2. **Gradual Unfreezing**: Layers are gradually unfrozen during training, starting with the top layers and progressively including lower layers. This technique helps prevent catastrophic forgetting.

3. **Class Weighting**: The model uses weighted loss based on class frequencies to handle imbalanced datasets.

4. **Validation-based Model Selection**: The model is evaluated after each epoch, and the best-performing model on the validation set is saved.

Sources: [finbert/finbert.py:347-496]()

## Evaluation System

The `evaluate` method assesses the model's performance on a dataset:

1. Accepts a trained model and evaluation examples
2. Creates a data loader for the evaluation data
3. Runs the model in evaluation mode
4. Calculates loss and predictions for each batch
5. Returns a DataFrame with predictions, actual labels, and agreement levels

Sources: [finbert/finbert.py:498-578]()

## Prediction Functionality

The `predict` function provides a standalone interface for making predictions with a trained FinBERT model:

```mermaid
graph TD
    A["predict(text, model, ...)"] --> B["Tokenize Text into Sentences"]
    B --> C["Create InputExamples"]
    C --> D["Convert to Features"]
    D --> E["Batch Processing"]
    
    subgraph "For each batch"
        E --> F["Prepare Tensor Inputs"]
        F --> G["Model Forward Pass"]
        G --> H["Apply Softmax to Logits"]
        H --> I["Calculate Sentiment Scores"]
        I --> J["Get Predictions"]
    end
    
    J --> K["Combine Results"]
    K --> L["Map Predictions to Labels"]
    L --> M["Return/Save Results"]
```

The prediction process:

1. Tokenizes input text into sentences using NLTK's `sent_tokenize`
2. Creates batches of examples for efficient processing
3. Converts examples to model-compatible features
4. Runs the model for each batch and collects predictions
5. Calculates sentiment scores as `positive_score - negative_score`
6. Returns a DataFrame with sentences, logits, predictions, and sentiment scores

Sources: [finbert/finbert.py:581-640]()

## Data Processing Pipeline

```mermaid
graph LR
    A["Raw Text Data"] --> B["Sentence Tokenization"]
    B --> C["InputExample Creation"]
    C --> D["convert_examples_to_features()"]
    
    D --> E["input_ids"]
    D --> F["attention_mask"]
    D --> G["token_type_ids"]
    D --> H["label_id"]
    
    E --> I["TensorDataset"]
    F --> I
    G --> I
    H --> I
    
    I --> J["DataLoader"]
    
    J -- "Train" --> K["RandomSampler"]
    J -- "Eval" --> L["SequentialSampler"]
```

The data processing pipeline transforms raw text into model-compatible tensors:

1. Text is processed into `InputExample` objects
2. `convert_examples_to_features` transforms examples into model features
3. Features are converted to tensors and organized in a `TensorDataset`
4. A `DataLoader` with appropriate sampling is created based on the phase (train/eval)

Sources: [finbert/finbert.py:295-345]()

## Advanced Training Techniques

FinBERT implements two key advanced training techniques:

### Discriminative Fine-tuning

Different learning rates are applied to different layers of the model, with lower layers having smaller learning rates. This is based on the intuition that lower layers capture more general features that require less adaptation.

```
Learning rate for layer L = base_lr / (dft_rate ^ (12 - L))
```

Where `dft_rate` is the discrimination rate (set to 1.2).

### Gradual Unfreezing

Layers are progressively unfrozen during training, starting with the top layers:

1. Initially, all BERT parameters are frozen
2. During training, layers are unfrozen from top to bottom at regular intervals
3. This helps prevent catastrophic forgetting of pre-trained knowledge

This technique is implemented in the training loop by checking the current step and unfreezing layers accordingly.

Sources: [finbert/finbert.py:225-278](), [finbert/finbert.py:387-406]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [finbert/finbert.py](finbert/finbert.py)

</details>



This page documents the configuration system in FinBERT that controls model architecture, training behavior, and inference parameters. For information about the overall model architecture, see [Model Architecture](#2).

## 1. Configuration Overview

FinBERT uses a hierarchical configuration system consisting of:

1. A `Config` class in the core FinBERT module that controls high-level behavior
2. A BERT configuration file (`config.json`) that defines the underlying transformer architecture parameters

The configuration system allows users to customize both the model architecture and training process for financial text analysis tasks.

```mermaid
flowchart TD
    A["Configuration System"] --> B["Config Class"]
    A --> C["config.json"]
    
    B --> D["Training Parameters"]
    B --> E["Fine-tuning Parameters"]
    B --> F["I/O Parameters"]
    
    C --> G["Transformer Architecture"]
    C --> H["Hidden Layer Configuration"]
    C --> I["Attention Parameters"]
    
    D -.-> J["FinBert.train()"]
    E -.-> K["FinBert.create_the_model()"]
    F -.-> L["FinBert.get_data()"]
    
    G -.-> M["BERT Architecture"]
    H -.-> M
    I -.-> M
```

Sources: [finbert/finbert.py:23-111](). [config.json:1-13]()

## 2. The Config Class

The `Config` class is defined in `finbert.py` and serves as the primary configuration interface for FinBERT. It encapsulates all parameters needed to define, train, and evaluate a FinBERT model.

### 2.1 Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data_dir` | str | - | Path to training and evaluation datasets |
| `bert_model` | BertModel | - | The BERT model to be used |
| `model_dir` | str | - | Path where the trained model will be saved |
| `max_seq_length` | int | 64 | Maximum sequence length for input text |
| `train_batch_size` | int | 32 | Batch size for training |
| `eval_batch_size` | int | 32 | Batch size for evaluation |
| `learning_rate` | float | 5e-5 | Learning rate for optimization |
| `num_train_epochs` | float | 10.0 | Number of training epochs |
| `warm_up_proportion` | float | 0.1 | Proportion of training used for learning rate warm-up |
| `output_mode` | str | 'classification' | 'classification' or 'regression' |
| `discriminate` | bool | True | Whether to use discriminative fine-tuning |
| `gradual_unfreeze` | bool | True | Whether to gradually unfreeze layers during training |
| `encoder_no` | int | 12 | Defines from which layer the model is fine-tuned |
| `base_model` | str | 'bert-base-uncased' | Base model identifier |

Sources: [finbert/finbert.py:23-111]()

### 2.2 Configuration Flow

The following diagram illustrates how the configuration parameters flow through the FinBERT system:

```mermaid
sequenceDiagram
    participant User
    participant Config as "Config Class"
    participant FinBert as "FinBert Class"
    participant Model as "BERT Model"
    participant Trainer as "Training Loop"
    
    User->>Config: Set configuration parameters
    User->>FinBert: Initialize with config
    FinBert->>Config: Access config parameters
    FinBert->>Model: prepare_model() with config parameters
    FinBert->>Model: create_the_model() with config parameters
    FinBert->>Trainer: Configure training with params
    
    Note over Trainer: Fine-tuning with gradual_unfreeze
    Note over Trainer: Discriminative learning rates
    Note over Trainer: Learning rate scheduling
```

Sources: [finbert/finbert.py:114-175](). [finbert/finbert.py:210-293](), [finbert/finbert.py:347-496]()

## 3. Advanced Configuration Features

### 3.1 Discriminative Fine-tuning

When `discriminate=True`, FinBERT applies different learning rates to different layers of the model. This technique, known as discriminative fine-tuning, is based on the idea that different layers of the model capture different types of information.

```mermaid
graph TD
    A["Learning Rate (lr)"] --> B["Pooler Layer: lr"]
    A --> C["Classifier Layer: lr"]
    A --> D["Encoder Layer 12: lr"]
    A --> E["Encoder Layer 11: lr/1.2"]
    A --> F["Encoder Layer 10: lr/1.2²"]
    A --> G["..."]
    A --> H["Encoder Layer 1: lr/1.2¹¹"]
    A --> I["Embeddings: lr/1.2¹²"]
    
    J["Config.discriminate = True"]  --> K["create_the_model()"]
    K --> L["Discriminative Learning Rates"]
    L --> B
    L --> C
    L --> D
    L --> E
    L --> F
    L --> G
    L --> H
    L --> I
```

Sources: [finbert/finbert.py:222-280]()

### 3.2 Gradual Unfreezing

When `gradual_unfreeze=True`, FinBERT gradually unfreezes the layers of the model during training. This starts with the higher layers (closer to the output) and gradually includes lower layers as training progresses.

```mermaid
graph TD
    A["Training Start"] --> B["Freeze All BERT Parameters"]
    B --> C["Train 1/3 of an Epoch"]
    C --> D["Unfreeze Layer encoder_no"]
    D --> E["Train 1/3 of an Epoch"]
    E --> F["Unfreeze Layer encoder_no-1"]
    F --> G["..."]
    G --> H["Unfreeze All Layers"]
    H --> I["Continue Training"]
    
    J["Config.gradual_unfreeze = True"] --> K["train() Method"]
    K --> L["Gradual Unfreezing Logic"]
    L --> B
```

Sources: [finbert/finbert.py:387-406]()

## 4. BERT Configuration (config.json)

The `config.json` file contains the low-level configuration of the BERT transformer architecture. These parameters define the structure and behavior of the underlying transformer model.

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `attention_probs_dropout_prob` | float | 0.1 | Dropout probability for attention probabilities |
| `hidden_act` | string | "gelu" | Activation function for hidden layers |
| `hidden_dropout_prob` | float | 0.1 | Dropout probability for hidden layers |
| `hidden_size` | int | 768 | Size of the hidden layers |
| `initializer_range` | float | 0.02 | Range for weight initialization |
| `intermediate_size` | int | 3072 | Size of intermediate (feed-forward) layer |
| `max_position_embeddings` | int | 512 | Maximum number of position embeddings |
| `num_attention_heads` | int | 12 | Number of attention heads |
| `num_hidden_layers` | int | 12 | Number of hidden layers (transformer blocks) |
| `type_vocab_size` | int | 2 | Size of token type vocabulary |
| `vocab_size` | int | 30522 | Size of the total vocabulary |

Sources: [config.json:1-13]()

## 5. Configuration in Practice

### 5.1 Creating a Custom Configuration

To create a custom configuration for FinBERT, instantiate the `Config` class with your desired parameters:

```python
from finbert.finbert import Config

# Create a custom configuration
config = Config(
    data_dir='path/to/data',
    bert_model=bert_model,
    model_dir='path/to/save/model',
    learning_rate=3e-5,
    train_batch_size=16,
    num_train_epochs=4.0,
    gradual_unfreeze=True,
    discriminate=True,
    encoder_no=10
)
```

Sources: [finbert/finbert.py:23-111]()

### 5.2 Configuration to Training Pipeline Flow

The following diagram illustrates how the configuration parameters influence the training pipeline:

```mermaid
graph TD
    A["config = Config(...)"] --> B["finbert = FinBert(config)"]
    B --> C["finbert.prepare_model(labels)"]
    C --> D["finbert.get_data('train')"]
    D --> E["finbert.create_the_model()"]
    E --> F["finbert.train(examples, model)"]
    
    subgraph "Configuration Impact"
        G["data_dir"] --> D
        H["learning_rate"] --> E
        I["train_batch_size"] --> D
        J["num_train_epochs"] --> F
        K["discriminate"] --> E
        L["gradual_unfreeze"] --> F
        M["encoder_no"] --> F
    end
```

Sources: [finbert/finbert.py:114-175](), [finbert/finbert.py:210-293](), [finbert/finbert.py:347-496]()

## 6. Common Configuration Patterns

### 6.1 Financial Sentiment Analysis Configuration

For sentiment analysis tasks, the recommended configuration uses:
- `output_mode='classification'` (for sentiment labels)
- `discriminate=True` (for better fine-tuning)
- `gradual_unfreeze=True` (for stable training)

### 6.2 Performance vs. Speed Trade-offs

| Configuration | Speed | Performance | Use Case |
|--------------|-------|-------------|----------|
| Lower `max_seq_length` (e.g., 32) | Faster | Lower accuracy | Short financial text |
| Higher `train_batch_size` | Faster (with GPU) | Requires more GPU memory | When hardware allows |
| Lower `learning_rate` | Slower convergence | More stable training | Fine-tuning on small datasets |
| `discriminate=False` | Slightly faster | May reduce performance | Quick experimentation |
| `gradual_unfreeze=False` | Faster | May reduce performance | Quick experimentation |

Sources: [finbert/finbert.py:23-111](), [finbert/finbert.py:347-496]()

## 7. Configuration Relationship to Model Architecture

The following diagram shows how configuration parameters relate to the FinBERT model architecture:

```mermaid
graph TB
    subgraph "Config Parameters"
        A1["max_seq_length"]
        A2["encoder_no"]
        A3["base_model"]
    end
    
    subgraph "config.json Parameters"
        B1["hidden_size"]
        B2["num_attention_heads"]
        B3["num_hidden_layers"]
    end
    
    subgraph "FinBERT Model"
        C1["Tokenizer (AutoTokenizer)"]
        C2["BERT Embeddings"]
        C3["BERT Encoder Layers (12)"]
        C4["BERT Pooler"]
        C5["Classifier Layer"]
    end
    
    A1 --> C1
    A3 --> C1
    B1 --> C2
    B1 --> C3
    B2 --> C3
    B3 --> C3
    A2 --> C3
    B1 --> C4
    B1 --> C5
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
```

Sources: [finbert/finbert.py:23-111](), [config.json:1-13](), [finbert/finbert.py:210-293]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finbert/utils.py](finbert/utils.py)
- [scripts/datasets.py](scripts/datasets.py)

</details>



This document explains how FinBERT processes financial text data for sentiment analysis. It covers the data structures, processing pipeline, and key functions involved in transforming raw text into model-ready inputs. For information about preparing specific datasets, see [Dataset Preparation](#3.1). For details about using these processed data in the model, see [Model Architecture](#2).

## Overview of Data Processing Flow

The data processing system in FinBERT transforms raw financial text into features that can be used by the BERT-based model for training and prediction. The pipeline handles dataset splitting, text tokenization, feature extraction, and label mapping.

```mermaid
flowchart TD
    A["Raw Financial Text"] --> B["DataProcessor._read_tsv()"]
    B --> C["FinSentProcessor._create_examples()"]
    C --> D["InputExample Objects"]
    D --> E["convert_examples_to_features()"]
    E --> F["InputFeatures Objects"]
    F --> G["BERT Model Input"]
    
    H["Dataset Splitting (datasets.py)"] --> I["train.csv / validation.csv / test.csv"]
    I --> B
    
    subgraph "Feature Conversion"
        E --> E1["Tokenization"]
        E1 --> E2["Special Token Addition [CLS], [SEP]"]
        E2 --> E3["Convert to IDs"]
        E3 --> E4["Create Attention Masks"]
        E4 --> E5["Padding"]
        E5 --> E6["Label Mapping"]
    end
```

Sources: [finbert/utils.py:24-204](), [scripts/datasets.py:1-20]()

## Key Data Structures

FinBERT uses several custom classes to represent and process data:

### InputExample

The `InputExample` class represents a single training or testing instance:

```
InputExample:
- guid: Unique identifier for the example (e.g., "train-123")
- text: The financial text to analyze
- label: Sentiment label ("positive", "negative", "neutral")
- agree: Inter-annotator agreement level (optional)
```

Sources: [finbert/utils.py:27-47]()

### InputFeatures

The `InputFeatures` class holds the processed features that are directly fed into the model:

```
InputFeatures:
- input_ids: Token IDs (numerical representation of tokens)
- attention_mask: Indicates which tokens should be attended to (1) vs padding (0)
- token_type_ids: Segment identifiers (all 0 for single sequence tasks)
- label_id: Numerical representation of the label
- agree: Inter-annotator agreement level
```

Sources: [finbert/utils.py:50-60]()

### Data Processors

FinBERT uses two processor classes to handle data loading and preparation:

1. `DataProcessor`: Base class with a utility method `_read_tsv()` that reads tab-separated files
2. `FinSentProcessor`: Financial sentiment-specific processor that:
   - Loads data files from specified directories
   - Creates `InputExample` objects
   - Provides the label set ["positive", "negative", "neutral"]

Sources: [finbert/utils.py:63-115]()

## Dataset Preparation and Splitting

The script `datasets.py` handles the initial dataset preparation:

```mermaid
flowchart LR
    A["Input CSV (.@-separated)"] --> B["pandas.read_csv()"]
    B --> C["train_test_split (80/20)"]
    C --> D["Training Data (80%)"]
    C --> E["Test Data (20%)"]
    D --> F["train_test_split (90/10)"]
    F --> G["Final Training Data (72%)"]
    F --> H["Validation Data (8%)"]
    
    G --> I["train.csv"]
    H --> J["validation.csv"]
    E --> K["test.csv"]
```

The script:
1. Takes a raw data file with financial text and sentiment labels
2. Splits it into train (72%), validation (8%), and test (20%) sets
3. Saves each split as a tab-separated CSV file

Sources: [scripts/datasets.py:1-20]()

## Text Processing and Feature Extraction

The core of FinBERT's data processing is the `convert_examples_to_features` function, which transforms `InputExample` objects into model-ready `InputFeatures`:

```mermaid
flowchart TD
    A["InputExample"] --> B["Tokenize Text"]
    B --> C["Truncate if > max_seq_length"]
    C --> D["Add Special Tokens ([CLS], [SEP])"]
    D --> E["Create Token Type IDs"]
    E --> F["Convert Tokens to IDs"]
    F --> G["Create Attention Mask"]
    G --> H["Add Padding"]
    H --> I["Map Labels to IDs"]
    I --> J["Create InputFeatures"]
```

Key aspects of this process:

1. **Tokenization**: The text is tokenized using BERT's WordPiece tokenizer
2. **Truncation Strategy**: Long sequences are truncated by keeping the first quarter and last three quarters of tokens
3. **Special Tokens**: [CLS] token is added at the beginning and [SEP] at the end
4. **Padding**: Sequences are padded to the maximum sequence length
5. **Label Mapping**: Text labels are converted to numeric IDs (positive=0, negative=1, neutral=2)

Sources: [finbert/utils.py:118-204]()

## Prediction Pipeline

For making predictions on new text, FinBERT provides the `get_prediction` function:

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenize"]
    B --> C["Add Special Tokens"]
    C --> D["Generate Masks"]
    D --> E["Convert to Tensors"]
    E --> F["Model Inference"]
    F --> G["Apply Softmax"]
    G --> H["Sentiment Probabilities"]
```

This function:
1. Processes a single text input through the same tokenization pipeline
2. Converts the processed input to PyTorch tensors
3. Runs the model to get predictions
4. Applies softmax to get probability distributions across sentiment classes

Sources: [finbert/utils.py:243-285]()

## Evaluation Metrics

The `get_metrics` function calculates performance metrics for sentiment analysis:

- Overall accuracy
- Per-class precision, recall, and F1-scores (for positive, negative, and neutral sentiments)

This function helps evaluate the model's performance on test data and provides insights into how well it handles different sentiment categories.

Sources: [finbert/utils.py:218-240]()

## Usage in the FinBERT Workflow

Data processing is integrated into FinBERT's workflow as follows:

1. **Dataset Preparation**: Using `datasets.py` to split raw data into train/validation/test sets
2. **Training Data Loading**: `FinSentProcessor` loads and processes datasets
3. **Feature Extraction**: `convert_examples_to_features` transforms examples into model inputs
4. **Evaluation**: Processed test data is used with `get_metrics` to evaluate model performance
5. **Inference**: New texts are processed with `get_prediction` for sentiment analysis

For specific usage examples of these processing components, see the [Training](#4.1) and [Prediction](#4.2) documentation pages.

Sources: [finbert/utils.py:27-285](), [scripts/datasets.py:1-20]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/datasets.py](scripts/datasets.py)

</details>



## Purpose and Scope

This document explains how to prepare datasets for training, validating, and testing the FinBERT sentiment analysis model. It covers the dataset requirements, acquisition process, and the automated splitting functionality provided in the codebase. For information about how the prepared data is processed for model input, see [Input Processing Pipeline](#3.2).

## Datasets Overview

FinBERT uses two distinct datasets for different training stages:

1. **Reuters TRC2**: Used for further pre-training the language model in the financial domain
2. **Financial PhraseBank**: Used for fine-tuning the sentiment analysis classifier

```mermaid
flowchart LR
    subgraph "Dataset Types"
        A["Reuters TRC2 Dataset"] -->|"Language Model Training"| C["FinBERT Language Model"]
        B["Financial PhraseBank"] -->|"Sentiment Fine-tuning"| D["FinBERT Sentiment Classifier"]
    end
```

Sources: [README.md:35-40]()

## Dataset Acquisition

### Reuters TRC2 Dataset
The Reuters TRC2 dataset is used for language model training but is not publicly available. Researchers can apply for access through the TREC (Text REtrieval Conference) website.

### Financial PhraseBank Dataset
The Financial PhraseBank dataset from Malo et al. (2014) is used for sentiment analysis fine-tuning. This dataset contains financial sentences labeled with sentiment by human annotators.

To acquire the dataset:
1. Download from the research repository link
2. Extract the `Sentences_50Agree.txt` file from the archive
3. Prepare it for FinBERT using the dataset preparation script (detailed below)

Sources: [README.md:34-47]()

## Dataset Preparation Process

The FinBERT codebase includes a script to automatically prepare the Financial PhraseBank dataset by splitting it into training, validation, and test sets.

```mermaid
flowchart TD
    A["Sentences_50Agree.txt"] -->|"datasets.py splits data"| B["Data Splitting"]
    
    B --> C["train.csv (72%)"]
    B --> D["validation.csv (8%)"]
    B --> E["test.csv (20%)"]
    
    C --> F["data/sentiment_data/"]
    D --> F
    E --> F
    
    G["sklearn.model_selection.train_test_split"] --> B
```

Sources: [scripts/datasets.py:1-20](), [README.md:42-47]()

## Using the Dataset Preparation Script

To prepare the Financial PhraseBank dataset for FinBERT:

1. Download the dataset from the link provided in the README
2. Extract the `Sentences_50Agree.txt` file
3. Run the dataset preparation script:

```
python scripts/datasets.py --data_path <path to Sentences_50Agree.txt>
```

This will:
1. Create the necessary directory structure if it doesn't exist
2. Read the dataset file with the correct separator
3. Split the data into train, validation, and test sets
4. Save the sets as TSV files in the `data/sentiment_data/` directory

Sources: [scripts/datasets.py:1-20](), [README.md:42-47]()

## Dataset Format and Structure

### Input Format
The input dataset (`Sentences_50Agree.txt`) should be in a specific format:

- Text and labels separated by the `.@` separator
- Each line contains a financial sentence and its sentiment label

### Output Format
The script produces three TSV files with the following characteristics:

| File | Purpose | Size | Format |
|------|---------|------|--------|
| `train.csv` | Model training | 72% of data | TSV with text and label columns |
| `validation.csv` | Hyperparameter tuning | 8% of data | TSV with text and label columns |
| `test.csv` | Final evaluation | 20% of data | TSV with text and label columns |

The split is performed using a fixed random state (0) to ensure reproducibility.

```mermaid
classDiagram
    class datasets_script {
        +read_input_data(path)
        +split_data()
        +save_to_tsv()
    }
    
    class InputData {
        +text: String
        +label: String
    }
    
    class OutputFiles {
        +train.csv
        +validation.csv
        +test.csv
    }
    
    InputData --> datasets_script: processes
    datasets_script --> OutputFiles: creates
```

Sources: [scripts/datasets.py:13-19]()

## Dataset in the FinBERT Workflow

The prepared datasets serve as inputs to the training process. The diagram below shows how the dataset preparation fits into the overall FinBERT workflow:

```mermaid
flowchart LR
    A["Financial PhraseBank"] -->|"datasets.py"| B["Split Datasets"]
    
    B --> C["train.csv"]
    B --> D["validation.csv"]
    B --> E["test.csv"]
    
    C -->|"Input to model training"| F["FinBERT Training"]
    D -->|"Validation during training"| F
    E -->|"Final model evaluation"| F
    
    F -->|"finbert_training.ipynb"| G["Trained FinBERT Model"]
    
    G -->|"Used by"| H["Prediction Script (predict.py)"]
    G -->|"Used by"| I["Web Service (main.py)"]
```

Sources: [README.md:42-52]()

## Technical Implementation

The dataset preparation script is implemented in `scripts/datasets.py`. It uses:

- `pandas` for data handling
- `sklearn.model_selection.train_test_split` for dataset splitting
- A two-step splitting approach to create the three required datasets

The key implementation details are:

1. The script reads the input file using pandas with a specific separator ('.@')
2. It first splits the data into train (80%) and test (20%) sets
3. It then further splits the train set into actual train (90% of original train) and validation (10% of original train) sets
4. The final distribution is approximately 72% train, 8% validation, and 20% test
5. Each dataset is saved as a TSV file in the `data/sentiment_data/` directory

Sources: [scripts/datasets.py:1-20]()

## Directory Structure

After running the dataset preparation script, your directory structure should look like this:

```
finBERT/
├── data/
│   └── sentiment_data/
│       ├── train.csv
│       ├── validation.csv
│       └── test.csv
├── scripts/
│   └── datasets.py
└── ...
```

This structure is expected by the training notebook and other components of the FinBERT system.

Sources: [scripts/datasets.py:6-7](), [README.md:42-47]()

---

# Page: Input Processing Pipeline

# Input Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finbert/utils.py](finbert/utils.py)

</details>



## Purpose and Scope

This document explains how FinBERT processes raw financial text data into a format suitable for model training and inference. The input processing pipeline transforms unstructured text into tokenized, numerical representations that can be fed into the BERT-based neural network. For information about dataset preparation before this pipeline, see [Dataset Preparation](#3.1).

## Overview

The FinBERT input processing pipeline converts raw financial text into tokenized, padded sequences with appropriate metadata for the model. This transformation is critical for both training and inference workflows.

```mermaid
flowchart TB
    A["Raw Financial Text"] --> B["Text Preprocessing"]
    B --> C["Tokenization"]
    C --> D["Token to ID Conversion"]
    D --> E["Adding Special Tokens"]
    E --> F["Padding/Truncation"]
    F --> G["Feature Creation"]
    G --> H["Model Input Tensors"]
    
    subgraph "InputExample Creation"
    B
    end
    
    subgraph "convert_examples_to_features"
    C
    D
    E
    F
    G
    end
```

Sources: [finbert/utils.py:27-204]()

## Key Components

The input processing pipeline consists of several key classes and functions that work together to transform raw text into model-ready inputs.

### Data Structures

#### InputExample

The `InputExample` class represents a single instance of raw text data with its associated metadata.

```mermaid
classDiagram
    class InputExample {
        +guid: str
        +text: str
        +label: str
        +agree: str
        +__init__(guid, text, label, agree)
    }
```

Key fields:
- `guid`: Unique identifier for the example
- `text`: The raw financial text to be analyzed
- `label`: The sentiment label (positive, negative, neutral)
- `agree`: Inter-annotator agreement level (used in the original FinBERT training)

Sources: [finbert/utils.py:27-47]()

#### InputFeatures

The `InputFeatures` class represents the processed, model-ready version of an `InputExample`.

```mermaid
classDiagram
    class InputFeatures {
        +input_ids: list
        +attention_mask: list
        +token_type_ids: list
        +label_id: int
        +agree: int
        +__init__(input_ids, attention_mask, token_type_ids, label_id, agree)
    }
```

Key fields:
- `input_ids`: List of token IDs corresponding to the text
- `attention_mask`: Binary mask indicating which tokens should be attended to
- `token_type_ids`: Segment IDs to differentiate between different sequences (always 0 for single sequence tasks)
- `label_id`: Numerical representation of the label
- `agree`: Numerical representation of inter-annotator agreement

Sources: [finbert/utils.py:50-60]()

### Processors

#### DataProcessor

The `DataProcessor` is a base class that provides functionality for reading data files.

```mermaid
classDiagram
    class DataProcessor {
        +_read_tsv(input_file): list
    }
```

The `_read_tsv` method reads tab-separated files and returns the content as a list of lines.

Sources: [finbert/utils.py:63-76]()

#### FinSentProcessor

The `FinSentProcessor` extends `DataProcessor` to handle financial sentiment data specifically.

```mermaid
classDiagram
    DataProcessor <|-- FinSentProcessor
    class FinSentProcessor {
        +get_examples(data_dir, phase): list
        +get_labels(): list
        -_create_examples(lines, set_type): list
    }
```

Key methods:
- `get_examples`: Loads examples from a specific phase (train, dev, test)
- `get_labels`: Returns the list of possible labels ("positive", "negative", "neutral")
- `_create_examples`: Creates `InputExample` objects from the raw data

Sources: [finbert/utils.py:79-115]()

### Core Transformation Function

#### convert_examples_to_features

This function is the core of the input processing pipeline, transforming `InputExample` objects into `InputFeatures`.

```mermaid
flowchart TB
    A["InputExample"] --> B["Tokenize Text"]
    B --> C["Handle Long Sequences"]
    C --> D["Add Special Tokens"]
    D --> E["Create Attention Mask"]
    E --> F["Convert Tokens to IDs"]
    F --> G["Add Padding"]
    G --> H["Map Labels to IDs"]
    H --> I["Create InputFeatures"]
```

Sources: [finbert/utils.py:118-204]()

## Detailed Processing Flow

### From Raw Text to Model Input

The complete transformation from raw text to model-ready input follows these steps:

1. **Text Reading**: Data is read from TSV/CSV files using `DataProcessor._read_tsv`
2. **Example Creation**: `FinSentProcessor._create_examples` creates `InputExample` objects
3. **Tokenization**: Text is tokenized using the BERT tokenizer
4. **Handling Long Sequences**: If tokenized text exceeds max length, it's truncated using a strategy that preserves beginning and end portions
5. **Special Token Addition**: [CLS] and [SEP] tokens are added at the beginning and end
6. **Token ID Conversion**: Tokens are converted to their numerical IDs
7. **Attention Mask Creation**: Binary mask (1 for real tokens, 0 for padding)
8. **Token Type IDs**: For single-sequence tasks, all 0s
9. **Padding**: Sequences shorter than max_seq_length are padded with 0s
10. **Label Mapping**: Text labels are converted to numerical IDs
11. **Feature Creation**: All processed elements are packaged into an `InputFeatures` object

This table shows the transformation of an example sentence through the pipeline:

| Stage | Output |
|-------|--------|
| Raw Text | "The company reported strong earnings this quarter." |
| Tokenization | ["the", "company", "reported", "strong", "earnings", "this", "quarter", "."] |
| With Special Tokens | ["[CLS]", "the", "company", "reported", "strong", "earnings", "this", "quarter", ".", "[SEP]"] |
| Token IDs | [101, 1996, 2236, 3399, 2339, 10740, 2023, 2924, 1012, 102, 0, 0, ...] |
| Attention Mask | [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, ...] |
| Token Type IDs | [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, ...] |

Sources: [finbert/utils.py:118-204]()

### Handling Long Sequences

When input text produces more tokens than the maximum sequence length allows, FinBERT uses a specific truncation strategy:

```
if len(tokens) > max_seq_length - 2:
    tokens = tokens[:(max_seq_length // 4) - 1] + tokens[len(tokens) - (3 * max_seq_length // 4) + 1:]
```

This preserves the first 25% and last 75% of tokens, which is particularly useful for financial texts where important information might appear both at the beginning (context) and throughout the document (specific details).

Sources: [finbert/utils.py:150-152]()

## Inference Processing

During inference, a simplified version of the processing pipeline is used through the `get_prediction` function:

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenize"]
    B --> C["Add Special Tokens"]
    C --> D["Convert to IDs"]
    D --> E["Create Masks"]
    E --> F["Pad to Fixed Length"]
    F --> G["Create Features"]
    G --> H["Convert to Tensors"]
    H --> I["Model Inference"]
    I --> J["Softmax Probabilities"]
```

The function handles a single text input and returns sentiment probabilities after processing the text through the model.

Sources: [finbert/utils.py:243-285]()

## Integration with FinBERT Workflow

The input processing pipeline is a crucial bridge between raw financial text data and the BERT-based model architecture in FinBERT.

```mermaid
flowchart TB
    A["Financial Datasets"] --> B["FinSentProcessor"]
    B --> C["InputExamples"]
    C --> D["convert_examples_to_features"]
    D --> E["InputFeatures"]
    E --> F["PyTorch Tensors"]
    F --> G["FinBERT Model"]
    
    H["New Financial Text"] --> I["get_prediction"]
    I --> G
    G --> J["Sentiment Predictions"]
```

During training, the full pipeline processes batches of examples, while during inference, the `get_prediction` function provides a streamlined path for individual text inputs.

Sources: [finbert/utils.py:27-285]()

## Agreement Level Processing

FinBERT includes support for tracking inter-annotator agreement levels, which can be used to assess the reliability of sentiment labels:

```
mapagree = {'0.5': 1, '0.66': 2, '0.75': 3, '1.0': 4}
```

This agreement mapping converts string representation of agreement ratios to integer values, which can be useful for filtering or weighting examples during training or evaluation.

Sources: [finbert/utils.py:181-185]()

## Summary

The input processing pipeline transforms raw financial text into structured, numerical representations that BERT-based models can process. This crucial component bridges the gap between human-readable financial text and the mathematical operations of neural networks, ensuring that FinBERT can effectively learn financial sentiment patterns during training and recognize them during inference.

---

# Page: Usage and Examples

# Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/finbert_training.ipynb](notebooks/finbert_training.ipynb)
- [scripts/predict.py](scripts/predict.py)

</details>



This page provides a high-level overview of how to use FinBERT for financial sentiment analysis. It covers the basic workflow, getting started steps, and usage examples. For detailed instructions on specific use cases, refer to the child pages: [Training](#4.1), [Prediction](#4.2), and [Web Service](#4.3).

## Overview of FinBERT Usage

FinBERT is a pre-trained NLP model for analyzing sentiment in financial texts. It can classify text into three sentiment categories: positive, negative, and neutral. The following diagram illustrates the typical usage workflow:

```mermaid
flowchart TD
    A["Financial Text Input"] --> B["Pre-processing Pipeline"]
    B --> C["FinBERT Model"]
    C --> D["Sentiment Analysis"]
    D --> E["Results"]
    
    subgraph "Results Format"
        E --> F["Classification Labels\n(positive/negative/neutral)"]
        E --> G["Probability Scores"]
        E --> H["Sentiment Score\n(positive_prob - negative_prob)"]
    end
    
    I["Pre-trained Models"] --> C
    
    subgraph "Usage Scenarios"
        J["Command-line Prediction"]
        K["Jupyter Notebook"]
        L["Web Service"]
    end
    
    C --> J
    C --> K
    C --> L
```

Sources: [README.md:69-71](), [notebooks/finbert_training.ipynb:762-777]()

## Getting Started

### Installation

FinBERT requires a specific environment setup. You can create and activate the required Conda environment:

```bash
conda env create -f environment.yml
conda activate finbert
```

Sources: [README.md:13-19]()

### Model Acquisition

You have two options for obtaining the FinBERT model:

1. **From Hugging Face (Recommended)**: The FinBERT sentiment analysis model is available on the Hugging Face model hub.

2. **Direct Download**: Alternatively, you can download the models from the provided links.

After downloading, the models should be organized as follows:

```
models/sentiment/<model_directory_name>/
├── pytorch_model.bin
└── config.json
```

Sources: [README.md:21-32]()

## Prediction Pipeline

The following diagram shows how the prediction process works in FinBERT:

```mermaid
graph TD
    A["Text Input"] --> B["Sentence Splitting\n(NLTK)"]
    B --> C["Input Processing"]
    
    subgraph "Input Processing"
        C1["Create InputExample Objects"]
        C2["Convert to InputFeatures"]
        C3["Tokenization"]
        C1 --> C2 --> C3
    end
    
    C --> C1
    
    C3 --> D["FinBERT Model\n(from_pretrained)"]
    D --> E["Model Inference"]
    E --> F["Softmax Probabilities"]
    
    F --> G1["Prediction Label"]
    F --> G2["Sentiment Score"]
    
    G1 --> H["Results DataFrame"]
    G2 --> H
    
    H --> I["CSV Output\n(Optional)"]
```

Sources: [scripts/predict.py:1-27](), [notebooks/finbert_training.ipynb:770-777](), [notebooks/finbert_training.ipynb:885-887]()

## Usage Examples

### Command-line Prediction

The simplest way to use FinBERT is through the `predict.py` script:

```bash
python predict.py --text_path test.txt --output_dir output/ --model_path models/classifier_model/finbert-sentiment
```

This command:
1. Reads text from `test.txt`
2. Loads the model from the specified path
3. Analyzes sentiment for each sentence in the text
4. Writes results to `output/predictions.csv`

Sources: [README.md:72-75](), [scripts/predict.py:1-27]()

### Using FinBERT in Python

For more flexibility, you can use FinBERT directly in Python code:

```python
# Load the model
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained(
    'models/classifier_model/finbert-sentiment',
    num_labels=3
)

# Make predictions
from finbert.finbert import predict
result = predict(text, model)
```

The `result` is a DataFrame with the following columns:
- `sentence`: The original sentence
- `logit`: Probability values for each sentiment class
- `prediction`: Predicted sentiment label (positive, negative, or neutral)
- `sentiment_score`: Score calculated as (probability of positive - probability of negative)

Sources: [notebooks/finbert_training.ipynb:813-887]()

## Example Results

Here's an example of the prediction output:

| sentence | logit | prediction | sentiment_score |
|----------|-------|------------|-----------------|
| "Shares in the spin-off of South African e-commerce group Naspers surged more than 25%" | [0.93, 0.02, 0.05] | positive | 0.91 |
| "Apple's share price fell by around 7% in after-hours trading" | [0.01, 0.98, 0.01] | negative | -0.96 |
| "Prosus comprises Naspers' global empire of consumer internet assets" | [0.17, 0.01, 0.82] | neutral | 0.16 |

You can also calculate aggregate sentiment for a document:

```python
# Average sentiment score across all sentences
print(f'Average sentiment is {result.sentiment_score.mean():.2f}')
```

Sources: [notebooks/finbert_training.ipynb:1031-1037](), [notebooks/finbert_training.ipynb:1261-1270]()

## Code Components and Relationships

This diagram shows the key components involved in using FinBERT:

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: Model
        +num_train_epochs: float
        +model_dir: str
        +max_seq_length: int
        +train_batch_size: int
        +learning_rate: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
    }
    
    class FinBert {
        +config: Config
        +prepare_model()
        +get_data()
        +create_the_model()
        +train()
        +evaluate()
    }
    
    class predict_function {
        +predict(text, model, write_to_csv, path)
    }
    
    class predict_script {
        +argument_parsing
        +load_model
        +predict_on_file
    }
    
    Config --> FinBert: configures
    FinBert --> predict_function: uses
    predict_script --> predict_function: calls
    predict_function --> "transformers.AutoModelForSequenceClassification": uses
```

Sources: [notebooks/finbert_training.ipynb:145-166](), [scripts/predict.py:1-27]()

## Advanced Configuration

When training or fine-tuning FinBERT, you can configure various parameters:

```python
config = Config(
    data_dir=data_path,               # Path to data directory
    bert_model=model,                 # Base BERT model
    num_train_epochs=4,               # Number of training epochs
    model_dir=output_path,            # Where to save the model
    max_seq_length=48,                # Maximum sequence length
    train_batch_size=32,              # Batch size for training
    learning_rate=2e-5,               # Learning rate
    output_mode='classification',     # Output mode
    discriminate=True,                # Use discriminative learning rates
    gradual_unfreeze=True             # Gradually unfreeze layers
)
```

The last two parameters help prevent catastrophic forgetting during fine-tuning.

For quicker training with a trade-off in accuracy, you can freeze some layers:

```python
# Freeze the first 6 layers
freeze = 6
for param in model.bert.embeddings.parameters():
    param.requires_grad = False
    
for i in range(freeze):
    for param in model.bert.encoder.layer[i].parameters():
        param.requires_grad = False
```

Sources: [notebooks/finbert_training.ipynb:145-166](), [notebooks/finbert_training.ipynb:269-279]()

## Next Steps

- For detailed instructions on training FinBERT, see [Training](#4.1)
- For in-depth prediction methods, see [Prediction](#4.2)
- To deploy FinBERT as a web service, see [Web Service](#4.3)

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finbert/finbert.py](finbert/finbert.py)
- [notebooks/finbert_training.ipynb](notebooks/finbert_training.ipynb)

</details>



This document provides detailed instructions for training or fine-tuning the FinBERT model on custom datasets for financial sentiment analysis. It covers the training configuration, data preparation, model setup, training process, and best practices to achieve optimal performance. For using a pre-trained model to make predictions, see [Prediction](#4.2).

## 1. Overview of the Training Process

Training a FinBERT model involves several steps, from configuration setup to model evaluation. The process leverages transfer learning by fine-tuning a pre-trained BERT model on financial text data.

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Configuration Setup"]
    B --> C["Model Initialization"]
    C --> D["Training Loop"]
    D --> E["Model Evaluation"]
    D --> F["Save Best Model"]
    
    subgraph "Advanced Training Techniques"
        G["Discriminative Learning Rates"]
        H["Gradual Unfreezing"]
    end
    
    G --> D
    H --> D
    
    F --> I["Use for Prediction"]
```

Sources: [finbert/finbert.py:347-496](), [notebooks/finbert_training.ipynb:72-590]()

## 2. Configuration Setup

Before training, you need to configure the training parameters using the `Config` class.

### 2.1. Key Configuration Parameters

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: BertModel
        +model_dir: str
        +max_seq_length: int
        +train_batch_size: int
        +eval_batch_size: int
        +learning_rate: float
        +num_train_epochs: float
        +warm_up_proportion: float
        +discriminate: bool
        +gradual_unfreeze: bool
        +encoder_no: int
    }
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data_dir` | Path for training and evaluation datasets | Required |
| `bert_model` | The BERT model to be used | Required |
| `model_dir` | Path where the resulting model will be saved | Required |
| `max_seq_length` | Maximum length of the sequence | 64 |
| `train_batch_size` | Batch size for training | 32 |
| `learning_rate` | Learning rate | 5e-5 |
| `num_train_epochs` | Number of epochs to train | 10.0 |
| `discriminate` | Whether to apply discriminative fine-tuning | True |
| `gradual_unfreeze` | Whether to gradually unfreeze layers | True |
| `encoder_no` | Starting layer for fine-tuning (12 = all layers) | 12 |

Sources: [finbert/finbert.py:23-111](), [notebooks/finbert_training.ipynb:154-166]()

### 2.2. Example Configuration

Here's how to initialize the configuration for training:

```python
config = Config(
    data_dir=cl_data_path,
    bert_model=bertmodel,
    num_train_epochs=4,
    model_dir=cl_path,
    max_seq_length=48,
    train_batch_size=32,
    learning_rate=2e-5,
    output_mode='classification',
    warm_up_proportion=0.2,
    discriminate=True,
    gradual_unfreeze=True
)
```

Sources: [notebooks/finbert_training.ipynb:154-166]()

## 3. Data Preparation

### 3.1. Data Format Requirements

The training data should be in TSV (tab-separated values) format with columns for text, sentiment label, and optionally agreement level. The files should be named according to their purpose:

- `train.csv`: Training dataset
- `validation.csv`: Validation dataset
- `test.csv`: Testing dataset

### 3.2. Loading Data

The `get_data` method in the `FinBert` class handles data loading:

```mermaid
flowchart LR
    A["CSV Files in data_dir"] --> B["Processor.get_examples()"]
    B --> C["InputExample Objects"]
    C --> D["Calculate Class Weights"]
    D --> E["Return Examples"]
```

The method calculates class weights to handle imbalanced datasets:

```python
class_weights = [train.shape[0] / train[train.label == label].shape[0] for label in labels]
```

Sources: [finbert/finbert.py:177-208](), [notebooks/finbert_training.ipynb:234-236]()

## 4. Model Preparation

### 4.1. Initializing the FinBert Class

The `FinBert` class is the main interface for training:

```python
finbert = FinBert(config)
finbert.base_model = 'bert-base-uncased'
finbert.prepare_model(label_list=['positive', 'negative', 'neutral'])
```

The `prepare_model` method sets up:
- Processors for the dataset
- Number of labels
- Device configuration (GPU/CPU)
- Tokenizer

Sources: [finbert/finbert.py:123-176](), [notebooks/finbert_training.ipynb:186-212]()

### 4.2. Model Architecture and Creation

```mermaid
flowchart TD
    A["Input Text"] --> B["BERT Tokenizer"]
    B --> C["Embeddings"]
    C --> D["Transformer Encoder Layers"]
    D --> E["Classification Layer"]
    E --> F["Sentiment Prediction"]
    
    subgraph "FinBert.create_the_model()"
        G["Set Up Model Architecture"]
        H["Configure Discriminative Learning Rates"]
        I["Initialize Optimizer"]
        J["Set Up Learning Rate Scheduler"]
    end
    
    G --> D
    H --> I
```

The `create_the_model` method configures:
- Model architecture for classification
- Discriminative learning rates (if enabled)
- Optimizer with AdamW
- Learning rate scheduler with warm-up

Sources: [finbert/finbert.py:210-293](), [notebooks/finbert_training.ipynb:247-250]()

## 5. Optional: Freezing Layers

For faster training with potentially lower accuracy, you can freeze some layers of the model:

```python
freeze = 6  # Freeze the first 6 layers

# Freeze embeddings
for param in model.bert.embeddings.parameters():
    param.requires_grad = False
    
# Freeze the first 'freeze' encoder layers
for i in range(freeze):
    for param in model.bert.encoder.layer[i].parameters():
        param.requires_grad = False
```

Sources: [notebooks/finbert_training.ipynb:268-279]()

## 6. Training Process

The `train` method handles the training loop, validation, and model saving:

```mermaid
flowchart TB
    A["Initialize Training"] --> B["Get Training Data"]
    B --> C["Create Model"]
    C --> D["Training Loop"]
    
    subgraph "For Each Epoch"
        D --> E["Process Batches"]
        E --> F["Apply Gradual Unfreezing"]
        F --> G["Calculate Loss"]
        G --> H["Backpropagation"]
        H --> I["Update Parameters"]
        I --> J["Validate Model"]
        J --> K["Save If Best"]
    end
    
    K --> L["Return Best Model"]
```

### 6.1. Training Loop Details

1. For each epoch:
   - Set model to training mode
   - Process batches of data
   - Apply gradual unfreezing (if enabled)
   - Calculate loss with class weights
   - Perform backpropagation
   - Update model parameters with optimizer
   - Validate model on validation set
   - Save if validation loss improves

2. Return the best model based on validation loss

Sources: [finbert/finbert.py:347-496](), [notebooks/finbert_training.ipynb:285-599]()

### 6.2. Advanced Training Techniques

#### Discriminative Fine-tuning

When enabled (`discriminate=True`), different learning rates are applied to different layers of the model:
- Higher learning rates for top layers (closer to output)
- Lower learning rates for bottom layers (closer to input)

This is implemented in the `create_the_model` method where learning rates are set based on layer position with a discrimination rate.

#### Gradual Unfreezing

When enabled (`gradual_unfreeze=True`), layers are progressively unfrozen during training:
- Start with all layers frozen except the classification layer
- Gradually unfreeze layers from top to bottom as training progresses

This is implemented in the training loop, with layers being unfrozen based on training progress.

Sources: [finbert/finbert.py:220-269](), [finbert/finbert.py:387-406]()

## 7. Model Evaluation

After training, evaluate the model with the test dataset:

```python
test_data = finbert.get_data('test')
results = finbert.evaluate(examples=test_data, model=trained_model)
```

The evaluation returns a DataFrame with predictions and true labels, which can be used to calculate metrics:

```python
results['prediction'] = results.predictions.apply(lambda x: np.argmax(x, axis=0))
```

### 7.1. Example Evaluation Output

| Metric | Value |
|--------|-------|
| Loss | 0.39 |
| Accuracy | 0.83 |
| F1-score (weighted) | 0.83 |

```
Classification Report:
              precision    recall  f1-score   support

           0       0.72      0.87      0.78       267
           1       0.78      0.89      0.83       128
           2       0.92      0.80      0.85       575

    accuracy                           0.83       970
   macro avg       0.80      0.85      0.82       970
weighted avg       0.84      0.83      0.83       970
```

Sources: [finbert/finbert.py:498-578](), [notebooks/finbert_training.ipynb:678-757]()

## 8. Complete Training Workflow

The following diagram illustrates the complete workflow for training a FinBERT model:

```mermaid
flowchart TD
    A["Initialize Config"] --> B["Create FinBert Instance"]
    B --> C["Prepare Model"]
    C --> D["Get Training Data"]
    D --> E["Create Model"]
    
    subgraph "Optional"
        F["Freeze Layers"]
    end
    
    E --> F
    F --> G["Train Model"]
    G --> H["Evaluate Model"]
    H --> I["Save Model"]
    
    J["Class Weights"] --> G
    K["Discriminative Learning Rates"] --> G
    L["Gradual Unfreezing"] --> G
```

This workflow is demonstrated in the example notebook, which shows the complete process from configuration setup to model evaluation.

Sources: [notebooks/finbert_training.ipynb:7-599]()

## 9. Example Usage

The complete training process is implemented in the [finbert_training.ipynb]() notebook. Here's a summary of the steps:

1. Set up environment and import required modules
2. Define paths for data and model
3. Configure training parameters
4. Initialize FinBert with the configuration
5. Prepare the model with label list
6. Get training data
7. Create the model
8. (Optional) Freeze layers for faster training
9. Train the model
10. Evaluate the model on test data
11. Generate classification report

After training, the model can be used for prediction as demonstrated in the [Prediction](#4.2) section.

Sources: [notebooks/finbert_training.ipynb:1-1038]()

---

# Page: Prediction

# Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/predict.py](scripts/predict.py)

</details>



This page documents how to use FinBERT to predict sentiment in financial texts. FinBERT's prediction functionality allows you to analyze sentiment in financial documents, classifying text into positive, negative, or neutral categories. For information about training the model, see [Training](#4.1); for deploying the model as a web service, see [Web Service](#4.3).

## Overview of Prediction Process

FinBERT's prediction capability is primarily accessed through the `predict.py` script, which takes financial text as input and produces sentiment predictions as output. The prediction process transforms raw financial text into sentiment predictions through a series of steps.

```mermaid
flowchart TD
    A["Financial Text (.txt)"] --> B["Text Loading"]
    B --> C["Tokenization"]
    C --> D["Feature Extraction"]
    D --> E["Model Inference"]
    F["Pre-trained FinBERT Model"] --> E
    E --> G["Sentiment Probabilities"]
    G --> H["Classification Decision"]
    G --> I["Sentiment Score Calculation"]
    H --> J["CSV Output"]
    I --> J
```

The prediction pipeline handles the entire process from loading text to producing final sentiment classifications. The system first processes the input text into tokens that the model can understand, runs these through the pre-trained FinBERT model, and then processes the output probabilities to determine sentiment classification.

Sources: [scripts/predict.py:1-27](scripts/predict.py:1-27), [README.md:70-75](README.md:70-75)

## Using the Prediction Script

The simplest way to use FinBERT for prediction is via the command line using the provided `predict.py` script. This script accepts a text file as input and produces a CSV file containing sentiment predictions.

```mermaid
flowchart LR
    A["User"] --> B["predict.py Script"]
    B -- "Reads" --> C["Input Text File"]
    B -- "Loads" --> D["FinBERT Model"]
    B -- "Writes" --> E["predictions.csv"]

    subgraph "Command Arguments"
        F["--text_path"]
        G["--output_dir"]
        H["--model_path"]
    end

    F --> B
    G --> B
    H --> B
```

### Basic Usage

To predict sentiment in a financial text file, use the following command:

```bash
python predict.py --text_path test.txt --output_dir output/ --model_path models/classifier_model/finbert-sentiment
```

Command-line arguments:
- `--text_path`: Path to the input text file containing financial text
- `--output_dir`: Directory where the prediction results will be saved
- `--model_path`: Path to the pre-trained FinBERT sentiment model

Sources: [scripts/predict.py:7-15](scripts/predict.py:7-15), [README.md:72-75](README.md:72-75)

## Prediction Implementation

The prediction process is implemented in the `predict.py` script, which relies on the `predict` function from the FinBERT module. The script loads a pre-trained model using Hugging Face's `AutoModelForSequenceClassification` and then passes the text and model to the `predict` function.

```mermaid
classDiagram
    class predict_script {
        +parse_arguments()
        +load_text_from_file()
        +load_model()
        +call_predict_function()
    }
    
    class finbert_module {
        +predict(text, model, write_to_csv, path)
    }
    
    class AutoModelForSequenceClassification {
        +from_pretrained(model_path, num_labels)
    }
    
    predict_script --> finbert_module: calls
    predict_script --> AutoModelForSequenceClassification: uses
```

The key steps in the prediction implementation are:
1. Load the text file content
2. Initialize the pre-trained FinBERT model
3. Call the `predict` function to process the text and generate sentiment predictions
4. Save the results to a CSV file

Sources: [scripts/predict.py:1-27](scripts/predict.py:1-27)

## Understanding Prediction Output

The prediction script produces a CSV file with the following columns:

| Column | Description |
|--------|-------------|
| sentence | The input text segment being analyzed |
| probabilities | Softmax probabilities for each sentiment class |
| prediction | The predicted sentiment class (positive, negative, or neutral) |
| sentiment_score | Calculated as (probability of positive - probability of negative) |

### Sentiment Score Interpretation

The sentiment score ranges from -1 to 1:
- Values close to 1: Strongly positive sentiment
- Values close to 0: Neutral sentiment or mixed signals
- Values close to -1: Strongly negative sentiment

This scoring system allows for more nuanced analysis beyond the categorical predictions, enabling users to gauge the strength of sentiment in financial texts.

```mermaid
flowchart LR
    A["Prediction Output"] --> B["Sentence"]
    A --> C["Probability Values"]
    A --> D["Sentiment Class"]
    A --> E["Sentiment Score"]
    
    C --> F["prob_positive"]
    C --> G["prob_negative"]
    C --> H["prob_neutral"]
    
    E --> I["prob_positive - prob_negative"]
```

Sources: [README.md:70-71](README.md:70-71)

## Programmatic Usage

While the command-line script is convenient for many use cases, the `predict` function can also be called programmatically from Python code.

The basic pattern for using the prediction functionality in your code is:

```python
from finbert.finbert import predict
from transformers import AutoModelForSequenceClassification

# Load the model
model = AutoModelForSequenceClassification.from_pretrained('path/to/model', num_labels=3)

# Text to analyze
text = "Financial quarterly results exceeded expectations."

# Get predictions
predict(text, model, write_to_csv=True, path='path/to/output.csv')
```

This allows for integration of FinBERT sentiment analysis into larger applications or workflows.

Sources: [scripts/predict.py:1-27](scripts/predict.py:1-27)

## Best Practices for Prediction

For optimal results when using FinBERT for prediction:

1. **Text Preparation**: While the model can handle raw text, best results are obtained with clean, well-formed financial sentences.

2. **Batch Processing**: For large documents, consider splitting them into sentences or paragraphs before processing to get more granular sentiment analysis.

3. **Model Selection**: Make sure you're using the financial sentiment model rather than the base language model for sentiment predictions.

4. **Interpreting Results**: Look at both the categorical prediction and the sentiment score to get a complete picture of the sentiment.

5. **Context Awareness**: Be aware that financial sentiment is often context-dependent; the same phrase might have different implications in different market conditions.

## Technical Implementation Details

The prediction functionality relies on several key components:

1. **Hugging Face's Transformers Library**: FinBERT leverages the `AutoModelForSequenceClassification` class to load and run the pre-trained model.

2. **BERT Tokenizer**: The tokenizer converts text into token IDs that can be processed by the model.

3. **FinBERT Model**: The pre-trained model that has been fine-tuned on financial sentiment data.

4. **Prediction Logic**: The `predict` function in the FinBERT module handles the text processing, model inference, and result formatting.

```mermaid
flowchart TD
    A["Input Text"] --> B["BERT Tokenizer"]
    B --> C["Token IDs"]
    C --> D["FinBERT Model"]
    D --> E["Raw Logits"]
    E --> F["Softmax Function"]
    F --> G["Class Probabilities"]
    G --> H["Sentiment Decision"]
    G --> I["Score Calculation"]
    H --> J["Final Output"]
    I --> J
```

Sources: [scripts/predict.py:1-27](scripts/predict.py:1-27), [README.md:19-32](README.md:19-32)

## Conclusion

FinBERT's prediction functionality provides a straightforward way to analyze sentiment in financial texts. Whether used via the command-line script or programmatically, it offers valuable insights into the sentiment expressed in financial documents, news articles, or reports. The combination of categorical predictions and numerical sentiment scores makes it flexible for various analytical needs.

---

# Page: Web Service

# Web Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [main.py](main.py)

</details>



This document describes the Flask-based web service included in the FinBERT repository that enables sentiment analysis of financial texts through an HTTP API. The web service provides a simple way to integrate FinBERT's sentiment analysis capabilities into other applications without requiring direct Python integration.

For information about performing sentiment prediction via command-line scripts, see [Prediction](#4.2).

## Overview

The FinBERT web service is a lightweight Flask application that exposes the sentiment analysis model through a RESTful API. It loads a pre-trained FinBERT sentiment model and processes incoming text requests to return sentiment predictions.

```mermaid
graph LR
    A["Client"] -->|"HTTP POST Request"| B["Flask Web Service"]
    B -->|"JSON Response"| A
    B -->|"predict()"| C["FinBERT Sentiment Model"]
    C -->|"Sentiment Predictions"| B
    
    subgraph "Docker Container"
        B
        C
    end
```

Sources: [main.py:1-25](), [Dockerfile:1-10]()

## Architecture

The web service consists of several key components that work together to serve sentiment analysis predictions:

```mermaid
flowchart TB
    A["Flask Application<br>(main.py)"] -->|"loads"| B["Pre-trained<br>FinBERT Model"]
    C["Client Request"] -->|"POST /"| D["score() Endpoint"]
    D -->|"calls"| E["predict() Function"]
    E -->|"uses"| B
    E -->|"returns"| F["JSON Response<br>(Sentiment Predictions)"]
    D -->|"returns"| F
    
    subgraph "Web Service Components"
        A
        D
    end
    
    subgraph "FinBERT Components"
        B
        E
    end
```

Sources: [main.py:1-25](), [main.py:19-22]()

### Key Components

1. **Flask Application** - The web framework that handles HTTP requests and responses
2. **CORS Support** - Enables cross-origin resource sharing for browser-based clients
3. **Pre-trained FinBERT Model** - The sentiment analysis model loaded at startup
4. **API Endpoint** - A single endpoint that processes text and returns sentiment predictions

Sources: [main.py:1-17]()

## Setup and Deployment

The FinBERT web service can be deployed using Docker, which provides an isolated environment with all necessary dependencies.

### Docker Deployment

```mermaid
flowchart LR
    A["Dockerfile"] -->|"defines"| B["Container Image"]
    B -->|"includes"| C["Python + PyTorch"]
    B -->|"includes"| D["Flask + Dependencies"]
    B -->|"includes"| E["FinBERT Code"]
    B -->|"includes"| F["Pre-trained Models"]
    B -->|"exposes"| G["Port 8080"]
    B -->|"runs"| H["main.py"]
```

Sources: [Dockerfile:1-10](), [.dockerignore:1-5]()

The Dockerfile specifies:

1. Base image: PyTorch latest
2. Required dependencies: pytorch_pretrained_bert, numpy, pandas, nltk, Flask, flask-cors, transformers
3. Files to copy into the container: main.py, finbert directory, models directory
4. Port to expose: 8080
5. Command to run: `python3 /src/main.py`

To deploy using Docker:

1. Build the Docker image:
   ```bash
   docker build -t finbert-service .
   ```

2. Run the Docker container:
   ```bash
   docker run -p 8080:8080 finbert-service
   ```

Sources: [Dockerfile:1-10]()

## API Documentation

The FinBERT web service exposes a single API endpoint:

### Sentiment Analysis Endpoint

- **URL**: `/`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Request Body**:
  ```json
  {
    "text": "Financial text to analyze"
  }
  ```
- **Response**: JSON array of sentiment predictions

Example response:
```json
[
  {
    "sentence": "Financial text to analyze",
    "logit": [0.1234, 0.5678, 0.3456],
    "prediction": "positive",
    "sentiment_score": 0.5678
  }
]
```

Sources: [main.py:19-22]()

## How It Works

The web service follows a simple request-response flow:

```mermaid
sequenceDiagram
    participant Client
    participant Flask as "Flask App (main.py)"
    participant Endpoint as "score() Function"
    participant FinBERT as "predict() Function"
    participant Model as "FinBERT Model"
    
    Client->>Flask: POST / with JSON {"text": "..."}
    Flask->>Endpoint: Route request to score()
    Endpoint->>FinBERT: Call predict(text, model)
    FinBERT->>Model: Process text through model
    Model-->>FinBERT: Return predictions
    FinBERT-->>Endpoint: Return pandas DataFrame
    Endpoint-->>Flask: Convert DataFrame to JSON
    Flask-->>Client: Return JSON response
```

1. The client sends a POST request to the web service with a JSON payload containing the text to analyze.
2. The Flask application routes the request to the `score()` function.
3. The `score()` function extracts the text from the request and calls the FinBERT `predict()` function.
4. The `predict()` function processes the text through the FinBERT model and returns the predictions as a pandas DataFrame.
5. The `score()` function converts the DataFrame to JSON and returns it to the client.

Sources: [main.py:19-22]()

## Implementation Details

The Flask application is defined in `main.py` with the following key components:

1. **Application Initialization**:
   - Creates a Flask application
   - Enables CORS to allow cross-origin requests
   - Loads the pre-trained FinBERT model at startup

   ```python
   app = Flask(__name__)
   CORS(app)
   model = BertForSequenceClassification.from_pretrained('/src/models/classifier_model/finbert-sentiment', num_labels=3, cache_dir=None)
   ```

2. **API Endpoint**:
   - Defines a single POST endpoint at the root URL
   - Extracts text from the JSON request
   - Calls the FinBERT `predict()` function
   - Returns the result as JSON

   ```python
   @app.route("/",methods=['POST'])
   def score():
       text=request.get_json()['text']
       return(predict(text, model).to_json(orient='records'))
   ```

3. **Server Configuration**:
   - Runs the server on all interfaces (0.0.0.0)
   - Uses port 8080
   - Disables debug mode
   - Enables threading

   ```python
   app.run(host='0.0.0.0', port=8080, debug=False, threaded=True)
   ```

Sources: [main.py:13-25]()

## Usage Examples

### Using cURL

```bash
curl -X POST \
  http://localhost:8080/ \
  -H 'Content-Type: application/json' \
  -d '{"text": "The company reported strong earnings growth this quarter."}'
```

### Using Python Requests

```python
import requests
import json

url = "http://localhost:8080/"
payload = {"text": "The company reported strong earnings growth this quarter."}
headers = {"Content-Type": "application/json"}

response = requests.post(url, data=json.dumps(payload), headers=headers)
predictions = response.json()
print(predictions)
```

## Customization

### Using a Different Model

To use a different pre-trained model, you can modify the model loading line in `main.py`:

```python
model = BertForSequenceClassification.from_pretrained('/path/to/your/model', num_labels=3, cache_dir=None)
```

### Changing the Port

To change the port the service runs on, modify the `app.run()` line in `main.py`:

```python
app.run(host='0.0.0.0', port=your_port, debug=False, threaded=True)
```

You would also need to update the `EXPOSE` directive in the Dockerfile to match the new port.

Sources: [main.py:24-25](), [Dockerfile:9]()

## Security Considerations

The current implementation has minimal security features:

1. No authentication is implemented
2. CORS is enabled for all origins
3. The service accepts requests from any IP address

For production deployments, consider:

1. Adding authentication (e.g., API keys, OAuth)
2. Restricting CORS to specific origins
3. Running behind a reverse proxy (e.g., Nginx)
4. Implementing rate limiting

Sources: [main.py:1-25]()

## Performance Considerations

The web service loads the model at startup, which provides good performance for subsequent requests. The service is configured with threading enabled, allowing it to handle multiple requests concurrently.

For high-traffic scenarios, consider:

1. Scaling horizontally (multiple containers)
2. Using a production-grade WSGI server (e.g., Gunicorn, uWSGI)
3. Implementing request queuing and load balancing

Sources: [main.py:24-25]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING](CONTRIBUTING)
- [finbert/finbert.py](finbert/finbert.py)

</details>



This guide provides technical information for developers who want to understand, modify, or extend the FinBERT codebase. It focuses on the core architecture, development workflow, and code organization to help you effectively work with the codebase.

For detailed information about the project structure, see [Project Structure](#5.1). For specific guidelines on extending the model for different financial NLP tasks, see [Extending the Model](#5.2).

## Core Components and Architecture

FinBERT is built upon BERT (Bidirectional Encoder Representations from Transformers) with specific adaptations for financial text analysis. The core components are implemented in the `finbert.py` file.

### High-level System Architecture

**FinBERT System Architecture Diagram**
```mermaid
graph TD
    A["FinBERT System"] --> B["Config Class"]
    A --> C["FinBert Class"]
    A --> D["predict() Function"]
    
    C --> E["prepare_model()"]
    C --> F["get_data()"]
    C --> G["create_the_model()"]
    C --> H["get_loader()"]
    C --> I["train()"]
    C --> J["evaluate()"]
    
    B -.-> C
    J -.-> D
```

Sources: [finbert/finbert.py:22-641]()

### Key Class Relationships

**FinBERT Class Relationships**
```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: BertModel
        +model_dir: str
        +max_seq_length: int
        +train_batch_size: int
        +learning_rate: float
        +num_train_epochs: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
    }
    
    class FinBert {
        -config: Config
        -device: torch.device
        -tokenizer: AutoTokenizer
        -processor: FinSentProcessor
        +prepare_model(label_list)
        +get_data(phase)
        +create_the_model()
        +get_loader(examples, phase)
        +train(train_examples, model)
        +evaluate(model, examples)
    }
    
    class predict {
        <<function>>
        predict(text, model, write_to_csv, path, use_gpu, gpu_name, batch_size)
    }
    
    Config --> FinBert: "configures"
    FinBert ..> predict: "enables inference"
```

Sources: [finbert/finbert.py:23-111](), [finbert/finbert.py:114-578](), [finbert/finbert.py:581-640]()

## Development Workflow

### Setting Up for Development

To set up your development environment for FinBERT:

1. Clone the repository:
```bash
git clone https://github.com/ProsusAI/finBERT.git
cd finBERT
```

2. Review the CONTRIBUTING guide for important information about the contribution process.

Sources: [CONTRIBUTING:1-7]()

### Contribution Guidelines

When contributing to FinBERT:

1. Contact the maintainers before making significant changes at the email addresses listed in the CONTRIBUTING file.
2. If you find a bug, submit an issue or a pull request with a fix to the GitHub repository.

Sources: [CONTRIBUTING:1-7]()

## Core Classes Deep Dive

### The Config Class

The `Config` class stores all the configuration parameters for model training and evaluation.

```mermaid
graph TD
    A["Config.__init__()"] --> B["Store data paths"]
    A --> C["Store model parameters"]
    A --> D["Store training parameters"]
    A --> E["Store fine-tuning options"]
```

Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| data_dir | Path for datasets | Required |
| bert_model | The BERT model to use | Required |
| model_dir | Path to save the model | Required |
| max_seq_length | Max sequence length | 64 |
| train_batch_size | Batch size for training | 32 |
| learning_rate | Learning rate | 5e-5 |
| num_train_epochs | Number of epochs | 10.0 |
| output_mode | Classification or regression | 'classification' |
| discriminate | Use discriminative fine-tuning | True |
| gradual_unfreeze | Gradually unfreeze layers | True |

Sources: [finbert/finbert.py:23-111]()

### The FinBert Class

The `FinBert` class is the central component, responsible for all aspects of model management.

```mermaid
flowchart TD
    A["FinBert"] --> B["prepare_model()"]
    A --> C["get_data()"]
    A --> D["create_the_model()"]
    A --> E["get_loader()"]
    A --> F["train()"]
    A --> G["evaluate()"]
    
    B --> B1["Set up processor"]
    B --> B2["Configure device"]
    B --> B3["Set random seeds"]
    B --> B4["Initialize tokenizer"]
    
    C --> C1["Load examples"]
    C --> C2["Calculate class weights"]
    
    D --> D1["Apply model configuration"]
    D --> D2["Set up discriminative learning rates if enabled"]
    D --> D3["Configure optimizer and scheduler"]
    
    E --> E1["Convert examples to features"]
    E --> E2["Create TensorDataset"]
    E --> E3["Create DataLoader with appropriate sampler"]
    
    F --> F1["Load validation data"]
    F --> F2["Train for specified epochs"]
    F --> F3["Validate after each epoch"]
    F --> F4["Save best model"]
    
    G --> G1["Make predictions"]
    G --> G2["Create evaluation DataFrame"]
```

Sources: [finbert/finbert.py:114-578]()

### The Prediction Function

The `predict` function handles the inference workflow for sentiment analysis.

```mermaid
flowchart LR
    A["predict()"] --> B["Tokenize text into sentences"]
    B --> C["Process sentences in batches"]
    C --> D["Create features for each sentence"]
    D --> E["Run model inference"]
    E --> F["Apply softmax to logits"]
    F --> G["Calculate sentiment scores"]
    G --> H["Return results DataFrame"]
```

Sources: [finbert/finbert.py:581-640]()

## Advanced Features

### Discriminative Fine-tuning

Discriminative fine-tuning applies different learning rates to different layers of the model. This technique is implemented in the `create_the_model` method.

**Discriminative Fine-tuning Implementation Flow**

```mermaid
flowchart TD
    A["create_the_model()"] --> B{"config.discriminate?"}
    B -->|"Yes"| C["Set up encoder parameter groups with layer-specific rates"]
    B -->|"No"| D["Use same learning rate for all parameters"]
    C --> E["Higher rates for higher layers"]
    E --> F["Create optimizer with grouped parameters"]
    D --> F
```

In the code, learning rates are calculated as:
```
lr / (dft_rate ** (12 - i))
```
where `i` is the layer number, resulting in lower learning rates for lower layers.

Sources: [finbert/finbert.py:210-293]()

### Gradual Unfreezing

Gradual unfreezing incrementally unfreezes layers during training, starting from the top (task-specific) layers. This technique is implemented in the `train` method.

**Gradual Unfreezing Implementation Flow**

```mermaid
flowchart TD
    A["train()"] --> B{"config.gradual_unfreeze?"}
    B -->|"Yes"| C["Initially freeze all BERT parameters"]
    B -->|"No"| D["All parameters trainable from start"]
    C --> E["Unfreeze layers progressively by epoch"]
    C --> F["Start with top layers"]
    F --> G["Move to lower layers"]
    E --> H["Continue training"]
    D --> H
```

Sources: [finbert/finbert.py:347-496]()

## Model Training and Evaluation Process

The training and evaluation process involves several key steps:

**Training and Evaluation Flow**

```mermaid
flowchart LR
    A["prepare_model()"] --> B["get_data('train')"]
    B --> C["create_the_model()"]
    C --> D["train()"]
    D --> E["evaluate()"]
    
    subgraph "Train Loop"
        D1["For each epoch"]
        D2["For each batch"]
        D3["Apply gradual unfreezing if enabled"]
        D4["Forward pass"]
        D5["Calculate loss"]
        D6["Backward pass"]
        D7["Update parameters"]
        D8["Validate model"]
        D9["Save if best performance"]
        
        D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7 --> D2
        D1 --> D8 --> D9 --> D1
    end
    
    D --> D1
```

Sources: [finbert/finbert.py:347-496](), [finbert/finbert.py:498-578]()

## Key Implementation Details

### Data Processing

The data processing pipeline converts raw text into features that can be consumed by the model:

```mermaid
flowchart LR
    A["Raw Text"] --> B["InputExample objects"]
    B --> C["convert_examples_to_features()"]
    C --> D["InputFeatures objects"]
    D --> E["TensorDataset"]
    E --> F["DataLoader"]
```

Sources: [finbert/finbert.py:295-345]()

### Model Evaluation

The `evaluate` method processes examples and returns evaluation metrics:

```mermaid
flowchart TD
    A["evaluate()"] --> B["Create evaluation DataLoader"]
    B --> C["Set model to evaluation mode"]
    C --> D["For each batch"]
    D --> E["Run model inference"]
    E --> F["Calculate loss"]
    F --> G["Collect predictions and labels"]
    G --> H["Create evaluation DataFrame"]
```

Sources: [finbert/finbert.py:498-578]()

## Next Steps

For detailed information about the project structure, including key files and directories, see [Project Structure](#5.1).

For guidelines on extending or modifying the FinBERT model for different financial NLP tasks, see [Extending the Model](#5.2).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [finbert/__init__.py](finbert/__init__.py)

</details>



This page provides a technical overview of the FinBERT repository structure, explaining key files, directories, and their relationships. It serves as a guide for developers who want to understand, modify, or extend the codebase. For information about extending the model for different financial NLP tasks, see [Extending the Model](#5.2).

## Repository Organization

The FinBERT repository follows a straightforward organization that separates the core library code, models, data, and scripts. Below is the high-level directory structure:

```mermaid
graph TD
    A["finBERT Repository Root"] --> B["finbert/"]
    A --> C["scripts/"]
    A --> D["models/"]
    A --> E["data/"]
    A --> F["finbert_training.ipynb"]
    A --> G["predict.py"]
    A --> H["environment.yml"]
    A --> I["config.json"]
    A --> J["main.py"]
    
    B --> B1["__init__.py"]
    B --> B2["modeling.py"]
    B --> B3["utils.py"]
    
    C --> C1["datasets.py"]
    
    D --> D1["language_model/"]
    D --> D2["classifier_model/"]
    
    D2 --> D21["finbert-sentiment/"]
    D21 --> D211["pytorch_model.bin"]
    D21 --> D212["config.json"]
    
    E --> E1["sentiment_data/"]
    E1 --> E11["train.csv"]
    E1 --> E12["validation.csv"]
    E1 --> E13["test.csv"]
```

Sources: [README.md:1-86](), [.gitignore:1-38]()

## Key Directories

| Directory | Purpose |
|-----------|---------|
| `finbert/` | Core library files for the FinBERT model and utilities |
| `scripts/` | Helper scripts, including dataset preparation |
| `models/` | Directory for storing trained models |
| `data/` | Directory for storing training, validation, and test datasets |

Sources: [README.md:20-33](), [README.md:34-47]()

## Key Files

| File | Purpose |
|------|---------|
| `finbert_training.ipynb` | Jupyter notebook for training the FinBERT sentiment analysis model |
| `predict.py` | Script for running sentiment predictions on text files |
| `main.py` | Flask web service for sentiment analysis |
| `environment.yml` | Conda environment configuration file |
| `config.json` | Model configuration parameters |
| `scripts/datasets.py` | Script for preparing and splitting datasets |

Sources: [README.md:49-65](), [README.md:69-75]()

## Model Storage Structure

FinBERT uses a specific structure for storing models:

```mermaid
graph TD
    A["models/"] --> B["language_model/"]
    A --> C["classifier_model/"]
    
    B --> B1["pytorch_model.bin"]
    B --> B2["config.json"]
    
    C --> C1["finbert-sentiment/"]
    C1 --> C11["pytorch_model.bin"]
    C1 --> C12["config.json"]
```

Pre-trained models should be downloaded and placed according to this structure. The language model is stored in `models/language_model/` while the sentiment analysis model is stored in `models/classifier_model/finbert-sentiment/`.

Sources: [README.md:21-32]()

## Code Organization and Relationships

The following diagram illustrates how the key components in the codebase interact with each other:

```mermaid
flowchart TD
    A["finbert_training.ipynb"] -->|"uses"| B["finbert/utils.py"]
    A -->|"loads"| C["config.json"]
    A -->|"reads"| D["data/sentiment_data/train.csv"]
    A -->|"reads"| E["data/sentiment_data/validation.csv"]
    A -->|"saves model to"| F["models/classifier_model/finbert-sentiment/"]
    
    G["predict.py"] -->|"loads model from"| F
    G -->|"reads"| H["input text file"]
    G -->|"outputs"| I["predictions.csv"]
    
    J["scripts/datasets.py"] -->|"creates"| D
    J -->|"creates"| E
    J -->|"creates"| K["data/sentiment_data/test.csv"]
    
    L["main.py"] -->|"loads model from"| F
    L -->|"provides"| M["Flask web service"]
```

Sources: [README.md:49-65](), [README.md:69-75]()

## Data Processing Flow

This diagram illustrates how data flows through the FinBERT system during both training and inference:

```mermaid
flowchart LR
    A["Financial Text Data"] --> B["scripts/datasets.py"]
    B -->|"splits into"| C["Train/Val/Test Sets"]
    
    C --> D["finbert_training.ipynb"]
    D -->|"trains"| E["FinBERT Model"]
    E -->|"saved to"| F["models/classifier_model/finbert-sentiment/pytorch_model.bin"]
    
    G["New Text"] --> H["predict.py"]
    F -->|"loaded by"| H
    H -->|"outputs"| I["Sentiment Predictions"]
    
    J["API Request"] --> K["main.py"]
    F -->|"loaded by"| K
    K -->|"returns"| L["Sentiment Response"]
```

Sources: [README.md:34-47](), [README.md:69-75]()

## Configuration System

The configuration in FinBERT is primarily handled through two files:

1. `environment.yml` - Conda environment configuration for installing dependencies
2. `config.json` - Model configuration parameters

The model configuration parameters include:

```mermaid
graph TD
    A["config.json"] --> B["data_dir"]
    A --> C["bert_model"]
    A --> D["num_train_epochs"]
    A --> E["model_dir"]
    A --> F["max_seq_length"]
    A --> G["train_batch_size"]
    A --> H["learning_rate"]
    A --> I["output_mode"]
    A --> J["warm_up_proportion"]
    A --> K["local_rank"]
    A --> L["discriminate"]
    A --> M["gradual_unfreeze"]
```

These configuration parameters control the behavior of the training process and model architecture.

Sources: [README.md:52-65]()

## Model Training Configuration

The training parameters are defined in the `finbert_training.ipynb` notebook:

```
config = Config(
    data_dir=cl_data_path,
    bert_model=bertmodel,
    num_train_epochs=4.0,
    model_dir=cl_path,
    max_seq_length = 64,
    train_batch_size = 32,
    learning_rate = 2e-5,
    output_mode='classification',
    warm_up_proportion=0.2,
    local_rank=-1,
    discriminate=True,
    gradual_unfreeze=True
)
```

The last two parameters (`discriminate` and `gradual_unfreeze`) are techniques used to prevent catastrophic forgetting during fine-tuning.

Sources: [README.md:52-67]()

## Dataset Structure and Preparation

FinBERT uses two main datasets:

1. Reuters TRC2 - For language model training (not publicly available)
2. Financial PhraseBank - For sentiment analysis fine-tuning

The sentiment data should be structured as follows:

```mermaid
graph TD
    A["data/"] --> B["sentiment_data/"]
    B --> C["train.csv"]
    B --> D["validation.csv"]
    B --> E["test.csv"]
```

These files can be created by using the `scripts/datasets.py` script:

```bash
python scripts/datasets.py --data_path <path to Sentences_50Agree.txt>
```

Sources: [README.md:34-47]()

## Usage Workflow Components

The following diagram illustrates the main workflow components in the FinBERT system:

```mermaid
flowchart LR
    A["environment.yml"] -->|"creates"| B["Conda Environment"]
    B -->|"enables"| C["Training Process"]
    B -->|"enables"| D["Prediction Process"]
    B -->|"enables"| E["Web Service"]
    
    F["finbert_training.ipynb"] -->|"implements"| C
    G["predict.py"] -->|"implements"| D
    H["main.py"] -->|"implements"| E
    
    I["config.json"] -->|"configures"| C
    I -->|"configures"| D
    I -->|"configures"| E
```

Sources: [README.md:13-19](), [README.md:49-51](), [README.md:69-75]()

## Core Classes and Their Relationships

The core classes in the FinBERT system have the following relationships:

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: str
        +model_dir: str
        +learning_rate: float
        +train_batch_size: int
        +num_train_epochs: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
    }
    
    class FinBert {
        -config: Config
        -device: torch.device
        -tokenizer: BertTokenizer
        -processor: FinSentProcessor
        +prepare_model()
        +get_data()
        +create_the_model()
        +train()
        +evaluate()
    }
    
    class InputExample {
        +guid: str
        +text: str
        +label: str
    }
    
    class InputFeatures {
        +input_ids: List[int]
        +attention_mask: List[int]
        +token_type_ids: List[int]
        +label_id: int
    }
    
    class DataProcessor {
        +_read_tsv()
    }
    
    class FinSentProcessor {
        +get_examples()
        +get_labels()
        +_create_examples()
    }
    
    Config --> FinBert
    DataProcessor <|-- FinSentProcessor
    FinSentProcessor ..> InputExample: creates
    InputExample ..> InputFeatures: converted via convert_examples_to_features
    FinBert ..> FinSentProcessor: uses
```

This diagram shows the key classes in the FinBERT system and their relationships. The `Config` class contains parameters for the `FinBert` class, which orchestrates the model creation, training, and evaluation. The `FinSentProcessor` processes financial sentiment data, creating `InputExample` objects that are converted to `InputFeatures` for the model.

## Gitignore Configuration

The `.gitignore` file indicates which directories and files are excluded from version control:

| Excluded Items | Reason |
|----------------|--------|
| `data/` | Contains potentially large datasets |
| `models/` | Contains large model files |
| `__pycache__/` | Python cache files |
| `.ipynb_checkpoints` | Jupyter notebook checkpoints |
| Various Python and IDE-specific files | Temporary/generated files |

This configuration helps manage repository size and avoids tracking files that should be generated locally.

Sources: [.gitignore:1-38]()

## Large File Handling

The `.gitattributes` file specifies that binary files (*.bin) should be handled by Git LFS (Large File Storage):

```
*.bin filter=lfs diff=lfs merge=lfs -text
*bin filter=lfs diff=lfs merge=lfs -text
```

This is important for managing the large model files (`pytorch_model.bin`) efficiently in version control.

Sources: [.gitattributes:1-3]()

This project structure documentation provides a comprehensive overview of the FinBERT repository organization and the relationships between different components, enabling developers to navigate and extend the codebase effectively.

---

# Page: Extending the Model

# Extending the Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finbert/finbert.py](finbert/finbert.py)
- [finbert/utils.py](finbert/utils.py)

</details>



This page provides comprehensive guidance for developers who want to extend or modify the FinBERT model for different financial NLP tasks beyond the default sentiment analysis. For basic usage of the existing model, see [Usage and Examples](#4), and for understanding the core architecture, see [Model Architecture](#2).

## Understanding Extension Points

FinBERT offers several ways to extend its functionality for new financial NLP tasks:

1. **Task adaptation** - Modifying the model for classification tasks beyond sentiment analysis
2. **Domain adaptation** - Fine-tuning for specific financial subdomains
3. **Architecture customization** - Adjusting the model's structure and training parameters
4. **Data processing pipeline extension** - Creating custom processors for new data formats

## Model Architecture Overview

Before extending FinBERT, it's important to understand its architecture:

```mermaid
graph TD
    A["FinBert Class"] --> B["Config Object"]
    A --> C["Model Preparation"]
    A --> D["Data Loading"]
    A --> E["Training & Evaluation"]
    
    B --> B1["Training Parameters"]
    B --> B2["Model Architecture"]
    B --> B3["Advanced Training Techniques"]
    
    C --> C1["Tokenizer"]
    C --> C2["Processor Selection"]
    
    D --> D1["DataProcessor"]
    D --> D2["InputExample"]
    D --> D3["InputFeatures"]
    
    E --> E1["Optimizer Configuration"]
    E --> E2["Training Loop"]
    E --> E3["Evaluation Metrics"]
    
    F["Extension Points"] --> F1["Custom Processors"]
    F --> F2["Task-Specific Configurations"]
    F --> F3["Fine-tuning Parameters"]
    F --> F4["Custom Metrics"]
```

Sources: [finbert/finbert.py:114-577](), [finbert/utils.py:27-115]()

## Customizing the Configuration

The `Config` class provides extensive customization options for model behavior. These parameters affect model performance and are the first extension point for adapting to new tasks.

### Key Configuration Parameters

| Parameter | Description | Use Case for Extension |
|-----------|-------------|------------------------|
| `output_mode` | Classification or regression | Change for regression tasks |
| `max_seq_length` | Maximum token sequence length | Adjust for longer financial documents |
| `learning_rate` | Training learning rate | Task-specific tuning |
| `discriminate` | Whether to use discriminative fine-tuning | Domain adaptation |
| `gradual_unfreeze` | Whether to gradually unfreeze layers | Specialized fine-tuning |
| `encoder_no` | Starting encoder layer for fine-tuning | Layer-specific adaptations |

Example of creating a custom configuration for a different financial NLP task:

```mermaid
graph LR
    A["Default Config"] --> B["Task-Specific Config"]
    
    B --> C1["Classification → Regression"]
    B --> C2["Seq Length: 64 → 128"]
    B --> C3["Learning Rate: 5e-5 → 2e-5"]
    B --> C4["Discriminative Fine-tuning: true"]
    
    D["Use Cases"] --> D1["Financial Number Prediction"]
    D --> D2["Long Document Analysis"]
    D --> D3["Low-resource Domain Adaptation"]
```

Sources: [finbert/finbert.py:23-111]()

## Creating Custom Data Processors

To extend FinBERT for new tasks, you often need to create custom data processors that inherit from the `DataProcessor` class.

### Steps to Create a Custom Processor

1. Create a new class that inherits from `DataProcessor`
2. Implement the `get_examples()` method to process your data format
3. Implement the `get_labels()` method to define your task's labels
4. Implement the `_create_examples()` method to transform raw data into `InputExample` objects

```mermaid
classDiagram
    class DataProcessor {
        +_read_tsv(input_file)
    }
    
    class FinSentProcessor {
        +get_examples(data_dir, phase)
        +get_labels()
        +_create_examples(lines, set_type)
    }
    
    class CustomFinancialProcessor {
        +get_examples(data_dir, phase)
        +get_labels()
        +_create_examples(lines, set_type)
        +task_specific_preprocessing(data)
    }
    
    DataProcessor <|-- FinSentProcessor
    DataProcessor <|-- CustomFinancialProcessor
    
    CustomFinancialProcessor ..> InputExample : "creates"
```

Sources: [finbert/utils.py:63-115]()

## Fine-tuning for New Tasks

For new financial NLP tasks, you'll need to adjust the fine-tuning process. FinBERT provides advanced training techniques that can be customized.

### Discriminative Fine-tuning

FinBERT implements discriminative fine-tuning, which applies different learning rates to different layers of the model. This is especially useful when adapting to specific financial domains.

```mermaid
graph TD
    A["Discriminative Fine-tuning"] --> B["Lower Layers (Domain Knowledge)"]
    A --> C["Middle Layers"]
    A --> D["Upper Layers (Task-Specific)"]
    
    B --> B1["Smaller Learning Rate"]
    C --> C1["Medium Learning Rate"]
    D --> D1["Larger Learning Rate"]
    
    E["Use when:"] --> E1["Adapting to New Financial Subdomain"]
    E --> E2["Limited Training Data"]
    E --> E3["Preserving General Financial Knowledge"]
```

The discriminative fine-tuning is implemented in the `create_the_model()` method of the `FinBert` class [finbert/finbert.py:225-268]().

Sources: [finbert/finbert.py:210-293]()

### Gradual Unfreezing

Gradual unfreezing progressively unfreezes deeper and deeper layers during training. This technique helps prevent catastrophic forgetting when adapting to new domains.

```mermaid
flowchart LR
    subgraph "Training Timeline"
        A1["Start Training"] --> A2["1/3 of Training"] --> A3["2/3 of Training"] --> A4["End of Training"]
    end
    
    subgraph "Layer Unfreezing"
        B1["Only Output Layer"] --> B2["+ Upper Encoders"] --> B3["+ Middle Encoders"] --> B4["+ Lower Encoders & Embeddings"]
    end
    
    A1 -.-> B1
    A2 -.-> B2
    A3 -.-> B3
    A4 -.-> B4
```

The implementation of gradual unfreezing can be found in the `train()` method [finbert/finbert.py:387-406]().

Sources: [finbert/finbert.py:347-496]()

## Implementing Custom Loss Functions

For different tasks, you may need to implement custom loss functions. The default implementation supports both classification (CrossEntropyLoss) and regression (MSELoss).

To implement a custom loss function, you'll need to modify the relevant sections in the `train()` and `evaluate()` methods:

```mermaid
graph TD
    A["Loss Function Selection"] --> B["Classification Task"]
    A --> C["Regression Task"]
    A --> D["Custom Task"]
    
    B --> B1["CrossEntropyLoss"]
    C --> C1["MSELoss"]
    D --> D1["Custom Loss"]
    
    E["Implementation Locations"] --> E1["train() method"]
    E --> E2["evaluate() method"]
    E --> E3["predict() function"]
```

Sources: [finbert/finbert.py:415-420](), [finbert/finbert.py:460-465](), [finbert/finbert.py:538-543]()

## Custom Prediction Pipeline

The `predict()` function can be extended for custom task requirements. For example, you might need to adapt it for batch processing of financial documents or integrate with specific APIs.

### Steps to Customize the Prediction Pipeline:

1. Modify tokenization for your specific use case
2. Adjust the prediction logic based on your task (classification vs. regression)
3. Customize the output format for your application needs

```mermaid
flowchart LR
    A["Input Text"] --> B["Sentence Tokenization"]
    B --> C["BERT Tokenization"]
    C --> D["Batch Processing"]
    D --> E["Model Inference"]
    E --> F["Post-processing"]
    F --> G["Result Formatting"]
    
    H["Extension Points"] -.-> B
    H -.-> D
    H -.-> F
    H -.-> G
```

Sources: [finbert/finbert.py:581-640]()

## Example: Extending for Financial Number Prediction

Here's a concrete example of extending FinBERT for financial number prediction (e.g., predicting stock prices or financial metrics):

1. Create a custom configuration with regression output mode:
   ```python
   config = Config(
       data_dir='financial_numbers_data/',
       bert_model=model,
       model_dir='financial_numbers_model/',
       output_mode='regression',
       max_seq_length=128,
       learning_rate=2e-5,
       num_train_epochs=6.0,
       discriminate=True,
       gradual_unfreeze=True
   )
   ```

2. Implement a custom processor for financial number data:
   ```python
   class FinNumberProcessor(DataProcessor):
       def get_examples(self, data_dir, phase):
           return self._create_examples(self._read_tsv(os.path.join(data_dir, (phase + ".csv"))), phase)
           
       def get_labels(self):
           # For regression tasks, this can return None or a label range
           return None
           
       def _create_examples(self, lines, set_type):
           examples = []
           for (i, line) in enumerate(lines):
               if i == 0:
                   continue
               guid = "%s-%s" % (set_type, str(i))
               text = line[1]
               value = line[2]  # numerical value to predict
               examples.append(InputExample(guid=guid, text=text, label=value))
           return examples
   ```

3. Modify the training loop to use MSELoss for regression

4. Adapt the prediction function for numerical output

Sources: [finbert/finbert.py:114-577](), [finbert/utils.py:63-115]()

## Best Practices for Extending FinBERT

When extending FinBERT for new financial NLP tasks, consider these best practices:

1. **Domain-specific pre-training**: For highly specialized financial domains, consider additional pre-training on domain-specific corpora before fine-tuning

2. **Hyperparameter tuning**: Use validation performance to tune parameters like learning rate, batch size, and training epochs

3. **Data augmentation**: For limited training data, use techniques like back-translation or synonym replacement to augment your dataset

4. **Evaluation metrics**: Define appropriate metrics for your task (e.g., MSE for regression, F1-score for classification)

5. **Model size considerations**: For faster inference, consider knowledge distillation to create smaller models

6. **Cross-validation**: Use k-fold cross-validation to ensure robust performance, especially with limited data

## Integration with Custom Applications

To integrate your extended FinBERT model with custom applications:

```mermaid
graph TD
    A["Extended FinBERT Model"] --> B["Inference Pipeline"]
    B --> C["API Layer"]
    
    C --> D["Financial Dashboard"]
    C --> E["Trading System"]
    C --> F["Risk Analysis Tool"]
    
    B --> B1["Tokenization"]
    B --> B2["Inference"]
    B --> B3["Post-processing"]
    
    C --> C1["Input Validation"]
    C --> C2["Response Formatting"]
    C --> C3["Rate Limiting"]
```

The existing Flask web service can be modified to support your extended model. For more information on the web service, see [Web Service](#4.3).

Sources: [finbert/finbert.py:581-640]()