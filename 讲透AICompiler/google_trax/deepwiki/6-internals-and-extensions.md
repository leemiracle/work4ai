<!-- source: DeepWiki mcp.deepwiki.com · repo google/trax · page 6 Internals and Extensions · fetched 2026-11-17 -->

# Internals and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.travis.yml](.travis.yml)
- [oss_scripts/oss_pip_install.sh](oss_scripts/oss_pip_install.sh)
- [oss_scripts/oss_tests.sh](oss_scripts/oss_tests.sh)
- [trax/tf_numpy/examples/mnist/model.py](trax/tf_numpy/examples/mnist/model.py)
- [trax/tf_numpy/extensions/extensions.py](trax/tf_numpy/extensions/extensions.py)
- [trax/tf_numpy/extensions/extensions_test.py](trax/tf_numpy/extensions/extensions_test.py)
- [trax/tf_numpy/jax_tests/config.py](trax/tf_numpy/jax_tests/config.py)
- [trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py](trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py)
- [trax/tf_numpy/jax_tests/lax_numpy_test.py](trax/tf_numpy/jax_tests/lax_numpy_test.py)
- [trax/tf_numpy/jax_tests/test_util.py](trax/tf_numpy/jax_tests/test_util.py)
- [trax/tf_numpy/jax_tests/vmap_test.py](trax/tf_numpy/jax_tests/vmap_test.py)
- [trax/tf_numpy/numpy/__init__.py](trax/tf_numpy/numpy/__init__.py)
- [trax/tf_numpy/numpy_impl/tests/array_ops_test.py](trax/tf_numpy/numpy_impl/tests/array_ops_test.py)
- [trax/trax2keras_test.py](trax/trax2keras_test.py)

</details>



