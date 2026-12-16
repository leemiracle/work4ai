<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 8 Example Usage · fetched 2026-11-19 -->

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/optimizers.py](mlfromscratch/deep_learning/optimizers.py)
- [mlfromscratch/examples/convolutional_neural_network.py](mlfromscratch/examples/convolutional_neural_network.py)
- [mlfromscratch/examples/decision_tree_regressor.py](mlfromscratch/examples/decision_tree_regressor.py)
- [mlfromscratch/examples/gradient_boosting_regressor.py](mlfromscratch/examples/gradient_boosting_regressor.py)
- [mlfromscratch/examples/lasso_regression.py](mlfromscratch/examples/lasso_regression.py)
- [mlfromscratch/examples/multilayer_perceptron.py](mlfromscratch/examples/multilayer_perceptron.py)
- [mlfromscratch/examples/naive_bayes.py](mlfromscratch/examples/naive_bayes.py)
- [mlfromscratch/examples/neuroevolution.py](mlfromscratch/examples/neuroevolution.py)
- [mlfromscratch/examples/recurrent_neural_network.py](mlfromscratch/examples/recurrent_neural_network.py)
- [mlfromscratch/supervised_learning/k_nearest_neighbors.py](mlfromscratch/supervised_learning/k_nearest_neighbors.py)
- [mlfromscratch/supervised_learning/neuroevolution.py](mlfromscratch/supervised_learning/neuroevolution.py)

</details>



This page provides a comprehensive guide on using the example scripts included in the ML-From-Scratch repository. These examples demonstrate practical applications of the machine learning algorithms implemented in the library, serving as both educational resources and usage templates for your own projects.

For information on the general repository structure, see [Overview](#1). For details about installing the library, see [Installation and Requirements](#9).

## Example Script Structure

All example scripts in the ML-From-Scratch repository follow a consistent pattern that makes them easy to understand and adapt.

```mermaid
flowchart TD
    A["Data Acquisition"] --> B["Data Preprocessing"]
    B --> C["Train/Test Split"]
    C --> D["Model Initialization"]
    D --> E["Model Training"]
    E --> F["Model Evaluation"]
    F --> G["Result Visualization"]
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:16-76](), [mlfromscratch/examples/convolutional_neural_network.py:21-84](), [mlfromscratch/examples/naive_bayes.py:7-23]()

Each example script is structured as a standalone Python file that can be executed directly. The scripts typically:

1. Import necessary modules from the ML-From-Scratch library
2. Load or generate a dataset
3. Preprocess the data and split it into training and test sets
4. Initialize and configure a model
5. Train the model on the training data
6. Evaluate the model on the test data
7. Visualize the results

## Data Preparation

The examples demonstrate various approaches to acquiring and preparing data for machine learning tasks.

### Data Sources

Examples typically use one of the following data sources:

| Data Source | Description | Examples |
|-------------|-------------|----------|
| Scikit-learn datasets | Built-in datasets from scikit-learn | Digits, classification datasets |
| CSV files | External CSV data loaded with pandas | Temperature data |
| Generated data | Synthetic data created programmatically | Number sequences, multiplication series |

### Data Preprocessing

Common preprocessing steps demonstrated in the examples include:

```mermaid
flowchart LR
    A["Raw Data"] --> B["Normalization\nStandardization"]
    B --> C["Reshaping\nDimensionality Changes"]
    C --> D["Train/Test Split"]
    C --> E["One-hot Encoding"]
    E --> D
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:25-35](), [mlfromscratch/examples/convolutional_neural_network.py:28-40](), [mlfromscratch/examples/neuroevolution.py:16-46]()

## Model Initialization

Examples show how to initialize models with appropriate hyperparameters and configurations.

### Traditional ML Models

Traditional machine learning models are typically initialized with specific hyperparameters:

```python
# Example initialization patterns
model = KNN(k=5)
model = NaiveBayes()
model = GradientBoostingRegressor()
model = RegressionTree()
model = LassoRegression(degree=15, reg_factor=0.05, learning_rate=0.001, n_iterations=4000)
```

Sources: [mlfromscratch/supervised_learning/k_nearest_neighbors.py:14-15](), [mlfromscratch/examples/naive_bayes.py:14](), [mlfromscratch/examples/gradient_boosting_regressor.py:29](), [mlfromscratch/examples/decision_tree_regressor.py:25](), [mlfromscratch/examples/lasso_regression.py:26-29]()

### Neural Network Models

Neural network models require more complex initialization and architecture definition:

```mermaid
flowchart TD
    A["Initialize NeuralNetwork with Optimizer and Loss"] --> B["Add Layers"]
    B --> C["Add Activation Functions"]
    C --> D["Add Additional Layers"]
    D --> E["Optional: Add Regularization\n(Dropout, BatchNorm)"]
    E --> F["Add Output Layer"]
    F --> G["Add Output Activation"]
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:37-53](), [mlfromscratch/examples/convolutional_neural_network.py:42-60](), [mlfromscratch/examples/recurrent_neural_network.py:47-50]()

## Training Process

The examples demonstrate various training approaches depending on the model type.

### Traditional Models

Most traditional ML models use a simple `fit` method:

```python
model.fit(X_train, y_train)
```

Sources: [mlfromscratch/examples/naive_bayes.py:15](), [mlfromscratch/examples/gradient_boosting_regressor.py:30](), [mlfromscratch/examples/decision_tree_regressor.py:26]()

### Neural Networks

Neural network training is more complex, often including:
- Batch training
- Epoch configuration
- Training and validation error tracking

```python
train_err, val_err = model.fit(X_train, y_train, n_epochs=50, batch_size=256)
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:58](), [mlfromscratch/examples/convolutional_neural_network.py:65](), [mlfromscratch/examples/recurrent_neural_network.py:61]()

### Evolutionary Methods

Evolutionary algorithms use a different training paradigm:

```python
model = model.evolve(X_train, y_train, n_generations=n_generations)
```

Sources: [mlfromscratch/examples/neuroevolution.py:52](), [mlfromscratch/supervised_learning/neuroevolution.py:85-124]()

## Model Evaluation and Visualization

The examples show standard ways to evaluate model performance and visualize results.

### Performance Metrics

Common evaluation metrics demonstrated in the examples:

| Algorithm Type | Metrics |
|----------------|---------|
| Classification | Accuracy, Cross-Entropy Loss |
| Regression | Mean Squared Error (MSE) |
| Neural Networks | Training and Validation Loss/Error |

### Visualization Techniques

```mermaid
flowchart TD
    A["Model Predictions"] --> B["Performance Metrics"]
    A --> C["Visualization Methods"]
    C --> D["Error Plots"]
    C --> E["2D Projection\nusing PCA"]
    C --> F["Prediction vs\nActual Plots"]
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:60-75](), [mlfromscratch/examples/decision_tree_regressor.py:38-48](), [mlfromscratch/examples/lasso_regression.py:32-59]()

## Example Categories

The repository provides examples for various machine learning paradigms.

### Supervised Learning Examples

#### Classification Examples

- Naive Bayes: [mlfromscratch/examples/naive_bayes.py]()
- K-Nearest Neighbors: Uses KNN implementation to classify data
- Decision Trees: Classification using decision trees

#### Regression Examples

- Linear Regression: Basic linear regression on various datasets
- Lasso Regression: [mlfromscratch/examples/lasso_regression.py]()
- Decision Tree Regressor: [mlfromscratch/examples/decision_tree_regressor.py]()
- Gradient Boosting Regressor: [mlfromscratch/examples/gradient_boosting_regressor.py]()

### Deep Learning Examples

- Multilayer Perceptron: [mlfromscratch/examples/multilayer_perceptron.py]()
- Convolutional Neural Network: [mlfromscratch/examples/convolutional_neural_network.py]()
- Recurrent Neural Network: [mlfromscratch/examples/recurrent_neural_network.py]()
- Neuroevolution: [mlfromscratch/examples/neuroevolution.py]()

## Detailed Example Walkthrough: Multilayer Perceptron

Let's walk through a specific example to illustrate the typical workflow.

```mermaid
sequenceDiagram
    participant Data as "Data Handling"
    participant Model as "Model Definition"
    participant Train as "Training"
    participant Eval as "Evaluation"
    
    Data->>Data: Load digits dataset
    Data->>Data: Normalize data
    Data->>Data: Convert to one-hot encoding
    Data->>Data: Split into train/test
    Model->>Model: Initialize NeuralNetwork with Adam optimizer
    Model->>Model: Add Dense layer (input)
    Model->>Model: Add Activation (LeakyReLU)
    Model->>Model: Add multiple hidden layers with dropout
    Model->>Model: Add output layer and softmax
    Model->>Train: Print model summary
    Train->>Train: Fit model for 50 epochs
    Train->>Eval: Plot training and validation error
    Eval->>Eval: Test model accuracy
    Eval->>Eval: Visualize results in 2D
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:17-76]()

### Step-by-Step Explanation

1. **Data Preparation**
   ```python
   data = datasets.load_digits()
   X = data.data
   y = data.target
   y = to_categorical(y.astype("int"))
   X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, seed=1)
   ```

