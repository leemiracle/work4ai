<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 6 Spark Integration · fetched 2026-11-19 -->

# Spark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/spark.rst](docs/spark.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/spark/common/params.py](horovod/spark/common/params.py)
- [horovod/spark/common/store.py](horovod/spark/common/store.py)
- [horovod/spark/common/util.py](horovod/spark/common/util.py)
- [horovod/spark/keras/datamodule.py](horovod/spark/keras/datamodule.py)
- [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py)
- [horovod/spark/keras/remote.py](horovod/spark/keras/remote.py)
- [horovod/spark/keras/util.py](horovod/spark/keras/util.py)
- [horovod/spark/torch/datamodule.py](horovod/spark/torch/datamodule.py)
- [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py)
- [horovod/spark/torch/remote.py](horovod/spark/torch/remote.py)
- [test/integration/test_spark.py](test/integration/test_spark.py)
- [test/integration/test_spark_keras.py](test/integration/test_spark_keras.py)
- [test/integration/test_spark_torch.py](test/integration/test_spark_torch.py)
- [test/parallel/test_keras.py](test/parallel/test_keras.py)
- [test/parallel/test_timeline.py](test/parallel/test_timeline.py)
- [test/utils/spark_common.py](test/utils/spark_common.py)

</details>



This page documents Horovod's integration with Apache Spark, which enables distributed deep learning training across a Spark cluster. Horovod's Spark integration allows you to leverage Spark's data processing capabilities alongside Horovod's efficient distributed training, making it easier to scale training to large datasets across multiple nodes.

## Overview

Horovod's Spark integration provides a high-level API for training deep learning models with PyTorch, Keras (TensorFlow), and PyTorch Lightning. The integration handles data preparation, distributed training coordination, and model synchronization.

The key components of the Spark integration include:

1. **Estimators**: High-level APIs for model training (TorchEstimator, KerasEstimator)
2. **Model wrappers**: Trained models that can be used for inference (TorchModel, KerasModel)
3. **Remote trainers**: Functions that execute on Spark workers to perform distributed training
4. **Storage systems**: Abstractions for storing intermediate data, checkpoints, and logs
5. **Data modules**: Components for loading and preprocessing data during training

## Architecture

The following diagram illustrates the high-level architecture of Horovod's Spark integration:

```mermaid
graph TD
    subgraph "Client"
        SparkDF["Spark DataFrame"]
        Estimator["Estimator\n(TorchEstimator/KerasEstimator)"]
        ModelWrapper["Model Wrapper\n(TorchModel/KerasModel)"]
    end
    
    subgraph "Spark Cluster"
        SparkBackend["Spark Backend"]
        
        subgraph "Worker 1 (Rank 0)"
            RT1["RemoteTrainer"]
            HVD1["Horovod (hvd.init)"]
            DL1["Deep Learning Framework\n(PyTorch/Keras/Lightning)"]
            DM1["DataModule"]
        end
        
        subgraph "Worker 2 (Rank 1)"
            RT2["RemoteTrainer"]
            HVD2["Horovod (hvd.init)"]
            DL2["Deep Learning Framework\n(PyTorch/Keras/Lightning)"]
            DM2["DataModule"]
        end
        
        Store["Store\n(LocalStore/HDFSStore)"]
    end
    
    SparkDF --> Estimator
    Estimator --> SparkBackend
    SparkBackend --> RT1
    SparkBackend --> RT2
    RT1 --> HVD1
    RT2 --> HVD2
    RT1 --> DL1
    RT2 --> DL2
    HVD1 <--> HVD2
    Store --> DM1
    Store --> DM2
    RT1 --> Store
    RT1 --> ModelWrapper
```

Sources: [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py), [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py), [horovod/spark/common/store.py](horovod/spark/common/store.py)

## Training Workflow

