<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 6 Training System · fetched 2026-11-17 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/training/__init__.py](chainer/training/__init__.py)
- [chainer/training/updater.py](chainer/training/updater.py)
- [examples/cifar/train_cifar_custom_loop.py](examples/cifar/train_cifar_custom_loop.py)
- [examples/imagenet/compute_mean.py](examples/imagenet/compute_mean.py)
- [examples/imagenet/train_imagenet.py](examples/imagenet/train_imagenet.py)
- [examples/mnist/train_mnist.py](examples/mnist/train_mnist.py)
- [examples/mnist/train_mnist_custom_loop.py](examples/mnist/train_mnist_custom_loop.py)
- [examples/mnist/train_mnist_data_parallel.py](examples/mnist/train_mnist_data_parallel.py)
- [examples/mnist/train_mnist_model_parallel.py](examples/mnist/train_mnist_model_parallel.py)
- [examples/modelzoo/download_mean_file.py](examples/modelzoo/download_mean_file.py)
- [examples/modelzoo/download_model.py](examples/modelzoo/download_model.py)
- [examples/modelzoo/evaluate_caffe_net.py](examples/modelzoo/evaluate_caffe_net.py)
- [examples/ptb/gentxt.py](examples/ptb/gentxt.py)
- [examples/ptb/train_ptb.py](examples/ptb/train_ptb.py)
- [examples/ptb/train_ptb_custom_loop.py](examples/ptb/train_ptb_custom_loop.py)
- [examples/sentiment/download.py](examples/sentiment/download.py)
- [examples/sentiment/train_sentiment.py](examples/sentiment/train_sentiment.py)
- [examples/word2vec/search.py](examples/word2vec/search.py)
- [examples/word2vec/train_word2vec.py](examples/word2vec/train_word2vec.py)

</details>



The Chainer Training System provides a framework for structuring and organizing the neural network training process. It offers a flexible, modular approach for defining training loops, parameter updates, and evaluation procedures while providing hooks for customizing training behavior. This page describes the key components of Chainer's training system and how they interact to facilitate efficient model training.