This page documents the internal systems and extension mechanisms in Trax, focusing on the TensorFlow-NumPy integration (tf_numpy) and the functional programming extensions like `jit` and `grad`. For information about the core architecture and training system, see [Core Architecture](#2), and for information about the layers system, see [Layer System](#2.1).

## TensorFlow-NumPy Integration Overview

The `tf_numpy` module in Trax provides a NumPy-like API implemented using TensorFlow, allowing Trax to leverage TensorFlow's execution engine while offering a familiar NumPy-like interface. This is a critical bridging component that enables Trax to have a backend-agnostic mathematics library.

### TensorFlow-NumPy Architecture

```mermaid
graph TD
    subgraph "tf_numpy Module Structure"
        TFNumPy["trax.tf_numpy"] --> NumPy["trax.tf_numpy.numpy"]
        TFNumPy --> Extensions["trax.tf_numpy.extensions"]
        TFNumPy --> JAXTests["trax.tf_numpy.jax_tests"]
        
        NumPy --> TFNumPyNative["tensorflow.experimental.numpy"]
        NumPy --> NumPyImpl["trax.tf_numpy.numpy_impl"]
        
        NumPyImpl --> ArrayOps["array_ops.py"]
        NumPyImpl --> MathOps["math_ops.py"]
        NumPyImpl --> Arrays["arrays.py"]
        NumPyImpl --> DTypes["dtypes.py"]
        
        Extensions --> ExtensionsMod["extensions.py"]
        ExtensionsMod --> JIT["jit()"]
        ExtensionsMod --> GRAD["grad()"]
        ExtensionsMod --> VJP["vjp()"]
        ExtensionsMod --> CustomGrad["custom_grad()"]
        
        JAXTests --> LaxTests["lax_numpy_test.py"]
        JAXTests --> IndexingTests["lax_numpy_indexing_test.py"]
        JAXTests --> VMapTest["vmap_test.py"]
    end
    
    TF["tensorflow.compat.v2"] --> TFNumPy
    Trax["trax.fastmath"] --> TFNumPy
```

Sources: [trax/tf_numpy/numpy/__init__.py](), [trax/tf_numpy/extensions/extensions.py](), [trax/tf_numpy/jax_tests/lax_numpy_test.py](), [trax/tf_numpy/jax_tests/test_util.py]()

The `tf_numpy` module has three main components:

1. **NumPy API Implementation**: A compatibility layer that prioritizes using TensorFlow's official NumPy-compatible APIs (`tensorflow.experimental.numpy`), but falls back to a custom implementation in `trax.tf_numpy.numpy_impl` if needed.

2. **Extensions**: JAX-like functional programming primitives (`jit`, `grad`, `vjp`, etc.) implemented on top of TensorFlow.

3. **JAX Tests**: Test suites borrowed from JAX to ensure API compatibility, allowing code written for JAX to work with minimal modifications.

## Functional Extensions

The `extensions` module provides JAX-like functional programming primitives that transform Python functions. These are key to Trax's ability to optimize computational graphs and perform automatic differentiation.

### Function Transformation Workflow

```mermaid
graph TD
    subgraph "Function Transformation Flow"
        F["Python Function f"] --> JIT["jit(f)"]
        F --> GRAD["grad(f)"]
        F --> VJP["vjp(f)"]
        
        JIT --> TFFunction["tf.function Decorated f"]
        GRAD --> GradTape["tf.GradientTape Wrapped f"]
        VJP --> VJPFunction["Vector-Jacobian Product f"]
        
        TFFunction --> XLA["XLA Compilation (optional)"]
        GradTape --> BackProp["Automatic Differentiation"]
        VJPFunction --> Gradients["Custom Gradients"]
    end
    
    Inputs["Input Arrays/Tensors"] --> F
    XLA --> OptimizedExecution["Optimized Execution"]
    BackProp --> ComputedGradients["Computed Gradients"]
    Gradients --> CustomDerivatives["Custom Derivatives"]
```

Sources: [trax/tf_numpy/extensions/extensions.py:283-384](), [trax/tf_numpy/extensions/extensions.py:217-261](), [trax/tf_numpy/extensions/extensions.py:175-213]()

### Key Extension Functions

#### JIT (Just-In-Time) Compilation

The `jit` function compiles Python functions for more efficient execution, similar to JAX's `jit`. It's implemented in [trax/tf_numpy/extensions/extensions.py:283-384]() and uses TensorFlow's `tf.function` decorator with several additional features:

- Handles conversion between TensorFlow tensors and Trax's NumPy arrays
- Supports marking arguments as static (not traced)
- Provides optional XLA compilation with `xla_forced_compile=True` 
- Supports custom input signatures

```python
def jit(f, static_argnums=(), xla_forced_compile=False, input_signature=None,
        autograph=False, experimental_compile=False):
  """Returns a function that runs a trace-compiled version of `f`."""
  @tf.function(input_signature=input_signature, autograph=autograph,
               experimental_compile=experimental_compile)
  def _tf_f(*args, **kwargs):
    # Convert TF tensors to tf_numpy arrays
    np_args = _tf_to_np(args)
    kwargs = {k: _tf_to_np(v) for k, v in kwargs.items()}
    
    # Handle optional XLA compilation
    if xla_forced_compile:
      # Force XLA compilation
      np_out = tf.xla.experimental.compile(lambda: f_(*np_args, **kwargs))
    else:
      # Regular execution
      np_out = f(*np_args, **kwargs)
    return np_out
  
  # Function to be returned
  def _f(*args, **kwargs):
    # Handle static arguments
    args = [_canonicalize_jit_arguments(arg) if i not in static_argnums else arg
            for i, arg in enumerate(args)]
    kwargs = {k: _canonicalize_jit_arguments(v) for k, v in kwargs.items()}
    tf_out = _tf_f(*args, **kwargs)
    return _tf_to_np(tf_out)
  
  _f.tf_function = _tf_f
  return _f
```

#### Gradient Computation (grad)

The `grad` function computes derivatives of Python functions, similar to JAX's `grad`. It's implemented in [trax/tf_numpy/extensions/extensions.py:217-261]() using TensorFlow's `GradientTape` API:

```python
def grad(f, has_aux=False):
  """Returns a function that computes gradient of f.
  
  Args:
    f: a function of type (params, *args) -> scalar
    has_aux: whether f returns additional auxiliary data
  
  Returns:
    A gradient function of type (params, *args) -> gradients
  """
  def _f(params, *args):
    with tf.GradientTape() as g:
      g.watch(tf.nest.flatten(params))
      outputs = f(params, *args)
      if has_aux:
        np_loss, aux = outputs
      else:
        np_loss = outputs
      
      # Check that result is a scalar
      if not isinstance(np_loss, tf_np.ndarray):
        raise ValueError("The result of the function to take gradient must be an ndarray.")
      if not np_loss.shape.is_compatible_with([]):
        raise ValueError("The result of the function to take gradient must be a scalar.")
      
      # Compute gradients
      tf_grads = g.gradient(np_loss, params)
      
      if has_aux:
        res = (tf_grads, aux)
      else:
        res = tf_grads
      return _tf_to_np(res)
  
  return _f
```

#### Vector-Jacobian Products (vjp)

The `vjp` function returns both the result of a function and a function to compute vector-Jacobian products. It's implemented in [trax/tf_numpy/extensions/extensions.py:175-213]() and is useful for reverse-mode differentiation:

```python
def vjp(f, *primals, has_aux=False):
  """Returns the result and the VJP function of `f`.
  
  Args:
    f: function to compute VJP for
    *primals: the inputs to f
    has_aux: whether f returns auxiliary outputs
    
  Returns:
    A pair (y, vjpfun) or tuple (y, vjpfun, aux) if has_aux is True
  """
  with tf.GradientTape(persistent=True) as tape:
    tape.watch(tf.nest.flatten(primals))
    outputs = f(*primals)
    if has_aux:
      np_out, aux = outputs
    else:
      np_out = outputs

    def _vjp(dy):
      tf_dx = tape.gradient(np_out, primals, output_gradients=dy)
      return _tf_to_np(tf_dx)

  if has_aux:
    ret = (np_out, _vjp, aux)
  else:
    ret = (np_out, _vjp)
  return ret
```

#### Custom Gradients

The `custom_grad` function allows defining functions with custom gradients, implemented in [trax/tf_numpy/extensions/extensions.py:130-172](). This is useful for implementing numerically stable operations or operations with specialized gradients:

```python
def custom_grad(f_vjp, f_original=None):
  """Decorator to define a function with a custom gradient.
  
  Args:
    f_vjp: function that computes both the output and the VJP function
    f_original: not used, for compatibility with JAX
    
  Returns:
    A function with custom gradient
  """
  @tf.custom_gradient
  def tf_f(*tf_args, **tf_kwargs):
    np_args = _tf_to_np(tf_args)
    np_kwargs = _tf_to_np(tf_kwargs)
    np_y, np_vjp = f_vjp(*np_args, **np_kwargs)
    tf_y = np_y

    def tf_vjp(*flat_tf_dy):
      tf_dy = tf.nest.pack_sequence_as(tf_y, flat_tf_dy)
      np_dy = _tf_to_np(tf_dy)
      np_dx = np_vjp(np_dy)
      return tf.nest.flatten(np_dx)

    return tf_y, tf_vjp

  def np_f(*args, **kwargs):
    return _tf_to_np(tf_f(*args), **kwargs)

  return np_f
```

### Array Manipulation Extensions

The `extensions` module also provides several array manipulation functions that mirror JAX's functionality:

- `index_update`, `index_add`, `index_min`, `index_max`: Pure array indexing operations that return new arrays with specific indices updated.
- `logsumexp`: Numerically stable computation of log(sum(exp(x)))
- `expit`: Computes 1 / (1 + exp(-x))
- `erf`: Computes the Gauss error function

Sources: [trax/tf_numpy/extensions/extensions.py:487-613]()

## Integration with Trax

The TensorFlow-NumPy integration allows Trax to support interoperability with the broader TensorFlow ecosystem while maintaining a functional programming style similar to JAX.

### Backend Integration Architecture

```mermaid
graph TD
    subgraph "Trax Backend System"
        FastMath["trax.fastmath"] --> BackendSwitch["Backend Selection"]
        BackendSwitch --> TFBackend["tensorflow-numpy Backend"]
        BackendSwitch --> JAXBackend["jax Backend"]
        
        TFBackend --> TF_numpy["trax.tf_numpy"]
        JAXBackend --> JAX["jax Module"]
        
        FastMath --> NumPyAPI["NumPy-like API"]
        TF_numpy --> TensorFlow["tensorflow.compat.v2"]
        JAX --> XLA["XLA Compiler"]
        
        Layers["trax.layers"] --> FastMath
        Models["trax.models"] --> Layers
        Training["trax.supervised"] --> Models
    end
    
    Models --> Trax2Keras["trax.trax2keras"]
    Trax2Keras --> KerasModels["tf.keras.Model"]
```

Sources: [trax/trax2keras_test.py:36-192]()

### Trax to Keras Conversion

The `trax2keras` module allows converting Trax models to Keras models through the `AsKeras` wrapper class tested in [trax/trax2keras_test.py:36-192](). This enables interoperability with TensorFlow's ecosystem, including:

- Using Trax models in TensorFlow-specific workflows
- Exporting models with the SavedModel format
- Deploying models with TensorFlow Serving
- Using TensorFlow-specific tools and visualizations

The `AsKeras` wrapper handles:
- Converting between Trax and TensorFlow data formats
- Managing weights and state consistently
- Handling random number generation
- Supporting TensorFlow's automatic differentiation

## Testing and Compatibility

The `tf_numpy` module includes extensive testing to ensure compatibility with both NumPy and JAX APIs.

### JAX Compatibility Tests

The `jax_tests` directory contains tests that verify that the TensorFlow-NumPy implementation matches JAX's behavior:

- **Basic NumPy Tests**: Tests for NumPy operations in [trax/tf_numpy/jax_tests/lax_numpy_test.py:477-768]()
- **Indexing Tests**: Tests for advanced indexing operations in [trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py:77-641]()
- **Vectorized Mapping Tests**: Tests for `vmap`-like functionality in [trax/tf_numpy/jax_tests/vmap_test.py:28-167]()

These tests ensure that code written for JAX can be easily ported to Trax with minimal changes, making it possible to leverage both ecosystems.

### Extension Tests

The extensions are tested in [trax/tf_numpy/extensions/extensions_test.py:93-748](), which verifies that:

- JIT compilation works correctly and avoids unnecessary retracing
- Gradient computation is accurate compared to TensorFlow's built-in gradients
- Custom gradients work as expected
- Array operations produce the expected results

## Example Applications

### MNIST Example

A simple example of using the TensorFlow-NumPy integration is provided in [trax/tf_numpy/examples/mnist/model.py:25-132](), which demonstrates:

```python
class Model(object):
  """A simple neural network with dense layers and sigmoid non-linearity."""

  def __init__(self, hidden_layers, input_size=784, num_classes=10):
    # Initialize weights with NumPy-style API
    self.weights = []
    self.biases = []
    for i in range(len(hidden_layers) - 1):
      self.weights.append(
          np.array(
              np.random.randn(hidden_layers[i + 1], hidden_layers[i]),
              copy=False,
              dtype=float32))
      self.biases.append(
          np.array(
              np.random.randn(hidden_layers[i + 1]), copy=False, dtype=float32))

  def train(self, x, y, learning_rate=0.01):
    """Runs a single training pass."""
    x = np.array(x, copy=False)
    y = np.array(y, copy=False)

    # Use TensorFlow's GradientTape API with NumPy-like arrays
    wb_tensors = self.weights + self.biases
    with tf.GradientTape() as g:
      g.watch(wb_tensors)
      loss = mean_squared_error(self.forward(x), y)
    gradients = g.gradient(loss, wb_tensors)
    gradients = [np.asarray(grad) for grad in gradients]

    # Update weights and biases with gradients
    for v, dv in zip(self.weights + self.biases, gradients):
      new_weights_and_biases.append(v - learning_rate * dv)
```

This example showcases how to combine TensorFlow's automatic differentiation with NumPy-like syntax, which is the core value proposition of the TensorFlow-NumPy integration.

## Configuration and Infrastructure

### CI/CD and Testing Infrastructure

The TensorFlow-NumPy integration is tested in Trax's CI/CD pipeline:

- **Travis CI**: Runs tests for the library components in [.travis.yml:1-19]()
- **GitHub Actions**: Runs tests across different Python and TensorFlow versions in [.github/workflows/build.yaml:15-91]()

The tests can be run separately as specified in [oss_scripts/oss_tests.sh:1-143](), with dependencies managed by [oss_scripts/oss_pip_install.sh:1-51]().

Test coverage is tracked with configuration in [.coveragerc:1-17](), ensuring high-quality code.

## Summary

The Trax Internals and Extensions system, particularly the TensorFlow-NumPy integration, provides a powerful foundation for the library:

1. It enables a familiar NumPy-like API that works with TensorFlow's execution engine
2. It provides JAX-like functional programming primitives for optimization and differentiation  
3. It ensures compatibility with both NumPy and JAX codebases
4. It allows interoperability with the broader TensorFlow ecosystem

This system makes Trax flexible, efficient, and easy to use for machine learning research and development.

Sources: [trax/tf_numpy/extensions/extensions.py](), [trax/tf_numpy/numpy/__init__.py](), [trax/tf_numpy/jax_tests/lax_numpy_test.py](), [trax/trax2keras_test.py]()

---