When using Horovod's Spark integration, the training workflow follows these steps:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Estimator as Estimator
    participant Store as Store System
    participant Backend as Spark Backend
    participant Worker1 as Worker 1 (Rank 0)
    participant Worker2 as Worker 2 (Rank 1)
    
    User->>Estimator: Create estimator(model, optimizer, loss)
    User->>Estimator: fit(dataframe)
    activate Estimator
    
    Estimator->>Store: Prepare and store training data
    Estimator->>Backend: Start distributed training
    Backend->>Worker1: Run RemoteTrainer
    Backend->>Worker2: Run RemoteTrainer
    
    activate Worker1
    activate Worker2
    
    Worker1->>Worker1: Initialize Horovod (hvd.init)
    Worker2->>Worker2: Initialize Horovod (hvd.init)
    
    Worker1->>Worker1: Setup model for distributed training
    Worker2->>Worker2: Setup model for distributed training
    
    Worker1->>Worker2: Broadcast initial model parameters
    
    loop For each epoch
        Worker1->>Store: Load training data batch
        Worker2->>Store: Load training data batch
        
        Worker1->>Worker1: Forward pass & calculate loss
        Worker2->>Worker2: Forward pass & calculate loss
        
        Worker1->>Worker1: Backward pass (compute gradients)
        Worker2->>Worker2: Backward pass (compute gradients)
        
        Worker1->>Worker2: AllReduce gradients
        Worker1->>Worker1: Update model parameters
        Worker2->>Worker2: Update model parameters
        
        Worker1->>Store: Save checkpoint
    end
    
    Worker1->>Backend: Return trained model
    deactivate Worker1
    deactivate Worker2
    
    Backend->>Estimator: Return results
    Estimator->>User: Return model wrapper
    deactivate Estimator
```

Sources: [horovod/spark/torch/remote.py:38-418](horovod/spark/torch/remote.py:38-418), [horovod/spark/keras/remote.py:35-290](horovod/spark/keras/remote.py:35-290), [horovod/spark/lightning/remote.py:40-322](horovod/spark/lightning/remote.py:40-322)

## Estimators

The core components of Horovod's Spark integration are Estimators, which manage the training process. Estimators take a model, optimizer, loss function, and other training parameters, and handle distributing the training across a Spark cluster.

### TorchEstimator

The `TorchEstimator` is used for training PyTorch models:

```python
import torch.nn as nn
import torch.optim as optim
import horovod.spark.torch as hvd

# Define a model
model = nn.Sequential(
    nn.Linear(2, 8),
    nn.ReLU(),
    nn.Linear(8, 1),
    nn.Sigmoid()
)

# Create optimizer and loss function
optimizer = optim.SGD(model.parameters(), lr=0.1)
loss = nn.BCELoss()

# Create a store for intermediate data
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=['features'],  # Column names in the DataFrame
    label_cols=['label'],
    batch_size=32,
    epochs=10,
    num_proc=4,  # Number of Horovod processes (Spark tasks)
    store=store
)

# Train the model on a Spark DataFrame
trained_model = estimator.fit(df)

# Use the trained model for predictions
predictions = trained_model.transform(df)
```

Sources: [horovod/spark/torch/estimator.py:94-378](horovod/spark/torch/estimator.py:94-378)

### KerasEstimator

The `KerasEstimator` is used for training Keras (TensorFlow) models:

```python
import tensorflow as tf
import horovod.spark.keras as hvd

# Define a model
model = tf.keras.Sequential([
    tf.keras.layers.Dense(8, activation='relu', input_shape=(2,)),
    tf.keras.layers.Dense(1, activation='sigmoid')
])

# Create optimizer and loss function
optimizer = tf.keras.optimizers.SGD(lr=0.1)
loss = tf.keras.losses.BinaryCrossentropy()

# Create a store for intermediate data
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.KerasEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=['features'],
    label_cols=['label'],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store
)

# Train the model on a Spark DataFrame
trained_model = estimator.fit(df)

# Use the trained model for predictions
predictions = trained_model.transform(df)
```

Sources: [horovod/spark/keras/estimator.py:98-386](horovod/spark/keras/estimator.py:98-386)

### PyTorch Lightning Integration

Horovod also supports training PyTorch Lightning models:

```python
import pytorch_lightning as pl
import torch.nn as nn
import torch.nn.functional as F
import horovod.spark.lightning as hvd

