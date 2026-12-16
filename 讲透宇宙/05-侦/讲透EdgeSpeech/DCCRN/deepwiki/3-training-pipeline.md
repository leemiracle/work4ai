<!-- source: DeepWiki mcp.deepwiki.com · repo maggie0830/DCCRN · page 3 Training Pipeline · fetched 2026-11-25 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_utils.py](train_utils.py)

</details>



This document details the training pipeline for the DCCRN (Deep Complex Convolutional Recurrent Network) speech enhancement system. It covers the data preparation, training process, evaluation methodology, and checkpoint management involved in training the DCCRN model. For information about the model architecture itself, see [DCCRN Model](#2.1), and for details about the complex-valued neural network layers, see [Complex-Valued Neural Network Layers](#2.2).

## Training Pipeline Overview

The training pipeline handles the entire process from data preparation to model evaluation and saving. It includes data loading, model training, periodic evaluation, and checkpoint management.

```mermaid
flowchart TD
    subgraph "Configuration & Setup"
        A["Hyperparameter Configuration"]
        B["Data Path Configuration"]
        C["Model Initialization"]
        D["Optimizer Setup"]
        E["Loss Function (Si-SNR)"]
    end
    
    subgraph "Data Preparation"
        F["Dataset Splitting (train_test)"]
        G["File Path Generation"]
        H["WavDataset Creation"]
        I["DataLoader Creation"]
    end
    
    subgraph "Training Loop"
        J["Epoch Iteration"]
        K["Batch Processing"]
        L["Forward Pass"]
        M["Loss Calculation"]
        N["Backpropagation"]
        O["Parameter Update"]
    end
    
    subgraph "Evaluation & Logging"
        P["Test Evaluation"]
        Q["Loss Plotting"]
        R["Model Checkpointing"]
        S["Loss Logging"]
    end
    
    A --> C
    B --> F
    F --> G
    G --> H
    H --> I
    C --> J
    D --> N
    E --> M
    I --> K
    K --> L
    L --> M
    M --> N
    N --> O
    J --> K
    K --> P
    P --> Q
    P --> R
    Q --> S
```

Sources: [train.py:1-47](), [train_utils.py:59-118]()

## Configuration and Setup

The training pipeline begins with configuration of hyperparameters and system paths.

### Key Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| batch_size | 400 | Calculation batch size |
| load_batch | 100 | Data loading batch size |
| lr | 0.001 | Learning rate for Adam optimizer |
| max_epoch | 500 | Maximum number of training epochs |
| n_fft | 512 | FFT size for STFT |
| hop_len | 100 | Hop length (6.25ms at 16kHz) |
| win_length | 400 | Window length (25ms at 16kHz) |

Sources: [train.py:15-22](), [train.py:24-41]()

### Model and Optimizer Initialization

The DCCRN model is initialized with network parameters from `net_config.py`. The Adam optimizer is used with the learning rate specified in the configuration. The Scale-Invariant Signal-to-Noise Ratio (Si-SNR) is used as the loss function.

```python
dccrn = model_cov_bn.DCCRN_(
    n_fft=512, hop_len=int(6.25 * 16000 / 1000), 
    net_params=net_config.get_net_params(), 
    batch_size=batch_size, device=device, 
    win_length=int((25 * 16000 / 1000))).to(device)

optimizer = torch.optim.Adam(dccrn.parameters(), lr=lr)
criterion = SiSnr()
```

Sources: [train.py:39-44]()

## Data Preparation

The training pipeline handles data preparation in multiple steps, including dataset splitting, file path generation, and dataloader creation.

```mermaid
flowchart TD
    A["DNS Dataset Directory"] --> B["get_train_test_name()"]
    B --> C["Train/Test Split Dictionary"]
    C --> D["get_all_names()"]
    D --> E["File Paths for Clean/Noisy Samples"]
    E --> F["WavDataset Creation"]
    F --> G["DataLoader Creation"]
    G --> H["Training Pipeline"]
    
    subgraph "Data Structure"
        I["DNS Dataset"]
        I --> J["clean/"]
        I --> K["noisy/"]
        J --> L["clean_fileid_XXXXX"]
        K --> M["noisy_fileid_XXXXX"]
    end
    
    A -.-> I
```

Sources: [train.py:25-37](), [train_utils.py:15-36](), [train_utils.py:120-131]()

### Dataset Splitting

The dataset is split into training (80%) and testing (20%) sets. The function `get_train_test_name` processes the DNS Challenge dataset directory and creates this split:

```python
def get_train_test_name(dns_home):
    all_name = []
    for i in os.walk(os.path.join(dns_home, "noisy")):
        for name in i[2]:
            all_name.append(name)
    train_names = all_name[:-len(all_name) // 5]
    test_names = all_name[-len(all_name) // 5:]
    data = {"train": train_names, "test": test_names}
    pickle.dump(data, open("./train_test_names.data", "wb"))
    return data
```

Sources: [train_utils.py:120-131]()

### File Path Generation

The function `get_all_names` generates the complete file paths for both noisy and clean audio files based on the train/test split:

```python
def get_all_names(train_test, dns_home):
    train_names = train_test["train"]
    test_names = train_test["test"]
    
    train_noisy_names = []
    train_clean_names = []
    test_noisy_names = []
    test_clean_names = []
    
    # Generate paths for training files
    for name in train_names:
        code = str(name).split('_')[-1]
        clean_file = os.path.join(dns_home, 'clean', 'clean_fileid_%s' % code)
        noisy_file = os.path.join(dns_home, 'noisy', name)
        train_clean_names.append(clean_file)
        train_noisy_names.append(noisy_file)
        
    # Generate paths for testing files
    for name in test_names:
        # Similar process for test files
        ...
        
    return train_noisy_names, train_clean_names, test_noisy_names, test_clean_names
```

Sources: [train_utils.py:15-36]()

### Dataset and DataLoader Creation

After preparing file paths, `WavDataset` objects are created for both training and testing data, which are then wrapped in PyTorch DataLoaders for efficient batch processing:

```python
train_dataset = loader.WavDataset(train_noisy_names, train_clean_names, frame_dur=37.5)
test_dataset = loader.WavDataset(test_noisy_names, test_clean_names, frame_dur=37.5)

train_dataloader = DataLoader(train_dataset, batch_size=load_batch, shuffle=True)
test_dataloader = DataLoader(test_dataset, batch_size=load_batch, shuffle=True)
```

Sources: [train.py:33-37]()

## Training Process

The training process is orchestrated by the `train` function in `train_utils.py`. This function manages the training loop, evaluation, and model checkpointing.

```mermaid
sequenceDiagram
    participant Main as train.py
    participant Trainer as train_utils.train()
    participant Model as DCCRN_
    participant Eval as test_epoch()
    participant DataLoader
    
    Main->>Trainer: train(model, optimizer, criterion, train_iter, test_iter, ...)
    loop For each epoch
        Trainer->>DataLoader: Get batch (x, y)
        DataLoader-->>Trainer: Batch of noisy/clean samples
        Trainer->>Trainer: Reshape and shuffle data
        loop For each mini-batch
            Trainer->>Model: Forward pass (x_item)
            Model-->>Trainer: Enhanced audio (y_p)
            Trainer->>Trainer: Calculate loss
            Trainer->>Trainer: Backpropagation
            Trainer->>Trainer: Optimizer step
        end
        
        alt Periodic evaluation
            Trainer->>Eval: test_epoch(model, test_iter, ...)
            Eval->>Model: Forward pass (test mode)
            Model-->>Eval: Enhanced audio (y_p)
            Eval->>Eval: Calculate test loss
            Eval-->>Trainer: Test loss
            Trainer->>Trainer: Log and plot losses
        end
        
        alt Periodic checkpointing
            Trainer->>Trainer: Save model and losses
        end
    end
```

Sources: [train_utils.py:59-118](), [train.py:45-47]()

### Main Training Loop

The main training function iterates through epochs, batches, and mini-batches:

1. For each epoch:
   - Iterate through batches from the DataLoader
   - For each batch:
     - Reshape and shuffle data
     - Process in mini-batches of size `batch_size`
     - Forward pass through model
     - Calculate loss using Si-SNR
     - Backpropagation and parameter update
   - Periodically evaluate on test data
   - Save model checkpoints

The key part of the training loop:

```python
for epoch in range(max_epoch):
    loss_sum = 0
    i = 0
    for step, (x, y) in enumerate(train_iter):
        x = x.view(x.size(0) * x.size(1), x.size(2)).to(device).float()
        y = y.view(y.size(0) * y.size(1), y.size(2)).to(device).float()
        shuffle = torch.randperm(x.size(0))
        x = x[shuffle]
        y = y[shuffle]
        for index in range(0, x.size(0) - batch_size + 1, batch_size):
            model.train()
            x_item = x[index:index + batch_size, :].squeeze(0)
            y_item = y[index:index + batch_size, :].squeeze(0)
            optimizer.zero_grad()
            y_p = model(x_item)
            loss = criterion(source=y_item.unsqueeze(1), estimate_source=y_p)
            loss.backward()
            optimizer.step()
            loss_sum += loss.item()
            i += 1
```

Sources: [train_utils.py:62-93]()

### Evaluation Process

The model is periodically evaluated on the test dataset using the `test_epoch` function:

```python
def test_epoch(model, test_iter, device, criterion, batch_size, test_all=False):
    model.eval()
    with torch.no_grad():
        loss_sum = 0
        i = 0
        for ind, (x, y) in enumerate(test_iter):
            x = x.view(x.size(0) * x.size(1), x.size(2)).to(device).float()
            y = y.view(y.size(0) * y.size(1), y.size(2)).to(device).float()
            for index in range(0, x.size(0) - batch_size, batch_size):
                x_item = x[index:index + batch_size, :].squeeze(0)
                y_item = y[index:index + batch_size, :].squeeze(0)
                y_p = model(x_item, train=False)
                loss = criterion(source=y_item.unsqueeze(1), estimate_source=y_p)
                loss_sum += loss.item()
                i += 1
            if not test_all:
                break
    return loss_sum / i
```

Evaluation happens at specific intervals during training:
- After the first mini-batch of the first epoch
- Every 10% of an epoch
- At the end of each epoch

Sources: [train_utils.py:39-56](), [train_utils.py:94-107]()

### Checkpointing and Logging

The training pipeline includes a comprehensive logging and checkpointing mechanism:

1. **Loss Tracking**: Both training and test losses are recorded throughout training
2. **Loss Visualization**: Matplotlib is used to plot the losses and save the plots as PNG files
3. **Model Checkpointing**: The model is saved periodically (every 1/3 of an epoch and at the end of each epoch)
4. **Loss Logging**: Loss data is pickled and saved for later analysis

Example from the code:

```python
if (step % int(len(train_iter) // 3) == 0 and step != 0) or step == len(train_iter) - 1:
    print("save model,epoch:%d,step:%d,time:%s" % (
        epoch, step, time.strftime("%Y-%m-%d %H-%M-%S", time.localtime())))
    torch.save(model, os.path.join(log_path, "parameter_epoch%d_%s.pth" % (
        epoch, time.strftime("%Y-%m-%d %H-%M-%S", time.localtime()))))
    pickle.dump({"train loss": train_losses, "test loss": test_losses},
                open(os.path.join(log_path, "loss_time%s_epoch%d.log" % (
                    time.strftime("%Y-%m-%d %H-%M-%S", time.localtime()), epoch)), "wb"))
```

Sources: [train_utils.py:108-115]()

## Component Interactions in Training Pipeline

The following diagram illustrates how the different components of the training pipeline interact:

```mermaid
classDiagram
    class train.py {
        +Set hyperparameters
        +Configure paths
        +Create model
        +Create optimizer
        +Create loss function
        +Call train()
    }
    
    class train_utils {
        +get_train_test_name()
        +get_all_names()
        +test_epoch()
        +train()
    }
    
    class WavDataset {
        +__init__(noisy_names, clean_names, frame_dur)
        +__getitem__(index)
        +__len__()
    }
    
    class DCCRN_ {
        +__init__(n_fft, hop_len, net_params, ...)
        +forward(x, train=True)
    }
    
    class SiSnr {
        +__init__()
        +forward(source, estimate_source)
    }
    
    train.py --> train_utils : uses
    train.py --> WavDataset : creates
    train.py --> DCCRN_ : instantiates
    train.py --> SiSnr : creates loss function
    train_utils --> DCCRN_ : trains model
    train_utils --> SiSnr : calculates loss
    WavDataset --> train_utils : provides data
```

Sources: [train.py:1-47](), [train_utils.py:1-131]()

## Data Flow in Training Process

This diagram illustrates the data flow during the training process:

```mermaid
flowchart LR
    A["Noisy Audio"] --> B["WavDataset"]
    C["Clean Audio"] --> B
    B --> D["DataLoader"]
    D --> E["Batch Processing"]
    E --> F["Model Forward Pass"]
    F --> G["Enhanced Audio"]
    G --> H["Loss Calculation"]
    C -.-> H
    H --> I["Backpropagation"]
    I --> J["Parameter Update"]
    
    subgraph "Model Processing"
        F1["STFT"] --> F2["Complex DCCRN"]
        F2 --> F3["Apply Mask"]
        F3 --> F4["ISTFT"]
    end
    
    F -.-> F1
    F4 -.-> G
```

Sources: [train.py:33-47](), [train_utils.py:59-118]()

## Summary

The DCCRN training pipeline consists of several interconnected components that work together to train the speech enhancement model:

1. **Data Preparation**: Handling dataset splitting, file path generation, and data loading
2. **Model Configuration**: Setting up the DCCRN model with appropriate parameters
3. **Training Process**: Iterating through batches, calculating losses, and updating parameters
4. **Evaluation**: Periodically evaluating model performance on test data
5. **Checkpointing**: Saving model parameters and training logs

This pipeline is designed to train the DCCRN model on the DNS Challenge dataset, which consists of pairs of clean and noisy speech samples. The training process optimizes the model to enhance noisy speech by minimizing the Scale-Invariant Signal-to-Noise Ratio (Si-SNR) loss between the enhanced and clean speech.

For more details on data preparation and loading, see [Data Preparation and Loading](#3.1). For information about the Si-SNR loss function, see [Loss Function](#3.2).

---