For information about core components like Variable, Function, and Link, see [Core Components](#2). For details about specific optimization algorithms, see [Optimizers](#2.4).

## Architecture Overview

The training system in Chainer is designed around a few central abstractions that work together to provide a complete training workflow.

```mermaid
graph TD
    subgraph "Key Components"
        A["Trainer"] --> B["Updater"]
        B --> C["Iterator"]
        B --> D["Optimizer"]
        A --> E["Extensions"]
    end
    
    subgraph "Extension Types"
        E --> E1["Evaluator"]
        E --> E2["LogReport"]
        E --> E3["PrintReport"]
        E --> E4["ProgressBar"]
        E --> E5["Snapshot"]
        E --> E6["PlotReport"]
    end
    
    C -->|"provides data"| B
    D -->|"updates model"| M["Model"]
    B -->|"computes gradients"| M
    E1 -->|"evaluates"| M
    E5 -->|"saves"| M
    E5 -->|"saves"| D
```

**Training System Architecture**

Sources: [examples/mnist/train_mnist.py:86-89](). [examples/mnist/train_mnist.py:92-106](). [examples/mnist/train_mnist.py:110-120]().

## Core Components

### Trainer

The `Trainer` class is the central coordinator of the training process. It manages the training loop, triggers extension executions, and handles the overall flow of training. 

```python
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)
```

The `Trainer` constructor takes three key arguments:
- An `Updater` instance that defines how model parameters are updated
- A trigger specifying when to stop training, typically `(n_epochs, 'epoch')`  
- An output directory for storing results

The trainer's primary method is `run()`, which executes the training process until completion or until a stop trigger is activated.

Sources: [examples/mnist/train_mnist.py:89](). [examples/imagenet/train_imagenet.py:154](). [examples/word2vec/train_word2vec.py:265]().

### Updater

The `Updater` is responsible for updating model parameters using training data. Chainer provides two standard updater implementations:

1. **StandardUpdater**: For training on a single device
2. **ParallelUpdater**: For data-parallel training across multiple devices

The updater handles the following tasks:
- Retrieving mini-batches from the iterator
- Computing gradients on the mini-batch
- Applying the optimizer to update model parameters
- Managing the iteration state

```python
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
```

For specialized training scenarios, custom updaters can be created by inheriting from the base `Updater` class. For example, the `BPTTUpdater` in the PTB example implements truncated backpropagation through time for recurrent neural networks.

Sources: [examples/mnist/train_mnist.py:86-88](). [examples/ptb/train_ptb.py:141-172](). [examples/mnist/train_mnist_data_parallel.py:71-76]().

### Iterators

Iterators provide the training and validation data in mini-batches. They manage the dataset traversal, randomization, and batching. Common iterators include:

- `SerialIterator`: A basic iterator that provides data sequentially in mini-batches
- `MultiprocessIterator`: An iterator that loads data using multiple processes
- `DaliIterator`: A specialized iterator for efficient GPU-accelerated data loading

Iterators have two important flags:
- `repeat`: Whether to repeat the dataset after one epoch is complete
- `shuffle`: Whether to shuffle the dataset

```python
train_iter = chainer.iterators.SerialIterator(train, args.batchsize)
test_iter = chainer.iterators.SerialIterator(test, args.batchsize,
                                           repeat=False, shuffle=False)
```

Sources: [examples/mnist/train_mnist.py:82-84](). [examples/word2vec/train_word2vec.py:257-258](). [examples/imagenet/train_imagenet.py:130-131]().

## Extension System

```mermaid
graph TB
    A["Trainer"] --> B["trigger system"]
    A --> C["priority system"]
    
    subgraph "Extensions"
        D["Evaluator"]
        E["LogReport"]
        F["PrintReport"]
        G["ProgressBar"]
        H["Snapshot"]
        I["PlotReport"]
        J["DumpGraph"]
    end
    
    B -->|"when to call"| D
    B -->|"when to call"| E
    B -->|"when to call"| F
    B -->|"when to call"| G
    B -->|"when to call"| H
    B -->|"when to call"| I
    B -->|"when to call"| J
    
    C -->|"execution order"| D
    C -->|"execution order"| E
    C -->|"execution order"| F
    C -->|"execution order"| G
    C -->|"execution order"| H
    C -->|"execution order"| I
    C -->|"execution order"| J
    
    K["Reporter"] -->|"collects data"| E
    E -->|"provides data"| F
    E -->|"provides data"| I
```

**Extension System Architecture**

Sources: [examples/mnist/train_mnist.py:92-134](). [examples/imagenet/train_imagenet.py:162-178]().

Extensions are components that add functionality to the training process without affecting the core update logic. They are called at specific points during training, determined by their trigger patterns. Common extensions include:

### Evaluator

Evaluates the model on a validation dataset:

```python
trainer.extend(extensions.Evaluator(test_iter, model, device=device))
```

This extension runs the model on validation data and reports metrics like accuracy and loss.

Sources: [examples/mnist/train_mnist.py:92-93](). [examples/word2vec/train_word2vec.py:267-268]().

### LogReport

Collects and stores training metrics:

```python
trainer.extend(extensions.LogReport())
```

LogReport aggregates metrics such as loss and accuracy from both training and validation.

Sources: [examples/mnist/train_mnist.py:110](). [examples/word2vec/train_word2vec.py:269]().

### PrintReport

Prints selected metrics to the console:

```python
trainer.extend(extensions.PrintReport(
    ['epoch', 'main/loss', 'validation/main/loss',
     'main/accuracy', 'validation/main/accuracy', 'elapsed_time']))
```

This extension formats and displays metrics in a tabular format.

Sources: [examples/mnist/train_mnist.py:128-131](). [examples/word2vec/train_word2vec.py:270-271]().

### ProgressBar

Displays a progress bar during training:

```python
trainer.extend(extensions.ProgressBar())
```

Shows the progress of the current epoch or iteration.

Sources: [examples/mnist/train_mnist.py:134](). [examples/word2vec/train_word2vec.py:272]().

### Snapshot

Saves model and optimizer state:

```python
trainer.extend(extensions.snapshot(), trigger=(args.epoch, 'epoch'))
```

Takes snapshots of the current state, enabling resumption of training and model deployment.

Sources: [examples/mnist/train_mnist.py:106-107](). [examples/imagenet/train_imagenet.py:167-169]().

### Visualization Extensions

Chainer includes several extensions for visualizing training progress:

- **PlotReport**: Generates plots of training metrics
- **DumpGraph**: Visualizes the computational graph

```python
trainer.extend(
    extensions.PlotReport(['main/loss', 'validation/main/loss'],
                          'epoch', file_name='loss.png'))
```

Sources: [examples/mnist/train_mnist.py:113-121](). [examples/imagenet/train_imagenet.py:166]().

## Training Workflow

The typical workflow for training a model with Chainer's training system follows these steps:

```mermaid
sequenceDiagram
    participant U as User Code
    participant T as Trainer
    participant Up as Updater
    participant O as Optimizer
    participant M as Model
    participant E as Extensions
    
    U->>M: Define model architecture
    U->>O: Create optimizer
    U->>O: Setup optimizer with model
    U->>Up: Create updater with iterator and optimizer
    U->>T: Create trainer with updater
    U->>E: Register extensions with trainer
    U->>T: Start training with run()
    
    loop For each iteration
        T->>Up: Update model parameters
        Up->>M: Forward pass (compute loss)
        M-->>Up: Return loss
        Up->>M: Backward pass (compute gradients)
        Up->>O: Update parameters with gradients
        T->>E: Execute extensions (based on triggers)
    end
```

**Typical Training Workflow**

Sources: [examples/mnist/train_mnist.py:32-143](). [examples/imagenet/train_imagenet.py:148-183]().

### Basic Training Example

Here's a minimal example of setting up training for an MNIST classifier:

```python
# Set up a model
model = L.Classifier(MLP(args.unit, 10))
model.to_device(device)

# Set up an optimizer
optimizer = chainer.optimizers.Adam()
optimizer.setup(model)

# Create iterators for dataset
train_iter = chainer.iterators.SerialIterator(train, args.batchsize)
test_iter = chainer.iterators.SerialIterator(test, args.batchsize,
                                            repeat=False, shuffle=False)

# Set up a trainer
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)

# Add extensions for evaluation, logging, etc.
trainer.extend(extensions.Evaluator(test_iter, model, device=device))
trainer.extend(extensions.LogReport())
trainer.extend(extensions.PrintReport(
    ['epoch', 'main/loss', 'validation/main/loss',
     'main/accuracy', 'validation/main/accuracy', 'elapsed_time']))
trainer.extend(extensions.ProgressBar())

# Start training
trainer.run()
```

Sources: [examples/mnist/train_mnist.py:71-143]().

## Advanced Training Configurations

### Custom Updaters

For specialized training requirements, you can create custom updaters by inheriting from the base `Updater` class and overriding the `update_core` method. For example, the `BPTTUpdater` in the PTB example implements truncated backpropagation through time:

```python
class BPTTUpdater(training.updaters.StandardUpdater):
    def __init__(self, train_iter, optimizer, bprop_len, device):
        super(BPTTUpdater, self).__init__(
            train_iter, optimizer, device=device)
        self.bprop_len = bprop_len

    def update_core(self):
        loss = 0
        train_iter = self.get_iterator('main')
        optimizer = self.get_optimizer('main')

        # Progress the dataset iterator for bprop_len words
        for i in range(self.bprop_len):
            batch = train_iter.__next__()
            x, t = self.converter(batch, self.device)
            loss += optimizer.target(x, t)

        optimizer.target.cleargrads()  # Clear the parameter gradients
        loss.backward()  # Backprop
        loss.unchain_backward()  # Truncate the graph
        optimizer.update()  # Update the parameters
```

Sources: [examples/ptb/train_ptb.py:141-172]().

### Data Parallel Training

Chainer supports data parallelism using the `ParallelUpdater`:

```python
updater = training.updaters.ParallelUpdater(
    train_iter,
    optimizer,
    devices={'main': device0, 'second': device1},
)
```

This distributes the training batch across multiple devices, computes gradients on each device, and then combines them before updating the model.

Sources: [examples/mnist/train_mnist_data_parallel.py:71-77]().

### Model Parallel Training

For large models that cannot fit on a single device, Chainer supports model parallelism where different parts of the model are placed on different devices:

```python
class ParallelMLP(chainer.Chain):
    def __init__(self, n_units, n_out, device0, device1):
        super(ParallelMLP, self).__init__()
        self.device0 = device0
        self.device1 = device1

        with self.init_scope():
            self.first0 = train_mnist.MLP(n_units // 2, n_units)
            self.first1 = train_mnist.MLP(n_units // 2, n_units)
            self.first0.to_device(device0)
            self.first1.to_device(device1)
            # ... rest of model definition ...
```

Sources: [examples/mnist/train_mnist_model_parallel.py:17-61]().

### Custom Training Loops

For complete control over the training process, you can implement custom training loops without using the Trainer class:

```python
while train_iter.epoch < args.epoch:
    batch = train_iter.next()
    x, t = convert.concat_examples(batch, device)
    optimizer.update(model, x, t)
    
    if train_iter.is_new_epoch:
        # Evaluation at the end of each epoch
        with configuration.using_config('train', False):
            with chainer.using_config('enable_backprop', False):
                # Evaluate on test data
```

This approach provides maximum flexibility at the cost of more verbose code.

Sources: [examples/mnist/train_mnist_custom_loop.py:88-119](). [examples/ptb/train_ptb_custom_loop.py:124-158]().

## Serialization and Resuming Training

Chainer provides mechanisms to save and load the state of models, optimizers, and trainers, allowing training to be resumed from a specific point:

```python
# Save model and optimizer
serializers.save_npz('model.npz', model)
serializers.save_npz('optimizer.npz', optimizer)

# Load model and optimizer
serializers.load_npz('model.npz', model)
serializers.load_npz('optimizer.npz', optimizer)

# Resume training from snapshot
chainer.serializers.load_npz('snapshot.npz', trainer)
```

The `snapshot` extension handles this automatically during training.

Sources: [examples/mnist/train_mnist.py:106-107](). [examples/imagenet/train_imagenet.py:167-169](). [examples/mnist/train_mnist_custom_loop.py:122-128]().

## Device Abstraction in Training

Chainer's training system works seamlessly with different devices (CPU, GPU, multiple GPUs) through its device abstraction layer:

```python
device = chainer.get_device(args.device)
device.use()

model.to_device(device)
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
```

This allows training code to be written once and run on any supported hardware.

Sources: [examples/mnist/train_mnist.py:60-73](). [examples/mnist/train_mnist.py:86-89]().

## Summary

Chainer's training system provides a flexible, extensible framework for neural network training. Key components include:

1. **Trainer**: Manages the training loop and extensions
2. **Updater**: Handles parameter updates with mini-batches
3. **Extensions**: Add functionality like evaluation, logging, visualization
4. **Iterators**: Provide data in mini-batches
5. **Device abstraction**: Enables seamless execution across different hardware

The system supports advanced use cases such as custom updaters, parallel training, resuming from snapshots, and custom training loops, making it adaptable to a wide range of machine learning tasks.

Sources: [examples/mnist/train_mnist.py](). [chainer/training/__init__.py](). [chainer/training/updater.py]().

---