# Define a LightningModule
class LitModel(pl.LightningModule):
    def __init__(self):
        super().__init__()
        self.layer1 = nn.Linear(2, 8)
        self.layer2 = nn.Linear(8, 1)
        
    def forward(self, x):
        x = F.relu(self.layer1(x))
        return torch.sigmoid(self.layer2(x))
    
    def training_step(self, batch, batch_idx):
        x, y = batch['features'], batch['label']
        y_hat = self(x)
        loss = F.binary_cross_entropy(y_hat, y)
        self.log('train_loss', loss)
        return loss
    
    def configure_optimizers(self):
        return torch.optim.SGD(self.parameters(), lr=0.1)

# Create a LightningModule
model = LitModel()

# Create a store for intermediate data
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.TorchEstimator(
    model=model,
    feature_cols=['features'],
    label_cols=['label'],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store
)

# Train the model on a Spark DataFrame
trained_model = estimator.fit(df)
```

Sources: [horovod/spark/lightning/estimator.py:100-399](horovod/spark/lightning/estimator.py:100-399), [horovod/spark/lightning/remote.py:40-322](horovod/spark/lightning/remote.py:40-322)

## Remote Trainers

The RemoteTrainer functions execute on Spark workers to perform the actual distributed training. Each framework (PyTorch, Keras, PyTorch Lightning) has its own RemoteTrainer implementation, but they all follow a similar pattern:

1. Initialize Horovod with `hvd.init()`
2. Set up the model for distributed training
3. Broadcast initial model parameters from rank 0 to all workers
4. Wrap the optimizer with Horovod's DistributedOptimizer
5. Train the model for the specified number of epochs, performing allreduce operations to synchronize gradients
6. Save checkpoints and return the trained model

The communication between workers happens through Horovod's collective operations, primarily `allreduce` for gradient synchronization.

Sources: [horovod/spark/torch/remote.py:38-418](horovod/spark/torch/remote.py:38-418), [horovod/spark/keras/remote.py:35-290](horovod/spark/keras/remote.py:35-290), [horovod/spark/lightning/remote.py:40-322](horovod/spark/lightning/remote.py:40-322)

## Storage System

Horovod's Spark integration uses a Store abstraction to handle data storage. The Store is responsible for:

1. Storing training data from Spark DataFrames in a format that can be read by deep learning frameworks
2. Saving model checkpoints during training
3. Storing training logs and metrics

```mermaid
classDiagram
    class Store {
        +get_train_data_path()
        +get_val_data_path()
        +get_checkpoint_path()
        +get_logs_path()
        +to_remote()
    }
    
    class AbstractFilesystemStore {
        +prefix_path
        +_train_path
        +_val_path
        +_runs_path
    }
    
    class FilesystemStore {
        +storage_options
        +get_localized_path()
        +get_full_path()
    }
    
    class LocalStore {
    }
    
    class HDFSStore {
        +_url_prefix
        +_hdfs_kwargs
        +parse_url()
    }
    
    class DBFSLocalStore {
        +_dbfs_prefix
    }
    
    Store <|-- AbstractFilesystemStore
    AbstractFilesystemStore <|-- FilesystemStore
    FilesystemStore <|-- LocalStore
    AbstractFilesystemStore <|-- HDFSStore
    AbstractFilesystemStore <|-- DBFSLocalStore
```

Several store implementations are available:

- **LocalStore**: Stores data on the local filesystem
- **HDFSStore**: Stores data on HDFS
- **DBFSLocalStore**: Stores data on the Databricks File System

Sources: [horovod/spark/common/store.py:38-590](horovod/spark/common/store.py:38-590)

## Data Modules

Data modules handle loading and preprocessing data during training. The default implementation uses Petastorm to read data from Parquet files, but custom data modules can be implemented.

For PyTorch and PyTorch Lightning, Horovod provides a `PetastormDataModule` that reads data from Parquet files and converts it to PyTorch tensors. For Keras, a similar mechanism is used but with TensorFlow's data loading utilities.

Sources: [horovod/spark/torch/estimator.py:215-216](horovod/spark/torch/estimator.py:215-216), [horovod/spark/lightning/estimator.py:217-218](horovod/spark/lightning/estimator.py:217-218)

## Complete Example

Here's a complete example of using Horovod's Spark integration to train a PyTorch model:

```python
import torch
import torch.nn as nn
import torch.optim as optim
import pyspark.sql.functions as F
from pyspark.ml.feature import VectorAssembler
from pyspark.sql import SparkSession
import horovod.spark.torch as hvd

