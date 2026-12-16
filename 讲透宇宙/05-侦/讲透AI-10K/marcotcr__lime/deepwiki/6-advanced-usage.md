<!-- source: DeepWiki mcp.deepwiki.com · repo marcotcr/lime · page 6 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/discretize.py](lime/discretize.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/submodular_pick.py](lime/submodular_pick.py)
- [lime/tests/test_discretize.py](lime/tests/test_discretize.py)

</details>



This document covers advanced customization and configuration options for LIME. It is intended for users who need to extend LIME beyond its default functionality or fine-tune its parameters for specific use cases. For basic usage of LIME with common data types, see [Tutorials](#5).

## Table of Contents
- Custom Discretizers
- Custom Domain Mappers
- Parameter Tuning
- Advanced Sampling Methods
- Using SubmodularPick for Global Understanding

## LIME Customization Points

LIME provides several key extension points that allow users to customize its behavior for specific needs.

```mermaid
flowchart TD
    subgraph "Core Functionality"
        A["LimeBase"] --> B["explain_instance_with_data()"]
    end
    
    subgraph "Customizable Components"
        C["BaseDiscretizer"] -->|"Extend"| C1["Custom Discretizer"]
        D["DomainMapper"] -->|"Extend"| D1["Custom Domain Mapper"]
        E["Kernel Function"] -->|"Replace"| E1["Custom Kernel"]
        F["Model Regressor"] -->|"Replace"| F1["Custom Regressor"]
        G["Sampling Method"] -->|"Configure"| G1["'gaussian' or 'lhs'"]
        H["Feature Selection"] -->|"Configure"| H1["'auto', 'forward_selection', 'lasso_path', 'none'"]
    end
    
    subgraph "Advanced Use Cases"
        I["SubmodularPick"] -->|"Global Understanding"| J["Representative Explanations"]
        K["RecurrentTabularExplainer"] -->|"Specialized Explainer"| L["Time Series Analysis"]
    end
    
    A --- C
    A --- E
    A --- F
    A --- H
    B --- G
```

Sources: [lime/lime_tabular.py:117-468](), [lime/discretize.py:12-99](), [lime/submodular_pick.py:5-128]()

## Custom Discretizers

Discretizers convert continuous features into categorical ones, which can significantly impact the quality of LIME explanations. LIME provides several built-in discretizers, but you can also create custom ones by extending the `BaseDiscretizer` class.

### Understanding the Discretizer Architecture

```mermaid
classDiagram
    class BaseDiscretizer {
        <<abstract>>
        +__init__(data, categorical_features, feature_names, labels, random_state, data_stats)
        +bins(data, labels)* 
        +discretize(data)
        +undiscretize(data)
        +get_undiscretize_values(feature, values)
    }
    
    class QuartileDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class DecileDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class EntropyDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class StatsDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state, data_stats)
        +bins(data, labels)
    }
    
    class CustomDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    BaseDiscretizer <|-- QuartileDiscretizer
    BaseDiscretizer <|-- DecileDiscretizer 
    BaseDiscretizer <|-- EntropyDiscretizer
    BaseDiscretizer <|-- StatsDiscretizer
    BaseDiscretizer <|-- CustomDiscretizer
```

Sources: [lime/discretize.py:12-99](), [lime/discretize.py:150-173](), [lime/discretize.py:175-232]()

### Creating a Custom Discretizer

To create a custom discretizer:

1. Extend the `BaseDiscretizer` class
2. Implement the `bins()` method to define how features are discretized
3. The `bins()` method should return a list of numpy arrays, where each array contains the bin boundaries for a feature

Here's how to implement a custom discretizer:

```python
from lime.discretize import BaseDiscretizer
import numpy as np

class CustomDiscretizer(BaseDiscretizer):
    def __init__(self, data, categorical_features, feature_names, labels=None, random_state=None):
        BaseDiscretizer.__init__(self, data, categorical_features,
                                 feature_names, labels=labels,
                                 random_state=random_state)
    
    def bins(self, data, labels):
        """
        Custom binning strategy.
        Returns a list of arrays, where each array contains the bin boundaries
        for a feature.
        """
        bins = []
        for feature in self.to_discretize:
            # Your custom binning logic here
            # Example: Fixed-width binning
            min_val = np.min(data[:, feature])
            max_val = np.max(data[:, feature])
            # Create 5 equal-width bins
            bin_boundaries = np.linspace(min_val, max_val, 5)[1:-1]
            bins.append(bin_boundaries)
        return bins
```

The `bins()` method is the core of any discretizer. It should return a list of numpy arrays, where each array contains the bin boundaries for the corresponding feature. The built-in discretizers provide good examples of different binning strategies:

- `QuartileDiscretizer`: Creates bins at the 25th, 50th, and 75th percentiles
- `DecileDiscretizer`: Creates bins at every 10th percentile
- `EntropyDiscretizer`: Uses a decision tree to find optimal bin boundaries

Sources: [lime/discretize.py:90-98](), [lime/discretize.py:175-187](), [lime/discretize.py:190-202](), [lime/discretize.py:205-232]()

### Using a Custom Discretizer

To use your custom discretizer with a tabular explainer:

```python
import lime.lime_tabular

# Initialize your custom discretizer
discretizer = CustomDiscretizer(training_data, categorical_features, feature_names)

# Use the discretizer with LimeTabularExplainer
explainer = lime.lime_tabular.LimeTabularExplainer(
    training_data,
    discretize_continuous=True,
    discretizer=discretizer,  # Pass your custom discretizer here
    feature_names=feature_names,
    categorical_features=categorical_features
)
```

Sources: [lime/lime_tabular.py:126-256]()

## Custom Domain Mappers

Domain mappers translate LIME's internal representation to human-readable explanations. They map feature IDs to feature names and provide visualization logic. Custom domain mappers allow you to create specialized visualizations for your data.

### Domain Mapper Architecture

```mermaid
classDiagram
    class DomainMapper {
      <<abstract>>
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    class TableDomainMapper {
      +feature_names
      +feature_values
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name, show_table, show_all)
    }
    
    class TextDomainMapper {
      +indexed_string
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    class ImageDomainMapper {
      +image
      +segments
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    class CustomDomainMapper {
      +specialized_data
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    DomainMapper <|-- TableDomainMapper
    DomainMapper <|-- TextDomainMapper
    DomainMapper <|-- ImageDomainMapper
    DomainMapper <|-- CustomDomainMapper
```

Sources: [lime/lime_tabular.py:27-114]()

### Creating a Custom Domain Mapper

To create a custom domain mapper:

1. Extend the `DomainMapper` class from `lime.explanation`
2. Implement the `map_exp_ids()` method to map feature IDs to feature names
3. Implement the `visualize_instance_html()` method to generate custom visualizations

Example implementation (based on `TableDomainMapper`):

```python
from lime.explanation import DomainMapper
import json

class CustomDomainMapper(DomainMapper):
    def __init__(self, feature_names, feature_values, additional_data):
        """Initialize with custom parameters relevant to your domain."""
        self.feature_names = feature_names
        self.feature_values = feature_values
        self.additional_data = additional_data  # Domain-specific data
        
    def map_exp_ids(self, exp):
        """Maps feature IDs to feature names.
        
        Args:
            exp: list of tuples [(id, weight), (id, weight)]
            
        Returns:
            list of tuples (feature_name, weight)
        """
        return [(self.feature_names[x[0]], x[1]) for x in exp]
    
    def visualize_instance_html(self, exp, label, div_name, exp_object_name):
        """Creates custom HTML visualization.
        
        Args:
            exp: list of tuples [(id, weight), (id, weight)]
            label: label id (integer)
            div_name: div ID for rendering
            exp_object_name: name of JS explanation object
            
        Returns:
            HTML string for visualization
        """
        # Custom visualization logic here
        weights = [0] * len(self.feature_names)
        for x in exp:
            weights[x[0]] = x[1]
            
        out_list = list(zip(self.feature_names,
                          self.feature_values,
                          weights,
                          self.additional_data))  # Add custom data
        
        return u'''
            %s.show_custom_visualization(%s, %d, %s);
        ''' % (exp_object_name, json.dumps(out_list, ensure_ascii=False), label, div_name)
```

Sources: [lime/lime_tabular.py:27-114]()

### Using a Custom Domain Mapper

To use a custom domain mapper, you typically need to modify the `explain_instance()` method of your chosen explainer. This is more advanced than using a custom discretizer, as it requires deeper integration with LIME's internal logic.

Example integration with `LimeTabularExplainer`:

```python
# In your modified version of explain_instance
custom_mapper = CustomDomainMapper(feature_names, 
                                  feature_values,
                                  additional_data)

ret_exp = explanation.Explanation(custom_mapper,
                                 mode=self.mode,
                                 class_names=self.class_names)
```

Sources: [lime/lime_tabular.py:435-443]()

## Parameter Tuning

LIME has numerous parameters that can be tuned to improve explanation quality for specific use cases. Understanding these parameters is crucial for getting the best results.

### Key Parameters for Tabular Explainers

| Parameter | Description | Options | Impact |
|-----------|-------------|---------|--------|
| `kernel_width` | Controls locality of explanations | Float value (default: √features × 0.75) | Smaller values result in more local explanations |
| `feature_selection` | Method for selecting important features | 'auto', 'forward_selection', 'lasso_path', 'none' | Affects stability and fidelity of explanations |
| `discretize_continuous` | Whether to discretize continuous features | Boolean | Can improve explanation stability |
| `discretizer` | Method for discretizing continuous features | 'quartile', 'decile', 'entropy', or custom | Impacts granularity of explanations |
| `sample_around_instance` | Sample perturbations around instance vs. means | Boolean | True increases locality of explanations |
| `num_samples` | Number of perturbed samples to generate | Integer | Higher values may improve accuracy but increase computation time |
| `distance_metric` | Metric for computing locality weights | 'euclidean', 'cosine', etc. | Affects how locality is measured |
| `sampling_method` | Method for generating synthetic samples | 'gaussian', 'lhs' | Affects coverage of perturbation space |

Sources: [lime/lime_tabular.py:126-188](), [lime/lime_tabular.py:299-337]()

### Sampling Method Comparison

LIME supports two methods for generating synthetic samples:
- `gaussian`: Samples from a normal distribution (default)
- `lhs`: Latin Hypercube Sampling, which provides more even coverage of the feature space

Choosing between these methods can significantly impact the quality of explanations, especially for high-dimensional data or when features have complex interactions.

```mermaid
graph TD
    subgraph "Sampling Methods"
        A["sampling_method Parameter"] -->|"'gaussian'"| B["Gaussian Sampling"]
        A -->|"'lhs'"| C["Latin Hypercube Sampling"]
    end
    
    subgraph "Properties"
        B -->|"Properties"| D["- Random sampling from normal distribution
                              - Default method
                              - Simpler implementation"]
        C -->|"Properties"| E["- More uniform coverage of sample space
                              - Better for high-dimensional data
                              - More deterministic"]
    end
    
    subgraph "When to Use"
        D --> F["- Works well for most cases
                 - Faster computation
                 - More random perturbations"]
        E --> G["- High-dimensional data
                 - When feature interactions are important
                 - For more stable explanations across runs"]
    end
```

Sources: [lime/lime_tabular.py:475-578](), [lime/lime_tabular.py:521-532]()

### Configuring the Kernel Function

The kernel function determines how the proximity of perturbed samples to the original instance affects their importance in the explanation. By default, LIME uses an exponential kernel, but you can provide a custom kernel function for specialized needs.

```python
def custom_kernel(distance, kernel_width):
    """
    Custom kernel function that gives higher weight to closer samples.
    
    Args:
        distance: Distance between sample and original instance
        kernel_width: Kernel width parameter
        
    Returns:
        Float between 0 and 1 (weight)
    """
    return 1 / (1 + (distance / kernel_width)**2)

# Use the custom kernel with LimeTabularExplainer
explainer = lime.lime_tabular.LimeTabularExplainer(
    training_data,
    kernel=custom_kernel,
    kernel_width=0.5,  # Adjust based on your needs
    feature_names=feature_names
)
```

Sources: [lime/lime_tabular.py:248-256]()

## Using SubmodularPick for Global Understanding

While LIME primarily provides local explanations, the `SubmodularPick` class helps achieve global understanding by selecting a representative set of explanations.

```mermaid
flowchart TD
    A["Data Set"] --> B["SubmodularPick"]
    C["Prediction Function"] --> B
    B --> D["Generate Many Local Explanations"]
    D --> E["Create Explanation Matrix W"]
    E --> F["Compute Feature Importance Vector I"]
    F --> G["Select Representative Explanations via Greedy Algorithm"]
    G --> H["sp_explanations"] 
    
    subgraph "Result"
        H --> I["Representative Set of Local Explanations
                That Cover Important Features"]
    end
```

Sources: [lime/submodular_pick.py:5-128]()

### Key Parameters of SubmodularPick

| Parameter | Description | Default |
|-----------|-------------|---------|
| `explainer` | LIME explainer instance | Required |
| `data` | Dataset to explain | Required |
| `predict_fn` | Prediction function | Required |
| `method` | Method for generating candidates ('sample' or 'full') | 'sample' |
| `sample_size` | Number of instances to use if method='sample' | 1000 |
| `num_exps_desired` | Number of explanation objects to return | 5 |
| `num_features` | Maximum number of features per explanation | 10 |

```python
import lime
from lime import submodular_pick

# Initialize an explainer
explainer = lime.lime_tabular.LimeTabularExplainer(train_data, feature_names=feature_names)

# Use SubmodularPick to get representative explanations
sp_obj = submodular_pick.SubmodularPick(
    explainer,
    data=test_data,
    predict_fn=model.predict_proba,
    method='sample',
    sample_size=500,
    num_exps_desired=10,
    num_features=5
)

# Access the selected explanations
for exp in sp_obj.sp_explanations:
    print(exp.as_list())
```

Sources: [lime/submodular_pick.py:15-26](), [lime/submodular_pick.py:69-127]()

## Using Specialized Explainers

LIME provides specialized explainers for specific data types beyond the standard tabular, text, and image explainers.

### RecurrentTabularExplainer

The `RecurrentTabularExplainer` is designed for time series data processed by recurrent neural networks. It handles data with shape `(n_samples, n_timesteps, n_features)`.

```mermaid
flowchart TD
    A["RecurrentTabularExplainer"] -->|"Extends"| B["LimeTabularExplainer"]
    C["Time Series Data
      (n_samples, n_timesteps, n_features)"] -->|"Input"| A
    A -->|"Reshapes to"| D["Flattened Data
         (n_samples, n_timesteps * n_features)"]
    E["RNN Model"] -->|"Prediction Function"| F["_make_predict_proba Wrapper"]
    F -->|"Reshapes back to"| G["(n_samples, n_features, n_timesteps)"]
    F -->|"Calls"| E
    G -->|"Transpose to"| H["(n_samples, n_timesteps, n_features)"]
    A -->|"Uses"| F
    D -->|"Processed by"| B
```

Sources: [lime/lime_tabular.py:581-730]()

Example usage:

```python
import lime.lime_tabular

# For RNN data with shape (samples, timesteps, features)
explainer = lime.lime_tabular.RecurrentTabularExplainer(
    training_data,  # Shape: (samples, timesteps, features)
    feature_names=feature_names,
    class_names=class_names
)

# Explain an instance
explanation = explainer.explain_instance(
    data_row,  # Shape: (timesteps, features)
    classifier_fn=model.predict_proba,
    num_features=10
)
```

The `RecurrentTabularExplainer` handles the reshaping of data automatically, making it easier to work with time series models.

Sources: [lime/lime_tabular.py:581-730](), [lime/lime_tabular.py:670-684]()

## Summary

This document covered the advanced usage options for LIME, including:

1. Creating custom discretizers for specialized binning strategies
2. Implementing custom domain mappers for specialized visualizations
3. Tuning LIME parameters for optimal explanations
4. Using different sampling methods for generating perturbations
5. Applying SubmodularPick for global understanding
6. Working with specialized explainers for time series data

These advanced features allow you to adapt LIME to a wide range of use cases beyond the basic examples covered in the tutorials.

---

