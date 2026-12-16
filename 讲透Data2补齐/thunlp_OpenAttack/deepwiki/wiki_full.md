# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/examples/example1.rst](docs/source/examples/example1.rst)
- [docs/source/examples/example2.rst](docs/source/examples/example2.rst)
- [docs/source/examples/example3.rst](docs/source/examples/example3.rst)
- [docs/source/examples/example4.rst](docs/source/examples/example4.rst)
- [docs/source/examples/example5.rst](docs/source/examples/example5.rst)
- [docs/source/examples/example6.rst](docs/source/examples/example6.rst)
- [docs/source/images/logo-small.png](docs/source/images/logo-small.png)
- [docs/source/images/logo.jpg](docs/source/images/logo.jpg)
- [docs/source/images/logo.svg](docs/source/images/logo.svg)
- [docs/source/images/toolkit_framework.png](docs/source/images/toolkit_framework.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/quickstart/installation.rst](docs/source/quickstart/installation.rst)
- [docs/source/quickstart/introduction.rst](docs/source/quickstart/introduction.rst)

</details>



OpenAttack is an open-source Python-based textual adversarial attack toolkit that handles the whole process of textual adversarial attacking, including preprocessing text, accessing victim models, generating adversarial examples, and evaluating attack performance. This framework provides a comprehensive solution for researchers and practitioners working on adversarial attacks against NLP models.

