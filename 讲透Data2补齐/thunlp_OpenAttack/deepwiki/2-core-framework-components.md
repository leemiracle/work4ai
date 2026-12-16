<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenAttack · page 2 Core Framework Components · fetched 2026-11-22 -->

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

