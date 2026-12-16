<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenAttack · page 5 Usage Examples · fetched 2026-11-22 -->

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

