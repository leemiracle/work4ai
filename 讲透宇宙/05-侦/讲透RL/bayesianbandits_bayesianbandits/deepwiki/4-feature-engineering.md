<!-- source: DeepWiki mcp.deepwiki.com · repo bayesianbandits/bayesianbandits · page 4 Feature Engineering · fetched 2026-12-07 -->

# Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_arm_featurizer.py](bayesianbandits/_arm_featurizer.py)
- [bayesianbandits/featurizers/__init__.py](bayesianbandits/featurizers/__init__.py)
- [bayesianbandits/featurizers/_arm_column.py](bayesianbandits/featurizers/_arm_column.py)
- [bayesianbandits/featurizers/_function.py](bayesianbandits/featurizers/_function.py)
- [bayesianbandits/pipelines/_agent.py](bayesianbandits/pipelines/_agent.py)
- [bayesianbandits/policies/_epsilon_greedy.py](bayesianbandits/policies/_epsilon_greedy.py)
- [tests/test_arm_column_featurizer.py](tests/test_arm_column_featurizer.py)
- [tests/test_arm_featurizer.py](tests/test_arm_featurizer.py)

</details>



This document covers the feature engineering capabilities in the bayesianbandits library, focusing on transforming context and action information into appropriate feature representations for shared model bandits. The system provides both arm-level featurizers for contextual bandits and agent-level preprocessing pipelines.

