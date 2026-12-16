<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenAttack · page 3 Attack Strategies · fetched 2026-11-22 -->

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

