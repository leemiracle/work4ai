<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 2 D2L Library Architecture · fetched 2026-11-19 -->

# D2L Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_natural-language-processing-applications/finetuning-bert.md](chapter_natural-language-processing-applications/finetuning-bert.md)
- [chapter_natural-language-processing-applications/index.md](chapter_natural-language-processing-applications/index.md)
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md](chapter_natural-language-processing-applications/natural-language-inference-bert.md)
- [chapter_natural-language-processing-pretraining/bert-dataset.md](chapter_natural-language-processing-pretraining/bert-dataset.md)
- [chapter_natural-language-processing-pretraining/bert-pretraining.md](chapter_natural-language-processing-pretraining/bert-pretraining.md)
- [chapter_natural-language-processing-pretraining/bert.md](chapter_natural-language-processing-pretraining/bert.md)
- [chapter_natural-language-processing-pretraining/index.md](chapter_natural-language-processing-pretraining/index.md)
- [chapter_preface/index.md](chapter_preface/index.md)
- [chapter_recurrent-modern/seq2seq.md](chapter_recurrent-modern/seq2seq.md)
- [chapter_recurrent-neural-networks/rnn-scratch.md](chapter_recurrent-neural-networks/rnn-scratch.md)
- [d2l/jax.py](d2l/jax.py)
- [d2l/mxnet.py](d2l/mxnet.py)
- [d2l/tensorflow.py](d2l/tensorflow.py)
- [d2l/torch.py](d2l/torch.py)

</details>



The D2L (Dive into Deep Learning) library provides a consistent API for implementing and training deep learning models across multiple frameworks. It serves as the foundation for all code examples in the "Dive into Deep Learning" book and is designed with a focus on clarity, consistency, and educational value. The library enables users to run the same code with minimal changes across PyTorch, MXNet, TensorFlow, and JAX.