2. **Model Definition**
   ```python
   clf = NeuralNetwork(optimizer=optimizer, loss=CrossEntropy, validation_data=(X_test, y_test))
   clf.add(Dense(n_hidden, input_shape=(n_features,)))
   clf.add(Activation('leaky_relu'))
   # Add more layers...
   clf.add(Dense(10))
   clf.add(Activation('softmax'))
   ```

3. **Training**
   ```python
   train_err, val_err = clf.fit(X_train, y_train, n_epochs=50, batch_size=256)
   ```

4. **Evaluation and Visualization**
   ```python
   _, accuracy = clf.test_on_batch(X_test, y_test)
   y_pred = np.argmax(clf.predict(X_test), axis=1)
   Plot().plot_in_2d(X_test, y_pred, title="Multilayer Perceptron", accuracy=accuracy, legend_labels=range(10))
   ```

## Neural Network Examples

The neural network examples showcase the deep learning framework capabilities in the repository.

### Common Neural Network Components

```mermaid
flowchart TD
    A["NeuralNetwork Class"] --> B["Optimizer"]
    A --> C["Loss Function"]
    A --> D["Layers"]
    B --> B1["SGD"]
    B --> B2["Adam"]
    B --> B3["RMSprop"]
    B --> B4["Adagrad"]
    B --> B5["Adadelta"]
    C --> C1["CrossEntropy"]
    C --> C2["MSE"]
    D --> D1["Dense"]
    D --> D2["Conv2D"] 
    D --> D3["RNN"]
    D --> D4["Dropout"]
    D --> D5["BatchNormalization"]
    D --> D6["Activation"]
```

Sources: [mlfromscratch/deep_learning/optimizers.py:8-130](), [mlfromscratch/examples/convolutional_neural_network.py:9-17](), [mlfromscratch/examples/multilayer_perceptron.py:8-14]()

### Example: Convolutional Neural Network

The CNN example demonstrates how to construct more complex neural network architectures:

1. **Import necessary modules**
2. **Prepare digit data**
   ```python
   data = datasets.load_digits()
   X = data.data
   y = data.target
   y = to_categorical(y.astype("int"))
   X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, seed=1)
   X_train = X_train.reshape((-1,1,8,8))
   X_test = X_test.reshape((-1,1,8,8))
   ```

3. **Define model architecture**
   ```python
   clf = NeuralNetwork(optimizer=optimizer, loss=CrossEntropy, validation_data=(X_test, y_test))
   clf.add(Conv2D(n_filters=16, filter_shape=(3,3), stride=1, input_shape=(1,8,8), padding='same'))
   clf.add(Activation('relu'))
   # Add more layers...
   clf.add(Dense(10))
   clf.add(Activation('softmax'))
   ```

4. **Training and evaluation**
   Similar to other examples with error plotting and accuracy assessment

Sources: [mlfromscratch/examples/convolutional_neural_network.py:21-84]()

## Example: Neuroevolution

The neuroevolution example demonstrates evolutionary optimization of neural networks:

```mermaid
flowchart TD
    A["Initialize Population"] --> B["Evaluate Fitness"]
    B --> C["Selection"]
    C --> D["Crossover"]
    D --> E["Mutation"]
    E --> B
    E --> F["Final Model Selection"]
```

Sources: [mlfromscratch/examples/neuroevolution.py:14-62](), [mlfromscratch/supervised_learning/neuroevolution.py:5-126]()

### Implementation Details

1. **Model Builder Function**
   ```python
   def model_builder(n_inputs, n_outputs):    
       model = NeuralNetwork(optimizer=Adam(), loss=CrossEntropy)
       model.add(Dense(16, input_shape=(n_inputs,)))
       model.add(Activation('relu'))
       model.add(Dense(n_outputs))
       model.add(Activation('softmax'))
       return model
   ```

2. **Evolution Process**
   ```python
   model = Neuroevolution(population_size=population_size, 
                           mutation_rate=mutation_rate, 
                           model_builder=model_builder)
   model = model.evolve(X_train, y_train, n_generations=n_generations)
   ```

3. **Evaluation**
   ```python
   loss, accuracy = model.test_on_batch(X_test, y_test)
   ```

Sources: [mlfromscratch/examples/neuroevolution.py:24-58]()

## Running the Examples

To run any example script from the repository, navigate to the repository root directory and execute:

```bash
python -m mlfromscratch.examples.example_name
```

For instance, to run the multilayer perceptron example:

```bash
python -m mlfromscratch.examples.multilayer_perceptron
```

This will execute the entire script, printing progress information and displaying visualizations of the results.

---

