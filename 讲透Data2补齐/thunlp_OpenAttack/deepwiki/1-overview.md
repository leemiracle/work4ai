<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenAttack · page 1 Overview · fetched 2026-11-22 -->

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

