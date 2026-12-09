<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 9 Reference · fetched 2026-11-28 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides complete reference documentation for the MEND (Model Editing Networks using Gradient Decomposition) codebase. It covers the command-line interface, supported algorithms and experiments, configuration system, dependencies, and licensing information. For detailed explanations of individual algorithms, see [Model Editing Algorithms](#4). For configuration tutorials, see [Configuration System](#6).

## Command-Line Interface

The MEND framework uses a Hydra-based configuration system with the main entry point being the `run` module. All experiments are executed using the following pattern:

```bash
python -m run +alg=ALGORITHM +experiment=EXPERIMENT +model=MODEL [OVERRIDES...]
```

### Core Command Structure

```mermaid
graph LR
    A["python -m run"] --> B["+alg=ALGORITHM"]
    A --> C["+experiment=EXPERIMENT"] 
    A --> D["+model=MODEL"]
    A --> E["data.PARAM=VALUE"]
    A --> F["PARAM=VALUE"]
    
    B --> B1["mend"]
    B --> B2["efk"]
    B --> B3["enn"]
    B --> B4["ft"]
    
    C --> C1["gen"]
    C --> C2["fc"]
    C --> C3["qa"]
    
    D --> D1["distilgpt2"]
    D --> D2["gpt2"]
    D --> D3["bert-base"]
    D --> D4["bart-base"]
    
    E --> E1["data.wiki_webtext=False"]
    E --> E2["data.n_edits=5"]
    E --> E3["data.zsre_nq=False"]
```

**Command Line Interface Components**
Sources: [README.md:24-52]()

### Required Parameters

| Parameter | Description | Valid Values |
|-----------|-------------|--------------|
| `+alg` | Model editing algorithm | `mend`, `efk`, `enn`, `ft` |
| `+experiment` | Experimental setup | `gen`, `fc`, `qa` |
| `+model` | Base model configuration | See Model Reference below |

### Common Override Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `data.wiki_webtext` | Use WikiText/OpenWebText for locality | `True`, `False` |
| `data.zsre_nq` | Use zsRE/Natural Questions data | `True`, `False` |
| `data.n_edits` | Number of edits per batch | `1`, `5`, `10` |
| `batch_size` | Training batch size | `6`, `32`, `64` |
| `val_batch_size` | Validation batch size | `6`, `32`, `64` |

### Multi-Edit Configuration

For multi-edit experiments, configure batch sizing with the convention that `n_edits` examples are used for edits and the remaining batch elements for drawdown computation:

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
  data.n_edits=5 batch_size=6 val_batch_size=6
```

Sources: [README.md:45-52]()

## Algorithm Reference

### Supported Algorithms

```mermaid
graph TB
    subgraph "Algorithm_Implementations"
        A["mend"] --> A1["MendHparams"]
        A --> A2["MendRewriteExecutor"] 
        A --> A3["GradientTransform"]
        
        B["efk"] --> B1["EFKHparams"]
        B --> B2["OneShotLearner"]
        B --> B3["LSTM_Conditioner"]
        
        C["enn"] --> C1["ENNHparams"]
        C --> C2["FirstOrderMAML"]
        C --> C3["MetaLearning"]
        
        D["ft"] --> D1["FTHparams"]
        D --> D2["FineTuning"]
        D --> D3["LocalityRegularization"]
    end
    
    subgraph "Configuration_Files"
        E["config/alg/mend.yaml"]
        F["config/alg/efk.yaml"]
        G["config/alg/enn.yaml"]
        H["config/alg/ft.yaml"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Algorithm-to-Code Mapping**
Sources: [README.md:30-31]()

| Algorithm | Full Name | Implementation Approach |
|-----------|-----------|------------------------|
| `mend` | Model Editing Networks using Gradient Decomposition | Gradient transformation networks |
| `efk` | Editing Factual Knowledge | LSTM-conditioned one-shot learning |
| `enn` | Editable Neural Networks | First-order MAML approximation |
| `ft` | Fine-Tuning | Conservative editing with locality loss |

## Experiment Reference

### Experiment-Model Compatibility Matrix

```mermaid
graph TB
    subgraph "Experiments"
        A["gen<br/>Text Generation"]
        B["fc<br/>Fact Checking"] 
        C["qa<br/>Question Answering"]
    end
    
    subgraph "Compatible_Models"
        A --> A1["GPT-style models<br/>distilgpt2, gpt2, gpt2-large"]
        B --> B1["BERT models<br/>bert-base"]
        C --> C1["Seq2seq models<br/>bart-base, t5-small, t5-base"]
    end
    
    subgraph "Required_Data"
        A --> A2["WikiText, OpenWebText"]
        B --> B2["FEVER dataset"]
        C --> C2["zsRE, Natural Questions"]
    end
    
    subgraph "Config_Files"
        A --> A3["config/experiment/gen.yaml"]
        B --> B3["config/experiment/fc.yaml"] 
        C --> C3["config/experiment/qa.yaml"]
    end
```

**Experiment Compatibility and Requirements**
Sources: [README.md:32-36]()

| Experiment | Description | Compatible Models | Required Data |
|------------|-------------|-------------------|---------------|
| `gen` | Text generation editing | GPT-style models only | WikiText, OpenWebText |
| `fc` | FEVER fact checking | BERT models only | FEVER dataset, pre-trained BERT |
| `qa` | zsRE question answering | Seq2seq models only | zsRE, Natural Questions, pre-trained BART |

## Model Reference

### Available Model Configurations

| Model ID | Architecture | Description | Compatible Experiments |
|----------|-------------|-------------|----------------------|
| `distilgpt2` | GPT | Distilled GPT-2 | `gen` |
| `gpt2` | GPT | Standard GPT-2 | `gen` |
| `gpt2-large` | GPT | Large GPT-2 | `gen` |
| `bert-base` | BERT | BERT base model | `fc` |
| `bart-base` | BART | BART base model | `qa` |
| `t5-small` | T5 | T5 small model | `qa` |
| `t5-base` | T5 | T5 base model | `qa` |

### Model-Specific Data Overrides

Certain models require specific data configuration overrides to prevent using training data in locality evaluation:

| Model | Required Override | Reason |
|-------|------------------|---------|
| `distilgpt2` | `data.wiki_webtext=False` | Model was fine-tuned on WikiText |
| `bart-base` | `data.zsre_nq=False` | Prevent training data in evaluation |

Sources: [README.md:38-43]()

## Dependencies Reference

### Core Dependencies

```mermaid
graph TB
    subgraph "Configuration_System"
        A["hydra-core"] --> A1["Hierarchical configuration"]
        A --> A2["Parameter overrides"]
        A --> A3["Multi-run experiments"]
    end
    
    subgraph "Deep_Learning_Stack"
        B["torch"] --> B1["Model training"]
        B --> B2["Gradient computation"]
        B --> B3["Parameter updates"]
        
        C["higher"] --> C1["Functional models"]
        C --> C2["In-place editing"]
        C --> C3["Custom fork"]
        
        D["transformers"] --> D1["Pre-trained models"]
        D --> D2["Tokenizers"]
        D --> D3["Custom fork"]
    end
    
    subgraph "NLP_Processing"
        E["allennlp"] --> E1["NLP utilities"]
        E --> E2["Text processing"]
        
        F["spacy"] --> F1["Language processing"]
        F --> F2["Tokenization"]
        
        G["click==7.1.2"] --> G1["CLI interface"]
        G --> G2["Version pinned"]
    end
    
    subgraph "Data_Management"
        H["datasets"] --> H1["Data loading"]
        H --> H2["Preprocessing"]
        
        I["jsonlines"] --> I1["Data format"]
        I --> I2["File I/O"]
        
        J["numpy"] --> J1["Numerical computing"]
        J --> J2["Array operations"]
    end
    
    subgraph "Experiment_Tracking"
        K["wandb"] --> K1["Experiment logging"]
        K --> K2["Metric tracking"]
        K --> K3["Visualization"]
    end
```

**Dependency Architecture and Usage**
Sources: [requirements.txt:1-11]()

### Detailed Dependency Breakdown

| Package | Version Constraint | Purpose | Notes |
|---------|-------------------|---------|-------|
| `hydra-core` | Latest | Configuration management | Hierarchical configs, CLI overrides |
| `torch` | Latest | Deep learning framework | Model training, gradient computation |
| `numpy` | Latest | Numerical computing | Array operations, mathematical functions |
| `click` | `==7.1.2` | Command-line interface | Pinned due to spacy compatibility |
| `spacy` | Latest | Natural language processing | Text processing, tokenization |
| `allennlp` | Latest | NLP library | Advanced NLP utilities |
| `higher` | Custom fork | Functional model support | In-place editing capabilities |
| `transformers` | Custom fork | Pre-trained models | Gradient disabling for some models |
| `datasets` | Latest | Data loading | Hugging Face datasets integration |
| `jsonlines` | Latest | Data format | JSON Lines file handling |
| `wandb` | Latest | Experiment tracking | Logging, visualization, monitoring |

### Custom Dependency Forks

Two dependencies use custom forks with specific modifications:

| Package | Fork URL | Modifications |
|---------|----------|---------------|
| `higher` | `git+https://github.com/eric-mitchell/higher@master` | In-place functional models |
| `transformers` | `git+https://github.com/eric-mitchell/transformers@master` | Gradient disabling for some models |

Sources: [requirements.txt:7-8]()

## Configuration File Structure

```mermaid
graph TB
    subgraph "config_directory"
        A["config.yaml<br/>Root configuration"]
        
        B["config/alg/<br/>Algorithm configs"]
        C["config/model/<br/>Model configs"]
        D["config/experiment/<br/>Experiment configs"]
        
        B --> B1["mend.yaml"]
        B --> B2["efk.yaml"]
        B --> B3["enn.yaml"]
        B --> B4["ft.yaml"]
        
        C --> C1["distilgpt2.yaml"]
        C --> C2["gpt2.yaml"]
        C --> C3["bert-base.yaml"]
        C --> C4["bart-base.yaml"]
        C --> C5["t5-small.yaml"]
        C --> C6["t5-base.yaml"]
        
        D --> D1["gen.yaml"]
        D --> D2["fc.yaml"]
        D --> D3["qa.yaml"]
    end
```

**Configuration File Hierarchy**
Sources: [README.md:35]()

## License

The MEND codebase is released under the MIT License, which permits free use, modification, and distribution.

### License Terms

**Copyright (c) 2022 Eric Anthony Mitchell**

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

### Warranty Disclaimer

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Sources: [LICENSE:1-21]()

## Citation Information

If using this code or the associated research, use the following citation:

```bibtex
@inproceedings{mitchell2022fast,
    title={Fast Model Editing at Scale},
    author={Eric Mitchell and Charles Lin and Antoine Bosselut and Chelsea Finn and Christopher D Manning},
    booktitle={International Conference on Learning Representations},
    year={2022},
    url={https://openreview.net/pdf?id=0DcZxeWfOPt}
}
```

Sources: [README.md:57-63]()

## Support and Contact

For issues with the code, contact: `eric.mitchell@cs.stanford.edu`

Sources: [README.md:3]()

---