For information about the Bayesian estimators that consume these features, see [Bayesian Estimators](#3). For details on agent types and their usage patterns, see [Agent Types](#2.2).

## Core Abstractions

The feature engineering system is built around the `ArmFeaturizer` protocol, which defines how context features are transformed based on action tokens in shared model bandits. This enables efficient batch processing where a single model can handle multiple arm-context pairs.

### ArmFeaturizer Protocol

The `ArmFeaturizer` abstract base class provides the interface for vectorized arm feature transformation:

```mermaid
graph TB
    subgraph "ArmFeaturizer Interface"
        ArmFeaturizer["ArmFeaturizer&lt;TokenType&gt;"]
        transform["transform(X, action_tokens)"]
        
        ArmFeaturizer --> transform
    end
    
    subgraph "Input Processing"
        X["X: Sized<br/>(n_contexts, n_features)"]
        tokens["action_tokens: Sequence&lt;TokenType&gt;<br/>(n_arms)"]
        
        X --> transform
        tokens --> transform
    end
    
    subgraph "Output Format"
        output["X_transformed<br/>(n_contexts * n_arms, n_features_out)"]
        stacked["Stacked format:<br/>• Rows 0:n_contexts → arm 0<br/>• Rows n_contexts:2*n_contexts → arm 1<br/>• etc."]
        
        transform --> output
        output --> stacked
    end
```

Sources: [bayesianbandits/_arm_featurizer.py:18-69]()

The key design principle is that features are "stacked" such that each context is repeated for each arm, with arm-specific features appended. This allows a single model to process all arm-context pairs efficiently.

## Built-in Featurizers

The library provides two concrete implementations of `ArmFeaturizer` for common use cases:

### ArmColumnFeaturizer

The `ArmColumnFeaturizer` appends arm tokens as an additional column to context features, enabling integration with sklearn transformers:

```mermaid
graph LR
    subgraph "Input"
        X_in["X: (2, 2)<br/>[[1, 2],<br/> [3, 4]]"]
        tokens_in["action_tokens: [0, 1, 2]"]
    end
    
    subgraph "ArmColumnFeaturizer"
        tile["Tile contexts<br/>for each arm"]
        append["Append arm tokens<br/>as column"]
    end
    
    subgraph "Output"
        X_out["X_transformed: (6, 3)<br/>[[1, 2, 0],<br/> [3, 4, 0],<br/> [1, 2, 1],<br/> [3, 4, 1],<br/> [1, 2, 2],<br/> [3, 4, 2]]"]
    end
    
    X_in --> tile
    tokens_in --> append
    tile --> append
    append --> X_out
```

Sources: [bayesianbandits/featurizers/_arm_column.py:17-162]()

Key features:
- Preserves pandas DataFrame structure when input is a DataFrame
- Supports arbitrary token types (int, float, str, etc.)
- Configurable column name via `column_name` parameter
- Handles empty action tokens gracefully

### FunctionArmFeaturizer

The `FunctionArmFeaturizer` wraps user-provided functions to create custom featurizers:

```mermaid
graph TB
    subgraph "User Function"
        func["func(X, action_tokens)<br/>→ 3D array<br/>(n_contexts, n_features_out, n_arms)"]
    end
    
    subgraph "FunctionArmFeaturizer"
        wrapper["FunctionArmFeaturizer(func)"]
        validate["Validate 3D output<br/>dimensions"]
        reshape["Reshape to stacked format<br/>(n_contexts * n_arms, n_features_out)"]
        
        wrapper --> validate
        validate --> reshape
    end
    
    subgraph "Common Patterns"
        onehot["One-hot encoding<br/>for discrete actions"]
        polynomial["Polynomial features<br/>for continuous actions"]
        interaction["Context-action<br/>interactions"]
        
        func --> onehot
        func --> polynomial
        func --> interaction
    end
    
    func --> wrapper
```

Sources: [bayesianbandits/featurizers/_function.py:14-131]()

The function must return a 3D array with shape `(n_contexts, n_features_out, n_arms)`, which is then reshaped to the standard stacked format.

## Agent-level Preprocessing

The `AgentPipeline` system enables preprocessing at the agent level using sklearn-compatible transformers:

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        raw_input["Raw Input<br/>(any format)"]
        steps["Preprocessing Steps<br/>[(name, transformer), ...]"]
    end
    
    subgraph "AgentPipeline Factory"
        factory["AgentPipeline(steps, final_agent)"]
        contextual_check{"Is ContextualAgent?"}
        
        factory --> contextual_check
    end
    
    subgraph "Pipeline Types"
        contextual_pipeline["ContextualAgentPipeline<br/>Transforms X before agent"]
        noncontextual_pipeline["NonContextualAgentPipeline<br/>No transformation needed"]
        
        contextual_check -->|Yes| contextual_pipeline
        contextual_check -->|No| noncontextual_pipeline
    end
    
    subgraph "Agent Delegation"
        wrapped_agent["Wrapped Agent<br/>pull(), update(), etc."]
        
        contextual_pipeline --> wrapped_agent
        noncontextual_pipeline --> wrapped_agent
    end
    
    raw_input --> steps
    steps --> factory
```

Sources: [bayesianbandits/pipelines/_agent.py:414-478]()

### Preprocessing Pipeline Flow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "ContextualAgentPipeline"
    participant Transformers as "Preprocessing Steps"
    participant Agent as "Wrapped Agent"
    
    User->>Pipeline: pull(X_raw)
    Pipeline->>Transformers: transform(X_raw)
    Transformers-->>Pipeline: X_transformed
    Pipeline->>Agent: pull(X_transformed)
    Agent-->>Pipeline: selected_arms
    Pipeline-->>User: selected_arms
    
    User->>Pipeline: update(X_raw, y)
    Pipeline->>Transformers: transform(X_raw)
    Transformers-->>Pipeline: X_transformed
    Pipeline->>Agent: update(X_transformed, y)
```

Sources: [bayesianbandits/pipelines/_agent.py:122-167]()

Key constraints:
- All transformers must be either stateless or pre-fitted
- No fitting occurs during online learning
- Common stateless transformers: `FunctionTransformer`, `FeatureHasher`, `HashingVectorizer`
- Stateful transformers like `StandardScaler` must be fit on historical data first

## Integration with sklearn

The feature engineering system is designed for seamless integration with sklearn's preprocessing ecosystem:

### ColumnTransformer Integration

```mermaid
graph TB
    subgraph "Data Flow"
        context["Context Features<br/>[feature1, feature2]"]
        arm_column["ArmColumnFeaturizer<br/>Append arm tokens"]
        combined["Combined Features<br/>[feature1, feature2, arm_token]"]
        
        context --> arm_column
        arm_column --> combined
    end
    
    subgraph "ColumnTransformer"
        ct["ColumnTransformer"]
        context_transform["Context Processing<br/>StandardScaler([0, 1])"]
        arm_transform["Arm Processing<br/>OneHotEncoder([2])"]
        
        combined --> ct
        ct --> context_transform
        ct --> arm_transform
    end
    
    subgraph "Final Features"
        final["Final Feature Matrix<br/>[scaled_features, one_hot_arms]"]
        
        context_transform --> final
        arm_transform --> final
    end
```

Sources: [bayesianbandits/featurizers/_arm_column.py:50-84](), [tests/test_arm_column_featurizer.py:162-186]()

### Common Transformation Patterns

| Pattern | Implementation | Use Case |
|---------|----------------|----------|
| Discrete Arms | `ArmColumnFeaturizer` + `OneHotEncoder` | Categorical actions (products, ads) |
| Continuous Arms | `ArmColumnFeaturizer` + `PolynomialFeatures` | Continuous actions (prices, doses) |
| Custom Features | `FunctionArmFeaturizer` | Domain-specific transformations |
| Context Preprocessing | `AgentPipeline` | Text vectorization, scaling |

Sources: [bayesianbandits/featurizers/_arm_column.py:45-84](), [tests/test_arm_column_featurizer.py:187-207]()

## Advanced Usage Patterns

### Pandas DataFrame Support

The `ArmColumnFeaturizer` preserves DataFrame structure and column names when working with pandas:

```python
# Input DataFrame
df = pd.DataFrame({'user_age': [25, 30], 'user_income': [50000, 60000]})

# Transform with arm tokens
featurizer = ArmColumnFeaturizer(column_name='product_id')
df_with_arms = featurizer.transform(df, action_tokens=['A', 'B', 'C'])

# Result: DataFrame with columns ['user_age', 'user_income', 'product_id']
```

Sources: [bayesianbandits/featurizers/_arm_column.py:71-84]()

### High-dimensional Feature Engineering

For large action spaces, the system supports efficient sparse operations:

```mermaid
graph LR
    subgraph "High-dimensional Context"
        sparse_context["Sparse Context<br/>(n_contexts, n_features)"]
        large_action_space["Large Action Space<br/>(n_arms >> 1000)"]
    end
    
    subgraph "Efficient Processing"
        function_featurizer["FunctionArmFeaturizer<br/>Custom sparse operations"]
        sparse_output["Sparse Output<br/>Memory efficient"]
    end
    
    subgraph "Model Integration"
        bayesian_glm["BayesianGLM<br/>Sparse matrix support"]
        sparse_precision["Sparse precision<br/>matrix operations"]
    end
    
    sparse_context --> function_featurizer
    large_action_space --> function_featurizer
    function_featurizer --> sparse_output
    sparse_output --> bayesian_glm
    bayesian_glm --> sparse_precision
```

Sources: [bayesianbandits/featurizers/_function.py:53-73]()

### Error Handling and Validation

The system provides comprehensive error handling for common issues:

- **Unfitted transformers**: Clear error messages for stateful transformers not fitted before use
- **Dimension mismatches**: Validation that function outputs match expected dimensions
- **Empty action spaces**: Graceful handling of empty `action_tokens` lists
- **Type compatibility**: Automatic dtype handling for mixed token types

Sources: [bayesianbandits/pipelines/_agent.py:42-55](), [bayesianbandits/featurizers/_function.py:112-125]()

---

