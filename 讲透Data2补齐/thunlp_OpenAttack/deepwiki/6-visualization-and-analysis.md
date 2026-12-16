<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenAttack · page 6 Visualization and Analysis · fetched 2026-11-22 -->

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