For information about the build system used to generate the book itself, see [Build System](#1.2).

## Core Architecture Overview

The D2L library follows an object-oriented design pattern centered around several key base classes that form the foundation of the entire codebase. These classes provide a consistent interface across different frameworks while abstracting away framework-specific implementation details.

```mermaid
classDiagram
    class HyperParameters {
        +save_hyperparameters()
    }
    
    class ProgressBoard {
        +draw()
    }
    
    class Module {
        +forward()
        +loss()
        +training_step()
        +validation_step()
        +configure_optimizers()
        +plot()
    }
    
    class DataModule {
        +get_dataloader()
        +train_dataloader()
        +val_dataloader()
    }
    
    class Trainer {
        +prepare_data()
        +prepare_model()
        +fit()
        +fit_epoch()
    }
    
    HyperParameters <|-- Module
    HyperParameters <|-- DataModule
    HyperParameters <|-- Trainer
    HyperParameters <|-- ProgressBoard
    Module *-- ProgressBoard
```

The diagram above shows the key base classes and their relationships. The core architectural components are:

1. **HyperParameters**: Base class that provides functionality to store and manage hyperparameters
2. **Module**: Base model class that extends the native framework module (like `nn.Module` in PyTorch)
3. **DataModule**: Encapsulates dataset loading and preprocessing
4. **Trainer**: Handles training loop and model evaluation
5. **ProgressBoard**: Provides visualization tools for monitoring training progress

Sources: [d2l/torch.py:101-433](), [d2l/mxnet.py:94-253](), [d2l/tensorflow.py:89-312](), [d2l/jax.py:109-254]()

## Framework Support and Abstraction

The D2L library achieves multi-framework support through framework-specific implementations of the core classes, while maintaining consistent APIs across frameworks.

```mermaid
flowchart TD
    subgraph "Framework-Specific Implementation"
        PT["PyTorch Implementation\n(d2l.torch)"]
        MX["MXNet Implementation\n(d2l.mxnet)"]
        TF["TensorFlow Implementation\n(d2l.tensorflow)"]
        JX["JAX Implementation\n(d2l.jax)"]
    end
    
    subgraph "Base Abstractions"
        HP["HyperParameters"]
        MOD["Module"]
        DM["DataModule"]
        TR["Trainer"]
    end
    
    subgraph "User Models & Applications"
        LR["LinearRegression"]
        CNN["CNNs (LeNet, ResNet)"]
        RNN["RNNs & Transformers"]
        NLP["BERT & NLP Models"]
    end
    
    HP --> MOD & DM & TR
    MOD & DM & TR --> LR & CNN & RNN & NLP
    PT & MX & TF & JX --> HP
```

Each framework has its own implementation file:
- `d2l/torch.py` for PyTorch
- `d2l/mxnet.py` for MXNet
- `d2l/tensorflow.py` for TensorFlow
- `d2l/jax.py` for JAX

These files implement the same core abstractions with framework-specific code, allowing users to switch frameworks by simply changing their import statement.

Sources: [d2l/torch.py:1-40](), [d2l/mxnet.py:1-42](), [d2l/tensorflow.py:1-37](), [d2l/jax.py:1-41]()

## HyperParameters Base Class

The `HyperParameters` class serves as the foundation for all major components in the D2L library. It provides a mechanism to automatically save function arguments as class attributes, simplifying initialization and improving code readability.

```python
class HyperParameters:
    """The base class of hyperparameters."""
    def save_hyperparameters(self, ignore=[]):
        """Save function arguments into class attributes."""
        frame = inspect.currentframe().f_back
        _, _, _, local_vars = inspect.getargvalues(frame)
        self.hparams = {k:v for k, v in local_vars.items()
                        if k not in set(ignore+['self']) and not k.startswith('_')}
        for k, v in self.hparams.items():
            setattr(self, k, v)
```

This class allows derived classes to automatically capture initialization parameters as attributes. The implementation uses Python's introspection capabilities through the `inspect` module to access the calling function's local variables.

Sources: [d2l/torch.py:109-124](), [d2l/mxnet.py:102-117](), [d2l/tensorflow.py:97-112](), [d2l/jax.py:117-132]()

## Module Implementation

The `Module` class is a central component of the D2L library architecture, extending the native module class from each framework (e.g., `nn.Module` in PyTorch) and adding functionality specific to the D2L library.

```mermaid
classDiagram
    class Module {
        +forward(X): output
        +loss(y_hat, y): loss
        +training_step(batch): loss
        +validation_step(batch): void
        +configure_optimizers(): optimizer
        +plot(key, value, train): void
    }
    
    class Classifier {
        +accuracy(Y_hat, Y): accuracy
        +validation_step(batch): void
    }
    
    class LinearRegression {
        +forward(X): output
        +loss(y_hat, y): loss
        +configure_optimizers(): optimizer
    }
    
    class SoftmaxRegression {
        +forward(X): output
    }
    
    class LeNet {
        +layer_summary(X_shape): void
    }
    
    Module <|-- Classifier
    Classifier <|-- SoftmaxRegression
    Module <|-- LinearRegression
    Classifier <|-- LeNet
```

Key features of the `Module` class:

1. **Common Interface**: Provides a consistent interface for model definition, forward propagation, loss calculation, and optimization
2. **Training Support**: Implements `training_step` and `validation_step` for integration with the `Trainer` class
3. **Visualization**: Each module has a `ProgressBoard` for monitoring training metrics
4. **Framework Independence**: The implementation adapts to different frameworks while maintaining a consistent API

Sources: [d2l/torch.py:179-232](), [d2l/mxnet.py:172-239](), [d2l/tensorflow.py:167-218](), [d2l/jax.py:187-252]()

## DataModule Implementation

The `DataModule` class provides a unified interface for data loading and preprocessing across different datasets and frameworks.

```mermaid
classDiagram
    class DataModule {
        +get_dataloader(train): dataloader
        +train_dataloader(): dataloader
        +val_dataloader(): dataloader
        +get_tensorloader(tensors, train, indices): dataloader
    }
    
    class FashionMNIST {
        +text_labels(indices): labels
        +visualize(batch, nrows, ncols, labels): void
    }
    
    class TimeMachine {
        +_download(): raw_text
        +_preprocess(text): text
        +_tokenize(text): tokens
        +build(raw_text, vocab): corpus, vocab
    }
    
    class SyntheticRegressionData {
        +get_dataloader(train): dataloader
    }
    
    DataModule <|-- FashionMNIST
    DataModule <|-- TimeMachine
    DataModule <|-- SyntheticRegressionData
```

Key aspects of the `DataModule` class:

1. **Consistent Interface**: Provides standard methods for getting train and validation dataloaders
2. **Framework Adaptation**: Implementation details adjust to different frameworks (e.g., PyTorch's `DataLoader` vs TensorFlow's `tf.data.Dataset`)
3. **Common Patterns**: Implements common data loading patterns like tensor loading with slicing support
4. **Extensibility**: Easily extended for different dataset types through inheritance

Sources: [d2l/torch.py:234-255](), [d2l/mxnet.py:253-274](), [d2l/tensorflow.py:220-241](), [d2l/jax.py:254-278]()

## Trainer Implementation

The `Trainer` class handles the training loop, including forward and backward passes, parameter updates, and metric logging.

```mermaid
flowchart TB
    subgraph "Trainer"
        A["prepare_data(data)"] --> B["prepare_model(model)"]
        B --> C["configure_optimizers()"]
        C --> D["Training Loop"]
        D --> E["fit_epoch()"]
        E --> F["Model & Dataloader Interaction"]
        F --> G["Gradient Calculation"]
        G --> H["Parameter Updates"]
        H --> I["Metric Logging"]
        I --> |"next epoch"| E
    end
    
    subgraph "Integration Points"
        M["model.training_step()"]
        N["model.validation_step()"]
        O["model.plot()"]
    end
    
    F --> M
    F --> N
    I --> O
```

The `Trainer` class provides:

1. **Unified Training Loop**: Consistent training procedure across frameworks
2. **Device Management**: Handles model placement on CPU/GPU
3. **Gradient Clipping**: Built-in support for gradient clipping to prevent exploding gradients
4. **Progress Tracking**: Integration with the model's `ProgressBoard` to visualize training progress

Sources: [d2l/torch.py:257-341](), [d2l/mxnet.py:276-360](), [d2l/tensorflow.py:243-308](), [d2l/jax.py:280-345]()

## Model Implementations

The D2L library includes implementations of various deep learning models, ranging from simple linear regression to complex architectures like BERT. These implementations follow a consistent pattern using the core base classes.

```mermaid
flowchart TB
    subgraph "Basic Models"
        LR["LinearRegression"]
        SR["SoftmaxRegression"]
    end
    
    subgraph "CNN Models"
        LENET["LeNet"]
        RES["Residual (ResNet Block)"]
    end
    
    subgraph "RNN Models"
        RNNS["RNNScratch"]
        GRU["GRU"]
        SEQ2SEQ["Seq2SeqEncoder/Decoder"]
    end
    
    subgraph "NLP Models"
        BERT["BERTModel"]
        BERTVOCAB["BERTVocab"]
        BERTENC["BERTEncoder"]
    end
    
    MOD["Module"] --> LR & SR & LENET & RNNS & BERT
    CLS["Classifier"] --> SR & LENET
```

Key model implementations include:

1. **Basic Models**: Linear regression, softmax regression
2. **Computer Vision Models**: LeNet, ResNet, and other CNN architectures
3. **Sequence Models**: RNN implementations (from scratch and using built-in layers)
4. **NLP Models**: BERT and related components for natural language processing

Each model is implemented using the base classes, ensuring consistency in training and usage patterns.

Sources: [d2l/torch.py:362-808](), [d2l/mxnet.py:361-746](), [d2l/tensorflow.py:310-595](), [chapter_natural-language-processing-pretraining/bert.md:187-267]()

## Training Pattern

The D2L library uses a consistent training pattern across all models and frameworks, as illustrated below:

```mermaid
sequenceDiagram
    participant User
    participant Trainer
    participant Model
    participant DataModule
    participant Optimizer
    
    User->>DataModule: Create data module
    User->>Model: Create model
    User->>Trainer: Create trainer
    User->>Trainer: fit(model, data)
    
    Trainer->>DataModule: prepare_data()
    DataModule-->>Trainer: train_dataloader, val_dataloader
    
    Trainer->>Model: prepare_model()
    Model-->>Trainer: Ready for training
    
    Trainer->>Model: configure_optimizers()
    Model-->>Trainer: optimizer
    
    loop For each epoch
        Trainer->>Trainer: fit_epoch()
        
        loop For each batch in train_dataloader
            Trainer->>Model: training_step(batch)
            Model-->>Trainer: loss
            Trainer->>Optimizer: Update parameters
        end
        
        loop For each batch in val_dataloader
            Trainer->>Model: validation_step(batch)
        end
    end
```

This consistent pattern makes it easy to switch between different models and frameworks while maintaining the same training code.

Sources: [d2l/torch.py:277-312](), [d2l/mxnet.py:296-327](), [d2l/tensorflow.py:280-296](), [d2l/jax.py:300-338]()

## Framework-Specific Adaptations

While the D2L library provides a consistent API across frameworks, there are framework-specific adaptations in the implementation details.

| Feature | PyTorch | MXNet | TensorFlow | JAX |
|---------|---------|-------|------------|-----|
| **Module Base Class** | `nn.Module` | `nn.Block` | `tf.keras.Model` | `nn.Module` |
| **Dataloader** | `torch.utils.data.DataLoader` | `gluon.data.DataLoader` | `tf.data.Dataset` | `tfds.as_numpy` |
| **Autograd** | `torch.autograd` | `mxnet.autograd` | `tf.GradientTape` | `jax.value_and_grad` |
| **Device Management** | `torch.device` | `mxnet.context` | `tf.device` | JAX devices |

These adaptations ensure that the core functionality works consistently across frameworks while leveraging each framework's native capabilities.

Sources: [d2l/torch.py:1-40](), [d2l/mxnet.py:1-42](), [d2l/tensorflow.py:1-37](), [d2l/jax.py:1-41]()

## Integration with Natural Language Processing Models

The D2L library includes extensive support for natural language processing models, particularly BERT and related architectures. These components integrate with the core architecture while providing specialized functionality for NLP tasks.

```mermaid
classDiagram
    class BERTEncoder {
        +forward(tokens, segments, valid_lens): outputs
    }
    
    class BERTModel {
        +forward(tokens, segments, valid_lens, pred_positions): encoded_X, mlm_Y_hat, nsp_Y_hat
    }
    
    class Seq2SeqEncoder {
        +forward(X): outputs, state
    }
    
    class Seq2SeqDecoder {
        +init_state(enc_outputs): state
        +forward(X, state): output, state
    }
    
    class EncoderDecoder {
        +forward(enc_X, dec_X): outputs
    }
    
    Module <|-- BERTEncoder
    Module <|-- BERTModel
    Module <|-- Seq2SeqEncoder
    Module <|-- Seq2SeqDecoder
    Module <|-- EncoderDecoder
    
    EncoderDecoder o-- Seq2SeqEncoder
    EncoderDecoder o-- Seq2SeqDecoder
```

Key NLP components include:

1. **BERT Models**: Implementations of BERT encoders and the full BERT model
2. **Sequence-to-Sequence Models**: Encoder-decoder architectures for tasks like machine translation
3. **Tokenization and Embedding**: Support for processing and embedding text tokens
4. **Fine-tuning Infrastructure**: Components for fine-tuning pretrained models on downstream tasks

These components follow the same design patterns as the core library, ensuring consistency across different model types.

Sources: [chapter_natural-language-processing-pretraining/bert.md:186-500](), [chapter_recurrent-modern/seq2seq.md:194-304](), [chapter_natural-language-processing-applications/finetuning-bert.md:45-179]()

## Utility Functions and Tools

The D2L library includes various utility functions and tools to support model development, training, and visualization.

```mermaid
flowchart TD
    subgraph "Visualization Tools"
        PB["ProgressBoard"]
        PLOT["plot()"]
        SHOW["show_images()"]
    end
    
    subgraph "Tensor Operations"
        CORR["corr2d()"]
        RED["reduce_mean()"]
        MAT["matmul()"]
    end
    
    subgraph "Device Management"
        CPU["cpu()"]
        GPU["gpu()"]
        TRY["try_gpu()"]
        ALL["try_all_gpus()"]
    end
    
    subgraph "Training Helpers"
        CLIP["clip_gradients()"]
        SGD["SGD Optimizer"]
        INIT["init_seq2seq()"]
    end
    
    D2L["d2l Module"] --> PB & PLOT & SHOW & CORR & RED & MAT & CPU & GPU & TRY & ALL & CLIP & SGD & INIT
```

These utilities provide:

1. **Visualization Support**: Tools for plotting and displaying images and training metrics
2. **Common Operations**: Implementations of common tensor operations with a consistent API
3. **Device Management**: Functions for working with CPUs and GPUs
4. **Training Utilities**: Helpers for gradient clipping, initialization, and optimization

These utilities are designed to work consistently across different frameworks, providing a unified experience regardless of the underlying implementation.

Sources: [d2l/torch.py:50-99](), [d2l/mxnet.py:43-93](), [d2l/tensorflow.py:38-88](), [d2l/jax.py:58-108]()

## Conclusion

The D2L library architecture provides a unified framework for implementing, training, and evaluating deep learning models across multiple frameworks. Its object-oriented design, based on key abstractions like `HyperParameters`, `Module`, `DataModule`, and `Trainer`, ensures consistency while allowing for framework-specific optimizations.

This architecture supports a wide range of models, from basic linear regression to state-of-the-art BERT models for natural language processing. The consistent training pattern and unified API make it easy to switch between frameworks and experiment with different models, making the library an excellent tool for both learning and research.

The D2L library demonstrates how abstraction and careful design can create a unified interface across different deep learning frameworks, allowing users to focus on the concepts and models rather than framework-specific details.

---