# Create a Spark session
spark = SparkSession.builder.appName("HorovodSparkExample").getOrCreate()

# Create some dummy data
data = [(1.0, 2.0, 0.0), (2.0, 3.0, 0.0), (3.0, 4.0, 1.0), (4.0, 5.0, 1.0)]
df = spark.createDataFrame(data, ["x1", "x2", "y"])

# Create a feature vector column
assembler = VectorAssembler(inputCols=["x1", "x2"], outputCol="features")
df = assembler.transform(df)

# Define a simple model
class SimpleModel(nn.Module):
    def __init__(self):
        super(SimpleModel, self).__init__()
        self.linear = nn.Linear(2, 1)
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        return self.sigmoid(self.linear(x))

# Create the model
model = SimpleModel()
optimizer = optim.SGD(model.parameters(), lr=0.1)
loss = nn.BCELoss()

# Create a store
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=2,
    epochs=5,
    num_proc=2,
    verbose=1,
    store=store
)

# Train the model
trained_model = estimator.fit(df)

# Make predictions
predictions = trained_model.transform(df)
predictions.show()
```

Sources: [horovod/spark/torch/estimator.py:94-378](horovod/spark/torch/estimator.py:94-378), [test/integration/test_spark_torch.py:78-109](test/integration/test_spark_torch.py:78-109)

## Advanced Features

### Checkpointing and Resuming Training

Horovod's Spark integration supports checkpointing and resuming training. By specifying a `run_id`, you can resume training from the last checkpoint:

```python
# Initial training
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=5,
    num_proc=4,
    store=store,
    run_id="my_training_run"  # Specify a run ID
)
model1 = estimator.fit(df)

# Resume training for more epochs
estimator = hvd.TorchEstimator(
    model=model,  # Same model architecture
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=10,  # Train for more epochs
    num_proc=4,
    store=store,
    run_id="my_training_run"  # Same run ID to resume
)
model2 = estimator.fit(df)  # Will resume from the last checkpoint
```

Sources: [horovod/spark/torch/estimator.py:311-322](horovod/spark/torch/estimator.py:311-322), [test/integration/test_spark_torch.py:270-312](test/integration/test_spark_torch.py:270-312)

### Custom Callbacks

For PyTorch Lightning, you can provide custom callbacks to monitor and control the training process:

```python
from pytorch_lightning.callbacks import ModelCheckpoint, EarlyStopping

# Create callbacks
checkpoint_callback = ModelCheckpoint(monitor='val_loss')
early_stopping = EarlyStopping(monitor='val_loss', patience=3)

# Create the estimator with callbacks
estimator = hvd.TorchEstimator(
    model=model,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store,
    callbacks=[checkpoint_callback, early_stopping]
)
```

Sources: [horovod/spark/lightning/remote.py:126-190](horovod/spark/lightning/remote.py:126-190), [test/integration/test_spark_lightning.py:644-668](test/integration/test_spark_lightning.py:644-668)

### Custom Data Transformations

You can provide a transformation function to preprocess data before training:

```python
def transform_fn(data):
    # Normalize features
    data['features'] = data['features'] / 255.0
    return data

# Create the estimator with a transformation function
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store,
    transformation_fn=transform_fn
)
```

Sources: [horovod/spark/torch/estimator.py:204-205](horovod/spark/torch/estimator.py:204-205), [horovod/spark/keras/estimator.py:141-148](horovod/spark/keras/estimator.py:141-148)

## Conclusion

Horovod's Spark integration provides a powerful way to train deep learning models at scale, leveraging the distributed computing capabilities of Apache Spark. The integration supports PyTorch, Keras (TensorFlow), and PyTorch Lightning, making it accessible to users of different deep learning frameworks.

By handling data preparation, distributed training coordination, and model synchronization, Horovod's Spark integration simplifies the process of scaling deep learning training to large datasets and multiple nodes.

Sources: [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py), [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py), [horovod/spark/lightning/estimator.py](horovod/spark/lightning/estimator.py), [horovod/spark/common/store.py](horovod/spark/common/store.py)

---