Sources: [README.md:28-28](https://github.com/thunlp/OpenAttack/blob/master/README.md), [docs/source/index.rst:64-65](https://github.com/thunlp/OpenAttack/blob/master/docs/source/index.rst)

## Framework Architecture

OpenAttack is designed with modularity, extensibility, and standardization in mind. The framework consists of seven main modules that work together to provide a complete workflow for textual adversarial attacks.

**OpenAttack Framework Architecture**
```mermaid
graph TD
    User(["User"]) --> OpenAttack
    
    subgraph "OpenAttack Framework"
        AttackEval["AttackEval"] --> Attacker["Attacker"]
        AttackEval --> Victim["Classifier/Victim"]
        AttackEval --> Metric["Attack Metrics"]
        
        Attacker --> Victim
        Attacker --> TextProcessor["TextProcessor"]
        Attacker --> AttackAssist["AttackAssist"]
        
        DataManager["DataManager"] --> Attacker
        DataManager --> Victim
        DataManager --> TextProcessor
        DataManager --> AttackAssist
    end
    
    subgraph "External"
        HuggingFace["HuggingFace Libraries"]
        Dataset["Datasets"]
    end
    
    HuggingFace --> Victim
    Dataset --> AttackEval
```

The seven main modules are:

1. **TextProcessor**: Processes the original text sequences to assist attack models in generating adversarial examples
2. **Victim**: Wraps victim models (classifiers) that are being attacked
3. **Attacker**: Contains various attack models implementing different strategies
4. **AttackAssist**: Provides word/character substitution methods and other components used by attack models
5. **Metric**: Offers several adversarial example quality metrics for evaluation
6. **AttackEval**: Orchestrates attack process and evaluation
7. **DataManager**: Manages all data and saved models used by other modules

Sources: [README.md:315-326](https://github.com/thunlp/OpenAttack/blob/master/README.md), [docs/source/index.rst:36-43](https://github.com/thunlp/OpenAttack/blob/master/docs/source/index.rst)

## Core Components

### AttackEval System

The `AttackEval` class is the central orchestrator that coordinates between attackers, victim models, and evaluation metrics. It handles the entire attack process, from dataset loading to result visualization.

**Attack Evaluation Workflow**
```mermaid
sequenceDiagram
    participant User as "User"
    participant AttackEval as "AttackEval"
    participant Attacker as "Attacker"
    participant Victim as "Victim Model"
    participant TextProcessor as "TextProcessor"
    participant Metric as "MetricCalculator"
    
    User->>AttackEval: "eval(dataset)"
    loop "For each sample"
        AttackEval->>Victim: "Check original prediction"
        AttackEval->>Attacker: "attack(victim, text, goal)"
        
        Attacker->>TextProcessor: "Tokenize text"
        Attacker->>Attacker: "Calculate word importance"
        
        Attacker->>AttackAssist: "Generate candidates"
        loop "Until success or max iterations"
            Attacker->>Victim: "Query for prediction"
            Victim-->>Attacker: "Return prediction"
            Attacker->>Attacker: "Update adversarial example"
        end
        
        Attacker-->>AttackEval: "Return adversarial example"
        AttackEval->>Metric: "Calculate evaluation metrics"
    end
    AttackEval-->>User: "Return evaluation results"
```

The `AttackEval` class provides several methods:
- `eval()`: Evaluates attacks on a dataset and reports results
- `ieval()`: Iterator version for processing samples one by one
- Methods to calculate attack success rate, average query times, and other metrics

Sources: [docs/source/examples/example1.rst:61-63](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example1.rst), [docs/source/examples/example5.rst:22-48](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example5.rst)

### Victim Models and Classifiers

OpenAttack provides a standardized interface for victim models through the `Classifier` class. This interface enables compatibility between different types of models and attack strategies.

**Classifier Hierarchy**
```mermaid
classDiagram
    Classifier <|-- TransformersClassifier
    Classifier <|-- CustomClassifier
    
    class Classifier {
        +get_pred(input_)
        +get_prob(input_)
    }
    
    class TransformersClassifier {
        -model
        -tokenizer
        -embedding_layer
        +get_pred(input_)
        +get_prob(input_)
        +get_grad(input_, labels)
    }
    
    class CustomClassifier {
        -model
        +get_pred(input_)
        +get_prob(input_)
    }
```

The different methods in the `Classifier` interface correspond to different levels of access required by attackers:
- `get_pred()`: Returns predictions (Decision-based access)
- `get_prob()`: Returns probability scores (Score-based access)
- `get_grad()`: Returns gradients (Gradient-based access)

Users can create custom classifiers by extending the `Classifier` class and implementing the required methods based on their model.

Sources: [docs/source/examples/example2.rst:19-40](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example2.rst), [README.md:110-147](https://github.com/thunlp/OpenAttack/blob/master/README.md)

### Data Management System

The `DataManager` provides a centralized way to manage datasets, pre-trained models, and other resources needed by the framework. It handles downloading, caching, and loading of resources.

```python
# Example usage of DataManager
victim = OpenAttack.DataManager.loadVictim("BERT.SST")
```

The `DataManager` provides methods for loading:
- Victim models (e.g., BERT fine-tuned on SST)
- Word embeddings
- Substitution dictionaries
- Language-specific resources
- Datasets

Sources: [docs/source/examples/example1.rst:17-19](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example1.rst), [README.md:99](https://github.com/thunlp/OpenAttack/blob/master/README.md)

### Metrics and Evaluation Measures

OpenAttack provides several metrics to evaluate the quality and effectiveness of adversarial attacks:

| Metric | Description |
|--------|-------------|
| `AttackSuccessRate` | Percentage of successful attacks |
| `Fluency` | Measures the fluency of generated adversarial examples |
| `GrammaticalErrors` | Counts grammatical errors in generated examples |
| `SemanticSimilarity` | Measures semantic similarity between original and adversarial examples |
| `EditDistance` | Calculates the edit distance between original and adversarial examples |
| `ModificationRate` | Percentage of words/characters modified |

Users can also define custom metrics by extending the `AttackMetric` class:

```python
class SentenceLength(OpenAttack.AttackMetric):
    NAME = "Input Length"
    def after_attack(self, input, adversarial_sample):
        return len(input["x"].split(" "))
```

Sources: [docs/source/examples/example4.rst:13-18](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example4.rst), [docs/source/examples/example4.rst:38-44](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example4.rst)

## Attack Strategies

OpenAttack implements numerous text attack strategies that can be categorized by perturbation level and required access to the victim model.

**Attack Model Hierarchy**
```mermaid
graph TD
    Attacker["Attacker"] --> ClassificationAttacker["ClassificationAttacker"]
    
    ClassificationAttacker --> SentenceAttackers["Sentence-level Attackers"]
    ClassificationAttacker --> WordAttackers["Word-level Attackers"]
    ClassificationAttacker --> CharAttackers["Character-level Attackers"]
    
    SentenceAttackers --> SEA["SEAAttacker"]
    SentenceAttackers --> SCPN["SCPNAttacker"]
    SentenceAttackers --> GAN["GANAttacker"]
    
    WordAttackers --> TextFooler["TextFoolerAttacker"]
    WordAttackers --> PWWS["PWWSAttacker"]
    WordAttackers --> Genetic["GeneticAttacker"]
    WordAttackers --> BERT["BERT-ATTACK"]
    WordAttackers --> BAE["BAEAttacker"]
    
    CharAttackers --> VIPER["VIPERAttacker"]
    CharAttackers --> DeepWordBug["DeepWordBugAttacker"]
    
    ClassificationAttacker --> TextBugger["TextBuggerAttacker"]
    ClassificationAttacker --> UAT["UATAttacker"]
    ClassificationAttacker --> HotFlip["HotFlipAttacker"]
```

**Attack Categorization**
```mermaid
graph TD
    subgraph "By Perturbation Level"
        SentenceLevel["Sentence-level"]
        WordLevel["Word-level"]
        CharLevel["Character-level"]
    end
    
    subgraph "By Required Access"
        Gradient["Gradient-based"]
        Score["Score-based"]
        Decision["Decision-based"]
        Blind["Blind"]
    end
    
    SentenceLevel --> SCPN["SCPNAttacker"]
    SentenceLevel --> GAN["GANAttacker"]
    
    WordLevel --> TextFooler["TextFoolerAttacker"]
    WordLevel --> PWWS["PWWSAttacker"]
    WordLevel --> Genetic["GeneticAttacker"]
    WordLevel --> BERT["BERT-ATTACK"]
    WordLevel --> BAE["BAEAttacker"]
    
    CharLevel --> VIPER["VIPERAttacker"]
    CharLevel --> DeepWordBug["DeepWordBugAttacker"]
    
    WordLevel -.-> TextBugger["TextBuggerAttacker"]
    CharLevel -.-> TextBugger
    
    Gradient --> HotFlip["HotFlipAttacker"]
    Gradient --> UAT["UATAttacker"]
    
    Score --> TextFooler
    Score --> PWWS
    Score --> Genetic
    
    Decision --> GAN
    
    Blind --> SCPN
```

| Attack Type | Description | Examples |
|-------------|-------------|----------|
| Sentence-level | Modifies entire sentences | SEA, SCPN, GAN |
| Word-level | Replaces individual words | TextFooler, PWWS, Genetic, BERT-ATTACK |
| Character-level | Modifies characters | VIPER, DeepWordBug |

| Access Type | Description | Examples |
|-------------|-------------|----------|
| Gradient-based | Requires access to model gradients | HotFlip, UAT |
| Score-based | Requires access to prediction scores | TextFooler, PWWS, Genetic |
| Decision-based | Requires only access to model decisions | GAN |
| Blind | Requires no access to the model | SCPN |

Sources: [README.md:261-309](https://github.com/thunlp/OpenAttack/blob/master/README.md), [README.md:73-77](https://github.com/thunlp/OpenAttack/blob/master/README.md)

## Text Processing Components

OpenAttack includes various text processing components used across different attack strategies:

### Word and Character Substitution

These components provide methods to generate alternative words or characters during attacks:

- `WordEmbeddingSubstitute`: Uses word embeddings to find similar words
- `HowNetSubstitute`: Uses HowNet for synonym generation
- `CounterFittedSubstitute`: Uses counter-fitted word vectors
- `ChineseSynonymSubstitute`: Provides synonyms for Chinese words
- `CharacterSubstitute`: Generates character-level substitutions

### Tokenizers

- `PunctTokenizer`: Tokenizes text based on punctuation
- `SpacyTokenizer`: Uses spaCy for tokenization
- `JiebaTokenizer`: Specialized tokenizer for Chinese

Sources: [docs/source/examples/example3.rst:80](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example3.rst), [README.md:322](https://github.com/thunlp/OpenAttack/blob/master/README.md)

## Usage Examples

### Basic Attack Workflow

```python
import OpenAttack as oa
import datasets

# Load victim model
victim = oa.loadVictim("BERT.SST")

# Load dataset
def dataset_mapping(x):
    return {
        "x": x["sentence"],
        "y": 1 if x["label"] > 0.5 else 0,
    }
dataset = datasets.load_dataset("sst", split="train[:20]").map(function=dataset_mapping)

# Choose an attacker
attacker = oa.attackers.PWWSAttacker()

# Prepare for attacking
attack_eval = oa.AttackEval(attacker, victim)

# Launch attacks and print results
attack_eval.eval(dataset, visualize=True)
```

Sources: [docs/source/examples/example1.rst:70-85](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example1.rst), [README.md:89-107](https://github.com/thunlp/OpenAttack/blob/master/README.md)

### Customized Victim Model

```python
import OpenAttack as oa
import numpy as np
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Customize your own classifier
class MyClassifier(oa.Classifier):
    def __init__(self):
        self.model = SentimentIntensityAnalyzer()
    
    def get_pred(self, input_):
        return self.get_prob(input_).argmax(axis=1)

    def get_prob(self, input_):
        ret = []
        for sent in input_:
            res = self.model.polarity_scores(sent)
            prob = (res["pos"] + 1e-6) / (res["neg"] + res["pos"] + 2e-6)
            ret.append(np.array([1 - prob, prob]))
        return np.array(ret)

# Use your classifier with OpenAttack
victim = MyClassifier()
attacker = oa.attackers.PWWSAttacker()
attack_eval = oa.AttackEval(attacker, victim)
```

Sources: [docs/source/examples/example2.rst:73-97](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example2.rst), [README.md:112-147](https://github.com/thunlp/OpenAttack/blob/master/README.md)

### Multilingual Support

OpenAttack supports both English and Chinese languages. To use Chinese language support:

```python
# Load a Chinese victim model
victim = OpenAttack.loadVictim("BERT.AMAZON_ZH")

# Specify language when initializing the attacker
attacker = OpenAttack.attackers.PWWSAttacker(lang="chinese")

# Set language parameter in AttackEval
attack_eval = OpenAttack.AttackEval(attacker, victim, lang="chinese")
```

Sources: [docs/source/examples/example6.rst:69-78](https://github.com/thunlp/OpenAttack/blob/master/docs/source/examples/example6.rst), [README.md:36](https://github.com/thunlp/OpenAttack/blob/master/README.md)

## Key Features and Advantages

OpenAttack offers several key features that make it a valuable toolkit for research and applications:

1. **Comprehensive Attack Coverage**: Implementation of 15+ attack techniques spanning different perturbation levels and victim access requirements.

2. **Modular Architecture**: Different components (attackers, victims, metrics) can be easily swapped, following a plug-and-play approach.

3. **Standardized Interfaces**: Common interfaces like `Classifier` and `ClassificationAttacker` ensure compatibility between components.

4. **Resource Management**: The `DataManager` centralizes resource handling, making it easier to download and use pre-trained models and datasets.

5. **Multilingual Support**: Support for both English and Chinese languages, with specialized components for each.

6. **Parallel Processing**: Support for multi-process running of attack models to improve attack efficiency.

7. **Compatibility with 🤗 Hugging Face**: Full integration with Transformers and Datasets libraries.

8. **Extensibility**: Easy to attack a customized victim model on any dataset or develop custom attack models.

Sources: [README.md:32-43](https://github.com/thunlp/OpenAttack/blob/master/README.md), [README.md:46-56](https://github.com/thunlp/OpenAttack/blob/master/README.md), [docs/source/index.rst:83-127](https://github.com/thunlp/OpenAttack/blob/master/docs/source/index.rst)

## Use Cases

OpenAttack is designed to support various use cases:

1. **Attack Baselines**: Provides various handy baselines for attack models
2. **Evaluation**: Comprehensively evaluates attack models using thorough metrics
3. **Attack Development**: Assists in the quick development of new attack models
4. **Robustness Evaluation**: Evaluates the robustness of ML models against adversarial attacks
5. **Adversarial Training**: Conducts adversarial training to improve model robustness by enriching training data with generated adversarial examples

Sources: [README.md:46-56](https://github.com/thunlp/OpenAttack/blob/master/README.md), [docs/source/index.rst:136-167](https://github.com/thunlp/OpenAttack/blob/master/docs/source/index.rst)

---

# Page: Core Framework Components

# Core Framework Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [OpenAttack/__init__.py](OpenAttack/__init__.py)
- [OpenAttack/attack_assist/filter_words/__init__.py](OpenAttack/attack_assist/filter_words/__init__.py)
- [OpenAttack/attack_assist/filter_words/chinese.py](OpenAttack/attack_assist/filter_words/chinese.py)
- [OpenAttack/attack_assist/filter_words/english.py](OpenAttack/attack_assist/filter_words/english.py)
- [OpenAttack/attack_eval/attack_eval.py](OpenAttack/attack_eval/attack_eval.py)
- [OpenAttack/attackers/__init__.py](OpenAttack/attackers/__init__.py)
- [OpenAttack/attackers/geometry/__init__.py](OpenAttack/attackers/geometry/__init__.py)
- [OpenAttack/data/chinese_word2vec.py](OpenAttack/data/chinese_word2vec.py)
- [OpenAttack/data/counter_fit.py](OpenAttack/data/counter_fit.py)
- [OpenAttack/data_manager.py](OpenAttack/data_manager.py)
- [OpenAttack/metric/algorithms/__init__.py](OpenAttack/metric/algorithms/__init__.py)
- [README.md](README.md)
- [docs/source/images/logo.jpg](docs/source/images/logo.jpg)
- [docs/source/images/logo.svg](docs/source/images/logo.svg)
- [docs/source/images/toolkit_framework.png](docs/source/images/toolkit_framework.png)

</details>



This page provides an in-depth explanation of the main architectural components that form the backbone of the OpenAttack framework. Understanding these core components is essential for both using the toolkit effectively and extending it with custom implementations.

For specific information about attack strategies and algorithms, see [Attack Strategies](#3). For details on using the framework, see [Usage Examples](#5).

## Framework Architecture Overview

OpenAttack is designed with modularity and extensibility in mind, organizing its functionality into several core components that work together to facilitate textual adversarial attacks.

```mermaid
graph TD
    subgraph "Core OpenAttack Components"
        AttackEval["AttackEval<br>Orchestrates Attack Process"]
        Attackers["Attackers<br>Implements Attack Strategies"]
        Victim["Victim Models<br>Target Classifiers"]
        DataManager["DataManager<br>Resource Management"]
        Metrics["Metrics<br>Attack Evaluation"]
        AttackAssist["Attack Assist<br>Supporting Components"]
        TextProcess["Text Processing<br>Tokenization & Utilities"]
    end

    AttackEval --> Attackers
    AttackEval --> Victim
    AttackEval --> Metrics
    
    Attackers --> Victim
    Attackers --> TextProcess
    Attackers --> AttackAssist
    
    DataManager --> Attackers
    DataManager --> Victim
    DataManager --> TextProcess
    DataManager --> AttackAssist
```

The framework consists of seven core modules that interact with each other to execute adversarial attacks:

1. **AttackEval**: The central coordinator that manages the attack process and evaluation
2. **Attackers**: Implements various attack strategies (word-level, character-level, sentence-level)
3. **Victim Models**: Target classifiers that attackers attempt to fool
4. **DataManager**: Handles resource loading and management
5. **Metrics**: Tools for measuring attack performance and quality
6. **Attack Assist**: Supporting components like word substitution methods and paraphrasing models
7. **Text Processing**: Tokenization and other text utilities

Sources: [OpenAttack/__init__.py](OpenAttack/__init__.py), [README.md:312-326](README.md)

## Component Relationships and Data Flow

The following diagram illustrates how data flows between components during a typical attack process:

```mermaid
sequenceDiagram
    participant User
    participant AttackEval as "AttackEval"
    participant Attacker as "Attacker"
    participant Victim as "Victim Model"
    participant Metric as "Metrics"
    participant DataManager as "DataManager"

    User->>AttackEval: eval(dataset)
    
    loop For each sample
        AttackEval->>Victim: Check original prediction
        AttackEval->>Attacker: attack(victim, text, goal)
        
        opt Load resources
            Attacker->>DataManager: loadAttackAssist(resource)
        end
        
        Attacker->>Victim: Query model (multiple times)
        
        Attacker-->>AttackEval: Return adversarial example
        
        AttackEval->>Metric: Calculate evaluation metrics
    end
    
    AttackEval-->>User: Return attack results
```

This sequence depicts:
1. The user initiates an attack evaluation with a dataset
2. For each sample, the AttackEval component:
   - Checks the original prediction from the victim model
   - Delegates the attack to the appropriate attacker
3. The attacker interacts with the victim model multiple times to craft adversarial examples
4. Results are evaluated using metrics and returned to the user

Sources: [OpenAttack/attack_eval/attack_eval.py](OpenAttack/attack_eval/attack_eval.py), [README.md:86-107](README.md)

## AttackEval System

The `AttackEval` class serves as the central orchestration component of the OpenAttack framework. It manages the entire attack process, from coordinating between attackers and victim models to generating evaluation metrics.

```mermaid
classDiagram
    class AttackEval {
        +attacker: Attacker
        +victim: Victim
        +metrics: List[AttackMetric]
        +tokenizer: Tokenizer
        +invoke_limit: int
        +__init__(attacker, victim, language, tokenizer, invoke_limit, metrics)
        +eval(dataset, total_len, visualize, progress_bar, num_workers, chunk_size)
        +ieval(dataset, num_workers, chunk_size)
    }
```

Key responsibilities of the `AttackEval` class:
- Coordinating the attack process between attackers and victim models
- Executing attacks either in single-process or multi-process mode
- Collecting and calculating evaluation metrics
- Handling result visualization
- Supporting attack batching for efficiency

The `AttackEval` constructor takes the following parameters:
- `attacker`: An instance of an attack algorithm
- `victim`: The target model to be attacked
- `language`: Language used for evaluation (automatically determined if not specified)
- `tokenizer`: Used for visualization (default tokenizer is selected if not specified)
- `invoke_limit`: Optional limit on the number of model queries
- `metrics`: List of evaluation metrics to use

Sources: [OpenAttack/attack_eval/attack_eval.py:17-257](OpenAttack/attack_eval/attack_eval.py)

## Attacker Framework

OpenAttack implements a wide range of attack strategies through its attacker classes. All attackers inherit from the base `Attacker` class, with most text classification attackers inheriting from the `ClassificationAttacker` class.

```mermaid
classDiagram
    Attacker <|-- ClassificationAttacker
    ClassificationAttacker <|-- TextFoolerAttacker
    ClassificationAttacker <|-- PWWSAttacker
    ClassificationAttacker <|-- GeneticAttacker
    ClassificationAttacker <|-- BERTAttacker
    ClassificationAttacker <|-- BAEAttacker
    ClassificationAttacker <|-- TextBuggerAttacker
    ClassificationAttacker <|-- DeepWordBugAttacker
    ClassificationAttacker <|-- SCPNAttacker
    ClassificationAttacker <|-- UATAttacker
    ClassificationAttacker <|-- VIPERAttacker
    ClassificationAttacker <|-- GEOAttacker
    
    class Attacker {
        +attack()
    }
    
    class ClassificationAttacker {
        +attack(victim, input_text, goal)
    }
```

The framework includes attackers that operate at different levels of granularity:
1. **Word-level attackers**: Replace words with semantically similar alternatives (e.g., TextFooler, PWWS)
2. **Character-level attackers**: Modify individual characters (e.g., DeepWordBug, VIPER)
3. **Sentence-level attackers**: Generate entirely new sentences (e.g., SCPN)

Attackers can also be categorized by how they access the victim model:
1. **Gradient-based**: Require access to model gradients (HotFlip, UAT)
2. **Score-based**: Need probability scores (TextFooler, PWWS)
3. **Decision-based**: Only use final model decisions (GAN)
4. **Blind**: Operate without model feedback (SCPN)

Sources: [OpenAttack/attackers/__init__.py](OpenAttack/attackers/__init__.py), [README.md:261-289](README.md)

## Victim Models

Victim models in OpenAttack are the target of adversarial attacks. The framework provides a common interface for different types of models through the `Victim` base class and the `Classifier` class for classification models.

```mermaid
classDiagram
    Victim <|-- Classifier
    Classifier <|-- TransformersClassifier
    Classifier <|-- BERTClassifier
    Classifier <|-- LSTMClassifier
    Classifier <|-- CustomClassifier
    
    class Victim {
        +TAGS
        +supported_language
    }
    
    class Classifier {
        +get_pred(input_)
        +get_prob(input_)
        +set_context(data, batch)
        +clear_context()
    }
```

The `Classifier` interface requires implementing:
- `get_pred()`: Returns model predictions
- `get_prob()`: Returns probability scores

OpenAttack provides built-in victim models and allows easy integration of custom models by implementing these interfaces.

Sources: [OpenAttack/__init__.py:8-12](OpenAttack/__init__.py)

## DataManager System

The `DataManager` is responsible for handling all resources used by the OpenAttack framework, including datasets, pre-trained models, word embeddings, and other components.

```mermaid
graph TD
    DataManager["DataManager"]
    
    subgraph "Resource Types"
        Victim["Victim Models"]
        AttackAssist["Attack Assist Resources"]
        TProcess["Text Processing Resources"]
        GeneralData["General Data Resources"]
    end
    
    DataManager --> Victim
    DataManager --> AttackAssist
    DataManager --> TProcess
    DataManager --> GeneralData
    
    subgraph "Functions"
        Load["load(data_name)"]
        Download["download(data_name)"]
        Path["set_path(path, data_name)"]
        EnableCDN["enable_cdn()"]
        LoadSpecific["loadVictim(), loadAttackAssist(), loadTProcess()"]
    end
    
    DataManager --> Load
    DataManager --> Download
    DataManager --> Path
    DataManager --> EnableCDN
    DataManager --> LoadSpecific
```

Key features of the `DataManager`:
- **Lazy loading**: Resources are loaded only when needed
- **Auto-download**: Automatically downloads resources from remote server when not available locally
- **Resource caching**: Optional in-memory caching to avoid repeated disk I/O
- **Specialized loaders**: Convenience methods for loading specific resource types

The `DataManager` provides several methods for managing resources:
- `load(data_name, cached)`: Loads a resource by name
- `download(data_name, path, force)`: Downloads a resource
- `loadVictim(data_name)`: Loads a victim model
- `loadAttackAssist(data_name)`: Loads an attack assistance resource
- `loadTProcess(data_name)`: Loads a text processing resource
- `set_path(path, data_name)`: Sets custom paths for resources

Sources: [OpenAttack/data_manager.py:8-205](OpenAttack/data_manager.py)

## Metric System

OpenAttack includes various metrics to evaluate attack performance from different aspects:

```mermaid
classDiagram
    AttackMetric <|-- BLEU
    AttackMetric <|-- GPT2LM
    AttackMetric <|-- JaccardChar
    AttackMetric <|-- JaccardWord
    AttackMetric <|-- LanguageTool
    AttackMetric <|-- Levenshtein
    AttackMetric <|-- Modification
    AttackMetric <|-- SentenceSim
    AttackMetric <|-- UniversalSentenceEncoder
    
    class AttackMetric {
        +name: str
        +before_attack(input)
        +after_attack(input, adversarial_sample)
    }
```

The metrics in OpenAttack can be categorized into three main types:

1. **Attack Effectiveness Metrics**:
   - Success Rate: Percentage of successful attacks
   - Query Exceeded: Number of attacks that exceed query limit

2. **Text Quality Metrics**:
   - Language Model scores (GPT2LM)
   - Grammar checking (LanguageTool)
   - Sentence similarity (UniversalSentenceEncoder)

3. **Modification Degree Metrics**:
   - Modification rate
   - Levenshtein distance
   - BLEU score
   - Jaccard similarity

Every metric inherits from the `AttackMetric` base class and implements:
- `before_attack()`: Called before the attack starts
- `after_attack()`: Called after the attack completes (or fails)

Sources: [OpenAttack/metric/algorithms/__init__.py](OpenAttack/metric/algorithms/__init__.py)

## Attack Assist Components

OpenAttack provides several supporting components that are used by different attack strategies:

```mermaid
graph TD
    subgraph "Attack Assist Components"
        WordSub["Word Substitutes"]
        CharSub["Character Substitutes"]
        WordEmbed["Word Embeddings"]
        Goal["Attack Goals"]
        Filter["Filter Words"]
    end
    
    WordSub --> CounterFit["CounterFit Vectors"]
    WordEmbed --> ChineseWordVec["Chinese Word2Vec"]
    WordEmbed --> EnglishWordVec["English Word2Vec"]
    
    Filter --> ChineseFilter["Chinese Filter Words"]
    Filter --> EnglishFilter["English Filter Words"]
    
    Goal --> ClassifierGoal["Classifier Goals"]
```

1. **Word Substitutes**: Components that generate alternative words for substitution-based attacks
2. **Character Substitutes**: Generate alternative characters for character-level attacks
3. **Word Embeddings**: Pre-trained word embeddings used by various attackers
4. **Attack Goals**: Define the success criteria for attacks
5. **Filter Words**: Lists of words (like stopwords) that should not be modified during attacks

The framework provides separate resources for Chinese and English, supporting multilingual attacks.

Sources: [OpenAttack/attack_assist/filter_words/__init__.py](OpenAttack/attack_assist/filter_words/__init__.py), [OpenAttack/attack_assist/filter_words/chinese.py](OpenAttack/attack_assist/filter_words/chinese.py), [OpenAttack/attack_assist/filter_words/english.py](OpenAttack/attack_assist/filter_words/english.py), [OpenAttack/data/counter_fit.py](OpenAttack/data/counter_fit.py), [OpenAttack/data/chinese_word2vec.py](OpenAttack/data/chinese_word2vec.py)

## Example Component Interaction

To illustrate how these components work together, below is a typical workflow in OpenAttack:

```python
import OpenAttack as oa
import datasets

# Load a victim model
victim = oa.DataManager.loadVictim("BERT.SST")

# Load a dataset
dataset = datasets.load_dataset("sst", split="train[:20]").map(
    function=lambda x: {"x": x["sentence"], "y": 1 if x["label"] > 0.5 else 0}
)

# Create an attacker
attacker = oa.attackers.PWWSAttacker()

# Create evaluation object
attack_eval = oa.AttackEval(
    attacker, 
    victim,
    metrics=[
        oa.metric.Modification(),
        oa.metric.EditDistance()
    ]
)

# Launch attacks
results = attack_eval.eval(dataset, visualize=True)
```

In this workflow:
1. `DataManager` loads the pre-trained BERT model
2. An instance of the PWWS attack algorithm is created
3. `AttackEval` orchestrates the attack process
4. Metrics are used to evaluate attack performance
5. Results are returned to the user

Sources: [README.md:89-107](README.md)

## Conclusion

OpenAttack's core framework components work together to provide a flexible, extensible platform for textual adversarial attacks. The modular design allows researchers and practitioners to:

1. Implement and evaluate new attack algorithms
2. Test the robustness of NLP models
3. Conduct adversarial training to improve model robustness
4. Support multilingual attacks

By understanding these core components, users can effectively utilize the framework and extend it for their specific needs.

---

# Page: AttackEval System

# AttackEval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/__init__.py](OpenAttack/__init__.py)
- [OpenAttack/attack_assist/filter_words/__init__.py](OpenAttack/attack_assist/filter_words/__init__.py)
- [OpenAttack/attack_assist/filter_words/chinese.py](OpenAttack/attack_assist/filter_words/chinese.py)
- [OpenAttack/attack_assist/filter_words/english.py](OpenAttack/attack_assist/filter_words/english.py)
- [OpenAttack/attack_eval/attack_eval.py](OpenAttack/attack_eval/attack_eval.py)
- [OpenAttack/data/victim_bert_amazon_zh.py](OpenAttack/data/victim_bert_amazon_zh.py)
- [OpenAttack/metric/algorithms/__init__.py](OpenAttack/metric/algorithms/__init__.py)
- [OpenAttack/utils/__init__.py](OpenAttack/utils/__init__.py)
- [demo.py](demo.py)
- [demo_chinese.py](demo_chinese.py)
- [examples/chinese.py](examples/chinese.py)
- [examples/custom_attacker.py](examples/custom_attacker.py)
- [examples/multiprocess_eval.py](examples/multiprocess_eval.py)
- [examples/transformer.py](examples/transformer.py)
- [examples/workflow.py](examples/workflow.py)

</details>



## Purpose and Scope

The AttackEval system is the central orchestration component of the OpenAttack framework that coordinates adversarial attacks and evaluates their effectiveness. This document details the architecture, functionality, and usage of the AttackEval system, explaining how it integrates attackers, victim models, and evaluation metrics to provide a comprehensive assessment of adversarial attack strategies. For information about specific attack strategies, see [Attack Strategies](#3), and for victim models, see [Victim Models and Classifiers](#2.2).

## Overview

AttackEval serves as the bridge between attackers and victim models, coordinating the attack process while collecting performance metrics. It provides a standardized way to evaluate multiple attack algorithms against different models using consistent evaluation metrics.

```mermaid
graph TD
    subgraph "AttackEval System"
        AttackEval["AttackEval Class"]
        Process["Attack Process"]
        Metrics["Metrics Calculation"]
        Visualization["Results Visualization"]
    end
    
    subgraph "Inputs"
        Attacker["Attacker"]
        Victim["Victim Model"]
        Dataset["Dataset"]
        MetricList["Metrics List"]
    end
    
    subgraph "Outputs"
        Results["Attack Results"]
        Summary["Evaluation Summary"]
        Visual["Visualized Results"]
    end
    
    Attacker --> AttackEval
    Victim --> AttackEval
    Dataset --> Process
    MetricList --> Metrics
    
    AttackEval --> Process
    Process --> Results
    Results --> Metrics
    Metrics --> Summary
    Results --> Visualization
    Visualization --> Visual
```

Sources: [OpenAttack/attack_eval/attack_eval.py:17-260](). [demo.py:45-52]()

## Core Components

### AttackEval Class

The `AttackEval` class is implemented in `OpenAttack/attack_eval/attack_eval.py` and serves as the main controller for the attack evaluation process. It initializes with several key components:

```mermaid
classDiagram
    class AttackEval {
        -attacker: Attacker
        -victim: Victim
        -tokenizer: Tokenizer
        -invoke_limit: int
        -metrics: List[AttackMetric]
        +__init__(attacker, victim, language, tokenizer, invoke_limit, metrics)
        +eval(dataset, total_len, visualize, progress_bar, num_workers, chunk_size)
        +ieval(dataset, num_workers, chunk_size)
    }
```

The constructor parameters are:
- **attacker**: An instance of `Attacker` that implements the attack strategy
- **victim**: An instance of `Victim` representing the target model
- **language**: The language for evaluation (auto-detected if not provided)
- **tokenizer**: A tokenizer for text processing (default provided if not specified)
- **invoke_limit**: An optional limit on the number of model invocations
- **metrics**: A list of metrics to evaluate attack performance

Sources: [OpenAttack/attack_eval/attack_eval.py:17-76](). [examples/workflow.py:25-26]()

## Evaluation Process

### Single Attack Workflow

The AttackEval system conducts attacks and evaluations in the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant AttackEval
    participant Attacker
    participant Victim
    participant Metrics

    User->>AttackEval: eval(dataset)
    
    loop For each sample in dataset
        AttackEval->>Metrics: before_attack(sample)
        Metrics-->>AttackEval: processed sample
        
        AttackEval->>Attacker: attack(victim, sample, goal)
        Attacker->>Victim: query(sample)
        Victim-->>Attacker: prediction
        Attacker-->>AttackEval: adversarial example
        
        AttackEval->>Victim: verify predictions
        
        AttackEval->>Metrics: after_attack(sample, adversarial)
        Metrics-->>AttackEval: metric values
    end
    
    AttackEval->>AttackEval: calculate summary statistics
    AttackEval-->>User: return summary
```

Sources: [OpenAttack/attack_eval/attack_eval.py:144-257](). [demo.py:52]()

### Parallel Evaluation

AttackEval supports parallel processing for faster evaluation on large datasets:

```mermaid
graph TD
    subgraph "Main Process"
        AttackEval["AttackEval"]
        DataIterator["Dataset Iterator"]
        Results["Results Collection"]
    end
    
    subgraph "Worker Processes"
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        WorkerN["Worker N"]
    end
    
    AttackEval --> DataIterator
    DataIterator --> |"Samples"|Worker1
    DataIterator --> |"Samples"|Worker2
    DataIterator --> |"Samples"|WorkerN
    
    Worker1 --> |"Results"|Results
    Worker2 --> |"Results"|Results
    WorkerN --> |"Results"|Results
    
    Results --> AttackEval
```

This parallel processing is enabled by setting the `num_workers` parameter in the `eval` or `ieval` methods.

Sources: [OpenAttack/attack_eval/attack_eval.py:115-142](). [examples/multiprocess_eval.py:28-29]()

## Key Methods

### eval Method

The `eval` method is the primary interface for conducting attack evaluations. It processes a dataset, applies attacks, and calculates metrics:

```python
def eval(self, dataset, total_len=None, visualize=False, progress_bar=False, num_workers=0, chunk_size=None)
```

Parameters:
- **dataset**: An iterable dataset containing samples to attack
- **total_len**: Total length of dataset (used for progress tracking)
- **visualize**: Whether to display detailed results for each sample
- **progress_bar**: Whether to display a progress bar
- **num_workers**: Number of parallel processes to use
- **chunk_size**: Size of data chunks processed by each worker

Returns:
- A dictionary containing evaluation summaries, including:
  - Total attacked instances
  - Successful instances
  - Attack success rate
  - Average metrics (e.g., running time, modification rate)

Sources: [OpenAttack/attack_eval/attack_eval.py:144-257]()

### ieval Method

The `ieval` method provides an iterator-based evaluation:

```python
def ieval(self, dataset, num_workers=0, chunk_size=None)
```

This method yields results one by one, allowing for streaming processing of large datasets.

Sources: [OpenAttack/attack_eval/attack_eval.py:115-142]()

## Metrics Integration

The AttackEval system supports multiple metrics to evaluate different aspects of attack performance:

```mermaid
graph TD
    subgraph "Metrics Processing"
        BeforeAttack["Before Attack"]
        AfterAttack["After Attack"]
        Summary["Summary Calculation"]
    end
    
    subgraph "Available Metrics"
        Fluency["Fluency"]
        GrammaticalErrors["Grammatical Errors"]
        SemanticSimilarity["Semantic Similarity"]
        EditDistance["Edit Distance"]
        ModificationRate["Modification Rate"]
        RunningTime["Running Time"]
        Queries["Victim Model Queries"]
    end
    
    BeforeAttack --> |"Apply"|Metrics
    AfterAttack --> |"Apply"|Metrics
    Metrics --> Summary
    
    Fluency --> Metrics
    GrammaticalErrors --> Metrics
    SemanticSimilarity --> Metrics
    EditDistance --> Metrics
    ModificationRate --> Metrics
    RunningTime --> Metrics
    Queries --> Metrics
```

Metrics are processed in two phases:
1. **Before Attack**: Metrics can preprocess data before the attack
2. **After Attack**: Metrics evaluate the adversarial examples after the attack

Sources: [OpenAttack/attack_eval/attack_eval.py:81-87](). [OpenAttack/attack_eval/attack_eval.py:93-97](). [demo.py:45-51]()

## Language Support

AttackEval intelligently detects and handles language-specific components:

```mermaid
graph TD
    subgraph "Language Detection"
        LangTag["Language Tag"]
        Detector["Auto Detector"]
    end
    
    subgraph "Language-specific Components"
        EnTokenizer["English Tokenizer"]
        ZhTokenizer["Chinese Tokenizer"]
        EnFilters["English Filter Words"]
        ZhFilters["Chinese Filter Words"]
    end
    
    Attacker --> Detector
    Victim --> Detector
    Metrics --> Detector
    Tokenizer --> Detector
    
    Detector --> LangTag
    LangTag --> |"TAG_English"|EnTokenizer
    LangTag --> |"TAG_Chinese"|ZhTokenizer
    LangTag --> |"TAG_English"|EnFilters
    LangTag --> |"TAG_Chinese"|ZhFilters
```

The system supports both English and Chinese languages, automatically selecting the appropriate components based on the detected language tag.

Sources: [OpenAttack/attack_eval/attack_eval.py:39-55](). [demo_chinese.py:22-28](). [OpenAttack/attack_assist/filter_words/__init__.py:1-10]()

## Visualization

AttackEval provides detailed visualization of attack results to aid analysis:

- Individual sample results showing:
  - Original text and prediction
  - Adversarial text and prediction
  - Success/failure status
  - Metric values (fluency, edit distance, etc.)

- Summary statistics including:
  - Overall attack success rate
  - Average metric values
  - Count of exceeded query limits

Sources: [OpenAttack/attack_eval/attack_eval.py:254-256](). [OpenAttack/utils/__init__.py:3]()

## Usage Examples

### Basic Usage

```python
# Initialize attacker and victim model
attacker = OpenAttack.attackers.PWWSAttacker()
victim = OpenAttack.loadVictim("BERT.SST")

# Create AttackEval instance
attack_eval = OpenAttack.AttackEval(attacker, victim)

# Run evaluation on dataset
results = attack_eval.eval(dataset, visualize=True)
```

Sources: [examples/workflow.py:14-29]()

### With Custom Metrics

```python
# Initialize AttackEval with specific metrics
attack_eval = OpenAttack.AttackEval(
    attacker, 
    victim, 
    metrics=[
        OpenAttack.metric.Fluency(),
        OpenAttack.metric.GrammaticalErrors(),
        OpenAttack.metric.SemanticSimilarity(),
        OpenAttack.metric.EditDistance(),
        OpenAttack.metric.ModificationRate()
    ]
)
```

Sources: [demo.py:45-51]()

### Using Parallel Processing

```python
# Run evaluation with 4 worker processes
attack_eval.eval(dataset, visualize=True, num_workers=4)
```

Sources: [examples/multiprocess_eval.py:28-29]()

## Customizing AttackEval

While the AttackEval system is designed to work with built-in components, it can also accommodate custom attackers and victim models:

```python
# Create custom attacker
class MyAttacker(OpenAttack.attackers.ClassificationAttacker):
    # Implementation details...
    
# Use with AttackEval
attacker = MyAttacker()
attack_eval = OpenAttack.AttackEval(attacker, victim)
attack_eval.eval(dataset, visualize=True)
```

Sources: [examples/custom_attacker.py:11-45](). [examples/custom_attacker.py:57-59]()

## Technical Implementation Details

The AttackEval system manages the attack process by:

1. Iterating through dataset samples
2. Applying pre-attack metric processing
3. Invoking the attacker on each sample
4. Collecting and verifying results
5. Applying post-attack metric calculations
6. Aggregating and summarizing results

The implementation includes support for:
- Progress tracking and visualization
- Classification-specific result verification
- Multi-processing for performance optimization
- Language-specific component selection

For each successful attack, the system records:
- The original and adversarial samples
- The original and new model predictions
- Metric values (running time, queries, etc.)
- Success/failure status

Sources: [OpenAttack/attack_eval/attack_eval.py:178-240](). [OpenAttack/attack_eval/attack_eval.py:242-257]()

---

# Page: Victim Models and Classifiers

# Victim Models and Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [OpenAttack/attackers/uat/__init__.py](OpenAttack/attackers/uat/__init__.py)
- [OpenAttack/data/victim_bert.py](OpenAttack/data/victim_bert.py)
- [OpenAttack/utils/transformers_hook.py](OpenAttack/utils/transformers_hook.py)
- [OpenAttack/victim/classifiers/transformers.py](OpenAttack/victim/classifiers/transformers.py)
- [demo_deo.py](demo_deo.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-doc.txt](requirements-doc.txt)
- [requirements.txt](requirements.txt)
- [test/run_test.py](test/run_test.py)
- [test/test_default_text_processor.py](test/test_default_text_processor.py)
- [test/test_meta_classifier.py](test/test_meta_classifier.py)

</details>



This page documents the victim models and classifier components within the OpenAttack framework. In adversarial attacks, "victim models" are the target systems that attackers attempt to fool. In OpenAttack, these are implemented as classifiers that provide a standardized interface for different types of language models.

For information about how these classifiers are evaluated during attack execution, see [AttackEval System](#2.1).

## Classifier Interface

The fundamental building block for all victim models in OpenAttack is the `Classifier` base class, which provides a standardized interface for text classification models.

```mermaid
classDiagram
    class Classifier {
        +set_context(context, batch_manager)
        +get_pred(input_) List[int]
        +get_prob(input_) List[List[float]]
        +get_grad(input_, labels) Tuple
        +get_embedding() WordEmbedding
    }
    
    Classifier <|-- TransformersClassifier
    Classifier <|-- CustomClassifier
    
    class TransformersClassifier {
        -model: PreTrainedModel
        -tokenizer: TransformersTokenizer
        -device: torch.device
        +get_hidden_states(input_, labels)
    }
    
    class CustomClassifier {
        -model: Any
    }
```

### Core Methods

The `Classifier` interface requires implementing the following key methods:

1. **get_pred(input_)**: Returns predicted class labels for a list of input texts
2. **get_prob(input_)**: Returns probability distributions across classes for each input
3. **get_grad(input_, labels)**: Returns gradients for gradient-based attacks
4. **get_embedding()**: Returns word embeddings used by the model

Optional advanced functionality:
- **get_hidden_states()**: Returns hidden state representations (for deep models)

### Context System

Classifiers include a context mechanism that allows attackers to pass metadata during the attack process:

```python
# Context is set through set_context method
classifier.set_context({"attack_type": "word_level"}, batch_manager)

# Context can be accessed within classifier methods
self.context.input["attack_type"]  # Access context data
```

Sources: [test/test_meta_classifier.py:5-72]()

## Built-in Classifier Implementations

OpenAttack includes several classifier implementations designed to work with popular NLP frameworks.

### TransformersClassifier

The primary built-in classifier is `TransformersClassifier`, which wraps Hugging Face Transformers models.

```mermaid
graph TD
    subgraph "Transformers Classifier"
        TC["TransformersClassifier"]
        HFModel["Hugging Face Model"]
        HFTokenizer["Hugging Face Tokenizer"]
        Embedding["Word Embeddings"]
        HookSystem["Hook System"]
    end
    
    TC --> HFModel
    TC --> HFTokenizer
    TC --> Embedding
    TC --> HookSystem
    
    TC -- "get_pred()" --> Prediction["Classification Result"]
    TC -- "get_prob()" --> Probabilities["Class Probabilities"]
    TC -- "get_grad()" --> Gradients["Input Gradients"]
    TC -- "get_embedding()" --> WordEmbedding["Word Embedding Object"]
    TC -- "get_hidden_states()" --> HiddenStates["Hidden Layer Representations"]
```

The `TransformersClassifier` integrates:
- Transformer-based model (BERT, RoBERTa, etc.)
- Tokenization handling
- Gradient extraction through hooks
- Batched prediction for efficiency
- Device management (CPU/GPU)

Key initialization parameters:
- `model`: The Hugging Face model object
- `tokenizer`: The Hugging Face tokenizer
- `embedding_layer`: Reference to model's word embedding layer
- `device`: Computation device (defaults to CUDA if available)
- `max_length`: Maximum sequence length
- `batch_size`: Processing batch size
- `lang`: Language tag

Sources: [OpenAttack/victim/classifiers/transformers.py:10-171]()

### Loading Pre-trained Models

OpenAttack provides utilities to easily load pre-trained victim models:

```python
# Loading a pre-trained BERT classifier for SST
classifier = OpenAttack.DataManager.loadVictim("BERT.SST")
```

This loads a BERT model fine-tuned on the Stanford Sentiment Treebank (SST) dataset.

Sources: [OpenAttack/data/victim_bert.py:1-24](), [demo_deo.py:8-27]()

## Creating Custom Classifiers

Custom victim models can be created by extending the `Classifier` base class:

```mermaid
sequenceDiagram
    participant User
    participant CustomClassifier
    participant UnderlyingModel
    
    User->>CustomClassifier: Create custom classifier
    User->>CustomClassifier: get_pred(["I love this movie"])
    CustomClassifier->>UnderlyingModel: Pass text to underlying model
    UnderlyingModel-->>CustomClassifier: Return raw predictions
    CustomClassifier-->>User: Return formatted predictions [1]
```

Example implementation of a custom sentiment classifier using NLTK's VADER:

```python
class MyClassifier(OpenAttack.Classifier):
    def __init__(self):
        self.model = SentimentIntensityAnalyzer()
    
    def get_pred(self, input_):
        return self.get_prob(input_).argmax(axis=1)

    def get_prob(self, input_):
        ret = []
        for sent in input_:
            res = self.model.polarity_scores(sent)
            prob = (res["pos"] + 1e-6) / (res["neg"] + res["pos"] + 1e-6)
            ret.append(np.array([1 - prob, prob]))
        return np.array(ret)
```

Key requirements for custom classifiers:
1. Extend `OpenAttack.Classifier`
2. Implement at least `get_pred()` and `get_prob()`
3. Handle lists of inputs (batch processing)
4. Return NumPy arrays with appropriate shapes

Sources: [demo_deo.py:8-27]()

## Classifier Requirements for Different Attacks

Different attack strategies require different capabilities from victim models:

| Attack Type | Required Methods | Example Attackers |
|-------------|-----------------|------------------|
| Black-box (Decision-based) | `get_pred` | SCPN, GAN-based |
| Black-box (Score-based) | `get_pred`, `get_prob` | TextFooler, PWWS, Genetic |
| White-box (Gradient-based) | `get_pred`, `get_grad`, `get_embedding` | HotFlip, UAT |
| Transformer-based | All methods + `get_hidden_states` | BERT-Attack, BAE |

Example of attack-classifier requirements:

```python
# UATAttacker requirements
requires = [
    Tag("get_grad", "victim"), 
    Tag("get_prob", "victim"), 
    Tag("get_embedding", "victim"), 
    Tag("get_pred", "victim")
]
```

Sources: [OpenAttack/attackers/uat/__init__.py:95-98]()

## Advanced Functionality

### Gradient Access

Gradient-based attacks require access to model gradients. The `TransformersClassifier` implements this using hooks:

```mermaid
graph TD
    Attack["Gradient-based Attack"] --> |"call get_grad()"| Classifier
    Classifier --> |"forward pass"| Model
    Classifier --> |"register hook"| EmbeddingLayer["Embedding Layer"]
    EmbeddingLayer --> |"capture output"| HookCloser["HookCloser"]
    HookCloser --> |"store"| Gradients["Embedding Gradients"]
    Classifier --> |"backward pass"| Model
    Classifier --> |"retrieve"| Gradients
    Classifier --> |"return"| Attack
```

The hook system works by:
1. Registering a forward hook on the embedding layer
2. Capturing the embedding layer output during forward pass
3. Calling `.backward()` on the loss
4. Retrieving the gradients from the saved tensor

Sources: [OpenAttack/utils/transformers_hook.py:1-7](), [OpenAttack/victim/classifiers/transformers.py:120-161]()

### Word Embeddings

Word embeddings are crucial for many attacks that modify input at the word level:

```python
# Getting word embeddings from a classifier
word_embedding = classifier.get_embedding()

# Word embedding provides:
word2id = word_embedding.word2id  # Dictionary mapping words to IDs
embedding = word_embedding.embedding  # Numpy array of embeddings
```

The `TransformersClassifier` provides embeddings by exposing the model's embedding layer weights.

Sources: [OpenAttack/victim/classifiers/transformers.py:170-171]()

### Multilingual Support

Classifiers can work with different languages by specifying the language tag:

```python
# English classifier
classifier_en = TransformersClassifier(..., lang="en")

# Chinese classifier
classifier_zh = TransformersClassifier(..., lang="zh")
```

The language tag helps ensure compatibility with tokenizers and text processors.

Sources: [OpenAttack/victim/classifiers/transformers.py:37-48]()

## Integration with Attack System

Victim models integrate with the attack evaluation system as follows:

```mermaid
sequenceDiagram
    participant AttackEval
    participant Attacker
    participant Classifier
    
    AttackEval->>Classifier: Check original prediction
    AttackEval->>Attacker: attack(victim, text, goal)
    Attacker->>Classifier: get_pred(text)
    Classifier-->>Attacker: Return prediction
    
    alt Score-based attack
        Attacker->>Classifier: get_prob(modified_text)
        Classifier-->>Attacker: Return probabilities
    else Gradient-based attack
        Attacker->>Classifier: get_grad(text, label)
        Classifier-->>Attacker: Return gradients
        Attacker->>Classifier: get_embedding()
        Classifier-->>Attacker: Return word embeddings
    end
    
    Attacker-->>AttackEval: Return adversarial example
```

This interaction pattern allows different types of attackers to use the victim model according to their requirements.

Sources: [OpenAttack/attackers/uat/__init__.py:10-148]()

---

# Page: Data Management System

# Data Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [OpenAttack/attackers/__init__.py](OpenAttack/attackers/__init__.py)
- [OpenAttack/attackers/geometry/__init__.py](OpenAttack/attackers/geometry/__init__.py)
- [OpenAttack/data/chinese_word2vec.py](OpenAttack/data/chinese_word2vec.py)
- [OpenAttack/data/counter_fit.py](OpenAttack/data/counter_fit.py)
- [OpenAttack/data/glove.py](OpenAttack/data/glove.py)
- [OpenAttack/data/hownet_substitute_dict.py](OpenAttack/data/hownet_substitute_dict.py)
- [OpenAttack/data/nltk_perceptron_pos_tagger.py](OpenAttack/data/nltk_perceptron_pos_tagger.py)
- [OpenAttack/data/nltk_senttokenizer.py](OpenAttack/data/nltk_senttokenizer.py)
- [OpenAttack/data/nltk_wordnet.py](OpenAttack/data/nltk_wordnet.py)
- [OpenAttack/data/nltk_wordnet_delemma.py](OpenAttack/data/nltk_wordnet_delemma.py)
- [OpenAttack/data/scpn.py](OpenAttack/data/scpn.py)
- [OpenAttack/data/sentence_transformer.py](OpenAttack/data/sentence_transformer.py)
- [OpenAttack/data/stanford_ner.py](OpenAttack/data/stanford_ner.py)
- [OpenAttack/data/stanford_parser.py](OpenAttack/data/stanford_parser.py)
- [OpenAttack/data_manager.py](OpenAttack/data_manager.py)

</details>



## Purpose and Overview

The Data Management System is a core component of OpenAttack responsible for managing, loading, and downloading resources used by all other components of the framework. It handles a variety of resources including word embeddings, pre-trained models, dictionaries, parsers, and other data files required by attackers, victim models, and text processors.

The system provides a centralized mechanism for resource management, ensuring that required data is available when needed, either by loading from local storage or automatically downloading from remote servers.

For information about the attack evaluation system, see [AttackEval System](#2.1). For details on the victim models that use these resources, see [Victim Models and Classifiers](#2.2).

Sources: [OpenAttack/data_manager.py:8-26]()

## Data Manager Architecture

The Data Management System is implemented as a static utility class called `DataManager`. This design choice allows all components to access resources through a consistent interface without needing to instantiate instances of the manager.

### Core Components and Data Flow

```mermaid
graph TD
    subgraph "Framework Components"
        Attackers["Attackers"]
        Victims["Victim Models"]
        TextProc["Text Processors"]
        Metrics["Metrics"]
    end

    subgraph "Data Management System"
        DataManager["DataManager"]
        LocalStorage["Local Storage\n./data/"]
        Config["Resource Configurations\ndata_list"]
    end

    subgraph "Remote Resources"
        Server["Data Server\ndata.thunlp.org"]
        CDN["CDN\ncdn.data.thunlp.org"]
    end

    DataManager -- "load()" --> LocalStorage
    LocalStorage -- "return resource" --> DataManager
    Config -- "resource metadata" --> DataManager
    DataManager -- "download()" --> Server
    DataManager -- "download() with CDN" --> CDN
    Server -- "download resources" --> LocalStorage
    CDN -- "download resources" --> LocalStorage
    
    DataManager -- "provide resources" --> Attackers
    DataManager -- "provide resources" --> Victims
    DataManager -- "provide resources" --> TextProc
    DataManager -- "provide resources" --> Metrics
```

The DataManager uses a configuration list called `data_list` to identify available resources. Each resource has a unique name, a load function, and a download function. When a component requests a resource, the DataManager checks if it exists locally, downloads it if necessary, and then loads and returns it.

Sources: [OpenAttack/data_manager.py:8-46](), [OpenAttack/data_manager.py:172-204]()

### Resource Naming Conventions

Resources in OpenAttack follow a structured naming convention:

```mermaid
graph LR
    subgraph "Resource Name Structure"
        Category["Category Prefix"] --- Name["Resource Name"]
    end

    subgraph "Categories"
        AttackAssist["AttackAssist"]
        TProcess["TProcess"]
        Victim["Victim"]
    end

    Category -- "Can be" --> AttackAssist
    Category -- "Can be" --> TProcess
    Category -- "Can be" --> Victim
```

The three main categories are:
- **AttackAssist**: Resources used by attackers (embeddings, substitutes)
- **TProcess**: Text processing resources (tokenizers, parsers)
- **Victim**: Pre-trained victim models

This categorization is reflected in helper methods like `loadVictim()`, `loadTProcess()`, and `loadAttackAssist()`.

Sources: [OpenAttack/data_manager.py:102-120]()

## Resource Loading and Management

The DataManager provides several mechanisms for resource management:

### Loading Process

```mermaid
flowchart TD
    Start["Request: load(data_name)"] --> CheckAvailable{"Is data_name\nin AVAILABLE_DATAS?"}
    CheckAvailable -- "No" --> Error1["Raise UnknownDataException"]
    CheckAvailable -- "Yes" --> CheckExists{"Does data exist\nin local storage?"}
    
    CheckExists -- "No" --> CheckAutoDownload{"Is AutoDownload\nenabled?"}
    CheckAutoDownload -- "Yes" --> DownloadData["Download data"]
    CheckAutoDownload -- "No" --> Error2["Raise DataNotExistException"]
    
    DownloadData --> LoadData["Load data using\nspecific loader"]
    CheckExists -- "Yes" --> CheckCached{"Is cached\nenabled?"}
    
    CheckCached -- "Yes" --> CheckReference{"Is data already\nin cache?"}
    CheckCached -- "No" --> LoadData
    
    CheckReference -- "Yes" --> ReturnCache["Return cached data"]
    CheckReference -- "No" --> LoadAndCache["Load data and\ncache it"]
    
    LoadAndCache --> ReturnCache
    LoadData --> Return["Return loaded data"]
    ReturnCache --> Return
```

The loading process includes checking for the data's existence, auto-downloading if configured, and caching to improve performance for frequently used resources.

Sources: [OpenAttack/data_manager.py:63-98]()

### Download Configuration

The DataManager provides options to control download behavior:

1. **Auto-download toggle**: Enable or disable automatic downloading when resources are not found locally
2. **CDN configuration**: Switch between direct server or CDN downloads for improved performance
3. **Path configuration**: Set custom paths for all resources or specific resources

Sources: [OpenAttack/data_manager.py:48-61](), [OpenAttack/data_manager.py:123-170]()

## Available Resources

The DataManager handles a diverse set of resources organized by their usage purpose:

### Resource Types and Sizes

| Category | Resource | Description | Size |
|----------|----------|-------------|------|
| **AttackAssist** | CounterFit | Counter-fitted word vectors | 62MB |
| **AttackAssist** | ChineseWord2Vec | Chinese word embeddings | 3GB |
| **AttackAssist** | GloVe | GloVe word embeddings | 2.3GB |
| **AttackAssist** | SCPN | Models for SCPN attacker | 150MB |
| **AttackAssist** | HownetSubstituteDict | Word substitution dictionaries | - |
| **AttackAssist** | SentenceTransformer | Sentence embeddings model | 917MB |
| **TProcess** | NLTKPerceptronPosTagger | POS tagger model | 2.4MB |
| **TProcess** | NLTKSentTokenizer | Sentence tokenizer | 158KB |
| **TProcess** | StanfordParser | Syntactic parser | 604MB |
| **TProcess** | StanfordNER | Named entity recognition | 21MB |
| **TProcess** | NLTKWordNet | WordNet corpus | 10.3MB |
| **TProcess** | NLTKWordNetDelemma | Delemmatizer dictionary | 1.8MB |

Each resource has a specific loader function that handles the appropriate processing after download.

Sources: [OpenAttack/data/counter_fit.py:1-32](), [OpenAttack/data/chinese_word2vec.py:1-30](), [OpenAttack/data/glove.py:1-22](), [OpenAttack/data/scpn.py:1-22](), [OpenAttack/data/hownet_substitute_dict.py:1-13](), [OpenAttack/data/sentence_transformer.py:1-20](), [OpenAttack/data/nltk_perceptron_pos_tagger.py:1-21](), [OpenAttack/data/nltk_senttokenizer.py:1-19](), [OpenAttack/data/stanford_parser.py:1-28](), [OpenAttack/data/stanford_ner.py:1-27](), [OpenAttack/data/nltk_wordnet.py:1-19](), [OpenAttack/data/nltk_wordnet_delemma.py:1-9]()

### Resource Loading Mechanism

```mermaid
graph TD
    subgraph "Data Definition"
        DataList["data_list entry"]
        DataName["name: (str)"]
        DataDownload["download: (function)"]
        DataLoad["load: (function)"]
    end

    subgraph "Resource Lifecycle"
        Request["Component requests resource"] --> DataManager
        DataManager --> CheckLocal["Check local storage"]
        CheckLocal --> Download["Download if needed"]
        Download --> LoadResource["Load resource"]
        LoadResource --> Process["Resource specific processing"]
        Process --> ReturnInstance["Return usable instance"]
    end

    DataList --- DataName
    DataList --- DataDownload
    DataList --- DataLoad
    
    DataName -.- CheckLocal
    DataDownload -.- Download
    DataLoad -.- Process
```

Each resource defines how it should be downloaded and loaded, with resource-specific processing logic. For example, word embedding resources will parse text files into efficient vector representations, while pre-trained models might load their weights into the appropriate model architecture.

Sources: [OpenAttack/data_manager.py:27-37](), [OpenAttack/data/counter_fit.py:18-32](), [OpenAttack/data/glove.py:17-21]()

## Usage Examples

### Basic Resource Loading

The DataManager provides a straightforward interface for accessing resources:

```python
# Load a word embedding
word_vectors = OpenAttack.load("AttackAssist.CounterFit")

# Load a text processor
pos_tagger = OpenAttack.load("TProcess.NLTKPerceptronPosTagger") 

# Using the helper methods
word_vectors = OpenAttack.loadAttackAssist("CounterFit")
```

These loading methods handle all the complexity of downloading, caching, and initializing the resources.

Sources: [OpenAttack/data_manager.py:63-98](), [OpenAttack/data_manager.py:102-120]()

### Configuring Data Paths

For custom environments or data locations:

```python
# Set path for all data
OpenAttack.DataManager.set_path("/custom/data/path")

# Set path for a specific resource
OpenAttack.DataManager.set_path("/path/to/wordnet", "TProcess.NLTKWordNet") 
```

This is particularly useful for pre-downloading large resources or using custom versions of resources.

Sources: [OpenAttack/data_manager.py:147-170]()

### Controlling Download Behavior

For networks with restrictions or to enforce explicit data management:

```python
# Disable automatic downloading
OpenAttack.DataManager.setAutoDownload(False)

# Enable CDN for faster downloads
OpenAttack.DataManager.enable_cdn()

# Manually download a resource
OpenAttack.download("AttackAssist.CounterFit")
```

These controls help manage network usage and ensure predictable application behavior.

Sources: [OpenAttack/data_manager.py:48-61](), [OpenAttack/data_manager.py:123-131](), [OpenAttack/data_manager.py:172-204]()

## Integration with Attack Strategies

The Data Management System is crucial for the operation of attack strategies. Each attacker in OpenAttack relies on various resources to perform its function.

```mermaid
graph TD
    subgraph "Attack Example: TextFooler"
        TextFoolerAttacker["TextFoolerAttacker"]
        WordEmbedding["Word Embedding"]
        POSTagger["POS Tagger"]
        WordNet["WordNet"]
    end

    subgraph "Data Management System"
        DataManager["DataManager"]
        local1["./data/AttackAssist.CounterFit"]
        local2["./data/TProcess.NLTKPerceptronPosTagger"]
        local3["./data/TProcess.NLTKWordNet"]
    end

    TextFoolerAttacker -- "requests" --> WordEmbedding
    TextFoolerAttacker -- "requests" --> POSTagger
    TextFoolerAttacker -- "requests" --> WordNet
    
    WordEmbedding -- "loads via" --> DataManager
    POSTagger -- "loads via" --> DataManager
    WordNet -- "loads via" --> DataManager
    
    DataManager -- "manages" --> local1
    DataManager -- "manages" --> local2
    DataManager -- "manages" --> local3
```

This integration ensures that attackers can focus on implementing attack algorithms without needing to handle the complexities of resource management.

Sources: [OpenAttack/attackers/__init__.py:1-21](), [OpenAttack/attackers/geometry/__init__.py:17-26]()

## Implementation Details

Under the hood, the DataManager maintains several important data structures:

1. `AVAILABLE_DATAS`: A list of all available resource names
2. `data_path`: A dictionary mapping resource names to their local storage paths
3. `data_download`: A dictionary mapping resource names to their download functions
4. `data_loader`: A dictionary mapping resource names to their load functions
5. `data_reference`: A dictionary storing cached references to loaded resources

The system is designed to be extensible, allowing new resources to be added by simply defining their download and load functions, and adding them to the data list.

Sources: [OpenAttack/data_manager.py:28-38]()

The system uses a consistent error handling approach, with specific exceptions for unknown data requests (`UnknownDataException`) and data that doesn't exist locally when auto-download is disabled (`DataNotExistException`).

Sources: [OpenAttack/data_manager.py:74-77](), [OpenAttack/data_manager.py:80-87]()

## Summary

The Data Management System provides a robust, flexible foundation for resource management in OpenAttack. By centralizing resource handling, it simplifies the development of attack strategies and ensures consistent access to necessary data across all components of the framework.

Key benefits include:
- Automatic resource downloading
- Consistent interface for accessing diverse resource types
- Configurable paths and download behavior
- Caching for improved performance
- Clear categorization of resources by purpose

This system is essential for OpenAttack's operation, enabling the framework to work with a wide range of data resources while providing a simple interface for users and developers.

---

# Page: Metrics and Evaluation Measures

# Metrics and Evaluation Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/metric/__init__.py](OpenAttack/metric/__init__.py)
- [OpenAttack/metric/algorithms/base.py](OpenAttack/metric/algorithms/base.py)
- [OpenAttack/metric/algorithms/bleu.py](OpenAttack/metric/algorithms/bleu.py)
- [OpenAttack/metric/algorithms/gptlm.py](OpenAttack/metric/algorithms/gptlm.py)
- [OpenAttack/metric/algorithms/jaccard_char.py](OpenAttack/metric/algorithms/jaccard_char.py)
- [OpenAttack/metric/algorithms/jaccard_word.py](OpenAttack/metric/algorithms/jaccard_word.py)
- [OpenAttack/metric/algorithms/language_tool.py](OpenAttack/metric/algorithms/language_tool.py)
- [OpenAttack/metric/algorithms/modification.py](OpenAttack/metric/algorithms/modification.py)
- [OpenAttack/metric/algorithms/sentence_sim.py](OpenAttack/metric/algorithms/sentence_sim.py)
- [OpenAttack/metric/algorithms/usencoder.py](OpenAttack/metric/algorithms/usencoder.py)
- [OpenAttack/metric/selectors/base.py](OpenAttack/metric/selectors/base.py)
- [build-doc.py](build-doc.py)
- [docs/source/apis/attack_eval.rst](docs/source/apis/attack_eval.rst)
- [docs/source/apis/attacker.rst](docs/source/apis/attacker.rst)
- [docs/source/apis/data_manager.rst](docs/source/apis/data_manager.rst)
- [docs/source/apis/metric.rst](docs/source/apis/metric.rst)
- [docs/source/apis/substitute.rst](docs/source/apis/substitute.rst)
- [docs/source/apis/text_processor.rst](docs/source/apis/text_processor.rst)
- [docs/source/apis/utils.rst](docs/source/apis/utils.rst)

</details>



This document describes the metrics and evaluation measures used within the OpenAttack framework to assess the quality and effectiveness of adversarial attacks. Metrics play a crucial role in quantifying different aspects of adversarial examples, such as semantic similarity to the original text, fluency, modification rate, and grammatical correctness.

For information about conducting complete evaluation processes, see [AttackEval System](#2.1).

## Metric System Architecture

OpenAttack uses a modular metric system designed to measure various properties of adversarial examples. Each metric is derived from a common base class and follows a consistent interface for integration with the evaluation framework.

```mermaid
classDiagram
    class AttackMetric {
        +NAME: str
        +TAGS: Set[Tag]
        +before_attack(input)
        +after_attack(input, adversarial_sample)
        +name(): str
    }
    
    AttackMetric <|-- TextSimilarityMetric
    AttackMetric <|-- TextFluencyMetric
    AttackMetric <|-- TextModificationMetric
    AttackMetric <|-- GrammaticalMetric
    
    TextSimilarityMetric <|-- SentenceSim
    TextSimilarityMetric <|-- UniversalSentenceEncoder
    TextSimilarityMetric <|-- BLEU
    TextSimilarityMetric <|-- JaccardChar
    TextSimilarityMetric <|-- JaccardWord
    TextSimilarityMetric <|-- Levenshtein
    
    TextFluencyMetric <|-- GPT2LM
    TextFluencyMetric <|-- GPT2LMChinese
    
    TextModificationMetric <|-- Modification
    
    GrammaticalMetric <|-- LanguageTool
    GrammaticalMetric <|-- LanguageToolChinese
    
    class MetricSelector {
        +select(lang: Tag): AttackMetric
    }
    
    MetricSelector <|-- EditDistance
    MetricSelector <|-- Fluency
    MetricSelector <|-- GrammaticalErrors
    MetricSelector <|-- ModificationRate
    MetricSelector <|-- SemanticSimilarity
```

Sources: [OpenAttack/metric/algorithms/base.py](), [build-doc.py:116-168](), [docs/source/apis/metric.rst]()

### Base Classes and Interfaces

The foundation of the metric system is the `AttackMetric` base class. All specific metrics inherit from this class and implement its interface.

```mermaid
sequenceDiagram
    participant AttackEval
    participant AttackMetric
    participant VictimModel
    participant Attacker
    
    AttackEval->>AttackMetric: before_attack(input)
    AttackEval->>Attacker: attack(victim, input, target)
    Attacker->>VictimModel: predict(text)
    Attacker-->>AttackEval: return adversarial_sample
    AttackEval->>AttackMetric: after_attack(input, adversarial_sample)
    AttackMetric-->>AttackEval: return metric_score
```

Sources: [OpenAttack/metric/algorithms/base.py](), [docs/source/apis/attack_eval.rst]()

## Available Metrics

OpenAttack provides a diverse set of metrics to evaluate different aspects of adversarial examples. Each metric focuses on a specific property and can be used individually or in combination with others.

### Text Similarity Metrics

Text similarity metrics measure how semantically similar the adversarial example is to the original text.

| Metric | Name | Description | Language Support |
|--------|------|-------------|------------------|
| `SentenceSim` | Sentence Similarity | Uses sentence transformers to compute semantic similarity | English |
| `UniversalSentenceEncoder` | Semantic Similarity | Uses Universal Sentence Encoder to measure semantic similarity | English |
| `BLEU` | BLEU | Calculates BLEU score between original and adversarial text | Language-dependent on tokenizer |
| `JaccardChar` | Jaccard Char Similarity | Calculates Jaccard similarity at character level | All languages |
| `JaccardWord` | Jaccard Word Similarity | Calculates Jaccard similarity at word level | Language-dependent on tokenizer |
| `Levenshtein` | Levenshtein | Measures edit distance between original and adversarial text | All languages |

Sources: [OpenAttack/metric/algorithms/sentence_sim.py](), [OpenAttack/metric/algorithms/usencoder.py](), [OpenAttack/metric/algorithms/bleu.py](), [OpenAttack/metric/algorithms/jaccard_char.py](), [OpenAttack/metric/algorithms/jaccard_word.py]()

### Fluency Metrics

Fluency metrics assess how natural and readable the adversarial text is.

| Metric | Name | Description | Language Support |
|--------|------|-------------|------------------|
| `GPT2LM` | Fluency (ppl) | Uses GPT-2 language model to calculate perplexity (lower is better) | English |
| `GPT2LMChinese` | Fluency (ppl) | Uses Chinese GPT-2 model for perplexity | Chinese |

Sources: [OpenAttack/metric/algorithms/gptlm.py]()

### Modification Metrics

Modification metrics quantify the amount of change between the original and adversarial texts.

| Metric | Name | Description | Language Support |
|--------|------|-------------|------------------|
| `Modification` | Word Modif. Rate | Calculates the proportion of words changed | Language-dependent on tokenizer |

Sources: [OpenAttack/metric/algorithms/modification.py]()

### Grammatical Error Metrics

These metrics evaluate the grammatical correctness of adversarial examples.

| Metric | Name | Description | Language Support |
|--------|------|-------------|------------------|
| `LanguageTool` | Grammatical Errors | Counts grammatical errors using LanguageTool | English |
| `LanguageToolChinese` | Grammatical Errors | Counts grammatical errors for Chinese text | Chinese |

Sources: [OpenAttack/metric/algorithms/language_tool.py]()

## Metric Selectors

Metric selectors provide a way to choose appropriate metrics based on the language being used. This allows for language-specific evaluation strategies.

```mermaid
classDiagram
    class MetricSelector {
        +select(lang: Tag): AttackMetric
        #_select(lang: Tag): AttackMetric
    }
    
    MetricSelector <|-- EditDistance
    MetricSelector <|-- Fluency
    MetricSelector <|-- GrammaticalErrors
    MetricSelector <|-- ModificationRate
    MetricSelector <|-- SemanticSimilarity
    
    EditDistance --> Levenshtein: "selects for English"
    Fluency --> GPT2LM: "selects for English"
    Fluency --> GPT2LMChinese: "selects for Chinese"
    GrammaticalErrors --> LanguageTool: "selects for English"
    GrammaticalErrors --> LanguageToolChinese: "selects for Chinese"
    ModificationRate --> Modification: "selects appropriate tokenizer"
    SemanticSimilarity --> SentenceSim: "selects for English"
    SemanticSimilarity --> UniversalSentenceEncoder: "selects alternative for English"
```

Sources: [OpenAttack/metric/selectors/base.py](), [docs/source/apis/metric.rst:89-130]()

The following selectors are available:

| Selector | Purpose | Available Metrics |
|----------|---------|-------------------|
| `EditDistance` | Select edit distance metrics | `Levenshtein` |
| `Fluency` | Select fluency metrics | `GPT2LM`, `GPT2LMChinese` |
| `GrammaticalErrors` | Select grammatical error metrics | `LanguageTool`, `LanguageToolChinese` |
| `ModificationRate` | Select modification rate metrics | `Modification` |
| `SemanticSimilarity` | Select semantic similarity metrics | `SentenceSim`, `UniversalSentenceEncoder` |

## Using Metrics in Evaluations

The `AttackEval` class integrates with metrics to evaluate attack performance. Here's how metrics are typically used in an evaluation process:

```mermaid
flowchart TD
    A["Create AttackEval Instance"] -->|"Include metrics"| B["Initialize Evaluation"]
    B --> C["Run eval() or ieval()"]
    C --> D["AttackEval calls before_attack()"]
    D --> E["Attacker generates adversarial example"]
    E --> F["AttackEval calls after_attack()"]
    F --> G["Metrics calculate scores"]
    G --> H["Results returned with metric values"]
```

Sources: [docs/source/apis/attack_eval.rst]()

### Example Metric Implementation Structure

Most metrics follow a similar implementation pattern:

1. A constructor that initializes necessary resources
2. An `after_attack` method that computes the metric score after an attack
3. Often a `calc_score` helper method for direct computation

For instance, the `SentenceSim` metric's implementation demonstrates this pattern:

```python
# The metric performs initialization in __init__
def __init__(self):
    from sentence_transformers import SentenceTransformer
    from ...data_manager import DataManager
    self.model = SentenceTransformer(DataManager.load("AttackAssist.SentenceTransformer"), device='cuda')

# A calc_score method provides the core functionality
def calc_score(self, sen1: str, sen2: str) -> float:
    from sentence_transformers import util
    emb1, emb2 = self.model.encode([sen1, sen2], show_progress_bar=False)
    cos_sim = util.pytorch_cos_sim(emb1, emb2)
    return cos_sim.cpu().numpy()[0][0]

# The after_attack method is called by AttackEval
def after_attack(self, input, adversarial_sample):
    if adversarial_sample is not None:
        return self.calc_score(input["x"], adversarial_sample)
```

Sources: [OpenAttack/metric/algorithms/sentence_sim.py]()

## Extending with Custom Metrics

Users can create custom metrics by inheriting from the `AttackMetric` base class and implementing the required methods:

1. `before_attack`: Called before an attack starts (optional)
2. `after_attack`: Called after an attack finishes, should return the metric value

Metrics should also define:
- `NAME`: A human-readable name for the metric
- `TAGS`: The set of languages the metric supports

For language-specific metrics, appropriate language tags should be included to ensure they're used with compatible texts.

Sources: [OpenAttack/metric/algorithms/base.py](), [build-doc.py:116-168]()

## Language Support

OpenAttack provides metrics for both English and Chinese languages, with some metrics supporting multiple languages. The language support is indicated through tags in each metric's `TAGS` property.

| Language | Available Metrics |
|----------|-------------------|
| English | `SentenceSim`, `UniversalSentenceEncoder`, `BLEU`, `GPT2LM`, `LanguageTool` |
| Chinese | `GPT2LMChinese`, `LanguageToolChinese` |
| All Languages | `JaccardChar`, `Levenshtein` |
| Tokenizer-dependent | `JaccardWord`, `Modification`, `BLEU` |

Sources: [OpenAttack/metric/algorithms/gptlm.py](), [OpenAttack/metric/algorithms/language_tool.py](), [OpenAttack/metric/algorithms/jaccard_char.py]()

## Visualizing Metric Results

OpenAttack provides utilities for visualizing attack results along with metric scores through the `result_visualizer` function in the utils module.

Sources: [docs/source/apis/utils.rst]()

---

# Page: Attack Strategies

# Attack Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [OpenAttack/attackers/__init__.py](OpenAttack/attackers/__init__.py)
- [OpenAttack/attackers/bae/__init__.py](OpenAttack/attackers/bae/__init__.py)
- [OpenAttack/attackers/bert_attack/__init__.py](OpenAttack/attackers/bert_attack/__init__.py)
- [OpenAttack/attackers/deepwordbug/__init__.py](OpenAttack/attackers/deepwordbug/__init__.py)
- [OpenAttack/attackers/fd/__init__.py](OpenAttack/attackers/fd/__init__.py)
- [OpenAttack/attackers/gan/__init__.py](OpenAttack/attackers/gan/__init__.py)
- [OpenAttack/attackers/genetic/__init__.py](OpenAttack/attackers/genetic/__init__.py)
- [OpenAttack/attackers/geometry/__init__.py](OpenAttack/attackers/geometry/__init__.py)
- [OpenAttack/attackers/hotflip/__init__.py](OpenAttack/attackers/hotflip/__init__.py)
- [OpenAttack/attackers/pso/__init__.py](OpenAttack/attackers/pso/__init__.py)
- [OpenAttack/attackers/pwws/__init__.py](OpenAttack/attackers/pwws/__init__.py)
- [OpenAttack/attackers/scpn/__init__.py](OpenAttack/attackers/scpn/__init__.py)
- [OpenAttack/attackers/textbugger/__init__.py](OpenAttack/attackers/textbugger/__init__.py)
- [OpenAttack/attackers/textfooler/__init__.py](OpenAttack/attackers/textfooler/__init__.py)
- [OpenAttack/data/chinese_word2vec.py](OpenAttack/data/chinese_word2vec.py)
- [OpenAttack/data/counter_fit.py](OpenAttack/data/counter_fit.py)
- [OpenAttack/data_manager.py](OpenAttack/data_manager.py)
- [README.md](README.md)
- [docs/source/images/logo.jpg](docs/source/images/logo.jpg)
- [docs/source/images/logo.svg](docs/source/images/logo.svg)
- [docs/source/images/toolkit_framework.png](docs/source/images/toolkit_framework.png)

</details>



This page provides a comprehensive overview of the different adversarial attack methods implemented in OpenAttack. These attack strategies represent various approaches to generating adversarial examples that can fool text classification models while maintaining the semantic meaning of the original text.

OpenAttack implements a diverse range of textual attack methods that operate at different text granularity levels (character, word, or sentence) and require different levels of access to the victim model (gradient-based, score-based, decision-based, or blind). For information about how to evaluate these attacks, see [AttackEval System](#2.1).

## Classification of Attack Strategies

Attack strategies in OpenAttack can be categorized along two primary dimensions:

### By Perturbation Level

This categorization is based on the granularity of text units being modified:

1. **Sentence-level attacks**: Modify entire sentences using paraphrasing or text generation techniques
2. **Word-level attacks**: Replace individual words with semantically similar alternatives
3. **Character-level attacks**: Modify individual characters through insertion, deletion, or substitution

### By Required Model Access

This categorization is based on how much information about the victim model is required:

1. **Gradient-based attacks**: Require access to model gradients (white-box)
2. **Score-based attacks**: Require access to prediction probabilities (gray-box)
3. **Decision-based attacks**: Only require access to final predictions (black-box)
4. **Blind attacks**: Require no queries to the victim model (zero-knowledge)

```mermaid
graph TD
    subgraph "Attack Strategies"
        subgraph "By Perturbation Level"
            SentLevel["Sentence-level"]
            WordLevel["Word-level"]
            CharLevel["Character-level"]
        end

        subgraph "By Required Access"
            Gradient["Gradient-based"]
            Score["Score-based"]
            Decision["Decision-based"]
            Blind["Blind"]
        end
    end

    SentLevel --> SCPN["SCPNAttacker"]
    SentLevel --> GAN["GANAttacker"]
    
    WordLevel --> TextFooler["TextFoolerAttacker"]
    WordLevel --> PWWS["PWWSAttacker"]
    WordLevel --> Genetic["GeneticAttacker"]
    WordLevel --> BERT["BERTAttacker"]
    WordLevel --> BAE["BAEAttacker"]
    WordLevel --> PSO["PSOAttacker"]
    
    CharLevel --> VIPER["VIPERAttacker"]
    CharLevel --> DeepWordBug["DeepWordBugAttacker"]
    
    WordLevel -.-> TextBugger["TextBuggerAttacker"]
    CharLevel -.-> TextBugger
    
    Gradient --> HotFlip["HotFlipAttacker"]
    Gradient --> FD["FDAttacker"]
    Gradient --> UAT["UATAttacker"]
    
    Score --> TextFooler
    Score --> PWWS
    Score --> Genetic
    Score --> BERT
    Score --> BAE
    Score --> PSO
    Score --> DeepWordBug
    Score --> VIPER
    Score --> TextBugger
    
    Decision --> GAN
    
    Blind --> SCPN
```

Sources: [OpenAttack/attackers/__init__.py:1-20](), [README.md:260-309]()

## General Attack Workflow

Most attack strategies in OpenAttack follow a similar high-level workflow, with variations in specific components:

```mermaid
flowchart TD
    A["Original Text"] --> B["Tokenization"]
    B --> C["Importance Ranking"]
    C --> D["Candidate Generation"]
    D --> E["Victim Model Query"]
    E --> F{"Success?"}
    F -->|"Yes"| G["Return Adversarial Example"]
    F -->|"No"| H["Update Text"]
    H --> E
```

The workflow consists of the following steps:

1. **Tokenization**: The input text is tokenized based on the perturbation level (character, word, or sentence).
2. **Importance Ranking**: Words or characters are ranked by their importance to the classification decision.
3. **Candidate Generation**: Substitutes for important tokens are generated.
4. **Victim Model Query**: The modified text is sent to the victim model.
5. **Success Check**: If the attack succeeds (classification changes), return the adversarial example.
6. **Update Text**: If the attack fails, continue modifying the text and try again.

Sources: [OpenAttack/attackers/textfooler/__init__.py:82-173](), [OpenAttack/attackers/pwws/__init__.py:70-96](), [OpenAttack/attackers/bert_attack/__init__.py:91-195]()

## Implemented Attack Strategies

### Sentence-Level Attacks

Sentence-level attacks modify entire sentences through paraphrasing or generative approaches.

#### SCPNAttacker

Adversarial Example Generation with Syntactically Controlled Paraphrase Networks. Uses a neural paraphrase model to transform sentences while preserving semantics but using different syntactic structures.

```python
# Key parameters
templates = [   # Syntax templates for paraphrasing
    '( ROOT ( S ( NP ) ( VP ) ( . ) ) ) EOP',
    '( ROOT ( S ( VP ) ( . ) ) ) EOP',
    # Additional templates...
]
```

Sources: [OpenAttack/attackers/scpn/__init__.py:15-26](), [OpenAttack/attackers/scpn/__init__.py:42-139]()

#### GANAttacker

Generating Natural Adversarial Examples. Uses a generative adversarial network to create adversarial examples directly in the text space.

```python
# Attack process - High level logic
def attack(self, victim, sentence, goal):
    if self.gan_dataset == "snli":
        return self.snli_call(victim, sentence, goal)
    elif self.gan_dataset == "sst":
        return self.sst_call(victim, sentence, goal)
```

Sources: [OpenAttack/attackers/gan/__init__.py:27-39](), [OpenAttack/attackers/gan/__init__.py:65-70]()

### Word-Level Attacks

Word-level attacks replace individual words with semantically similar alternatives while attempting to change the classification result.

#### TextFoolerAttacker

A score-based attack that identifies important words and replaces them with semantically similar alternatives.

```mermaid
flowchart TD
    A["Input Text"] --> B["Calculate Word Importance"]
    B --> C["Generate Synonyms"]
    C --> D["Filter by POS & Semantic Similarity"]
    D --> E["Replace Words Greedily"]
    E --> F["Return Adversarial Example"]
    
    subgraph "Word Importance"
        B1["Create copies with each word removed"]
        B2["Query model for each modified text"]
        B3["Rank words by impact on classification"]
    end
    
    B --> B1 --> B2 --> B3
```

Sources: [OpenAttack/attackers/textfooler/__init__.py:13-195]()

#### PWWSAttacker

Probability Weighted Word Saliency. Combines word importance with the maximum change in prediction probability.

Key features:
- Calculates word saliency based on model confidence changes
- Weights replacement candidates by prediction probability changes
- Greedily replaces tokens in order of weighted importance

Sources: [OpenAttack/attackers/pwws/__init__.py:12-146]()

#### GeneticAttacker

Uses genetic algorithms to evolve adversarial examples through generations of selection and mutation.

Key features:
- Population-based approach with multiple text variants
- Fitness function based on prediction confidence
- Crossover and mutation operations for word replacements
- Selection mechanism to retain successful candidates

Sources: [OpenAttack/attackers/genetic/__init__.py:11-180]()

#### BERTAttacker

BERT-ATTACK: Adversarial Attack Against BERT Using BERT. Uses BERT to generate contextually appropriate substitutes.

```mermaid
flowchart TD
    A["Input Text"] --> B["Calculate Word Importance"]
    B --> C["Generate Contextual Substitutes using BERT MLM"]
    C --> D["Filter Substitutes"]
    D --> E["Replace Words Greedily"]
    E --> F["Return Adversarial Example"]
    
    subgraph "BERT Substitute Generation"
        C1["Mask target word"]
        C2["Get MLM predictions for mask"]
        C3["Filter by probability threshold"]
    end
    
    C --> C1 --> C2 --> C3
```

Sources: [OpenAttack/attackers/bert_attack/__init__.py:26-310]()

#### BAEAttacker

BAE: BERT-based Adversarial Examples for Text Classification. Similar to BERT-ATTACK but supports word insertion operations in addition to replacements.

Key features:
- Supports replacement, insertion, or combined operations
- Uses BERT masked language model for generating substitutes
- Maintains semantic similarity using Universal Sentence Encoder
- Supports four modes: replacement only, insertion only, replace OR insert, replace AND insert

Sources: [OpenAttack/attackers/bae/__init__.py:28-362]()

#### PSOAttacker

Word-level Textual Adversarial Attacking as Combinatorial Optimization. Uses Particle Swarm Optimization to search for adversarial examples.

Key features:
- Represents words as particles in a search space
- Updates particle positions based on local and global best solutions
- Optimizes for both attack success and semantic similarity
- Combinatorial optimization approach for discrete text space

Sources: [OpenAttack/attackers/pso/__init__.py:14-176]()

### Character-Level Attacks

Character-level attacks modify individual characters through insertion, deletion, substitution, or swapping.

#### DeepWordBugAttacker

Black-box Generation of Adversarial Text Sequences to Evade Deep Learning Classifiers. Modifies characters to create misspellings that maintain readability but fool classifiers.

Key features:
- Different scoring functions to identify important words
- Character-level transformations: homoglyph substitution and swap
- Maintains word readability for humans

```python
# Character transformation methods
def homoglyph(self, word):
    s = np.random.randint(0, len(word))
    if word[s] in homos:
        rletter = homos[word[s]]
    else:
        rletter = word[s]
    cword = word[:s] + rletter + word[s+1:]
    return cword

def swap(self, word):
    if len(word) != 1:
        s = np.random.randint(0, len(word)-1)
        cword = word[:s] + word[s+1] + word[s] + word[s+2:]
    else:
        cword = word
    return cword
```

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:16-166]()

#### VIPERAttacker

Text Processing Like Humans Do: Visually Attacking and Shielding NLP Systems. Replaces characters with visually similar alternatives.

Key features:
- Uses a dictionary of visually similar characters
- Targets are selected based on model confidence changes
- Preserves visual similarity for human readability

### Hybrid Attacks

Some attack methods operate at multiple perturbation levels.

#### TextBuggerAttacker

TEXTBUGGER: Generating Adversarial Text Against Real-world Applications. Combines word-level and character-level modifications.

```mermaid
flowchart TD
    A["Input Text"] --> B["Calculate Word Importance"]
    B --> C["Select Important Words"]
    C --> D["Generate 'Bugs'"]
    D --> E["Apply Bug Transformations"]
    E --> F["Query Victim Model"]
    F --> G{"Success?"}
    G -->|"Yes"| H["Return Adversarial Example"]
    G -->|"No"| I["Continue with Next Word"]
    I --> D
    
    subgraph "Bug Transformations"
        D1["Insert: Add Space"]
        D2["Delete: Remove Character"]
        D3["Swap: Swap Characters"]
        D4["Sub_C: Character Substitution"]
        D5["Sub_W: Word Substitution"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
```

Key features:
- Implements five bug transformations: insert, delete, swap, substitute character, substitute word
- Can operate in both black-box and white-box modes
- Uses word importance scoring to prioritize modifications
- Selects the best bug transformation for each word

Sources: [OpenAttack/attackers/textbugger/__init__.py:14-232]()

### Gradient-Based Attacks

These attacks require access to the victim model's gradients (white-box setting).

#### HotFlipAttacker

HotFlip: White-Box Adversarial Examples for Text Classification. Uses gradient information to identify the most effective character or word flips.

Key features:
- Uses first-order Taylor approximation to estimate change in loss
- Identifies optimal token replacements based on gradient direction
- Efficient computation of adversarial perturbations

Sources: [OpenAttack/attackers/hotflip/__init__.py:10-135]()

#### FDAttacker

Crafting Adversarial Input Sequences For Recurrent Neural Networks. Uses gradient information to guide word replacements.

Key features:
- Requires access to model embeddings and gradients
- Identifies important words based on gradient magnitude
- Selects substitutes that maximize loss change in gradient direction

Sources: [OpenAttack/attackers/fd/__init__.py:11-137]()

#### UATAttacker

Universal Adversarial Triggers for Attacking and Analyzing NLP. Optimizes a sequence of tokens that can be prepended to any input to cause misclassification.

Key features:
- Creates universal triggers that work across different inputs
- Uses gradient-based optimization to find effective triggers
- Can target specific outputs in a consistent manner

## Common Components in Attack Strategies

Most attack strategies share several common components:

### Word Importance Ranking

Different methods to rank words by their importance to the classification decision:

1. **Leave-one-out**: Measure prediction change when removing individual words
2. **Gradient-based**: Use gradient magnitude to identify influential words
3. **Probability-weighted**: Combine word saliency with maximum change in prediction

### Substitute Generation

Methods to generate candidate replacements:

1. **Synonym-based**: Using pre-defined synonym dictionaries
2. **Embedding-based**: Finding semantically similar words in embedding space
3. **Contextual**: Using language models like BERT to generate context-appropriate substitutes
4. **Character transformations**: Applying character-level changes

### Filtering Mechanisms

Common constraints to maintain validity and quality:

1. **Part-of-speech consistency**: Ensuring grammatical correctness
2. **Semantic similarity**: Preserving original meaning using sentence encoders
3. **Stop word preservation**: Avoiding modification of common functional words
4. **Character similarity**: Maintaining visual similarity for character-level attacks

## Attack Strategy Comparison

The following table summarizes the key characteristics of the implemented attack strategies:

| Attack Strategy | Perturbation Level | Required Access | Main Approach |
|-----------------|-------------------|----------------|---------------|
| TextFoolerAttacker | Word | Score | Greedy word substitution with semantic constraints |
| PWWSAttacker | Word | Score | Probability-weighted word saliency |
| GeneticAttacker | Word | Score | Genetic algorithm for word substitution |
| BERTAttacker | Word | Score | BERT-based contextual substitution |
| BAEAttacker | Word | Score | BERT-based substitution and insertion |
| PSOAttacker | Word | Score | Particle swarm optimization |
| TextBuggerAttacker | Word+Char | Score/Gradient | Multiple character/word transformations |
| DeepWordBugAttacker | Char | Score | Character-level transformations |
| VIPERAttacker | Char | Score | Visually similar character substitution |
| HotFlipAttacker | Word/Char | Gradient | Gradient-based token flipping |
| FDAttacker | Word | Gradient | Gradient-guided word replacement |
| UATAttacker | Word/Char | Gradient | Universal adversarial triggers |
| SCPNAttacker | Sentence | Blind | Syntactically controlled paraphrasing |
| GANAttacker | Sentence | Decision | Text generation via encoder-decoder |

Sources: [README.md:290-309]()

## Usage in OpenAttack

To use an attack strategy, instantiate the appropriate attacker class and pass it to the `AttackEval` framework:

```python
import OpenAttack as oa

# Create a victim model
victim = oa.DataManager.loadVictim("BERT.SST")

# Select an attack strategy
attacker = oa.attackers.PWWSAttacker()

# Set up the evaluation
attack_eval = oa.AttackEval(attacker, victim)

# Run the attack
attack_eval.eval(dataset, visualize=True)
```

For more details on evaluation, see [AttackEval System](#2.1) and [Metrics and Evaluation Measures](#2.4).

## Implementation Details

Most attack strategies are implemented as subclasses of `ClassificationAttacker`, with a standard interface for attacking text classifiers. The key method is `attack(victim, sentence, goal)` which attempts to generate an adversarial example for a given input.

Each attacker implementation includes:

1. Initialization parameters to customize the attack
2. TAGS property to indicate required victim model capabilities
3. Language specification and tokenizer/substitute initialization
4. Attack implementation with the core adversarial generation logic

Sources: [OpenAttack/attackers/textfooler/__init__.py:13-28](), [OpenAttack/attackers/pwws/__init__.py:12-24](), [OpenAttack/attackers/bert_attack/__init__.py:26-41]()

---

# Page: Word-level Attacks

# Word-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/attackers/bae/__init__.py](OpenAttack/attackers/bae/__init__.py)
- [OpenAttack/attackers/bert_attack/__init__.py](OpenAttack/attackers/bert_attack/__init__.py)
- [OpenAttack/attackers/deepwordbug/__init__.py](OpenAttack/attackers/deepwordbug/__init__.py)
- [OpenAttack/attackers/fd/__init__.py](OpenAttack/attackers/fd/__init__.py)
- [OpenAttack/attackers/gan/__init__.py](OpenAttack/attackers/gan/__init__.py)
- [OpenAttack/attackers/genetic/__init__.py](OpenAttack/attackers/genetic/__init__.py)
- [OpenAttack/attackers/hotflip/__init__.py](OpenAttack/attackers/hotflip/__init__.py)
- [OpenAttack/attackers/pso/__init__.py](OpenAttack/attackers/pso/__init__.py)
- [OpenAttack/attackers/pwws/__init__.py](OpenAttack/attackers/pwws/__init__.py)
- [OpenAttack/attackers/scpn/__init__.py](OpenAttack/attackers/scpn/__init__.py)
- [OpenAttack/attackers/textbugger/__init__.py](OpenAttack/attackers/textbugger/__init__.py)
- [OpenAttack/attackers/textfooler/__init__.py](OpenAttack/attackers/textfooler/__init__.py)
- [examples/chinese.py](examples/chinese.py)
- [examples/custom_attacker.py](examples/custom_attacker.py)
- [examples/multiprocess_eval.py](examples/multiprocess_eval.py)
- [examples/transformer.py](examples/transformer.py)
- [examples/workflow.py](examples/workflow.py)

</details>



## Purpose and Scope

This document covers word-level attacks in the OpenAttack framework, which operate by replacing individual words in a text with semantically similar alternatives to change a text classifier's prediction. Unlike character-level attacks ([Character-level Attacks](#3.2)) which modify characters within words, or transformer-based attacks ([Transformer-based Attacks](#3.3)) which leverage complex language models, word-level attacks focus specifically on word-level substitutions while attempting to preserve the original meaning and fluency of the text.

## Overview of Word-level Attacks

Word-level attacks represent a fundamental approach to generating adversarial examples against text classifiers. They work by identifying important words in a sentence and replacing them with semantically similar alternatives to deceive the victim model while maintaining text fluency and meaning.

```mermaid
flowchart TD
    A["Original Text"] --> B["Tokenization"]
    B --> C["Word Importance Ranking"]
    C --> D["Substitute Generation"]
    D --> E["Candidate Filtering"]
    E --> F["Attack Success Evaluation"]
    F -->|"Success"| G["Adversarial Example"]
    F -->|"Failure"| C
```

Sources: [OpenAttack/attackers/textfooler/__init__.py:82-174](), [OpenAttack/attackers/pwws/__init__.py:70-97]()

### Key Components of Word-level Attacks

Word-level attacks in OpenAttack typically contain the following key components:

1. **Tokenizer**: Breaks text into words for manipulation
2. **Word Substitute**: Provides candidate replacements for words 
3. **Word Importance Ranking**: Determines which words to prioritize for replacement
4. **Filter Words**: Common words to preserve during the attack process
5. **Victim Model Interface**: For querying the model being attacked

```mermaid
classDiagram
    class ClassificationAttacker {
        +attack(victim, sentence, goal)
    }
    
    class WordLevelAttacker {
        +tokenizer: Tokenizer
        +substitute: WordSubstitute
        +filter_words: List[str]
        -rank_words(words, victim, goal)
        -get_substitutes(word, pos)
        -filter_candidates(candidates)
    }
    
    ClassificationAttacker <|-- WordLevelAttacker
    WordLevelAttacker <|-- TextFoolerAttacker
    WordLevelAttacker <|-- PWWSAttacker
    WordLevelAttacker <|-- GeneticAttacker
```

Sources: [OpenAttack/attackers/textfooler/__init__.py:13-30](), [OpenAttack/attackers/pwws/__init__.py:12-35]()

## Word Importance Ranking Methods

Word-level attacks employ different strategies to identify the most important words that influence a classifier's decision:

### Leave-One-Out Method

Many attackers like TextFooler and PWWS use a "leave-one-out" approach where each word is temporarily removed to measure its impact on the classifier's prediction.

```mermaid
flowchart LR
    A["Original Text:\n'The movie was great'"] --> B["Remove Word"]
    B --> C1["'___ movie was great'"]
    B --> C2["'The ___ was great'"]
    B --> C3["'The movie ___ great'"]
    B --> C4["'The movie was ___'"]
    C1 --> D["Measure Change\nin Classification\nProbability"]
    C2 --> D
    C3 --> D
    C4 --> D
    D --> E["Rank Words\nby Importance"]
```

Sources: [OpenAttack/attackers/textfooler/__init__.py:103-108](), [OpenAttack/attackers/pwws/__init__.py:100-114]()

### Gradient-Based Ranking

Attackers like HotFlip and the BERT-Attack use model gradients to identify important words:

```python
# Example from BERT-Attack
important_scores = self.get_important_scores(words, victim, current_prob, goal.target, orig_probs)
list_of_index = sorted(enumerate(important_scores), key=lambda x: x[1], reverse=True)
```

Sources: [OpenAttack/attackers/bert_attack/__init__.py:118-120]()

## Word Substitution Methods

Different word-level attackers employ various substitution strategies:

| Attacker | Substitution Method | Advantages |
|----------|---------------------|------------|
| TextFooler | Word embeddings + Universal Sentence Encoder for filtering | Maintains semantic similarity |
| PWWS | WordNet synonyms | Ensures grammatical correctness |
| BERT-Attack | BERT masked language model | Context-aware substitutions |
| BAE | BERT with bidirectional encoding | Supports both replacements and insertions |
| Genetic | Evolutionary algorithm with word substitutes | Explores diverse attack paths |
| PSO | Particle swarm optimization | Efficient search in word substitution space |

Sources: [OpenAttack/attackers/textfooler/__init__.py:177-189](), [OpenAttack/attackers/bert_attack/__init__.py:137-146](), [OpenAttack/attackers/bae/__init__.py:137-146]()

## Implemented Word-level Attackers

OpenAttack implements several word-level attack strategies:

### TextFooler

TextFooler identifies important words through a leave-one-out approach and replaces them with semantically similar alternatives.

```mermaid
flowchart TD
    A["Calculate Word Importance"] --> B["Rank Words"]
    B --> C["Get Word Substitutes"]
    C --> D["Filter By Part-of-Speech"]
    D --> E["Filter By Semantic Similarity"]
    E --> F["Try Substitution"]
    F -->|"Success"| G["Return Adversarial Example"]
    F -->|"Failure"| C
```

Sources: [OpenAttack/attackers/textfooler/__init__.py:13-195]()

### PWWS (Probability Weighted Word Saliency)

PWWS assigns each word an importance score based on both its saliency (effect when removed) and the probability change caused by its substitutes.

```python
# PWWS combines word saliency with substitute effectiveness
S = self.get_saliency(victim, x_orig, goal)  # Calculate saliency
w_star = [ self.get_wstar(victim, x_orig, i, poss[i], goal) for i in range(len(x_orig)) ]  # Best substitute
H = [ (idx, w_star[idx][0], S_softmax[idx] * w_star[idx][1]) for idx in range(len(x_orig)) ]  # Combined score
```

Sources: [OpenAttack/attackers/pwws/__init__.py:78-86](), [OpenAttack/attackers/pwws/__init__.py:100-136]()

### BERT-Attack

BERT-Attack utilizes BERT's masked language model to generate contextually appropriate substitutes for words.

```mermaid
flowchart TD
    A["Tokenize Input"] --> B["Get Word Importance"]
    B --> C["Generate BERT Substitutes"]
    C --> D["Filter Substitutes"]
    D --> E["Try Substitutions"]
    E -->|"Success"| F["Return Adversarial Example"]
    E -->|"Failure"| G["Update Word Ranking"]
    G --> C
```

Sources: [OpenAttack/attackers/bert_attack/__init__.py:26-308]()

### BAE (BERT-based Adversarial Examples)

BAE extends BERT-Attack by supporting both word replacement and insertion operations.

```python
# BAE supports different substitution modes
if self.sub_mode == 0:  # Replacement only
    substitutes = self.get_substitues(top_index[0] + 1, sub_words, tokenizer, self.mlm_model, 'r', self.k, self.threshold_pred_score)
elif self.sub_mode == 1:  # Insertion only
    substitutes = self.get_substitues(top_index[0] + 1, sub_words, tokenizer, self.mlm_model, 'i', self.k, self.threshold_pred_score)
```

Sources: [OpenAttack/attackers/bae/__init__.py:28-303](), [OpenAttack/attackers/bae/__init__.py:165-183]()

### Genetic Attacker

The genetic attacker uses evolutionary algorithms to search for effective word substitutions.

```mermaid
flowchart TD
    A["Initial Population"] --> B["Evaluation"]
    B --> C["Selection"]
    C --> D["Crossover"]
    D --> E["Mutation"]
    E --> B
```

Sources: [OpenAttack/attackers/genetic/__init__.py:11-217]()

### PSO (Particle Swarm Optimization) Attacker

PSO uses particle swarm optimization to efficiently search the space of possible word substitutions.

```python
# PSO updates particle positions based on velocities
for id in range(self.pop_size):
    # Update velocity
    V_P[id][dim] = Omega * V_P[id][dim] + (1 - Omega) * (
                self.equal(pop[id][dim], part_elites[id][dim]) + self.equal(pop[id][dim], all_elite[dim]))
    # Calculate turn probability
    turn_prob = [self.sigmod(V_P[id][d]) for d in range(x_len)]
```

Sources: [OpenAttack/attackers/pso/__init__.py:14-307](), [OpenAttack/attackers/pso/__init__.py:147-160]()

## Implementation Details

The implementation of word-level attackers in OpenAttack follows a common pattern:

```mermaid
classDiagram
    class ClassificationAttacker {
        +TAGS: Tags
        +attack(victim, sentence, goal): str
    }
    
    class WordLevelAttacker {
        +tokenizer: Tokenizer
        +substitute: WordSubstitute
        +filter_words: set
        +__init__(tokenizer, substitute, filter_words)
        +attack(victim, sentence, goal): str
    }
    
    ClassificationAttacker <|-- WordLevelAttacker
```

Each word-level attacker implementation typically:

1. Accepts a tokenizer for word segmentation
2. Uses a word substitute module for generating alternatives
3. Maintains a set of filter words that should not be modified
4. Follows the `attack(victim, sentence, goal)` interface
5. Returns either a successful adversarial example or None

Sources: [OpenAttack/attackers/textfooler/__init__.py:13-195](), [OpenAttack/attackers/pwws/__init__.py:12-146]()

## Usage Example

Here's how to use a word-level attacker in OpenAttack:

```python
import OpenAttack
import datasets

# Load victim model
victim = OpenAttack.loadVictim("BERT.SST")

# Create a word-level attacker (PWWS)
attacker = OpenAttack.attackers.PWWSAttacker()

# Prepare dataset
dataset = datasets.load_dataset("sst", split="train[:10]").map(
    lambda x: {
        "x": x["sentence"],
        "y": 1 if x["label"] > 0.5 else 0
    }
)

# Evaluate attack
attack_eval = OpenAttack.AttackEval(attacker, victim)
attack_eval.eval(dataset, visualize=True)
```

Sources: [examples/workflow.py:14-29]()

## Comparison of Word-level Attackers

| Attacker | Importance Ranking | Substitution Method | Search Strategy | Paper |
|----------|-------------------|---------------------|-----------------|-------|
| TextFooler | Leave-one-out | Word embeddings | Greedy | Jin et al., AAAI 2020 |
| PWWS | Weighted saliency | WordNet | Greedy | Ren et al., ACL 2019 |
| BERT-Attack | Gradient-based | BERT MLM | Greedy | Li et al., EMNLP 2020 |
| BAE | Gradient-based | BERT MLM | Greedy | Garg & Ramakrishnan, EMNLP 2020 |
| Genetic | Probability-weighted | WordNet/embeddings | Evolutionary | Alzantot et al., EMNLP 2018 |
| PSO | Probability-weighted | WordNet/embeddings | Particle swarm | Zang et al., ACL 2020 |

Sources: [OpenAttack/attackers/textfooler/__init__.py:28-32](), [OpenAttack/attackers/pwws/__init__.py:24-28](), [OpenAttack/attackers/bert_attack/__init__.py:41-45](), [OpenAttack/attackers/bae/__init__.py:45-49](), [OpenAttack/attackers/genetic/__init__.py:25-29](), [OpenAttack/attackers/pso/__init__.py:27-31]()

## Language Support

Most word-level attackers support both English and Chinese languages through configurable tokenizers and substitutes:

```python
# Example from TextFooler that shows language handling
if tokenizer is None:
    tokenizer = get_default_tokenizer(self.__lang_tag)
self.tokenizer = tokenizer

if substitute is None:
    substitute = get_default_substitute(self.__lang_tag)
self.substitute = substitute
```

For Chinese attacks, you need to specify the language:

```python
# Creating a Chinese PWWS attacker
attacker = OpenAttack.attackers.PWWSAttacker(lang="chinese")
```

Sources: [OpenAttack/attackers/textfooler/__init__.py:64-66](), [examples/chinese.py:14-15]()

## Filter Words

To prevent attacks from modifying essential words (like stop words), word-level attackers implement filtering:

```python
# Common pattern for filtering words
if filter_words is None:
    filter_words = get_default_filter_words(self.__lang_tag)
self.filter_words = set(filter_words)

# During attack
if word in self.filter_words:
    continue
```

Sources: [OpenAttack/attackers/textfooler/__init__.py:76-78](), [OpenAttack/attackers/textfooler/__init__.py:112]()

## Conclusion

Word-level attacks offer a powerful approach to generating adversarial examples against text classifiers. By targeting individual words for substitution, they maintain text fluency while effectively deceiving the victim model. OpenAttack provides a comprehensive suite of word-level attack methods, each with its own strengths and strategies for identifying important words, generating substitutes, and searching for effective adversarial examples.

---

# Page: Character-level Attacks

# Character-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/attackers/bae/__init__.py](OpenAttack/attackers/bae/__init__.py)
- [OpenAttack/attackers/bert_attack/__init__.py](OpenAttack/attackers/bert_attack/__init__.py)
- [OpenAttack/attackers/deepwordbug/__init__.py](OpenAttack/attackers/deepwordbug/__init__.py)
- [OpenAttack/attackers/fd/__init__.py](OpenAttack/attackers/fd/__init__.py)
- [OpenAttack/attackers/gan/__init__.py](OpenAttack/attackers/gan/__init__.py)
- [OpenAttack/attackers/genetic/__init__.py](OpenAttack/attackers/genetic/__init__.py)
- [OpenAttack/attackers/hotflip/__init__.py](OpenAttack/attackers/hotflip/__init__.py)
- [OpenAttack/attackers/pso/__init__.py](OpenAttack/attackers/pso/__init__.py)
- [OpenAttack/attackers/pwws/__init__.py](OpenAttack/attackers/pwws/__init__.py)
- [OpenAttack/attackers/scpn/__init__.py](OpenAttack/attackers/scpn/__init__.py)
- [OpenAttack/attackers/textbugger/__init__.py](OpenAttack/attackers/textbugger/__init__.py)
- [OpenAttack/attackers/textfooler/__init__.py](OpenAttack/attackers/textfooler/__init__.py)

</details>



## Purpose and Scope

This document details character-level adversarial attacks implemented in the OpenAttack framework. Character-level attacks generate adversarial examples by manipulating individual characters within words, rather than replacing entire words (see [Word-level Attacks](#3.1) for those approaches). These attacks are often more subtle and can preserve semantic similarity while still successfully deceiving machine learning models.

## Overview of Character-level Attacks

Character-level attacks operate by modifying text at its most granular level - the individual characters. Unlike word-level attacks that substitute entire words, these attacks make small modifications like character swapping, insertion, deletion, or replacement with visually similar characters.

```mermaid
graph TD
    subgraph "Character-level Attack Types"
        A["Character Substitution"] --> A1["Homoglyph Replacement"]
        A --> A2["Keyboard Proximity"]
        B["Character Manipulation"] --> B1["Character Insertion"]
        B --> B2["Character Deletion"]
        B --> B3["Character Swapping"]
    end
    
    subgraph "Example Transformations"
        C1["Original: 'machine'"]
        C2["Homoglyph: 'machіne' (i → і)"]
        C3["Swap: 'machnie'"]
        C4["Insert: 'mac hine'"]
        C5["Delete: 'machne'"]
    end
```

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:149-165](), [OpenAttack/attackers/textbugger/__init__.py:146-206]()

## Implemented Character-level Attackers

OpenAttack implements several character-level attack strategies, with the most notable being DeepWordBug and TextBugger's character-level components.

### DeepWordBug

DeepWordBug is a black-box attack method that generates adversarial text sequences by manipulating characters. It operates in two stages:

1. **Word Importance Ranking**: Identifies the most influential words using various scoring functions.
2. **Character-level Transforms**: Applies character-level transformations to the important words.

```mermaid
graph TD
    A["Input Text"] --> B["Word Importance Scoring"]
    B --> C["Select Top-Ranked Words"]
    C --> D["Apply Character Transformations"]
    D --> E["Generate Adversarial Example"]
    
    subgraph "Scoring Functions"
        F1["replaceone: Replace one word with UNK token"]
        F2["temporal: Use model's confidence change"]
        F3["temporaltail: Similar to temporal but from end"]
        F4["combined: Combination of temporal methods"]
    end
    
    subgraph "Character Transforms"
        G1["homoglyph: Replace with visually similar characters"]
        G2["swap: Swap adjacent characters"]
    end
```

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:16-165]()

#### Homoglyph Substitution

DeepWordBug utilizes a pre-defined mapping of homoglyphs, which are characters that look similar but have different Unicode values. This makes the changes nearly imperceptible to humans but can confuse machine learning models.

```
homos = {
    '-': '˗', '9': '৭', '8': 'Ȣ', '7': '𝟕', '6': 'б', '5': 'Ƽ', '4': 'Ꮞ', '3': 'Ʒ', '2': 'ᒿ', '1': 'l', '0': 'O',
    "'": '`', 'a': 'ɑ', 'b': 'Ь', 'c': 'ϲ', 'd': 'ԁ', 'e': 'е', 'f': '𝚏', 'g': 'ɡ', 'h': 'հ', 'i': 'і', 'j': 'ϳ',
    'k': '𝒌', 'l': 'ⅼ', 'm': 'ｍ', 'n': 'ո', 'o': 'о', 'p': 'р', 'q': 'ԛ', 'r': 'ⲅ', 's': 'ѕ', 't': '𝚝', 'u': 'ս',
    'v': 'ѵ', 'w': 'ԝ', 'x': '×', 'y': 'у', 'z': 'ᴢ'
}
```

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:8-13](), [OpenAttack/attackers/deepwordbug/__init__.py:150-157]()

### TextBugger's Character-level Components

TextBugger implements a hybrid approach with both word-level and character-level attack strategies. Its character-level transformations include:

1. **Character Insertion**: Inserts a space into a word
2. **Character Deletion**: Removes a character from a word
3. **Character Swapping**: Swaps two random characters
4. **Character Substitution**: Replaces a character with a similar one based on keyboard proximity

```mermaid
flowchart TD
    A["Input Text"] --> B["Word Importance Ranking"]
    B --> C["Select Important Words"]
    C --> D["Generate Character-level Bugs"]
    D --> E["Select Best Bug for Each Word"]
    E --> F["Apply Bugs to Create Adversarial Example"]
    
    subgraph "Character Bug Generation"
        G1["bug_insert: Add space within word"]
        G2["bug_delete: Remove character"]
        G3["bug_swap: Swap two characters"]
        G4["bug_sub_C: Replace with similar character"]
        G5["bug_sub_W: Replace with similar word"]
    end
```

Sources: [OpenAttack/attackers/textbugger/__init__.py:145-207]()

#### Keyboard Proximity Substitution

TextBugger implements a unique character substitution method based on keyboard proximity. Characters are replaced with those adjacent on a QWERTY keyboard, making the substitutions natural and easy to miss:

```python
# Keyboard proximity mapping
neighbors = {
    "q": "was", "w": "qeasd", "e": "wrsdf", "r": "etdfg", "t": "ryfgh", "y": "tughj", "u": "yihjk",
    "i": "uojkl", "o": "ipkl", "p": "ol",
    # ... additional mappings
}
```

Sources: [OpenAttack/attackers/textbugger/__init__.py:209-231]()

## Attack Execution Process

The execution of character-level attacks follows a common pattern despite differences in specific implementations.

```mermaid
sequenceDiagram
    participant User
    participant Attacker as "Character-level Attacker"
    participant Victim as "Victim Model"
    participant Tokenizer as "Tokenizer"
    
    User->>Attacker: attack(victim, sentence, goal)
    Attacker->>Tokenizer: tokenize(sentence)
    Attacker->>Attacker: Calculate word importance
    
    loop For important words
        Attacker->>Attacker: Generate character-level modifications
        loop For each modification
            Attacker->>Victim: Query(modified_text)
            Victim-->>Attacker: Return prediction
            Attacker->>Attacker: Check if attack succeeded
        end
    end
    
    alt Attack succeeded
        Attacker-->>User: Return adversarial example
    else Attack failed
        Attacker-->>User: Return None
    end
```

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:59-81](), [OpenAttack/attackers/textbugger/__init__.py:80-99]()

## Attack Component Architecture

The character-level attack components follow a modular architecture within the OpenAttack framework.

```mermaid
classDiagram
    ClassificationAttacker <|-- DeepWordBugAttacker
    ClassificationAttacker <|-- TextBuggerAttacker
    
    class ClassificationAttacker {
        +attack(victim, sentence, goal)
    }
    
    class DeepWordBugAttacker {
        -token_unk: str
        -scoring: str
        -transformer: str
        -power: int
        -tokenizer: Tokenizer
        +attack(victim, sentence, goal)
        -scorefunc(type, victim, tokens, goal)
        -transform(type, word)
        -homoglyph(word)
        -swap(word)
    }
    
    class TextBuggerAttacker {
        -tokenizer: Tokenizer
        -substitute: WordSubstitute
        -blackbox: bool
        -filter_words: Set[str]
        +attack(victim, sentence, goal)
        -get_word_importances(sentence_tokens, clsf, goal)
        -generateBugs(word, glove_vectors)
        -bug_insert(word)
        -bug_delete(word)
        -bug_swap(word)
        -bug_sub_C(word)
    }
```

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:16-166](), [OpenAttack/attackers/textbugger/__init__.py:14-232]()

## Character vs. Word-level Attacks

Character-level attacks differ from word-level attacks in several important ways:

| Aspect | Character-level Attacks | Word-level Attacks |
|--------|-------------------------|-------------------|
| **Granularity** | Modify individual characters | Replace entire words |
| **Perceptibility** | Often less perceptible to humans | More noticeable changes |
| **Semantic Preservation** | Usually preserves semantics well | May alter semantics |
| **Attack Surface** | Works on any character in any word | Limited by synonym availability |
| **Implementation** | Simple character operations | Requires word embeddings or thesauri |
| **Examples** | DeepWordBug, TextBugger (char component) | TextFooler, PWWS, BERT-Attack |

Sources: [OpenAttack/attackers/deepwordbug/__init__.py](), [OpenAttack/attackers/textbugger/__init__.py]()

## Effectiveness and Use Cases

Character-level attacks are particularly effective in scenarios where:

1. **Visual Similarity Matters**: When the model processes raw text without normalization.
2. **Word-Level Attacks Fail**: When no suitable word replacements exist in the word substitution dictionary.
3. **Minimal Semantic Change is Required**: When preserving the exact meaning is crucial.
4. **Stealthiness is a Priority**: When the attack needs to be less detectable by humans or defense systems.

### Configuration Parameters

The effectiveness of character-level attacks can be controlled through various parameters:

#### DeepWordBugAttacker Parameters

- `scoring`: Determines how word importance is calculated ("replaceone", "temporal", "tail", "combined")
- `transform`: The character transformation method ("homoglyph", "swap")
- `power`: Maximum number of words to modify

#### TextBugger Parameters

- `blackbox`: Whether to perform black-box or white-box attack
- `import_score_threshold`: Threshold used to choose important words
- `filter_words`: Words to preserve from modification

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:21-39](), [OpenAttack/attackers/textbugger/__init__.py:25-49]()

## Limitations

While character-level attacks are powerful, they do have limitations:

1. **Language Model Robustness**: Modern language models with subword tokenization can be resistant to character-level attacks.
2. **Character Normalization**: Systems that normalize text (converting similar characters to canonical forms) can neutralize homoglyph attacks.
3. **Spellchecking**: Models with integrated spellchecking might correct the introduced errors.
4. **Limited Modification Options**: There are only so many ways to modify a character while maintaining visual similarity.

## Integration with OpenAttack Framework

Character-level attackers integrate with the broader OpenAttack framework through standardized interfaces.

```mermaid
graph TD
    subgraph "OpenAttack Framework"
        A["AttackEval"]
        B["Classifier Interface"]
        C["Tokenizer Interface"]
        D["Metrics"]
    end
    
    subgraph "Character-level Attackers"
        E["DeepWordBugAttacker"]
        F["TextBuggerAttacker"]
    end
    
    A --> E
    A --> F
    E --> B
    F --> B
    E --> C
    F --> C
    A --> D
```

Sources: [OpenAttack/attackers/deepwordbug/__init__.py:16-22](), [OpenAttack/attackers/textbugger/__init__.py:14-23]()

## Summary

Character-level attacks represent a subtle yet effective approach to generating adversarial examples in NLP. By making small modifications to characters within words, these attacks can preserve semantic meaning while successfully deceiving machine learning models. OpenAttack's implementation of DeepWordBug and TextBugger's character-level components provides researchers with powerful tools to evaluate model robustness against these types of attacks.

---

# Page: Transformer-based Attacks

# Transformer-based Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/attackers/bae/__init__.py](OpenAttack/attackers/bae/__init__.py)
- [OpenAttack/attackers/bert_attack/__init__.py](OpenAttack/attackers/bert_attack/__init__.py)
- [OpenAttack/attackers/deepwordbug/__init__.py](OpenAttack/attackers/deepwordbug/__init__.py)
- [OpenAttack/attackers/fd/__init__.py](OpenAttack/attackers/fd/__init__.py)
- [OpenAttack/attackers/gan/__init__.py](OpenAttack/attackers/gan/__init__.py)
- [OpenAttack/attackers/genetic/__init__.py](OpenAttack/attackers/genetic/__init__.py)
- [OpenAttack/attackers/hotflip/__init__.py](OpenAttack/attackers/hotflip/__init__.py)
- [OpenAttack/attackers/pso/__init__.py](OpenAttack/attackers/pso/__init__.py)
- [OpenAttack/attackers/pwws/__init__.py](OpenAttack/attackers/pwws/__init__.py)
- [OpenAttack/attackers/scpn/__init__.py](OpenAttack/attackers/scpn/__init__.py)
- [OpenAttack/attackers/textbugger/__init__.py](OpenAttack/attackers/textbugger/__init__.py)
- [OpenAttack/attackers/textfooler/__init__.py](OpenAttack/attackers/textfooler/__init__.py)
- [OpenAttack/attackers/uat/__init__.py](OpenAttack/attackers/uat/__init__.py)
- [OpenAttack/victim/classifiers/transformers.py](OpenAttack/victim/classifiers/transformers.py)
- [demo_deo.py](demo_deo.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-doc.txt](requirements-doc.txt)
- [requirements.txt](requirements.txt)

</details>



This page documents the transformer-based attack strategies implemented in OpenAttack. These attacks leverage pre-trained transformer models (primarily BERT) to generate adversarial examples against text classifiers. Unlike traditional word-level and character-level attacks covered in [Word-level Attacks](#3.1) and [Character-level Attacks](#3.2), transformer-based attacks harness the contextual understanding of large language models to produce more effective and natural adversarial examples.

## Overview of Transformer-based Attacks

Transformer-based attacks utilize pre-trained language models to generate contextually appropriate substitutions for words in an input text. These attacks typically follow a process of:

1. Identifying important words in the text that influence the victim model's prediction
2. Using transformer models to generate contextually appropriate alternatives
3. Selecting alternatives that maintain semantic similarity while causing misclassification

```mermaid
flowchart TD
    Input["Input Text"] --> ImportanceRanking["Word Importance Ranking"]
    ImportanceRanking --> WordSelection["Select Important Words"]
    WordSelection --> MaskedPrediction["Transformer Masked Prediction"]
    MaskedPrediction --> CandidateFilter["Filter Candidates"]
    CandidateFilter --> Replacement["Replace Words"]
    Replacement --> VictimFeedback["Check Victim Model"]
    VictimFeedback -->|Success| Output["Adversarial Example"]
    VictimFeedback -->|Failure| WordSelection
```

Sources: [OpenAttack/attackers/bert_attack/__init__.py](), [OpenAttack/attackers/bae/__init__.py]()

## BERT-Attack

BERT-Attack, implemented in `BERTAttacker` class, uses BERT's masked language model (MLM) to generate semantically and syntactically similar adversarial examples. This attack was proposed in the paper "BERT-ATTACK: Adversarial Attack Against BERT Using BERT" (Li et al., 2020).

### Key Components and Workflow

```mermaid
flowchart LR
    subgraph "BERT-Attack System"
        InputText["Input Text"] --> Tokenization["Tokenization"]
        Tokenization --> WordImportance["Word Importance\nCalculation"]
        WordImportance --> WordRanking["Rank Words by\nImportance"]
        WordRanking --> MaskedLM["BERT Masked LM\nSubstitutes"]
        MaskedLM --> SimFilter["Similarity Filtering"]
        SimFilter --> AdversarialConstruction["Adversarial Text\nConstruction"]
        AdversarialConstruction --> VictimEvaluation["Victim Model\nEvaluation"]
        VictimEvaluation -->|Success| Output["Adversarial Example"]
        VictimEvaluation -->|Failure| NextWord["Try Next Word"]
        NextWord --> MaskedLM
    end
```

The attack proceeds iteratively:

1. **Tokenization**: The input text is tokenized into words and subwords
2. **Word Importance Calculation**: Importance of each word is measured by masking it and observing the change in prediction
3. **Word Ranking**: Words are ranked by their importance score
4. **BERT MLM Substitutes**: For each important word, BERT MLM suggests contextually appropriate substitutes
5. **Filtering**: Substitutes are filtered to ensure they're valid replacements (not subwords, not in a filter list, etc.)
6. **Evaluation**: Each substitution is tested against the victim model until successful misclassification

### Implementation Details

The BERTAttacker accepts several parameters that influence its behavior:

```python
BERTAttacker(
    mlm_path='bert-base-uncased',  # Path to BERT model
    k=36,                          # Max substitutions to consider
    use_bpe=True,                  # Whether to use BPE
    sim_mat=None,                  # Similarity matrix for filtering
    threshold_pred_score=0.3,      # Threshold for substitute selection
    max_length=512,                # Max input length
    device=None,                   # Computing device
    filter_words=None              # Words to preserve
)
```

The attack relies on two key methods:
- `get_important_scores`: Ranks words by their influence on the prediction [OpenAttack/attackers/bert_attack/__init__.py:221-234]()
- `get_substitues`: Generates candidate substitutions using BERT [OpenAttack/attackers/bert_attack/__init__.py:275-294]()

Sources: [OpenAttack/attackers/bert_attack/__init__.py]()

## BAE (BERT-based Adversarial Examples)

The BAE attack, implemented in `BAEAttacker` class, extends the concept of using BERT for adversarial example generation by introducing insertion operations alongside replacements. This attack was proposed in the paper "BAE: BERT-based Adversarial Examples for Text Classification" (Garg & Ramakrishnan, 2020).

### Operating Modes

BAE supports four distinct attack modes:

1. **BAE-R**: Replacement only (replace_rate=1.0, insert_rate=0.0)
2. **BAE-I**: Insertion only (replace_rate=0.0, insert_rate=1.0)
3. **BAE-R/I**: Replacement OR insertion (replace_rate + insert_rate = 1.0)
4. **BAE-R+I**: Replacement AND insertion (replace_rate=1.0, insert_rate=1.0)

```mermaid
flowchart TD
    subgraph "BAE Attack Modes"
        Original["Original Text"] --> BAER["BAE-R\nWord Replacement"]
        Original --> BAEI["BAE-I\nWord Insertion"]
        Original --> BAERI["BAE-R/I\nReplacement OR Insertion"]
        Original --> BAERI2["BAE-R+I\nReplacement AND Insertion"]
        
        BAER --> Output1["Adversarial Example"]
        BAEI --> Output2["Adversarial Example"]
        BAERI --> Output3["Adversarial Example"]
        BAERI2 --> Output4["Adversarial Example"]
    end
```

### Implementation Details

The BAEAttacker constructor accepts parameters to customize its behavior:

```python
BAEAttacker(
    mlm_path="bert-base-uncased",    # Path to BERT model
    k=50,                            # Max substitutions to consider
    threshold_pred_score=0.3,        # Threshold for substitute selection
    max_length=512,                  # Max input length
    batch_size=32,                   # Batch size for BERT
    replace_rate=1.0,                # Replace rate
    insert_rate=0.0,                 # Insert rate
    device=None,                     # Computing device
    sentence_encoder=None,           # Sentence encoder for similarity
    filter_words=None                # Words to preserve
)
```

The key distinguishing feature of BAE is its ability to generate substitutes for both replacement and insertion:

```python
# Excerpt from get_substitues method
if sub_mode == "r":
    masked_tokens[masked_index] = '[MASK]'  # For replacement
elif sub_mode == "i":
    masked_tokens.insert(masked_index, '[MASK]')  # For insertion
```

Additionally, BAE includes POS checking to maintain grammatical correctness:
```python
# Check if POS tag changes before accepting a substitution
if pos_tag_list_after != pos_tag_list_before:
    temp_replace[top_index[0]] = orig_word
    continue
```

Sources: [OpenAttack/attackers/bae/__init__.py]()

## UAT (Universal Adversarial Triggers)

The UAT attack, implemented in `UATAttacker` class, differs from other transformer-based attacks in that it doesn't modify the original input. Instead, it finds a set of "trigger" words that can be prepended to any input to cause misclassification. This attack was proposed in the paper "Universal Adversarial Triggers for Attacking and Analyzing NLP" (Wallace et al., 2019).

### Attack Workflow

```mermaid
flowchart TD
    subgraph "UAT Attack System"
        InitTriggers["Initialize Trigger\nWords"] --> TriggerOptimization["Trigger Optimization"]
        TriggerOptimization --> GradientAnalysis["Gradient Analysis"]
        GradientAnalysis --> CandidateSelection["Select Candidate\nTrigger Words"]
        CandidateSelection --> LossFunctionEvaluation["Evaluate Loss\nFunction"]
        LossFunctionEvaluation --> UpdateTriggers["Update Triggers"]
        UpdateTriggers -->|Not Converged| TriggerOptimization
        UpdateTriggers -->|Converged| FinalTriggers["Final Trigger\nWords"]
        FinalTriggers --> PrependToInput["Prepend to\nInput Text"]
        PrependToInput --> Output["Adversarial Example"]
    end
```

Unlike other transformer-based attacks, UAT:
1. Creates universal triggers that work across multiple inputs
2. Uses beam search to find optimal trigger words
3. Optimizes triggers using gradient information from the victim model

### Implementation Details

The UATAttacker can be initialized with pre-defined triggers or can learn triggers from a dataset:

```python
UATAttacker(
    triggers=["the", "the", "the"],  # Initial trigger words
    tokenizer=None,                  # Tokenizer
    lang=None                        # Language
)
```

The attack provides two main methods:
- `attack`: Prepends triggers to the input text [OpenAttack/attackers/uat/__init__.py:59-64]()
- `get_triggers`: Class method to learn optimal triggers from a dataset [OpenAttack/attackers/uat/__init__.py:67-148]()

The trigger optimization process uses beam search to iteratively improve the trigger words:
```python
for i in range(trigger_len):
    beams = nw_beams
    nw_beams = []
    for trigger, _ in beams:
        xt = list(map(lambda x: trigger + x, x))
        grad = victim.get_grad(xt, y)[1]
        candidates_words = get_candidates(grad[:, i, :].mean(axis=0), word2id[trigger[i]])
        # ... select best candidates based on loss
```

Sources: [OpenAttack/attackers/uat/__init__.py]()

## Comparison of Transformer-based Attacks

The following table compares the key features of the three transformer-based attacks:

| Attack | Operation | Universal | Model Used | Key Innovation |
|--------|-----------|-----------|------------|----------------|
| BERT-Attack | Word replacement | No | BERT MLM | Uses BERT to generate contextually appropriate substitutions |
| BAE | Word replacement and/or insertion | No | BERT MLM | Supports different replacement/insertion operations |
| UAT | Prepends trigger words | Yes | Any transformer model | Creates universal triggers that work across multiple inputs |

```mermaid
graph TD
    subgraph "Transformer-based Attacks in OpenAttack"
        direction LR
        TransformerAttacks["Transformer-based\nAttacks"]
        
        TransformerAttacks --> BERTAttack["BERTAttacker\n(Word Replacement)"]
        TransformerAttacks --> BAEAttack["BAEAttacker\n(Replacement + Insertion)"]
        TransformerAttacks --> UATAttack["UATAttacker\n(Universal Triggers)"]
        
        BERTAttack --> BertMLM1["BERT Masked\nLanguage Model"]
        BAEAttack --> BertMLM2["BERT Masked\nLanguage Model"]
        UATAttack --> GradientOpt["Gradient-based\nOptimization"]
        
        BertMLM1 --> Contextual1["Contextual\nSubstitutions"]
        BertMLM2 --> Contextual2["Contextual\nSubstitutions"]
        GradientOpt --> UniversalTriggers["Universal\nTrigger Words"]
    end
```

Sources: [OpenAttack/attackers/bert_attack/__init__.py](), [OpenAttack/attackers/bae/__init__.py](), [OpenAttack/attackers/uat/__init__.py]()

## Requirements and Integration

Transformer-based attacks in OpenAttack require additional dependencies compared to simpler attacks. The necessary packages include:

```
transformers>=4.0.0
torch>=1.5.1
```

These dependencies are specified in:
- `requirements.txt` [requirements.txt:4-6]()
- `requirements-dev.txt` [requirements-dev.txt:7-9]()

### Integration with Victim Models

To efficiently work with transformer-based attacks, OpenAttack provides the `TransformersClassifier` class, which wraps Hugging Face transformer models:

```mermaid
flowchart LR
    subgraph "Transformer Integration"
        TransformerAttack["Transformer-based\nAttack"] --> VictimModel["Victim Model"]
        
        subgraph "Attack Components"
            TransformerAttack --> BertMLM["BERT MLM\nfor Substitution"]
            TransformerAttack --> SimilarityEncoder["Similarity\nEncoder"]
        end
        
        subgraph "Victim Model Options"
            VictimModel --> CustomVictim["Custom\nClassifier"]
            VictimModel --> TransformersClassifier["TransformersClassifier"]
            
            TransformersClassifier --> HuggingFaceModel["Hugging Face\nTransformer Model"]
        end
    end
```

The `TransformersClassifier` provides methods required by transformer-based attacks, such as:
- `get_pred`: Get model predictions
- `get_prob`: Get probability outputs
- `get_grad`: Get gradients for input tokens
- `get_embedding`: Get word embeddings

Sources: [OpenAttack/victim/classifiers/transformers.py]()

## Practical Usage

To use a transformer-based attack in OpenAttack, you typically:

1. Initialize the attack with appropriate parameters
2. Create or load a victim model
3. Run the attack on specific inputs

Example for BERT-Attack:

```python
# Initialize attacker
attacker = OpenAttack.attackers.BERTAttacker(
    mlm_path="bert-base-uncased",
    k=50,
    use_bpe=True
)

# Load victim model
victim = OpenAttack.DataManager.loadVictim("BERT.SST")

# Attack a single instance
goal = OpenAttack.goal.ClassifierGoal(target=0)  # Targeting class 0
adv_text = attacker.attack(victim, "I really enjoyed this movie.", goal)
```

Example for BAE:

```python
# BAE-R (replacement only)
bae_r = OpenAttack.attackers.BAEAttacker(
    replace_rate=1.0,
    insert_rate=0.0
)

# BAE-I (insertion only)
bae_i = OpenAttack.attackers.BAEAttacker(
    replace_rate=0.0,
    insert_rate=1.0
)

# BAE-R/I (replacement OR insertion)
bae_ri = OpenAttack.attackers.BAEAttacker(
    replace_rate=0.5,
    insert_rate=0.5
)

# BAE-R+I (replacement AND insertion)
bae_r_plus_i = OpenAttack.attackers.BAEAttacker(
    replace_rate=1.0,
    insert_rate=1.0
)
```

Example for UAT with trigger optimization:

```python
# Initialize attacker with default triggers
attacker = OpenAttack.attackers.UATAttacker()

# Load dataset for trigger optimization
dataset = datasets.load_dataset("sst", split="train[:100]").map(
    function=lambda x: {"x": x["sentence"], "y": int(x["label"] > 0.5)}
)

# Optimize triggers
attacker.set_triggers(victim, dataset)
```

Sources: [demo_deo.py]()

## Conclusion

Transformer-based attacks represent the state-of-the-art in adversarial example generation for text classification. By leveraging the contextual understanding of large pre-trained language models, these attacks can generate more natural, grammatical, and semantically consistent adversarial examples compared to traditional word-level and character-level attacks.

The OpenAttack framework provides implementations of three major transformer-based attacks (BERT-Attack, BAE, and UAT), each with different characteristics and use cases. These implementations can be easily customized and integrated with various victim models, including other transformer-based models through the `TransformersClassifier` interface.

---

# Page: Text Processing Components

# Text Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [OpenAttack/data/glove.py](OpenAttack/data/glove.py)
- [OpenAttack/data/nltk_perceptron_pos_tagger.py](OpenAttack/data/nltk_perceptron_pos_tagger.py)
- [OpenAttack/data/nltk_senttokenizer.py](OpenAttack/data/nltk_senttokenizer.py)
- [OpenAttack/data/nltk_wordnet.py](OpenAttack/data/nltk_wordnet.py)
- [OpenAttack/data/nltk_wordnet_delemma.py](OpenAttack/data/nltk_wordnet_delemma.py)
- [OpenAttack/data/scpn.py](OpenAttack/data/scpn.py)
- [OpenAttack/data/stanford_ner.py](OpenAttack/data/stanford_ner.py)
- [OpenAttack/data/stanford_parser.py](OpenAttack/data/stanford_parser.py)
- [test/run_test.py](test/run_test.py)
- [test/test_default_text_processor.py](test/test_default_text_processor.py)
- [test/test_meta_classifier.py](test/test_meta_classifier.py)

</details>



This document details the text processing subsystems within OpenAttack that are used across different attack strategies. These components provide fundamental natural language processing capabilities crucial for implementing adversarial text attacks. For information about word and character substitution specifically, see [Word and Character Substitution](#4.1). For details on multilingual support, see [Multilingual Support](#4.2).

## Overview

The text processing components in OpenAttack form the foundation for analyzing, transforming, and manipulating text during the attack process. These components bridge the gap between raw text and the structured representations needed by attack algorithms.

```mermaid
graph TD
    subgraph "Text Processing Components"
        direction LR
        Tokenizers["Tokenizers"] --> SentTokenizer["Sentence Tokenizer"]
        Tokenizers --> WordTokenizer["Word Tokenizer (PunctTokenizer)"]
        
        LemmaTools["Lemmatization Tools"] --> Lemmatizer["WordNet Lemmatizer"]
        LemmaTools --> Delemmatizer["Delemmatizer"]
        
        POS["POS Tagging"] --> POSTagger["NLTK Perceptron POS Tagger"]
        
        SyntaxTools["Syntactic Analysis"] --> Parser["Stanford Parser"]
        SyntaxTools --> NER["Stanford NER"]
        
        WordRep["Word Representations"] --> WordVectors["Word Embeddings (GloVe)"]
    end
    
    Attackers["Attack Strategies"] --> Tokenizers
    Attackers --> LemmaTools
    Attackers --> POS
    Attackers --> SyntaxTools
    Attackers --> WordRep
```

Sources: `OpenAttack/data/nltk_senttokenizer.py`, `OpenAttack/data/nltk_wordnet.py`, `OpenAttack/data/nltk_perceptron_pos_tagger.py`, `OpenAttack/data/stanford_parser.py`, `OpenAttack/data/stanford_ner.py`, `OpenAttack/data/glove.py`, `test/test_default_text_processor.py`

## Text Processing Workflow

The text processing components are used at various stages of the attack process, from preprocessing the input text to generating and evaluating adversarial examples.

```mermaid
sequenceDiagram
    participant A as "Attacker"
    participant T as "Text Processing"
    participant V as "Victim Model"
    
    A->>T: Tokenize input text
    T-->>A: Return tokens
    A->>T: Get POS tags
    T-->>A: Return tagged tokens
    A->>T: Obtain word embeddings
    T-->>A: Return word vectors
    
    loop For each potential modification
        A->>T: Generate alternatives (lemmas, synonyms)
        T-->>A: Return candidates
        A->>A: Create modified text
        A->>V: Evaluate modified text
        V-->>A: Return prediction
    end
```

Sources: `test/test_meta_classifier.py`, `test/test_default_text_processor.py`

## Tokenization

Tokenization is a fundamental preprocessing step that splits text into meaningful units (tokens) for further analysis.

### Sentence Tokenization

OpenAttack uses NLTK's Punkt sentence tokenizer to segment text into sentences.

```python
# Example usage of sentence tokenizer
from OpenAttack.data import DataManager
sentence_tokenizer = DataManager.load("TProcess.NLTKSentTokenizer")
sentences = sentence_tokenizer("This is the first sentence. This is the second one.")
# Returns: ["This is the first sentence.", "This is the second one."]
```

Sources: `OpenAttack/data/nltk_senttokenizer.py`

### Word Tokenization

The `PunctTokenizer` class provides word-level tokenization, breaking sentences into words and punctuation.

```python
# Example usage of PunctTokenizer
from OpenAttack.text_process.tokenizer import PunctTokenizer
tokenizer = PunctTokenizer()
tokens = tokenizer.tokenize("This is an apple.")
# Returns a list of token tuples (word, pos)
```

The output of tokenization includes both the token text and its position information, allowing for precise manipulation of specific words.

Sources: `test/test_default_text_processor.py`

## Lemmatization

Lemmatization reduces words to their base or dictionary form, which is useful for word substitution attacks.

### WordNet Lemmatizer

OpenAttack includes a WordNet-based lemmatizer that converts words to their base form based on their part of speech.

```python
# Example usage of WordnetLemmatimer
from OpenAttack.text_process.lemmatizer import WordnetLemmatimer
lemmatizer = WordnetLemmatimer()
base_form = lemmatizer.lemmatize("apples", "noun")  # Returns "apple"
```

### Delemmatization

The framework also provides delemmatization capabilities, which convert base forms back to inflected forms (e.g., singular to plural).

```python
# Example usage of delemmatization
from OpenAttack.text_process.lemmatizer import WordnetLemmatimer
lemmatizer = WordnetLemmatimer()
inflected_form = lemmatizer.delemmatize("apple", "noun")  # Returns "apples"
```

Sources: `OpenAttack/data/nltk_wordnet.py`, `OpenAttack/data/nltk_wordnet_delemma.py`, `test/test_default_text_processor.py`

## Syntactic Analysis

Syntactic analysis tools help understand sentence structure, which is crucial for maintaining grammatical correctness in adversarial examples.

### Part-of-Speech Tagging

The NLTK Perceptron POS Tagger assigns grammatical categories to words:

```python
# Example usage of POS tagger
from OpenAttack.data import DataManager
pos_tagger = DataManager.load("TProcess.NLTKPerceptronPosTagger")
tagged_words = pos_tagger(["I", "love", "apples"])
# Returns: [("I", "PRP"), ("love", "VBP"), ("apples", "NNS")]
```

### Constituency Parsing

For more complex syntactic analysis, OpenAttack includes the Stanford Parser:

```python
# Example usage of Stanford Parser
from OpenAttack.data import DataManager
parser = DataManager.load("TProcess.StanfordParser")
parse_tree = parser("The quick brown fox jumps over a lazy dog.")
```

### Named Entity Recognition

The Stanford NER tagger identifies named entities in text:

```python
# Example usage of Stanford NER
from OpenAttack.data import DataManager
ner_tagger = DataManager.load("TProcess.StanfordNER")
tagged_entities = ner_tagger(["John", "lives", "in", "New", "York"])
```

Sources: `OpenAttack/data/nltk_perceptron_pos_tagger.py`, `OpenAttack/data/stanford_parser.py`, `OpenAttack/data/stanford_ner.py`

## Word Representations

Word embeddings provide dense vector representations of words, capturing semantic relationships that are crucial for substitution-based attacks.

### GloVe Word Embeddings

OpenAttack incorporates GloVe (Global Vectors for Word Representation) embeddings:

```python
# Example usage of GloVe embeddings
from OpenAttack.data import DataManager
word_embeddings = DataManager.load("AttackAssist.GloVe")
vector = word_embeddings["apple"]  # Get vector for the word "apple"
similar_words = word_embeddings.nearest_neighbors("apple", 5)  # Find 5 most similar words
```

Sources: `OpenAttack/data/glove.py`

## Component Architecture

The text processing components in OpenAttack follow a modular design, with resources managed through the DataManager system.

```mermaid
classDiagram
    class DataManager {
        +load(name: str)
        +download(name: str)
    }
    
    class TextProcessor {
        <<Interface>>
    }
    
    class Tokenizer {
        +tokenize(text: str)
        +detokenize(tokens: list)
    }
    
    class PunctTokenizer {
        +tokenize(text: str)
        +detokenize(tokens: list)
    }
    
    class Lemmatizer {
        +lemmatize(word: str, pos: str)
        +delemmatize(word: str, pos: str)
    }
    
    class WordnetLemmatimer {
        +lemmatize(word: str, pos: str)
        +delemmatize(word: str, pos: str)
    }
    
    class WordEmbedding {
        +__getitem__(word: str)
        +nearest_neighbors(word: str, k: int)
    }
    
    TextProcessor <|-- Tokenizer
    TextProcessor <|-- Lemmatizer
    Tokenizer <|-- PunctTokenizer
    Lemmatizer <|-- WordnetLemmatimer
    
    DataManager --> TextProcessor: loads
    DataManager --> WordEmbedding: loads
```

Sources: `test/test_default_text_processor.py`, `OpenAttack/data/glove.py`

## Integration with Attack Strategies

Attack strategies use text processing components at various stages of the attack process. Here's how they typically integrate:

1. **Text Analysis**: Attackers first analyze the input text using tokenizers, POS taggers, and parsers to understand its structure.

2. **Importance Scoring**: Many attackers determine which words are most important to modify, often using word embeddings to assess semantic impact.

3. **Candidate Generation**: For substitution-based attacks, lemmatizers and word embeddings help generate candidate replacements that maintain semantic similarity.

4. **Adversarial Example Construction**: The modified text is constructed by carefully replacing tokens while maintaining grammatical correctness.

```mermaid
graph TD
    subgraph "Attack Strategy"
        A1["1. Input Text Analysis"] --> A2["2. Word Importance Ranking"]
        A2 --> A3["3. Candidate Generation"]
        A3 --> A4["4. Adversarial Example Construction"]
    end
    
    subgraph "Text Processing Components"
        T1["Tokenizers"]
        T2["POS Tagger"]
        T3["Parser"]
        T4["Lemmatizer"]
        T5["Word Embeddings"]
    end
    
    A1 --> T1
    A1 --> T2
    A1 --> T3
    
    A2 --> T5
    
    A3 --> T4
    A3 --> T5
    
    A4 --> T1
```

Sources: `test/test_meta_classifier.py`, `test/test_default_text_processor.py`

## Resource Management

Text processing components often require pre-trained models and resources, which are managed through the DataManager system. This provides a consistent interface for downloading and loading resources on demand.

| Component | Resource ID | Size | Description |
|-----------|-------------|------|-------------|
| Sentence Tokenizer | TProcess.NLTKSentTokenizer | 158.351KB | NLTK punkt sentence tokenizer |
| POS Tagger | TProcess.NLTKPerceptronPosTagger | 2.41MB | NLTK perceptron POS tagger model |
| WordNet | TProcess.NLTKWordNet | 10.283MB | WordNet lexical database |
| Delemmatizer | TProcess.NLTKWordNetDelemma | 1.752MB | Dictionary for delemmatization |
| Stanford Parser | TProcess.StanfordParser | 603.979MB | Stanford constituency parser |
| Stanford NER | TProcess.StanfordNER | 21.164MB | Stanford named entity recognizer |
| GloVe | AttackAssist.GloVe | 2.273GB | GloVe word embeddings |

Sources: `OpenAttack/data/nltk_senttokenizer.py`, `OpenAttack/data/nltk_perceptron_pos_tagger.py`, `OpenAttack/data/nltk_wordnet.py`, `OpenAttack/data/nltk_wordnet_delemma.py`, `OpenAttack/data/stanford_parser.py`, `OpenAttack/data/stanford_ner.py`, `OpenAttack/data/glove.py`

## Summary

The text processing components in OpenAttack provide essential NLP capabilities for implementing adversarial attacks. These components handle tokenization, part-of-speech tagging, lemmatization, syntactic analysis, and word representations, enabling attack strategies to understand and manipulate text effectively. The modular design and integration with the DataManager system make these components easy to use and extend.

---

# Page: Word and Character Substitution

# Word and Character Substitution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/data/fyh_dict.py](OpenAttack/data/fyh_dict.py)
- [OpenAttack/data/hownet_substitute_dict.py](OpenAttack/data/hownet_substitute_dict.py)
- [OpenAttack/data/sentence_transformer.py](OpenAttack/data/sentence_transformer.py)
- [OpenAttack/data/sim_dict.py](OpenAttack/data/sim_dict.py)

</details>



## Purpose and Scope

This page documents the Word and Character Substitution components in OpenAttack, which serve as critical building blocks for generating adversarial text examples. These components provide methods to replace words or characters in text while preserving semantic meaning or introducing targeted perturbations designed to fool victim models.

For information about specific attack strategies that use these substitution methods, see [Word-level Attacks](#3.1), [Character-level Attacks](#3.2), and [Transformer-based Attacks](#3.3).

## Substitution Method Architecture

### Types of Substitution Methods

Word and character substitution in OpenAttack follows a hierarchical organization:

```mermaid
graph TD
    SubstitutionMethods["Substitution Methods"]
    WordSub["Word Substitution"]
    CharSub["Character Substitution"]
    
    WordNet["WordNetSubstitute"]
    EmbSim["EmbeddingSubstitute"]
    ContextSub["ContextualSubstitute"]
    HowNet["HowNetSubstitute"]
    
    VisualSim["VisualSimilaritySubstitute"]
    Typos["TypoSubstitute"]
    ChineseSIM["ChineseSIMSubstitute"]
    ChineseFYH["ChineseFYHSubstitute"]
    
    HowNetDict["hownet_substitute_dict.py"]
    SentTransformer["sentence_transformer.py"]
    SimDict["sim_dict.py"]
    FyhDict["fyh_dict.py"]
    
    SubstitutionMethods --> WordSub
    SubstitutionMethods --> CharSub
    
    WordSub --> WordNet
    WordSub --> EmbSim
    WordSub --> ContextSub
    WordSub --> HowNet
    
    CharSub --> VisualSim
    CharSub --> Typos
    CharSub --> ChineseSIM
    CharSub --> ChineseFYH
    
    HowNet --> HowNetDict
    EmbSim --> SentTransformer
    ChineseSIM --> SimDict
    ChineseFYH --> FyhDict
```

Sources: [OpenAttack/data/hownet_substitute_dict.py](), [OpenAttack/data/sentence_transformer.py](), [OpenAttack/data/sim_dict.py](), [OpenAttack/data/fyh_dict.py]()

### Word-level Substitution Methods

Word-level substitution methods replace entire words with alternatives that preserve meaning or context:

1. **WordNetSubstitute**: Uses WordNet synsets to find synonyms
2. **EmbeddingSubstitute**: Uses word embeddings to find semantically similar words
3. **ContextualSubstitute**: Uses contextual language models like BERT to generate context-appropriate replacements
4. **HowNetSubstitute**: Uses HowNet for Chinese word substitution

### Character-level Substitution Methods

Character-level methods modify individual characters to create perturbations:

1. **VisualSimilaritySubstitute**: Replaces characters with visually similar ones (e.g., 'o' → '0')
2. **TypoSubstitute**: Simulates typographical errors (insertions, deletions, swaps)
3. **ChineseSIMSubstitute**: Substitutes Chinese characters with visually similar alternatives
4. **ChineseFYHSubstitute**: Substitutes Chinese characters based on pronunciation and visual similarity

## Integration with Attack Strategies

Substitution methods form the foundation of many attack strategies, with different attackers leveraging specific types of substitution:

```mermaid
graph TD
    WordSub["WordSubstitute Interface"]
    CharSub["CharSubstitute Interface"]
    
    TextFooler["TextFoolerAttacker"]
    PWWS["PWWSAttacker"]
    BERT["BERTAttacker"]
    Genetic["GeneticAttacker"]
    
    VIPER["VIPERAttacker"]
    DeepWordBug["DeepWordBugAttacker"]
    TextBugger["TextBuggerAttacker"]
    
    EmbSub["EmbeddingSubstitute"]
    WordNetSub["WordNetSubstitute"]
    ContextSub["ContextualSubstitute"]
    VisualSub["VisualSimilaritySubstitute"]
    TypoSub["TypoSubstitute"]
    
    WordSub --> EmbSub
    WordSub --> WordNetSub
    WordSub --> ContextSub
    
    CharSub --> VisualSub
    CharSub --> TypoSub
    
    EmbSub --> TextFooler
    WordNetSub --> PWWS
    WordNetSub --> Genetic
    ContextSub --> BERT
    VisualSub --> VIPER
    TypoSub --> DeepWordBug
    
    WordSub -.-> TextBugger
    CharSub -.-> TextBugger
```

Sources: System architecture diagrams

## Substitution Process Flow

The following sequence diagram illustrates how substitution methods are used in the attack process:

```mermaid
sequenceDiagram
    participant OriginalText as "Original Text"
    participant Attacker as "Attacker"
    participant WordSub as "Word Substitute"
    participant CharSub as "Char Substitute"
    participant Resource as "Substitution Resource"
    participant ModifiedText as "Modified Text"
    
    OriginalText->>Attacker: Input for attack
    Attacker->>Attacker: Identify tokens to replace
    Attacker->>WordSub: Request word alternatives
    WordSub->>Resource: Query substitution resource
    Resource-->>WordSub: Return candidate words
    WordSub-->>Attacker: Return filtered candidates
    
    Attacker->>Attacker: Select best candidates
    Attacker->>ModifiedText: Generate adversarial example
```

## Substitution Resources

OpenAttack provides several specialized resources for both English and Chinese substitution:

### English Substitution Resources

1. **HowNet Dictionary**: For synonym substitution
   - Resource defined in `hownet_substitute_dict.py`
   - Identified as `AttackAssist.HownetSubstituteDict`
   - Downloaded as a packaged resource when requested

2. **Sentence Transformer Models**: For embedding-based similarity
   - Resource defined in `sentence_transformer.py`
   - Identified as `AttackAssist.SentenceTransformer`
   - Uses the pre-trained `stsb-bert-large` model for semantic similarity computation

Sources: [OpenAttack/data/hownet_substitute_dict.py](), [OpenAttack/data/sentence_transformer.py]()

### Chinese Substitution Resources

1. **SIM Dictionary**: Contains visually similar Chinese characters
   - Resource defined in `sim_dict.py`
   - Identified as `AttackAssist.SIM`
   - Size: 276.083KB

2. **FYH Dictionary**: Contains Chinese character substitutions with three components:
   - Traditional variants (`tra_dict.pkl`)
   - Visual similarity variants (`var_dict.pkl`)
   - Pronunciation/homophone variants (`hot_dict.pkl`)
   - Resource defined in `fyh_dict.py`
   - Identified as `AttackAssist.FYH`
   - Size: 127.6KB

Sources: [OpenAttack/data/sim_dict.py](), [OpenAttack/data/fyh_dict.py]()

### Resource Management

The DataManager component handles loading and caching of substitution resources:

```mermaid
graph TD
    DataManager["DataManager"]
    
    WordSubs["Word Substitution Resources"]
    CharSubs["Character Substitution Resources"]
    
    HowNetDict["hownet_substitute_dict.py\nNAME: AttackAssist.HownetSubstituteDict"]
    SentTransformer["sentence_transformer.py\nNAME: AttackAssist.SentenceTransformer"]
    SimDict["sim_dict.py\nNAME: AttackAssist.SIM"]
    FyhDict["fyh_dict.py\nNAME: AttackAssist.FYH"]
    
    DataManager --> WordSubs
    DataManager --> CharSubs
    
    WordSubs --> HowNetDict
    WordSubs --> SentTransformer
    
    CharSubs --> SimDict
    CharSubs --> FyhDict
```

Sources: [OpenAttack/data/hownet_substitute_dict.py](), [OpenAttack/data/sentence_transformer.py](), [OpenAttack/data/sim_dict.py](), [OpenAttack/data/fyh_dict.py]()

## Multilingual Support

OpenAttack's substitution framework has robust multilingual support, with specialized methods for different languages:

| Language | Word-level Methods | Character-level Methods | Key Resources |
|----------|-------------------|------------------------|--------------|
| English  | WordNetSubstitute, EmbeddingSubstitute, ContextualSubstitute | VisualSimilaritySubstitute, TypoSubstitute | WordNet, BERT, GloVe |
| Chinese  | HowNetSubstitute | ChineseSIMSubstitute, ChineseFYHSubstitute | HowNet, SIM dict, FYH dict |

Sources: [OpenAttack/data/sim_dict.py](), [OpenAttack/data/fyh_dict.py](), [OpenAttack/data/hownet_substitute_dict.py](), [OpenAttack/data/sentence_transformer.py]()

## Loading and Usage Patterns

### Resource Loading

The OpenAttack data resources follow a common pattern for loading:

1. Each resource defines a `NAME` identifier used by DataManager
2. Resources implement a `DOWNLOAD` method for retrieving data
3. Some resources implement a custom `LOAD` function for specialized processing

For example, the FYH dictionary loading process handles multiple pickle files:

```python
# From fyh_dict.py
def LOAD(path):
    with open(os.path.join(path, 'tra_dict.pkl'), 'rb') as f:
        tra_dict = pickle.load(f)
    with open(os.path.join(path, 'var_dict.pkl'), 'rb') as f:
        var_dict = pickle.load(f)
    with open(os.path.join(path, 'hot_dict.pkl'), 'rb') as f:
        hot_dict = pickle.load(f)

    return tra_dict, var_dict, hot_dict
```

Sources: [OpenAttack/data/fyh_dict.py:17-25]()

### Usage in Attack Strategies

When an attack strategy needs to generate substitutions:

1. It requests the appropriate resource from DataManager
2. It initializes the substitution method with the resource
3. It calls the substitution method for each target word/character
4. It filters and selects the best substitutions based on attack criteria

## Conclusion

The Word and Character Substitution components provide the foundational mechanisms for creating adversarial text examples in OpenAttack. By offering various substitution strategies at both word and character levels with multilingual support, these components enable the implementation of diverse attack strategies for testing model robustness.

For more information on implementing custom substitution methods or extending the existing ones, see the [Development Guide](#7).

---

# Page: Multilingual Support

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/data/fyh_dict.py](OpenAttack/data/fyh_dict.py)
- [OpenAttack/data/sim_dict.py](OpenAttack/data/sim_dict.py)
- [slow_tests/attackers.py](slow_tests/attackers.py)
- [slow_tests/attackers_chinese.py](slow_tests/attackers_chinese.py)
- [slow_tests/test_chinese_default.py](slow_tests/test_chinese_default.py)
- [slow_tests/test_chinese_multi_process.py](slow_tests/test_chinese_multi_process.py)
- [slow_tests/test_default.py](slow_tests/test_default.py)
- [slow_tests/test_multi_process.py](slow_tests/test_multi_process.py)

</details>



## Purpose and Scope

This document details how OpenAttack supports textual adversarial attacks in multiple languages. While the framework was initially designed for English, it has been extended to support other languages, with Chinese being the most extensively supported non-English language. This page explains language-specific components, configuration options, and substitution methods that enable cross-lingual attack capabilities.

For information on text processing components in general, see [Text Processing Components](#4).

## Supported Languages and Components

OpenAttack currently provides official support for:

1. **English** (default language)
2. **Chinese** (comprehensive support with dedicated components)

```mermaid
graph TB
    subgraph "Language Support Architecture"
        LanguageConfig["Language Configuration"] --> Attackers
        LanguageConfig --> SubstitutionMethods["Substitution Methods"]
        LanguageConfig --> Evaluation["AttackEval"]
        
        Attackers --> |"lang='chinese'"| ChineseAttackers["Chinese-enabled Attackers"]
        Attackers --> |"default"| EnglishAttackers["English Attackers"]
        
        SubstitutionMethods --> ChineseSubstitutes["Chinese Substitutes<br>(ChineseSIMChar, ChineseFYHChar)"]
        SubstitutionMethods --> EnglishSubstitutes["English Substitutes<br>(WordNet, Embedding, etc)"]
        
        Evaluation --> |"language='chinese'"| ChineseEval["Chinese Evaluation"]
        Evaluation --> |"default"| EnglishEval["English Evaluation"]
    end
```

Sources: [slow_tests/attackers.py](), [slow_tests/attackers_chinese.py](), [slow_tests/test_chinese_default.py](), [slow_tests/test_default.py]()

## Language Configuration in Attackers

Attackers in OpenAttack accept a `lang` parameter to customize their behavior for specific languages. This affects the internal components used such as tokenization, word importance calculation, and substitution generation.

### English (Default)

When no language is specified, attackers operate in English mode:

```python
# English attackers (default)
attacker = OpenAttack.attackers.TextFoolerAttacker()  # No language parameter needed
```

### Chinese

For Chinese language attacks, specify `lang="chinese"`:

```python
# Chinese attackers
attacker = OpenAttack.attackers.TextBuggerAttacker(lang="chinese")
attacker = OpenAttack.attackers.PWWSAttacker(lang="chinese")
```

```mermaid
classDiagram
    class ClassificationAttacker {
        +__init__(lang="english", ...)
        +attack(victim, sentence, goal)
    }
    
    ClassificationAttacker <|-- TextFoolerAttacker
    ClassificationAttacker <|-- TextBuggerAttacker
    ClassificationAttacker <|-- PWWSAttacker
    ClassificationAttacker <|-- GeneticAttacker
    
    class TextBuggerAttacker {
        +__init__(lang="english", ...)
    }
    
    class PWWSAttacker {
        +__init__(lang="english", ...)
    }
    
    class GeneticAttacker {
        +__init__(lang="english", filter_words=None, ...)
    }
    
    note for GeneticAttacker "For Chinese: filter_words=['的', '了', '着']"
```

Sources: [slow_tests/attackers_chinese.py:13-19](), [slow_tests/attackers.py:15-29]()

## Language-Specific Resources

OpenAttack provides language-specific resources for different components of the attack pipeline.

### Chinese-Specific Resources

#### Character Substitution Dictionaries

For Chinese attacks, OpenAttack includes specialized character substitution dictionaries:

1. **SIM Dictionary** (`AttackAssist.SIM`) - Contains similar-looking Chinese characters for visual-based attacks
2. **FYH Dictionary** (`AttackAssist.FYH`) - Contains three types of Chinese character mappings:
   - Traditional-to-simplified character mappings
   - Character variants
   - Frequently used ("hot") characters

```mermaid
graph LR
    subgraph "Chinese Character Substitution Resources"
        ChineseSubstitutes["Chinese Character<br>Substitutes"]
        
        ChineseSubstitutes --> SIMDict["SIM Dictionary<br>(Similar-looking Characters)<br>AttackAssist.SIM"]
        ChineseSubstitutes --> FYHDict["FYH Dictionary<br>AttackAssist.FYH"]
        
        FYHDict --> TraDict["Traditional Character<br>Dictionary (tra_dict.pkl)"]
        FYHDict --> VarDict["Variant Character<br>Dictionary (var_dict.pkl)"]
        FYHDict --> HotDict["Frequently Used Character<br>Dictionary (hot_dict.pkl)"]
    end
```

Sources: [OpenAttack/data/sim_dict.py](), [OpenAttack/data/fyh_dict.py]()

#### Language-Specific Considerations

When implementing Chinese attacks, certain language-specific considerations are addressed:

1. **Stop Words Filtering**: Chinese attackers use language-specific stop words like "的", "了", "着" which are filtered out in the GeneticAttacker
2. **Character-based Operations**: Many Chinese attacks operate at the character level rather than word level due to the logographic nature of Chinese writing
3. **Word Segmentation**: Chinese text doesn't use spaces between words, requiring specialized tokenization

Sources: [slow_tests/attackers_chinese.py:17]()

## Language Configuration in Evaluation

The `AttackEval` class accepts a `language` parameter to properly evaluate attacks in different languages:

```python
# English evaluation (default)
eval_result = OpenAttack.AttackEval(attacker, classifier).eval(dataset)

# Chinese evaluation 
eval_result = OpenAttack.AttackEval(attacker, classifier, language="chinese").eval(dataset)
```

This parameter affects:
- How text is processed during evaluation
- Language-specific constraints on adversarial examples
- Metrics calculation for specific languages

Sources: [slow_tests/test_chinese_default.py:29-31](), [slow_tests/test_default.py:28-30]()

## Language-Specific Datasets and Models

OpenAttack provides integration with language-specific datasets and models.

### Example Datasets

| Language | Common Datasets | Usage in OpenAttack |
|----------|----------------|---------------------|
| English | SST (Stanford Sentiment Treebank) | Used for sentiment classification |
| Chinese | Amazon Reviews Multi (Chinese subset) | Used for product review classification |

### Language-Specific Models

OpenAttack includes pre-trained victim models for different languages:

```python
# English model
english_model = OpenAttack.loadVictim("BERT.SST")

# Chinese model
chinese_model = OpenAttack.loadVictim("BERT.AMAZON_ZH")
```

Sources: [slow_tests/test_default.py:21](), [slow_tests/test_chinese_default.py:22]()

## Multilingual Attack Workflow

### English Attack Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant AttackEval
    participant EnglishAttacker as "Attacker (default lang)"
    participant EnglishModel as "Victim Model (English)"
    
    User->>AttackEval: Initialize AttackEval(attacker, model)
    User->>AttackEval: eval(english_dataset)
    
    loop For each sample
        AttackEval->>EnglishAttacker: attack(victim, text, goal)
        EnglishAttacker->>EnglishModel: get_pred(text)
        EnglishAttacker->>EnglishAttacker: Generate perturbations
        EnglishAttacker-->>AttackEval: Return adversarial example
    end
    
    AttackEval-->>User: Return evaluation results
```

Sources: [slow_tests/test_default.py:20-29]()

### Chinese Attack Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant AttackEval
    participant ChineseAttacker as "Attacker (lang='chinese')"
    participant ChineseModel as "Victim Model (Chinese)"
    
    User->>AttackEval: Initialize AttackEval(attacker, model, language="chinese")
    User->>AttackEval: eval(chinese_dataset)
    
    loop For each sample
        AttackEval->>ChineseAttacker: attack(victim, text, goal)
        ChineseAttacker->>ChineseModel: get_pred(text)
        ChineseAttacker->>ChineseAttacker: Use Chinese-specific substitutions
        ChineseAttacker-->>AttackEval: Return adversarial example
    end
    
    AttackEval-->>User: Return evaluation results
```

Sources: [slow_tests/test_chinese_default.py:19-31]()

## Supported Attackers with Multilingual Capabilities

The following attackers have been specifically tested and supported for Chinese language:

| Attacker | Supported Languages | Chinese-specific Customization |
|----------|---------------------|--------------------------------|
| TextBuggerAttacker | English, Chinese | Character-level perturbations |
| PWWSAttacker | English, Chinese | Word importance calculation |
| GeneticAttacker | English, Chinese | Specific stop words filtering |
| FDAttacker | English, Chinese | Uses token_unk parameter |
| UATAttacker | English, Chinese | Uses language-specific triggers |
| PSOAttacker | English, Chinese | Word substitution adaptations |

Sources: [slow_tests/attackers_chinese.py:13-19]()

## Using Multilingual Capabilities: Complete Example

Here's a complete example of setting up and running Chinese language attacks:

```python
import OpenAttack

# 1. Load a Chinese dataset
dataset = datasets.load_dataset("amazon_reviews_multi", "zh").map(
    lambda x: {"x": x["review_body"], "y": x["stars"]}
)

# 2. Load a Chinese classifier
classifier = OpenAttack.loadVictim("BERT.AMAZON_ZH")

# 3. Initialize a Chinese-enabled attacker
attacker = OpenAttack.attackers.TextBuggerAttacker(lang="chinese")

# 4. Set up evaluation with Chinese language configuration
attack_eval = OpenAttack.AttackEval(
    attacker, 
    classifier,
    language="chinese"  # Specify language for evaluation
)

# 5. Run the evaluation
results = attack_eval.eval(dataset, progress_bar=True)
```

Sources: [slow_tests/test_chinese_default.py:9-37]()

## Extending Support for New Languages

While OpenAttack currently has robust support for English and Chinese, the framework is designed to be extensible for other languages. To add support for a new language, developers would need to:

1. Implement language-specific substitution methods
2. Collect language-specific resources (dictionaries, embeddings)
3. Create language-specific stop word lists
4. Adapt existing attackers to handle the linguistic features of the new language
5. Extend the `language` parameter in the evaluation framework

These extensions would follow the same pattern established for the Chinese language support.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/data/victim_bert_amazon_zh.py](OpenAttack/data/victim_bert_amazon_zh.py)
- [OpenAttack/utils/__init__.py](OpenAttack/utils/__init__.py)
- [demo.py](demo.py)
- [demo_chinese.py](demo_chinese.py)
- [examples/chinese.py](examples/chinese.py)
- [examples/custom_attacker.py](examples/custom_attacker.py)
- [examples/multiprocess_eval.py](examples/multiprocess_eval.py)
- [examples/transformer.py](examples/transformer.py)
- [examples/workflow.py](examples/workflow.py)

</details>



This page provides practical examples of how to use OpenAttack for text adversarial attacks in various scenarios. It demonstrates the basic workflow, customization options, and advanced features available in the toolkit. For a high-level overview of the framework, see [Overview](#1), and for details about specific attack strategies, refer to [Attack Strategies](#3).

## Basic Attack Workflow

The most common use case for OpenAttack is to evaluate the robustness of a text classifier against adversarial attacks. The following diagram illustrates the basic workflow:

```mermaid
flowchart TD
    A["Load/Create Victim Model"] --> B["Initialize Attacker"]
    B --> C["Prepare Dataset"]
    C --> D["Create AttackEval"]
    D --> E["Run Evaluation"]
    E --> F["View Results"]
```

The basic workflow involves several key components:

1. **Victim Model**: The classifier you want to attack (either built-in or custom)
2. **Attacker**: The adversarial attack algorithm to use
3. **Dataset**: The text data to evaluate on
4. **AttackEval**: The evaluation framework that coordinates the attack process
5. **Metrics**: Measurements to evaluate attack performance

### Simple Example

Here's a minimal example that uses the PWWS attacker against a BERT model fine-tuned on the SST-2 dataset:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Victim as "BERT.SST Victim"
    participant Attacker as "PWWSAttacker"
    participant AttackEval as "AttackEval"
    participant Dataset as "SST Dataset"

    User->>Victim: loadVictim("BERT.SST")
    User->>Dataset: load_dataset("sst")
    User->>Attacker: PWWSAttacker()
    User->>AttackEval: AttackEval(attacker, victim)
    User->>AttackEval: eval(dataset, visualize=True)
    AttackEval->>Victim: get_pred(original_text)
    AttackEval->>Attacker: attack(victim, text, goal)
    Attacker->>Victim: Multiple queries
    AttackEval->>User: Return attack results
```

This example loads the SST dataset, initializes a PWWS attacker, and evaluates it against a BERT model. The key parts of the code are:

1. Loading a pre-built victim model with `OpenAttack.loadVictim()`
2. Creating an attacker instance
3. Setting up the evaluation with `AttackEval`
4. Running the evaluation on a dataset with visualization

Sources: [examples/workflow.py:1-32]()

### Using Custom Metrics

You can customize which metrics are used to evaluate the attack by passing a list of metric objects to the `AttackEval` constructor:

```python
attack_eval = OpenAttack.AttackEval(attacker, victim, metrics=[
    OpenAttack.metric.Fluency(),
    OpenAttack.metric.GrammaticalErrors(),
    OpenAttack.metric.SemanticSimilarity(),
    OpenAttack.metric.EditDistance(),
    OpenAttack.metric.ModificationRate()
])
```

This allows you to focus on specific aspects of attack performance that are most relevant to your use case.

Sources: [demo.py:45-51]()

## Customizing Attacks and Models

OpenAttack allows you to use both built-in components and create your own custom implementations.

### Creating a Custom Victim Model

You can create a custom victim model by implementing the `Classifier` interface. Here's an example of a custom NLTK-based sentiment classifier:

```mermaid
classDiagram
    class Classifier {
        <<interface>>
        +get_pred(input_)
        +get_prob(input_)
    }
    class MyClassifier {
        -model: SentimentIntensityAnalyzer
        +get_pred(input_)
        +get_prob(input_)
    }
    Classifier <|-- MyClassifier
```

The custom classifier needs to implement at least two methods:
- `get_pred()`: Returns class predictions for inputs
- `get_prob()`: Returns class probabilities for inputs

The implementation can use any underlying model or system as long as it conforms to the expected interface.

Sources: [demo.py:7-26]()

### Creating a Custom Attacker

You can also create a custom attacker by inheriting from `OpenAttack.attackers.ClassificationAttacker`:

```mermaid
classDiagram
    class ClassificationAttacker {
        <<abstract>>
        +attack(victim, input_, goal)
    }
    class MyAttacker {
        -tokenizer: TextProcessor
        +TAGS
        +attack(victim, input_, goal)
        -swap(sentence)
    }
    ClassificationAttacker <|-- MyAttacker
```

A custom attacker needs to:
1. Implement the `attack()` method to generate adversarial examples
2. Define the `TAGS` property to specify required capabilities
3. Implement any additional helper methods needed for the attack algorithm

The example below shows a simple attacker that shuffles tokens in the input text:

```python
class MyAttacker(OpenAttack.attackers.ClassificationAttacker):
    @property
    def TAGS(self):
        return { self.lang_tag, Tag("get_pred", "victim") }

    def __init__(self, tokenizer=None):
        if tokenizer is None:
            tokenizer = PunctTokenizer()
        self.tokenizer = tokenizer
        self.lang_tag = OpenAttack.utils.get_language([self.tokenizer])
    
    def attack(self, victim, input_, goal):
        x_new = self.tokenizer.detokenize(
            self.swap(self.tokenizer.tokenize(input_, pos_tagging=False))
        )
        
        y_new = victim.get_pred([x_new])
        
        if goal.check(x_new, y_new):
            return x_new
        return None
    
    def swap(self, sentence):        
        random.shuffle(sentence)
        return sentence
```

Sources: [examples/custom_attacker.py:11-45]()

## Multilingual Support

OpenAttack supports both English and Chinese languages. For Chinese, you need to specify the language when initializing attackers.

### Chinese Text Attack Example

Here's how to set up an attack for Chinese text:

```mermaid
flowchart TD
    A["Initialize PWWSAttacker with lang='chinese'"] --> B["Load Chinese Victim Model (BERT.AMAZON_ZH)"]
    B --> C["Prepare Chinese Dataset (amazon_reviews_multi)"]
    C --> D["Set Up AttackEval"]
    D --> E["Run Evaluation"]
```

The key differences when working with Chinese text are:
1. Specify `lang="chinese"` when creating the attacker
2. Use a Chinese pre-trained model
3. Use a Chinese dataset

Example code:
```python
# Initialize attacker for Chinese
attacker = OpenAttack.attackers.PWWSAttacker(lang="chinese")

# Load pre-trained Chinese model
victim = OpenAttack.loadVictim("BERT.AMAZON_ZH")

# Load Chinese dataset
dataset = datasets.load_dataset("amazon_reviews_multi", 'zh', split="train[:20]").map(function=dataset_mapping)

# Evaluate
attack_eval = OpenAttack.AttackEval(attacker, victim)
attack_eval.eval(dataset, visualize=True)
```

Sources: [examples/chinese.py:1-28](), [demo_chinese.py:1-31]()

## Advanced Usage

### Working with Transformers Models

OpenAttack provides seamless integration with Hugging Face's Transformers library. You can use any pre-trained transformer model as a victim:

```mermaid
flowchart TD
    A["Load Transformer Tokenizer"] --> B["Load Transformer Model"]
    B --> C["Create TransformersClassifier"]
    C --> D["Initialize Attacker"]
    D --> E["Set Up AttackEval"]
    E --> F["Run Evaluation"]
```

Example code for using a transformer model:
```python
# Load model and tokenizer from Hugging Face
tokenizer = transformers.AutoTokenizer.from_pretrained("model_name")
model = transformers.AutoModelForSequenceClassification.from_pretrained("model_name", num_labels=2)

# Create classifier wrapper
victim = OpenAttack.classifiers.TransformersClassifier(
    model, 
    tokenizer, 
    model.bert.embeddings.word_embeddings
)

# Continue with attack as usual
attacker = OpenAttack.attackers.PWWSAttacker()
attack_eval = OpenAttack.AttackEval(attacker, victim)
attack_eval.eval(dataset, visualize=True)
```

Sources: [examples/transformer.py:1-33]()

### Accelerating Attacks with Multiprocessing

For computationally intensive attacks or large datasets, OpenAttack supports multiprocessing:

```mermaid
flowchart LR
    A["AttackEval"] --> B["Worker 1"]
    A --> C["Worker 2"]
    A --> D["Worker 3"]
    A --> E["Worker 4"]
    
    B --> F["Results"]
    C --> F
    D --> F
    E --> F
```

You can enable multiprocessing by simply setting the `num_workers` parameter when calling `eval()`:

```python
# Enable multiprocessing with 4 workers
attack_eval.eval(dataset, visualize=True, num_workers=4)
```

This can significantly speed up the evaluation process, especially for computationally intensive attackers like GeneticAttacker.

Sources: [examples/multiprocess_eval.py:1-32]()

## Visualizing Results

OpenAttack provides built-in visualization for attack results. By setting `visualize=True` in the `eval()` method, you'll get a detailed report of the attack outcomes, including:

1. Attack success rate
2. Average query count
3. Original and adversarial examples
4. Metric scores

```python
# Enable visualization
attack_eval.eval(dataset, visualize=True)
```

You can also enable a progress bar to monitor attack progress in real-time:

```python
# Enable progress bar
attack_eval.eval(dataset, visualize=True, progress_bar=True)
```

Sources: [demo.py:52](), [examples/workflow.py:28-29]()

## Summary of Available Examples

| Example | Description | Source |
|---------|-------------|--------|
| Basic Workflow | Simple example using PWWS against BERT | [examples/workflow.py]() |
| Custom Victim | Creating a custom NLTK-based classifier | [demo.py]() |
| Custom Attacker | Creating a token-shuffling attacker | [examples/custom_attacker.py]() |
| Chinese Support | Running attacks on Chinese text | [examples/chinese.py]() |
| Transformers Integration | Using Hugging Face models | [examples/transformer.py]() |
| Multiprocessing | Accelerating attacks with parallel processing | [examples/multiprocess_eval.py]() |

These examples demonstrate the flexibility and extensibility of the OpenAttack framework, allowing you to adapt it to various use cases and requirements.

---

# Page: Basic Attack Workflow

# Basic Attack Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/data/victim_bert_amazon_zh.py](OpenAttack/data/victim_bert_amazon_zh.py)
- [OpenAttack/utils/__init__.py](OpenAttack/utils/__init__.py)
- [demo.py](demo.py)
- [demo_chinese.py](demo_chinese.py)
- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/examples/example1.rst](docs/source/examples/example1.rst)
- [docs/source/examples/example2.rst](docs/source/examples/example2.rst)
- [docs/source/examples/example3.rst](docs/source/examples/example3.rst)
- [docs/source/examples/example4.rst](docs/source/examples/example4.rst)
- [docs/source/examples/example5.rst](docs/source/examples/example5.rst)
- [docs/source/examples/example6.rst](docs/source/examples/example6.rst)
- [docs/source/images/logo-small.png](docs/source/images/logo-small.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/quickstart/installation.rst](docs/source/quickstart/installation.rst)
- [examples/chinese.py](examples/chinese.py)
- [examples/custom_attacker.py](examples/custom_attacker.py)
- [examples/multiprocess_eval.py](examples/multiprocess_eval.py)
- [examples/transformer.py](examples/transformer.py)
- [examples/workflow.py](examples/workflow.py)

</details>



This document explains the fundamental process of setting up and executing textual adversarial attacks using the OpenAttack framework. It covers the necessary components, their configuration, and the sequence of operations that occur during an attack.

For information about customizing attackers or victim models, see [Customizing Attacks and Models](#5.2). For details on specific attack strategies, refer to [Attack Strategies](#3).

## Overview of the Attack Process

In OpenAttack, the attack workflow consists of initializing the necessary components, loading data, executing attacks, and evaluating the results. This process is streamlined by the `AttackEval` class which orchestrates the interactions between attackers and victim models.

```mermaid
sequenceDiagram
    participant User
    participant AttackEval as "AttackEval"
    participant Attacker as "ClassificationAttacker"
    participant Victim as "Classifier"
    participant TextProcessor as "TextProcessor"
    
    User->>AttackEval: Initialize(attacker, victim)
    User->>AttackEval: eval(dataset)
    
    loop For each sample in dataset
        AttackEval->>Victim: get_pred([input_text])
        Note right of AttackEval: Check original prediction
        
        AttackEval->>Attacker: attack(victim, input_text, goal)
        
        Attacker->>TextProcessor: tokenize(input_text)
        Attacker->>Attacker: Calculate word importance
        
        loop Until success or max iterations
            Attacker->>Attacker: Generate candidate
            Attacker->>Victim: get_pred([candidate])
            Note right of Attacker: Check if attack successful
        end
        
        Attacker-->>AttackEval: Return adversarial example
        AttackEval->>AttackEval: Calculate metrics
    end
    
    AttackEval-->>User: Return attack results
```

Sources: [examples/workflow.py](), [demo.py]()

## Key Components in the Attack Workflow

The attack process involves several core components that work together to generate adversarial examples:

```mermaid
graph TD
    User([User]) --> AttackEval["AttackEval"]

    AttackEval --> |"orchestrates"| Attacker["ClassificationAttacker"]
    AttackEval --> |"evaluates"| Victim["Classifier"]
    AttackEval --> |"measures"| Metrics["AttackMetric"]

    Attacker --> |"processes text"| TextProcessor["TextProcessor"]
    Attacker --> |"generates alternatives"| Substitutes["WordSubstitute/CharSubstitute"]
    Attacker --> |"queries"| Victim
    
    subgraph "Implementation Examples"
        Attacker_Impl["PWWSAttacker/TextFoolerAttacker/etc."]
        Victim_Impl["BERT.SST/Custom Classifier"]
        Metrics_Impl["Fluency/EditDistance/ModificationRate"]
    end
    
    Attacker --> Attacker_Impl
    Victim --> Victim_Impl
    Metrics --> Metrics_Impl
```

Sources: [examples/workflow.py](), [demo.py](), [demo_chinese.py]()

## Setting Up an Attack

To set up a basic attack in OpenAttack, you need to initialize three main components:

1. A victim model (classifier)
2. An attacker
3. An attack evaluator

### Setting Up the Victim Model

OpenAttack supports different types of victim models:

1. **Built-in models** loaded via `OpenAttack.loadVictim()`
2. **Custom models** that implement the `Classifier` interface
3. **Models from external libraries** like Hugging Face Transformers

**Example: Loading a pre-trained model**

```python
# Load a pre-trained BERT model for SST dataset
victim = OpenAttack.loadVictim("BERT.SST")
```

**Example: Creating a custom classifier**

```python
class MyClassifier(OpenAttack.Classifier):
    def __init__(self):
        # Initialize model
        self.model = SentimentIntensityAnalyzer()
        
    def get_pred(self, input_):
        # Return predictions (label indices)
        return self.get_prob(input_).argmax(axis=1)

    def get_prob(self, input_):
        # Return probability distributions
        ret = []
        for sent in input_:
            res = self.model.polarity_scores(sent)
            prob = (res["pos"] + 1e-6) / (res["neg"] + res["pos"] + 1e-6)
            ret.append(np.array([1 - prob, prob]))
        return np.array(ret)
```

Sources: [examples/workflow.py:15-16](), [demo.py:7-25]()

### Setting Up the Attacker

OpenAttack provides multiple attack strategies through different attacker classes:

```python
# Initialize a PWWS attacker (English, default)
attacker = OpenAttack.attackers.PWWSAttacker()

# For Chinese language attacks
attacker = OpenAttack.attackers.PWWSAttacker(lang="chinese")
```

Sources: [examples/workflow.py:22-23](), [demo_chinese.py:12-13]()

### Setting Up the Attack Evaluation

The `AttackEval` class coordinates the attack process and collects metrics:

```python
# Basic setup
attack_eval = OpenAttack.AttackEval(attacker, victim)

# With custom metrics
attack_eval = OpenAttack.AttackEval(attacker, victim, metrics=[
    OpenAttack.metric.Fluency(),
    OpenAttack.metric.EditDistance(),
    OpenAttack.metric.ModificationRate()
])
```

Sources: [examples/workflow.py:25-26](), [demo.py:44-51]()

## Preparing the Dataset

OpenAttack works with datasets in a specific format. Each sample should have at least two fields:

- `x`: The input text to be attacked
- `y`: The ground truth label

The framework integrates well with the Hugging Face `datasets` library:

```python
import datasets

def dataset_mapping(x):
    return {
        "x": x["sentence"],
        "y": 1 if x["label"] > 0.5 else 0,
    }
    
dataset = datasets.load_dataset("sst", split="train[:100]").map(function=dataset_mapping)
```

Sources: [examples/workflow.py:7-10](), [demo.py:28-32]()

## Executing the Attack

Once all components are set up, you can execute the attack on your dataset:

```python
# Basic evaluation
attack_eval.eval(dataset)

# With visualization
attack_eval.eval(dataset, visualize=True)

# With progress bar
attack_eval.eval(dataset, progress_bar=True)

# With multi-processing
attack_eval.eval(dataset, num_workers=4)
```

Sources: [examples/workflow.py:28-29](), [demo.py:52](), [examples/multiprocess_eval.py:28-29]()

## The Attack Flow in Detail

The internal process of an attack involves several steps:

1. **Initialization**: Setting up the attack components
2. **Dataset Iteration**: Processing each sample in the dataset
3. **Original Prediction**: Checking the victim model's prediction on the original text
4. **Attack Execution**: Generating adversarial examples by perturbing the original text
5. **Evaluation**: Measuring the success and quality of the attack

```mermaid
flowchart TD
    Start([Start]) --> InitComponents["Initialize components:
    - victim: Classifier
    - attacker: ClassificationAttacker
    - attack_eval: AttackEval"]
    
    InitComponents --> LoadData["Load dataset:
    - x: input text
    - y: ground truth label"]
    
    LoadData --> ForEachSample{"For each sample
    in dataset"}
    
    ForEachSample -- "Next sample" --> CheckOriginal["Check original prediction
    victim.get_pred([sample['x']])"]
    
    CheckOriginal --> IsCorrect{"Is prediction
    correct?"}
    
    IsCorrect -- "No" --> Skip["Skip sample
    (can't attack wrong predictions)"]
    Skip --> ForEachSample
    
    IsCorrect -- "Yes" --> CallAttack["Call attacker.attack(
    victim, 
    sample['x'], 
    goal)"]
    
    CallAttack --> ProcessText["Process text:
    - Tokenize
    - Calculate word importance"]
    
    ProcessText --> GenerateLoop{"Generate and test
    candidates"}
    
    GenerateLoop -- "Generate candidate" --> EvalCandidate["Evaluate with
    victim.get_pred([candidate])"]
    
    EvalCandidate --> IsSuccessful{"Attack
    successful?"}
    
    IsSuccessful -- "No" --> MaxIter{"Max iterations
    reached?"}
    MaxIter -- "No" --> GenerateLoop
    MaxIter -- "Yes" --> ReturnFail["Return None (failure)"]
    
    IsSuccessful -- "Yes" --> ReturnSuccess["Return adversarial example"]
    
    ReturnFail --> CalculateMetrics["Calculate metrics"]
    ReturnSuccess --> CalculateMetrics
    
    CalculateMetrics --> ForEachSample
    
    ForEachSample -- "All samples processed" --> End([End: Return attack results])
```

Sources: [examples/workflow.py](), [examples/custom_attacker.py:25-38]()

## Complete Example

Here's a complete example of a basic attack workflow:

```python
import OpenAttack
import datasets

# Prepare dataset
def dataset_mapping(x):
    return {
        "x": x["sentence"],
        "y": 1 if x["label"] > 0.5 else 0,
    }
dataset = datasets.load_dataset("sst", split="train[:20]").map(function=dataset_mapping)

# Load victim model
victim = OpenAttack.loadVictim("BERT.SST")

# Initialize attacker
attacker = OpenAttack.attackers.PWWSAttacker()

# Create attack evaluation
attack_eval = OpenAttack.AttackEval(attacker, victim)

# Run attack
attack_eval.eval(dataset, visualize=True)
```

Sources: [examples/workflow.py:1-31]()

## Customizing the Attack Evaluation with Metrics

OpenAttack provides several built-in metrics to evaluate the quality of adversarial examples:

| Metric | Description |
|--------|-------------|
| `Fluency` | Measures the linguistic quality of the adversarial text |
| `GrammaticalErrors` | Counts grammatical errors in the adversarial text |
| `SemanticSimilarity` | Measures semantic similarity to the original text |
| `EditDistance` | Calculates the edit distance between original and adversarial texts |
| `ModificationRate` | Measures the percentage of words modified |

```python
attack_eval = OpenAttack.AttackEval(attacker, victim, metrics=[
    OpenAttack.metric.Fluency(),
    OpenAttack.metric.GrammaticalErrors(),
    OpenAttack.metric.SemanticSimilarity(),
    OpenAttack.metric.EditDistance(),
    OpenAttack.metric.ModificationRate()
])
```

You can also create custom metrics by extending the `AttackMetric` class:

```python
class SentenceLength(OpenAttack.AttackMetric):
    NAME = "Input Length"

    def after_attack(self, input, adversarial_sample):
        return len(input["x"].split(" "))
```

Sources: [demo.py:44-51](), [docs/source/examples/example4.rst:13-17]()

## Language Support

OpenAttack supports both English and Chinese languages:

```python
# English attack (default)
attacker = OpenAttack.attackers.PWWSAttacker()

# Chinese attack
attacker = OpenAttack.attackers.PWWSAttacker(lang="chinese")
victim = OpenAttack.loadVictim("BERT.AMAZON_ZH")
```

Sources: [demo_chinese.py:12-16](), [examples/chinese.py:14-18]()

## Conclusion

This document has covered the basic attack workflow in OpenAttack, from initializing components to executing attacks and evaluating results. The workflow centers around the `AttackEval` class, which orchestrates interactions between attackers and victim models.

For more advanced usage, such as creating custom attackers or victim models, see [Customizing Attacks and Models](#5.2). For information about specific attack strategies, refer to [Attack Strategies](#3).

---

# Page: Customizing Attacks and Models

# Customizing Attacks and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/adversarial_training.py](examples/adversarial_training.py)
- [examples/chinese.py](examples/chinese.py)
- [examples/custom_attacker.py](examples/custom_attacker.py)
- [examples/custom_dataset.py](examples/custom_dataset.py)
- [examples/custom_metrics.py](examples/custom_metrics.py)
- [examples/custom_victim.py](examples/custom_victim.py)
- [examples/multiprocess_eval.py](examples/multiprocess_eval.py)
- [examples/nli_attack.py](examples/nli_attack.py)
- [examples/transformer.py](examples/transformer.py)
- [examples/workflow.py](examples/workflow.py)

</details>



## Purpose and Scope

This page explains how to create custom attack strategies and victim models in the OpenAttack framework. It covers the interfaces and implementation patterns for extending the framework with your own components, allowing you to integrate custom attack algorithms or adapt existing machine learning models for adversarial testing. For basic usage of the pre-defined attacks and models, see [Basic Attack Workflow](#5.1).

## Overview of Customization Points

OpenAttack is designed to be extensible through various customization points. The primary components that can be customized are:

1. **Attack Models** - Custom attack algorithms that generate adversarial examples
2. **Victim Models** - Custom classifiers that can be targeted by attacks
3. **Text Processing** - Custom tokenizers and text manipulation components
4. **Evaluation Metrics** - Custom metrics for measuring attack performance

```mermaid
graph TD
    subgraph "OpenAttack Customization Points"
        A["CustomAttacker"] -->|inherits from| CA["ClassificationAttacker"]
        V["CustomVictim"] -->|inherits from| VC["Classifier"]
        
        CA -->|attacks| VC
        E["AttackEval"] -->|evaluates| CA
        E -->|targeted at| VC
        
        M["CustomMetrics"] -->|used by| E
        T["TextProcessor"] -->|used by| CA
    end
    
    subgraph "Framework Interfaces"
        CA
        VC
        E
        M["AttackMetric"]
        T
    end
```

Sources: [examples/custom_attacker.py](), [examples/custom_victim.py](), [examples/custom_metrics.py]()

## Customizing Attack Models

### Basic Structure of a Custom Attacker

To create a custom attack model, you need to extend the `ClassificationAttacker` class and implement its required methods. Here's the essential structure:

```mermaid
classDiagram
    class ClassificationAttacker {
        +attack(victim, input, goal) abstract
        +__init__()
        +TAGS property
    }
    
    class CustomAttacker {
        +__init__(tokenizer=None)
        +attack(victim, input, goal)
        +TAGS property
        -custom_methods()
    }
    
    ClassificationAttacker <|-- CustomAttacker
```

Sources: [examples/custom_attacker.py:11-45]()

### Implementing a Custom Attacker

The key components of a custom attacker include:

1. **TAGS property**: Defines the capabilities and requirements of your attacker
2. **__init__ method**: Initializes the attacker with necessary components
3. **attack method**: Implements the attack algorithm

Here's an example of a simple custom attacker that shuffles tokens in the input sentence:

```
class MyAttacker(OpenAttack.attackers.ClassificationAttacker):
    @property
    def TAGS(self):
        # returns tags to help OpenAttack check parameters
        return { self.lang_tag, Tag("get_pred", "victim") }

    def __init__(self, tokenizer = None):
        if tokenizer is None:
            tokenizer = PunctTokenizer()
        self.tokenizer = tokenizer
        self.lang_tag = OpenAttack.utils.get_language([self.tokenizer])
        
    def attack(self, victim, input_, goal):
        # Generate adversarial example
        x_new = self.tokenizer.detokenize(
            self.swap(self.tokenizer.tokenize(input_, pos_tagging=False))
        )
        
        # Get victim model predictions
        y_new = victim.get_pred([x_new])

        # Check attack success
        if goal.check(x_new, y_new):
            return x_new
        return None
    
    def swap(self, sentence):        
        # Attack-specific logic here
        random.shuffle(sentence)
        return sentence
```

Sources: [examples/custom_attacker.py:11-45]()

### Using a Custom Attacker

To use your custom attacker:

```
# Initialize your custom attacker
attacker = MyAttacker()

# Set up the attack evaluation
attack_eval = OpenAttack.AttackEval(attacker, victim)

# Run the evaluation
attack_eval.eval(dataset, visualize=True)
```

Sources: [examples/custom_attacker.py:53-59]()

## Customizing Victim Models

### Basic Structure of a Custom Victim Model

To create a custom victim model (classifier), you need to extend the `Classifier` class and implement its required methods:

```mermaid
classDiagram
    class Classifier {
        +get_pred(input_) abstract
        +get_prob(input_) abstract
    }
    
    class CustomClassifier {
        +__init__()
        +get_pred(input_)
        +get_prob(input_)
        -model
    }
    
    Classifier <|-- CustomClassifier
```

Sources: [examples/custom_victim.py:12-35]()

### Implementing a Custom Victim Model

The key requirements for a custom victim model are:

1. **get_prob method**: Returns classification probabilities for input sentences
2. **get_pred method**: Returns prediction labels for input sentences

Here's an example of a custom classifier that wraps NLTK's SentimentIntensityAnalyzer:

```
class MyClassifier(OpenAttack.Classifier):
    def __init__(self):
        # Initialize underlying model
        nltk.download('vader_lexicon')
        self.model = SentimentIntensityAnalyzer()
    
    def get_pred(self, input_):
        # Return predictions based on probabilities
        return self.get_prob(input_).argmax(axis=1)

    def get_prob(self, input_):
        ret = []
        for sent in input_:
            # Get sentiment scores
            res = self.model.polarity_scores(sent)
            # Convert to probability distribution
            prob = (res["pos"] + 1e-6) / (res["neg"] + res["pos"] + 2e-6)
            ret.append(np.array([1 - prob, prob]))
        
        # Return numpy array of shape (len(input_), 2)
        return np.array(ret)
```

Sources: [examples/custom_victim.py:12-35]()

### Integrating with Machine Learning Frameworks

OpenAttack provides built-in support for integrating models from popular frameworks:

#### Hugging Face Transformers Integration

```
# Load pre-trained model and tokenizer
tokenizer = transformers.AutoTokenizer.from_pretrained("echarlaix/bert-base-uncased-sst2-acc91.1-d37-hybrid")
model = transformers.AutoModelForSequenceClassification.from_pretrained(
    "echarlaix/bert-base-uncased-sst2-acc91.1-d37-hybrid", 
    num_labels=2, 
    output_hidden_states=False
)

# Create a TransformersClassifier wrapper
victim = OpenAttack.classifiers.TransformersClassifier(
    model, 
    tokenizer, 
    model.bert.embeddings.word_embeddings
)
```

Sources: [examples/transformer.py:15-18]()

#### PyTorch Integration for Custom Models

```
class MyClassifier(OpenAttack.Classifier):
    def __init__(self, model, vocab):
        self.model = model
        self.vocab = vocab
    
    def get_prob(self, sentences):
        with torch.no_grad():
            token_ids = make_batch_tokens([
                tokenizer.tokenize(sent, pos_tagging=False) 
                for sent in sentences
            ], self.vocab)
            token_ids = torch.LongTensor(token_ids)
            return self.model(token_ids).cpu().numpy()
    
    def get_pred(self, sentences):
        return self.get_prob(sentences).argmax(axis=1)
```

Sources: [examples/adversarial_training.py:14-28]()

## Advanced Customization Examples

### Task-Specific Model Wrappers

For specific tasks like Natural Language Inference (NLI), you may need to create specialized wrappers:

```
class NLIWrapper(OpenAttack.classifiers.Classifier):
    def __init__(self, model):
        self.model = model
    
    def get_pred(self, input_):
        return self.get_prob(input_).argmax(axis=1)

    def get_prob(self, input_):
        # Access context provided during evaluation
        ref = self.context.input["hypothesis"]
        
        # Combine premise (input_) with hypothesis
        input_sents = [sent + "</s></s>" + ref for sent in input_]
        
        # Get predictions from base model
        return self.model.get_prob(input_sents)
```

Sources: [examples/nli_attack.py:8-21]()

### Language-Specific Customization

For non-English languages, you may need to specify the language when initializing attackers:

```
# Initialize a Chinese PWWS attacker
attacker = OpenAttack.attackers.PWWSAttacker(lang="chinese")

# Load a Chinese victim model
victim = OpenAttack.loadVictim("BERT.AMAZON_ZH").to("cuda:0")
```

Sources: [examples/chinese.py:14-18]()

## Customizing Evaluation Metrics

To create custom evaluation metrics, extend the `AttackMetric` class:

```mermaid
classDiagram
    class AttackMetric {
        +NAME: str
        +after_attack(input, adversarial_sample)
    }
    
    class CustomMetric {
        +NAME: str
        +after_attack(input, adversarial_sample)
    }
    
    AttackMetric <|-- CustomMetric
```

Example implementation of a custom metric that measures input sentence length:

```
class SentenceLength(OpenAttack.AttackMetric):
    # Name of the metric
    NAME = "Input Length"

    def after_attack(self, input, adversarial_sample):
        # Returns the length of input sentence
        return len(input["x"].split(" "))
```

Use custom metrics in attack evaluation:

```
attack_eval = OpenAttack.AttackEval(attacker, victim, metrics=[
    SentenceLength(),
    OpenAttack.metric.EditDistance(),
    OpenAttack.metric.ModificationRate()
])
```

Sources: [examples/custom_metrics.py:7-13](), [examples/custom_metrics.py:26-28]()

## Integration Workflow

The following diagram illustrates how custom components fit into the overall OpenAttack workflow:

```mermaid
sequenceDiagram
    participant User
    participant AttackEval
    participant CustomAttacker
    participant CustomVictim
    participant CustomMetric
    
    User->>+AttackEval: Initialize with custom components
    User->>AttackEval: eval(dataset)
    
    loop For each dataset instance
        AttackEval->>+CustomVictim: get_pred(instance["x"])
        CustomVictim-->>-AttackEval: original prediction
        
        AttackEval->>+CustomAttacker: attack(victim, instance["x"], goal)
        
        loop Until success or max attempts
            CustomAttacker->>+CustomVictim: get_pred/get_prob(candidate)
            CustomVictim-->>-CustomAttacker: prediction/probabilities
            CustomAttacker->>CustomAttacker: Update candidate
        end
        
        CustomAttacker-->>-AttackEval: adversarial example
        
        AttackEval->>+CustomMetric: after_attack(instance, adversarial)
        CustomMetric-->>-AttackEval: metric value
    end
    
    AttackEval-->>-User: evaluation results
```

Sources: [examples/workflow.py](), [examples/custom_attacker.py](), [examples/custom_victim.py](), [examples/custom_metrics.py]()

## Summary

Customizing OpenAttack components allows you to:

1. Implement new attack algorithms by extending `ClassificationAttacker`
2. Integrate custom models by extending `Classifier`
3. Define new evaluation metrics by extending `AttackMetric`
4. Create specialized wrappers for specific tasks or languages

These extension points provide the flexibility to adapt OpenAttack to various research needs and application scenarios.

---

# Page: Adversarial Training

# Adversarial Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/examples/example1.rst](docs/source/examples/example1.rst)
- [docs/source/examples/example2.rst](docs/source/examples/example2.rst)
- [docs/source/examples/example3.rst](docs/source/examples/example3.rst)
- [docs/source/examples/example4.rst](docs/source/examples/example4.rst)
- [docs/source/examples/example5.rst](docs/source/examples/example5.rst)
- [docs/source/examples/example6.rst](docs/source/examples/example6.rst)
- [docs/source/images/logo-small.png](docs/source/images/logo-small.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/quickstart/installation.rst](docs/source/quickstart/installation.rst)
- [examples/adversarial_training.py](examples/adversarial_training.py)
- [examples/custom_dataset.py](examples/custom_dataset.py)
- [examples/custom_metrics.py](examples/custom_metrics.py)
- [examples/custom_victim.py](examples/custom_victim.py)
- [examples/nli_attack.py](examples/nli_attack.py)

</details>



## Purpose and Scope

This document explains how to use OpenAttack to implement adversarial training for improving the robustness of natural language processing models against adversarial attacks. Adversarial training is the process of augmenting a model's training data with adversarial examples (text samples that are deliberately crafted to cause misclassification) and then retraining the model on this augmented dataset. This technique helps models become more resistant to future adversarial attacks.

For information about basic attack workflows, see [Basic Attack Workflow](#5.1). For customizing attack models, see [Customizing Attacks and Models](#5.2).

## Adversarial Training Overview

Adversarial training in OpenAttack follows a four-step process:

1. Train an initial model on clean data
2. Generate adversarial examples by attacking the initial model
3. Augment the training dataset with successful adversarial examples
4. Retrain the model on the augmented dataset

```mermaid
flowchart TD
    A["Initial Model Training"] --> B["Adversarial Example Generation"]
    B --> C["Dataset Augmentation"]
    C --> D["Model Retraining"]
    D --> E["Robustness Evaluation"]
    
    subgraph "Attack Phase"
    B
    end
    
    subgraph "Training Phase"
    A
    C
    D
    end
    
    subgraph "Evaluation Phase"
    E
    end
```

Sources: [examples/adversarial_training.py:164-198](), [docs/source/examples/example5.rst:5-8]()

## Key Components for Adversarial Training

The adversarial training workflow in OpenAttack involves several key components that work together:

```mermaid
flowchart LR
    subgraph "OpenAttack Framework"
        AttackEval["AttackEval"] --> Attacker["Attacker\n(e.g., PWWSAttacker)"]
        AttackEval --> Classifier["Victim Classifier"]
        
        Classifier --> Model["Neural Network Model"]
        
        Dataset["Training Dataset"] --> AttackEval
        AdvExamples["Adversarial Examples"] --> AugmentedData["Augmented Dataset"]
        AugmentedData --> Model
    end
    
    AttackEval -- "Generate" --> AdvExamples
```

Sources: [examples/adversarial_training.py:134-162](), [docs/source/examples/example5.rst:9-48]()

## Implementing a Classifier for Adversarial Training

To perform adversarial training, you first need to implement a classifier compatible with OpenAttack's interface. This classifier wraps your machine learning model and provides methods for prediction and probability retrieval.

```python
class MyClassifier(OpenAttack.Classifier):
    def __init__(self, model, vocab) -> None:
        self.model = model
        self.vocab = vocab
    
    def get_prob(self, sentences):
        # Get probability distributions for input sentences
        with torch.no_grad():
            token_ids = make_batch_tokens([
                tokenizer.tokenize(sent, pos_tagging=False) for sent in sentences
            ], self.vocab)
            token_ids = torch.LongTensor(token_ids)
            return self.model(token_ids).cpu().numpy()
    
    def get_pred(self, sentences):
        # Get predicted labels for input sentences
        return self.get_prob(sentences).argmax(axis=1)
```

Sources: [examples/adversarial_training.py:14-28](), [docs/source/examples/example5.rst:66-80]()

## Generating Adversarial Examples

The core of adversarial training is generating adversarial examples using OpenAttack's attack strategies. The `attack()` function below shows how to generate these examples:

```python
def attack(classifier, dataset, attacker=OpenAttack.attackers.PWWSAttacker()):
    attack_eval = OpenAttack.AttackEval(
        attacker,
        classifier,
    )
    correct_samples = [
        inst for inst in dataset if classifier.get_pred([inst["x"]])[0] == inst["y"]
    ]
    
    adversarial_samples = {
        "x": [],
        "y": [],
        "tokens": []
    }
    
    for result in attack_eval.ieval(correct_samples):
        if result["success"]:
            adversarial_samples["x"].append(result["result"])
            adversarial_samples["y"].append(result["data"]["y"])
            adversarial_samples["tokens"].append(tokenizer.tokenize(result["result"], pos_tagging=False))
    
    return datasets.Dataset.from_dict(adversarial_samples)
```

Key points:
- Only attack samples that were initially correctly classified
- Use `attack_eval.ieval()` to generate adversarial examples iteratively
- Collect successful adversarial examples (those that caused misclassification)
- Return collected examples as a dataset

Sources: [examples/adversarial_training.py:134-162](), [docs/source/examples/example5.rst:20-48]()

## Adversarial Training Process Flow

The diagram below illustrates the detailed flow of adversarial training in OpenAttack:

```mermaid
sequenceDiagram
    participant Original as "Original Dataset"
    participant Victim as "Victim Model"
    participant Attacker as "Attacker"
    participant AttackEval as "AttackEval"
    participant AugmentedData as "Augmented Dataset"
    participant RetainedModel as "Retrained Model"
    
    Note over Original,Victim: Initial Training Phase
    Original->>Victim: Train initial model
    
    Note over Victim,AttackEval: Attack Phase
    Victim->>AttackEval: Provide model for attack
    Original->>AttackEval: Provide samples
    AttackEval->>Attacker: Initialize with victim
    
    loop For each correct sample
        AttackEval->>Attacker: Request attack
        Attacker->>Victim: Query predictions
        Victim-->>Attacker: Return predictions
        Attacker->>AttackEval: Return adversarial example if successful
    end
    
    Note over AttackEval,AugmentedData: Data Augmentation Phase
    AttackEval->>AugmentedData: Add successful adversarial examples
    Original->>AugmentedData: Add original examples
    
    Note over AugmentedData,RetainedModel: Retraining Phase
    AugmentedData->>RetainedModel: Retrain model with augmented data
    
    Note over RetainedModel: Evaluation Phase
    RetainedModel->>AttackEval: Evaluate robustness against attacks
```

Sources: [examples/adversarial_training.py:135-198](), [docs/source/examples/example5.rst:9-48]()

## Complete Adversarial Training Workflow

The complete adversarial training workflow consists of these main steps:

1. **Data Preparation**: Load and preprocess your dataset.
   ```python
   train, valid, test, vocab = prepare_data()
   ```

2. **Initial Model Training**: Train your initial model on the original dataset.
   ```python
   model = make_model(len(vocab))
   trained_model = train_model(model, train, valid, vocab)
   ```

3. **Adversarial Example Generation**: Attack the trained model to generate adversarial examples.
   ```python
   victim = MyClassifier(trained_model, vocab)
   adversarial_samples = attack(victim, train)
   ```

4. **Dataset Augmentation**: Combine original training data with adversarial examples.
   ```python
   new_dataset = {
       "x": [],
       "y": [],
       "tokens": []
   }
   # Add original examples
   for it in train:
       new_dataset["x"].append(it["x"])
       new_dataset["y"].append(it["y"])
       new_dataset["tokens"].append(it["tokens"])
   
   # Add adversarial examples
   for it in adversarial_samples:
       new_dataset["x"].append(it["x"])
       new_dataset["y"].append(it["y"])
       new_dataset["tokens"].append(it["tokens"])
   ```

5. **Model Retraining**: Retrain the model on the augmented dataset.
   ```python
   finetune_model = train_model(trained_model, datasets.Dataset.from_dict(new_dataset), valid, vocab)
   ```

6. **Robustness Evaluation**: Test the new model against attacks to measure improvement.
   ```python
   attack(victim, train)
   ```

Sources: [examples/adversarial_training.py:164-198](), [docs/source/examples/example5.rst:216-250]()

## Integration with OpenAttack Components

Adversarial training in OpenAttack leverages the framework's modular design to interact with various components:

```mermaid
graph TD
    subgraph "Adversarial Training Flow"
        AT["Adversarial Training Process"]
        
        AT -->|uses| AE["AttackEval"]
        AT -->|trains| VM["Victim Model"]
        AT -->|processes| TR["Training Data"]
        
        AE -->|configures| ATK["Attacker"]
        AE -->|attacks| VM
        AE -->|generates| ADV["Adversarial Examples"]
        
        ADV -->|augments| TR
        TR -->|retrains| VM
    end
    
    subgraph "OpenAttack Components"
        ATK -.->|type| PWWS["PWWSAttacker"]
        ATK -.->|type| TF["TextFoolerAttacker"]
        ATK -.->|type| BERT["BERTAttacker"]
        
        VM -.->|implements| CLS["Classifier Interface"]
        
        AE -.->|uses| MT["Evaluation Metrics"]
    end
```

Sources: [examples/adversarial_training.py:134-162](), [docs/source/examples/example5.rst:9-48]()

## Implementation Details

### Model Definition

For adversarial training, you need to define a model to be attacked and then improved. The following code shows how to create a simple feedforward neural network for sentiment analysis:

```python
def make_model(vocab_size):
    class TextSentiment(nn.Module):
        def __init__(self, vocab_size, embed_dim=32, num_class=2):
            super().__init__()
            self.embedding = nn.EmbeddingBag(vocab_size, embed_dim)
            self.fc = nn.Linear(embed_dim, num_class)
            self.softmax = nn.Softmax(dim=1)
            self.init_weights()

        def init_weights(self):
            initrange = 0.5
            self.embedding.weight.data.uniform_(-initrange, initrange)
            self.fc.weight.data.uniform_(-initrange, initrange)
            self.fc.bias.data.zero_()

        def forward(self, text):
            embedded = self.embedding(text, None)
            return self.softmax(self.fc(embedded))
    return TextSentiment(vocab_size)
```

Sources: [examples/adversarial_training.py:32-54](), [docs/source/examples/example5.rst:84-106]()

### Training Functions

You'll need functions to train and evaluate your model:

```python
def train_epoch(model, dataset, vocab, batch_size=128, learning_rate=5e-3):
    # Train the model for one epoch
    # ...
    
def eval_classifier_acc(dataset, victim):
    # Evaluate classifier accuracy
    # ...
    
def train_model(model, data_train, data_valid, vocab, num_epoch=10):
    # Train model for multiple epochs and keep best model
    # ...
```

Sources: [examples/adversarial_training.py:98-132](), [docs/source/examples/example5.rst:150-184]()

## Practical Considerations

When implementing adversarial training with OpenAttack, keep these considerations in mind:

| Consideration | Description |
|---------------|-------------|
| Computational Cost | Generating adversarial examples can be time-consuming. Consider using a subset of your training data for attack. |
| Attack Strategy | Different attackers (PWWSAttacker, TextFoolerAttacker, etc.) may yield different types of adversarial examples. Choose based on your threat model. |
| Balancing Data | Ensure a good balance between original examples and adversarial examples in your augmented dataset. |
| Evaluation | Evaluate robustness on both original test data and new adversarial examples. |
| Early Stopping | Consider implementing early stopping when retraining to avoid overfitting to the adversarial examples. |

Sources: [examples/adversarial_training.py:164-198](), [docs/source/examples/example5.rst:224-250]()

## Conclusion

Adversarial training is an effective technique for improving model robustness against textual adversarial attacks. OpenAttack provides a comprehensive framework for easily implementing adversarial training by:

1. Generating adversarial examples using various attack strategies
2. Augmenting training data with these examples
3. Retraining models for improved robustness

By following the approach outlined in this document, you can enhance your NLP models' resistance to adversarial attacks, ultimately making them more reliable for real-world applications.

Sources: [examples/adversarial_training.py:1-4](), [docs/source/examples/example5.rst:5-8]()

---

# Page: Visualization and Analysis

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAttack/data/victim_bert_amazon_zh.py](OpenAttack/data/victim_bert_amazon_zh.py)
- [OpenAttack/utils/__init__.py](OpenAttack/utils/__init__.py)
- [OpenAttack/utils/visualizer.py](OpenAttack/utils/visualizer.py)
- [demo.py](demo.py)
- [demo_chinese.py](demo_chinese.py)

</details>



This page documents the visualization and analysis capabilities of the OpenAttack framework, which help users understand, interpret, and evaluate the results of textual adversarial attacks. OpenAttack provides built-in visualization tools for displaying attack results in the terminal and offers various metrics for quantitatively analyzing the quality and effectiveness of generated adversarial examples.

## Visualization System

OpenAttack includes a comprehensive visualization system that displays both individual attack results and summary statistics in a readable format. The visualization system is primarily implemented in the `visualizer.py` file in the `utils` module.

```mermaid
flowchart TD
    subgraph "Attack Evaluation Process"
        AttackEval["AttackEval"]
        Attacker["Attacker"]
        Victim["Victim Model"]
        DataSet["Dataset"]
        
        DataSet --> AttackEval
        AttackEval --> Attacker
        Attacker --> Victim
        Victim --> Attacker
        
        subgraph "Visualization Components"
            direction LR
            Visualizer["visualizer()"]
            ResultVisualizer["result_visualizer()"]
            Metrics["Metrics Calculation"]
        end
        
        AttackEval --> Metrics
        Metrics --> Visualizer
        Metrics --> ResultVisualizer
    end
```

Sources: [OpenAttack/utils/visualizer.py](), [demo.py:45-52]()

### Individual Sample Visualization

The individual sample visualization displays:
1. Original text and its adversarial counterpart
2. Original and adversarial prediction labels
3. Highlighted differences between the original and adversarial texts
4. Various metrics for the specific example

The visualization uses color coding (in terminal output) to highlight modifications made to the original text:
- Red: Words/characters removed or changed in the original text
- Green: New words/characters added in the adversarial example

```mermaid
sequenceDiagram
    participant AttackEval as "AttackEval"
    participant Visualizer as "visualizer()"
    participant TokenProcessor as "Tokenizer"
    participant DiffEngine as "levenshtein_visual()"
    participant Terminal as "Terminal Output"
    
    AttackEval->>Visualizer: Send attack result data
    Visualizer->>TokenProcessor: Tokenize original and adversarial texts
    TokenProcessor-->>Visualizer: Return tokens
    Visualizer->>DiffEngine: Generate visual diff
    DiffEngine-->>Visualizer: Return formatted diff
    Visualizer->>Terminal: Display formatted output
```

Sources: [OpenAttack/utils/visualizer.py:175-221]()

The visualization function (`visualizer()`) takes the following parameters:
- `idx`: Index of the sample
- `x_orig`: Original text
- `y_orig`: Original prediction
- `x_adv`: Adversarial text (or `None` if attack failed)
- `y_adv`: Adversarial prediction
- `info`: Dictionary containing metrics and other information
- `stream_writer`: Function to write output (usually `print`)
- `tokenizer`: Tokenizer to split text into tokens

Example of individual sample visualization output:
```
Sample: 0 ===================================================================
Label: 1 (95.23%) --> 0 (87.65%)                      | Attack Success: yes  
                                                      | Fluency:        0.876 
it was a great movie with excellent                   | Grammaticality: 0.982 
                                                      | Edit Distance:  2     
it was a terrible movie with excellent                | Modification:   0.143 
                                                      |                      
```

Sources: [OpenAttack/utils/visualizer.py:108-151]()

### Result Summary Visualization

The result summary visualization provides an overview of the entire attack evaluation, displaying aggregate metrics across all samples. This is implemented in the `result_visualizer()` function.

```mermaid
flowchart LR
    AttackEval["AttackEval"] --> ResultDict["Result Dictionary"]
    ResultDict --> ResultVisualizer["result_visualizer()"]
    ResultVisualizer --> FormattedDisplay["Formatted Summary Table"]
```

Sources: [OpenAttack/utils/visualizer.py:223-271]()

Example of summary visualization output:
```
+=============================+
|          Summary           |
+=============================+
| Attack Success Rate: 0.78  |
| Average Fluency:     0.845 |
| Average Edit Dist.:  3.25  |
+=============================+
```

## Analysis Metrics

OpenAttack provides several metrics to quantitatively analyze the quality of adversarial examples. These metrics help evaluate different aspects of the attack, such as its effectiveness, the quality of generated text, and the extent of modifications.

### Core Metrics

```mermaid
classDiagram
    class MetricSystem {
        Evaluate quality and effectiveness
        Compute individual metrics
        Aggregate results
    }
    
    MetricSystem --> Fluency
    MetricSystem --> GrammaticalErrors
    MetricSystem --> SemanticSimilarity
    MetricSystem --> EditDistance
    MetricSystem --> ModificationRate
    
    class Fluency {
        Measures text fluency
        Range: 0-1 (higher is better)
    }
    
    class GrammaticalErrors {
        Counts grammatical errors
        Lower is better
    }
    
    class SemanticSimilarity {
        Measures semantic preservation
        Range: 0-1 (higher is better)
    }
    
    class EditDistance {
        Levenshtein distance between texts
        Lower is better
    }
    
    class ModificationRate {
        Proportion of modified tokens
        Range: 0-1 (lower is better)
    }
```

Sources: [demo.py:45-51](), [demo_chinese.py:22-27]()

### Metric Descriptions

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| Attack Success Rate | Proportion of successful attacks | Higher means more effective attack |
| Fluency | Measures how natural the text reads | Higher means better quality text |
| Grammatical Errors | Number of grammatical mistakes | Lower means better quality text |
| Semantic Similarity | How well meaning is preserved | Higher means better preservation |
| Edit Distance | Character/word-level changes made | Lower means more subtle changes |
| Modification Rate | Proportion of words modified | Lower means more efficient attack |

Sources: [demo.py:45-51](), [demo_chinese.py:22-27]()

## Using Visualization and Analysis

To enable visualization during attack evaluation, set the `visualize` parameter to `True` when calling the `eval` method of `AttackEval`. This will display real-time visualizations of each attack attempt in the terminal.

```python
attack_eval = OpenAttack.AttackEval(
    attacker, 
    victim_model, 
    metrics=[
        OpenAttack.metric.Fluency(),
        OpenAttack.metric.GrammaticalErrors(),
        OpenAttack.metric.SemanticSimilarity(),
        OpenAttack.metric.EditDistance(),
        OpenAttack.metric.ModificationRate()
    ]
)
attack_eval.eval(dataset, visualize=True, progress_bar=True)
```

Sources: [demo.py:44-52](), [demo_chinese.py:21-28]()

### Custom Visualization

The visualization system can be customized by:
1. Selecting which metrics to include in the analysis
2. Using a custom stream writer instead of the default `print` function
3. Adjusting formatting parameters like key lengths and value lengths

```mermaid
flowchart LR
    subgraph "Customization Options"
        direction TB
        CustomMetrics["Custom Metrics"]
        CustomWriter["Custom Stream Writer"]
        CustomFormat["Custom Formatting"]
    end
    
    CustomMetrics --> AttackEval["AttackEval"]
    CustomWriter --> AttackEval
    CustomFormat --> AttackEval
    
    AttackEval --> Visualization["Visualization System"]
```

Sources: [OpenAttack/utils/visualizer.py:175-176]()

## Multilingual Support

OpenAttack's visualization system supports both English and Chinese texts. The visualization mechanism handles character width properly for both languages, ensuring correct alignment and display.

```mermaid
flowchart TD
    TextInput["Text Input"] --> LanguageDetection["Language Detection"]
    LanguageDetection --> CharWidthCalculation["Character Width Calculation"]
    CharWidthCalculation --> VisualAlignment["Visual Alignment"]
    VisualAlignment --> Output["Formatted Output"]
```

Sources: [OpenAttack/utils/visualizer.py:4-22](), [demo_chinese.py]()

## Integration with Attack Evaluation

The visualization and analysis system is tightly integrated with the `AttackEval` class, which orchestrates the entire attack evaluation process. Here's how visualization fits into the overall workflow:

```mermaid
sequenceDiagram
    participant User
    participant AttackEval
    participant Attacker
    participant Victim
    participant Metrics
    participant Visualizer
    
    User->>AttackEval: eval(dataset, visualize=True)
    loop For each sample
        AttackEval->>Victim: Predict original label
        AttackEval->>Attacker: Generate adversarial example
        Attacker->>Victim: Query model
        Victim-->>Attacker: Return predictions
        Attacker-->>AttackEval: Return results
        AttackEval->>Metrics: Calculate metrics
        Metrics-->>AttackEval: Return metric values
        AttackEval->>Visualizer: Display sample results
    end
    AttackEval->>Visualizer: Display summary results
    Visualizer-->>User: Show formatted results
```

Sources: [demo.py:44-52](), [OpenAttack/utils/visualizer.py]()

## Related Pages

For more information about the core evaluation system that generates the data being visualized, see [AttackEval System](#2.1).

For details about the metrics used in analysis, see [Metrics and Evaluation Measures](#2.4).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deployment.yaml](.github/workflows/deployment.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [OpenAttack/attackers/uat/__init__.py](OpenAttack/attackers/uat/__init__.py)
- [OpenAttack/version.py](OpenAttack/version.py)
- [OpenAttack/victim/classifiers/transformers.py](OpenAttack/victim/classifiers/transformers.py)
- [demo_deo.py](demo_deo.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-doc.txt](requirements-doc.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/run_test.py](test/run_test.py)
- [test/test_default_text_processor.py](test/test_default_text_processor.py)
- [test/test_meta_classifier.py](test/test_meta_classifier.py)

</details>



This guide provides information for developers who want to contribute to the OpenAttack framework. It covers setting up a development environment, understanding the project structure, implementing new components, testing your changes, and the process for submitting contributions.

For information about using OpenAttack, see [Overview](#1) and [Usage Examples](#5).

## Development Environment Setup

### Prerequisites

- Python 3.6 or higher
- Git

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/thunlp/OpenAttack.git
   cd OpenAttack
   ```

2. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

3. Install the package in development mode:
   ```bash
   python setup.py develop
   ```

The development requirements include standard dependencies plus additional tools for development:

| Development Tool | Purpose |
|------------------|---------|
| black | Code formatter |
| twine | Package publishing tool |
| language_tool_python | Grammar error checking |

Sources: [requirements-dev.txt](), [requirements.txt](), [setup.py:10-13]()

## Development Workflow

The typical development workflow for contributing to OpenAttack follows these steps:

```mermaid
graph TD
    Clone["Clone Repository"] --> InstallDev["Install Dev Dependencies"]
    InstallDev --> Develop["Implement Changes"]
    Develop --> RunTests["Run Unit Tests"]
    RunTests -- "Tests Pass" --> PR["Create Pull Request"]
    RunTests -- "Tests Fail" --> Develop
    PR --> Review["Code Review"]
    Review -- "Changes Requested" --> Develop
    Review -- "Approved" --> Merge["Merge to Repository"]
```

Sources: [.github/workflows/test.yaml](), [test/run_test.py]()

## Project Structure

OpenAttack is organized in a modular architecture that allows for easy extension of various components. The main package components are:

```mermaid
classDiagram
    class OpenAttack {
        Main Package
    }
    OpenAttack --> Attackers
    OpenAttack --> Victim
    OpenAttack --> TextProcess
    OpenAttack --> AttackEval
    OpenAttack --> DataManager
    
    class Attackers {
        +ClassificationAttacker
        +TextBuggerAttacker
        +PWWSAttacker
        +UATAttacker
        +etc...
    }
    
    class Victim {
        +Classifier
        +TransformersClassifier
        +etc...
    }
    
    class TextProcess {
        +Tokenizer
        +Substitution
        +Language Support
    }
    
    class AttackEval {
        +AttackEval
        +Metrics
    }
    
    class DataManager {
        +DataManager
    }
```

Sources: [OpenAttack/attackers/uat/__init__.py](), [OpenAttack/victim/classifiers/transformers.py]()

## Implementing New Components

### Creating a New Attacker

To implement a new attack method, you need to create a class that inherits from `ClassificationAttacker` and implements the required methods:

```mermaid
classDiagram
    ClassificationAttacker <|-- YourNewAttacker
    
    class ClassificationAttacker {
        +attack(victim, sentence, goal)
    }
    
    class YourNewAttacker {
        +TAGS
        +__init__(...)
        +attack(victim, sentence, goal)
    }
```

Key steps:

1. Create a new directory in `OpenAttack/attackers/` for your attacker
2. Implement the `attack()` method which takes a victim model, input sentence, and attack goal
3. Define the `TAGS` property to indicate what capabilities your attacker requires from victim models
4. Add proper documentation describing the attack method and its parameters

Example skeleton based on the UAT attacker:

```python
from ..classification import ClassificationAttacker, Classifier, ClassifierGoal
from ...text_process.tokenizer import Tokenizer, get_default_tokenizer
from ...utils import get_language, check_language, language_by_name
from ...tags import Tag

class YourNewAttacker(ClassificationAttacker):
    @property
    def TAGS(self):
        return { self.__lang_tag, Tag("get_pred", "victim") }

    def __init__(self, param1=default1, tokenizer=None, lang=None):
        """
        Your attacker documentation here.
        
        Args:
            param1: Description of parameter
            tokenizer: A tokenizer that will be used during the attack
            lang: The language used in attacker
        """
        # Initialize language tag and tokenizer
        if tokenizer is not None:
            self.__lang_tag = get_language([tokenizer])
        else:
            self.__lang_tag = language_by_name(lang)
            
        if tokenizer is None:
            tokenizer = get_default_tokenizer(self.__lang_tag)
        self.tokenizer = tokenizer
        
        # Initialize other parameters
        
    def attack(self, victim: Classifier, sentence: str, goal: ClassifierGoal):
        """
        Implement the attack logic here
        """
        # Your attack implementation
        # Return modified sentence if successful, None otherwise
```

Sources: [OpenAttack/attackers/uat/__init__.py:10-64]()

### Implementing a Custom Victim Model

To create a custom victim model (classifier that can be attacked), implement a class that inherits from `Classifier`:

```mermaid
classDiagram
    Classifier <|-- YourCustomClassifier
    
    class Classifier {
        +get_pred(input_)
        +get_prob(input_)
        +get_grad(input_, labels)
    }
    
    class YourCustomClassifier {
        +TAGS
        +__init__(...)
        +get_pred(input_)
        +get_prob(input_)
    }
```

Essential implementation requirements:

1. Implement at minimum `get_pred()` to return predictions for input sentences
2. Optionally implement `get_prob()` for probability outputs and `get_grad()` for gradient-based attacks
3. Define the `TAGS` property to indicate supported languages and capabilities

Example based on test implementation:

```python
import OpenAttack
import numpy as np

class YourCustomClassifier(OpenAttack.Classifier):
    def __init__(self):
        # Initialize your model
        pass
    
    @property
    def TAGS(self):
        # Define capabilities and language
        return {TAG_English}
    
    def get_pred(self, input_):
        # Input is a list of strings
        # Returns a numpy array of predictions
        return self.get_prob(input_).argmax(axis=1)
    
    def get_prob(self, input_):
        # Returns probability distribution over classes
        # Shape: [batch_size, num_classes]
        # Implementation depends on your model
        pass
```

Sources: [test/test_meta_classifier.py:5-17](), [OpenAttack/victim/classifiers/transformers.py:10-171]()

## Testing

OpenAttack uses Python's `unittest` framework for testing. Tests are located in the `test/` directory.

### Running Tests

To run all tests:

```bash
cd test
python run_test.py
```

To run a specific test file:

```bash
python run_test.py --file test_specific_file.py
```

Sources: [test/run_test.py:1-24]()

### Writing Tests

When adding new functionality, create corresponding tests:

1. Create a new file in the `test/` directory named `test_your_feature.py`
2. Write test cases that inherit from `unittest.TestCase`
3. Implement test methods that verify your component works correctly

Example test structure:

```python
import OpenAttack
import unittest

class TestYourFeature(unittest.TestCase):
    def test_basic_functionality(self):
        # Initialize your component
        component = YourComponent()
        
        # Test the functionality
        result = component.some_method("test input")
        
        # Assert expected results
        self.assertEqual(expected_output, result)
```

Sources: [test/test_meta_classifier.py:19-72](), [test/test_default_text_processor.py:1-41]()

## Continuous Integration

OpenAttack uses GitHub Actions for continuous integration and deployment:

```mermaid
graph TD
    Push["Push to master/dev"] --> RunTests["Run Tests"]
    PR["Pull Request"] --> RunTests
    RunTests -- "Fail" --> Notify["Notify Failure"]
    RunTests -- "Pass" --> Ready["Ready for Review/Merge"]
    
    Release["Create Release"] --> BuildPackage["Build Package"]
    BuildPackage --> PublishPyPI["Publish to PyPI"]
```

### Test Workflow

The test workflow runs automatically on pushes to master/dev branches and on pull requests:

1. Sets up Python environment
2. Installs OpenAttack and its dependencies
3. Runs all tests in the test directory

Sources: [.github/workflows/test.yaml:1-22]()

### Deployment Workflow

The deployment workflow runs when a new release is published:

1. Updates version number based on the release tag
2. Builds distribution packages
3. Publishes to PyPI

Sources: [.github/workflows/deployment.yaml:1-26](), [OpenAttack/version.py]()

## Versioning and Releases

OpenAttack follows semantic versioning. When contributing:

1. Don't modify the version in `OpenAttack/version.py` - it's updated automatically during releases
2. Tag releases with version numbers (e.g., `v0.2.0`)
3. Releases published on GitHub are automatically deployed to PyPI

Sources: [setup.py:3-5](), [.github/workflows/deployment.yaml:17-19]()

## Code Quality Guidelines

1. Format your code with Black before submitting PRs
2. Write clear docstrings for all classes and methods
3. Include proper type annotations
4. Make sure all tests pass before submitting your changes

## Troubleshooting

### Common Issues

1. **Installation Problems**:
   - Ensure you have compatible versions of dependencies (e.g., `torch>=1.5.1`, `transformers>=4.0.0`)
   - Try installing with `pip install -e .` if `setup.py develop` fails

2. **Test Failures**:
   - Verify you've installed all dependencies with `pip install -r requirements-dev.txt`
   - Check that you're running tests from the `test/` directory
   - Inspect error messages for specific issues

3. **Development Environment**:
   - For debugging, consider installing additional tools like `pytest` for more verbose test output
   - If working with language models, ensure you have sufficient disk space for model downloads

Sources: [requirements-dev.txt](), [requirements.txt]()