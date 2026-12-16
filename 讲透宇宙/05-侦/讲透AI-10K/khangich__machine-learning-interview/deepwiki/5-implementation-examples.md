<!-- source: DeepWiki mcp.deepwiki.com · repo khangich/machine-learning-interview · page 5 Implementation Examples · fetched 2026-11-19 -->

# Implementation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample/kmeans.ipynb](sample/kmeans.ipynb)
- [sample/logistic_regression.ipynb](sample/logistic_regression.ipynb)

</details>



## Purpose and Scope

This page documents the sample implementations of machine learning algorithms provided in the repository. These implementations serve as practical examples to help users understand the fundamental concepts and implementation details of common ML algorithms. Unlike theoretical explanations, these examples provide concrete code that demonstrates how algorithms can be implemented from scratch, aiding in both interview preparation and deeper understanding of machine learning concepts.

Currently, this section focuses on a logistic regression implementation written in Python, but may be expanded to include additional algorithm implementations in the future.

Sources: [sample/logistic_regression.ipynb:1-340]()

## Logistic Regression Implementation

The repository includes a from-scratch implementation of logistic regression, one of the fundamental classification algorithms in machine learning. This implementation demonstrates how to build a logistic regression model without relying on high-level machine learning libraries (aside from numerical computation with NumPy).

### Implementation Overview

The logistic regression implementation is contained in a Jupyter notebook that:
- Loads and visualizes sample data from the Iris dataset
- Implements a `LogisticRegression` class from scratch
- Trains the model on the data
- Compares results with scikit-learn's implementation

Sources: [sample/logistic_regression.ipynb:1-25](), [sample/logistic_regression.ipynb:58-62]()

### Custom Logistic Regression Class Structure

The implementation provides a complete `LogisticRegression` class with methods for training and prediction.

**Diagram: Logistic Regression Class Structure**

```mermaid
classDiagram
    class LogisticRegression {
        +lr: float
        +num_iter: int
        +fit_intercept: bool
        +verbose: bool
        +theta: array
        +__init__(lr, num_iter, fit_intercept, verbose)
        -__add_intercept(X): array
        -__sigmoid(z): array
        -__loss(h, y): float
        +fit(X, y): void
        +predict_prob(X): array
        +predict(X): array
    }
```

Sources: [sample/logistic_regression.ipynb:72-115]()

### Implementation Details

The implementation consists of several key components:

1. **Class Initialization**:
   - Learning rate (`lr`): Controls step size in gradient descent
   - Number of iterations (`num_iter`): Controls training duration
   - Intercept fitting (`fit_intercept`): Option to include bias term
   - Verbosity (`verbose`): Controls output during training

2. **Helper Methods**:
   - `__add_intercept()`: Adds a column of ones to the input features
   - `__sigmoid()`: Implements the sigmoid activation function
   - `__loss()`: Calculates the log loss (binary cross-entropy)

3. **Training Method**:
   - `fit()`: Implements gradient descent to optimize model parameters

4. **Prediction Methods**:
   - `predict_prob()`: Returns probability estimates
   - `predict()`: Returns binary class predictions

Sources: [sample/logistic_regression.ipynb:72-115]()

### Training Process

The logistic regression training process follows the standard gradient descent algorithm to minimize the log loss.

**Diagram: Logistic Regression Training Flow**

```mermaid
flowchart TD
    A["Initialize weights (theta)"] --> B["Compute z = X * theta"]
    B --> C["Apply sigmoid function h = 1/(1+e^-z)"]
    C --> D["Compute gradient: grad = X^T * (h - y) / n"]
    D --> E["Update weights: theta = theta - lr * grad"]
    E --> F["Compute loss"]
    F --> G{"Convergence or\nmax iterations?"}
    G -->|"No"| B
    G -->|"Yes"| H["Return final weights"]
```

Sources: [sample/logistic_regression.ipynb:88-106]()

### Prediction Process

After training, the model can make predictions on new data using the learned parameters.

**Diagram: Prediction Process**

```mermaid
flowchart LR
    A["Input features X"] --> B["Add intercept if needed"]
    B --> C["Compute z = X * theta"]
    C --> D["Apply sigmoid function h = 1/(1+e^-z)"]
    D --> E["Probabilities"]
    E --> F["Round to get class predictions"]
```

Sources: [sample/logistic_regression.ipynb:108-115]()

### Using the Implementation

The implementation is demonstrated using a subset of the Iris dataset:

1. The data is prepared by:
   - Loading the Iris dataset
   - Selecting the first two features
   - Creating a binary classification problem

2. The custom model is instantiated with specific hyperparameters:
   ```python
   model = LogisticRegression(lr=0.1, num_iter=300000)
   ```

3. The model is trained on the data:
   ```python
   model.fit(X, y)
   ```

4. Predictions are made and evaluated:
   ```python
   preds = model.predict(X)
   (preds == y).mean()  # Accuracy
   ```

5. The decision boundary is visualized using contour plots.

Sources: [sample/logistic_regression.ipynb:26-62](), [sample/logistic_regression.ipynb:126-145](), [sample/logistic_regression.ipynb:205-214]()

### Comparison with scikit-learn

The notebook also demonstrates how to use scikit-learn's implementation of logistic regression on the same dataset. This provides a useful comparison between the custom implementation and a production-ready one.

Key differences include:
- Implementation complexity: The custom implementation is more verbose and explicit
- Performance: scikit-learn's implementation is significantly faster
- Functionality: scikit-learn offers more options and optimizations

The performance difference is notable:
- Custom implementation: ~14.3 seconds training time
- scikit-learn implementation: <1 millisecond training time

Both implementations achieve the same accuracy (100%) on the example dataset.

Sources: [sample/logistic_regression.ipynb:225-307]()

## Learning Value

The implementation examples serve several educational purposes:

1. **Algorithmic Understanding**: By implementing algorithms from scratch, users gain a deeper understanding of the underlying mathematics and principles.

2. **Code Proficiency**: Working through these implementations improves coding skills specific to machine learning.

3. **Interview Preparation**: Many technical interviews require explaining or implementing machine learning algorithms, making these examples valuable practice resources.

4. **Comparative Analysis**: Seeing both custom and library implementations helps users understand the trade-offs between writing code from scratch versus using established libraries.

The logistic regression example specifically demonstrates:
- How to implement gradient descent optimization
- The mathematics behind logistic regression
- Proper use of vectorized operations for efficiency
- Visualization of decision boundaries

Sources: [sample/logistic_regression.ipynb:1-340]()

## Future Extensions

While currently focused on logistic regression, the Implementation Examples section could be expanded to include other fundamental algorithms such as:

- Linear regression
- Decision trees
- Support vector machines
- Neural networks
- Clustering algorithms

Each implementation would follow a similar pattern of explaining the algorithm, implementing it from scratch, and comparing with established libraries.

---

