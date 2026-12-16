<!-- source: DeepWiki mcp.deepwiki.com · repo BVLC/caffe · page 5 Python Interface · fetched 2026-11-19 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/detection.ipynb](examples/detection.ipynb)
- [examples/net_surgery.ipynb](examples/net_surgery.ipynb)
- [examples/siamese/mnist_siamese.ipynb](examples/siamese/mnist_siamese.ipynb)
- [include/caffe/layer_factory.hpp](include/caffe/layer_factory.hpp)
- [python/caffe/__init__.py](python/caffe/__init__.py)
- [python/caffe/_caffe.cpp](python/caffe/_caffe.cpp)
- [python/caffe/classifier.py](python/caffe/classifier.py)
- [python/caffe/detector.py](python/caffe/detector.py)
- [python/caffe/draw.py](python/caffe/draw.py)
- [python/caffe/io.py](python/caffe/io.py)
- [python/caffe/pycaffe.py](python/caffe/pycaffe.py)
- [python/caffe/test/test_io.py](python/caffe/test/test_io.py)
- [python/caffe/test/test_layer_type_list.py](python/caffe/test/test_layer_type_list.py)
- [python/caffe/test/test_nccl.py](python/caffe/test/test_nccl.py)
- [python/classify.py](python/classify.py)
- [python/detect.py](python/detect.py)
- [python/draw_net.py](python/draw_net.py)
- [python/train.py](python/train.py)

</details>



The Python Interface (PyCaffe) provides a Pythonic wrapper around Caffe's C++ implementation, making it easy to define, train, and deploy deep learning models from Python. This page documents how to use the Python API for Caffe, including its core classes, data handling utilities, and common usage patterns.

For information about model definition via the NetSpec Python API, see [Net Specification](#4.1).

## Overview

PyCaffe consists of several components:
- Core classes (`Net`, `Solver`, `Blob`, `Layer`) that expose Caffe's functionality
- Utilities for data preprocessing and I/O
- High-level interfaces for classification and detection
- Visualization tools for network architecture

```mermaid
graph TD
    subgraph "Python Interface Structure"
        init["__init__.py<br>Exports main classes"]
        pycaffe["pycaffe.py<br>Pythonic wrapper"]
        _caffe["_caffe.so<br>C++ extension module"]
        io["io.py<br>Data I/O utilities"]
        class["classifier.py<br>Classification interface"]
        detect["detector.py<br>Detection interface"]
        draw["draw.py<br>Network visualization"]
    end
    
    init --> pycaffe
    init --> _caffe
    init --> io
    init --> class
    init --> detect
    init --> draw
    
    pycaffe --> _caffe
    class --> pycaffe
    detect --> pycaffe
    draw --> _caffe
```

Sources: [python/caffe/__init__.py:1-9](), [python/caffe/pycaffe.py:1-16](), [python/caffe/_caffe.cpp:1-22]()

## Installation and Setup

PyCaffe is built automatically when you compile Caffe with Python support. Make sure your `PYTHONPATH` environment variable includes the `python` directory of your Caffe installation.

Basic usage:

```python
import caffe
# Use CPU mode
caffe.set_mode_cpu()
# Or use GPU mode
# caffe.set_mode_gpu()
# caffe.set_device(0)  # Use first GPU
```

Sources: [python/caffe/_caffe.cpp:50-52]()

## Core Components

### Net Class

The `Net` class is the central component representing a neural network. It provides methods for forwarding data through the network, backward propagation, and accessing internal network state.

```mermaid
graph TD
    subgraph "Net Class Structure"
        net["Net"]
        blobs["blobs<br>(Data containers)"]
        params["params<br>(Learnable parameters)"]
        layers["layers<br>(Computational units)"]
        forward["forward()<br>(Forward pass)"]
        backward["backward()<br>(Backward pass)"]
    end
    
    net --> blobs
    net --> params
    net --> layers
    net --> forward
    net --> backward
    
    blobs --> forward
    forward --> blobs
    blobs --> backward
    backward --> blobs
    params --> forward
    backward --> params
```

Creating and using a Net:

```python
# Load a network from model definition and pre-trained weights
net = caffe.Net('model.prototxt', 'model.caffemodel', caffe.TEST)

# Forward pass
outputs = net.forward()  # Forward all layers
# or
outputs = net.forward(end='conv1')  # Forward to a specific layer
# or 
outputs = net.forward(blobs=['loss', 'accuracy'])  # Forward and return specific blobs

# Backward pass
gradients = net.backward()  # Backward through all layers
```

Key properties:
- `blobs`: Dictionary of data blobs (OrderedDict)
- `params`: Dictionary of network parameters (OrderedDict)
- `layers`: List of network layers
- `inputs`: List of input blob names
- `outputs`: List of output blob names

Sources: [python/caffe/pycaffe.py:24-102](), [python/caffe/pycaffe.py:137-182](), [python/caffe/_caffe.cpp:108-165]()

### Solver Class

The `Solver` class handles network optimization during training. Caffe provides several solver types:
- `SGDSolver`: Stochastic Gradient Descent
- `NesterovSolver`: SGD with Nesterov momentum
- `AdaGradSolver`: Adaptive Gradient
- `RMSPropSolver`: Root Mean Square Propagation
- `AdaDeltaSolver`: Adaptive learning rate method
- `AdamSolver`: Adaptive Moment Estimation

Creating and using a Solver:

```python
# Create a solver from a solver definition file
solver = caffe.SGDSolver('solver.prototxt')

# Train for a specific number of iterations
solver.solve()  # Train for iterations specified in solver.prototxt
# or
solver.step(1000)  # Train for 1000 iterations

# Access the network
net = solver.net
```

Key properties:
- `net`: The network being optimized
- `test_nets`: List of networks for testing
- `iter`: Current iteration number

Sources: [python/caffe/_caffe.cpp:199-515](), [python/caffe/__init__.py:1-2]()

### Blob Class

The `Blob` class is a 4D array container used for all data in Caffe: inputs, outputs, parameters, and gradients.

```python
# Access a blob from the network
blob = net.blobs['data']

# Access the data and gradients
data = blob.data  # numpy array with data
diff = blob.diff  # numpy array with gradients

# Shape information
num = blob.num     # Batch size
channels = blob.channels
height = blob.height
width = blob.width
shape = blob.shape
```

Sources: [python/caffe/_caffe.cpp:453-478]()

### Layer Class

The `Layer` class represents a computational unit in the network. Caffe has many built-in layer types, and you can implement custom layers in Python.

```python
# Access a layer from the network
layer = net.layer_dict['conv1']

# Get layer type
layer_type = layer.type

# Access layer parameters
params = layer.blobs
```

Sources: [python/caffe/_caffe.cpp:481-487]()

## Data Handling

### Transformer Class

The `Transformer` class handles preprocessing of input data for the network.

```python
# Create a transformer for a data blob
transformer = caffe.io.Transformer({'data': net.blobs['data'].data.shape})

# Set up preprocessing
transformer.set_transpose('data', (2, 0, 1))  # HWC -> CHW
transformer.set_mean('data', mean)            # Subtract mean
transformer.set_raw_scale('data', 255)        # [0,1] -> [0,255]
transformer.set_channel_swap('data', (2, 1, 0))  # RGB -> BGR

# Preprocess an image
preprocessed = transformer.preprocess('data', image)
```

Key methods:
- `set_transpose()`: Set dimension ordering
- `set_mean()`: Set mean to subtract
- `set_raw_scale()`: Set scale for raw input
- `set_channel_swap()`: Set channel ordering
- `preprocess()`: Apply preprocessing
- `deprocess()`: Inverse preprocessing

Sources: [python/caffe/io.py:98-185]()

### I/O Utilities

Caffe provides utilities for loading and transforming data.

```python
# Load an image
image = caffe.io.load_image('image.jpg')

# Resize an image
resized = caffe.io.resize_image(image, (256, 256))

# Convert between formats
datum = caffe.io.array_to_datum(array)
array = caffe.io.datum_to_array(datum)
```

Main functions:
- `load_image()`: Load an image file
- `resize_image()`: Resize an image
- `array_to_datum()`: Convert numpy array to Datum
- `datum_to_array()`: Convert Datum to numpy array
- `blobproto_to_array()`: Convert BlobProto to array
- `array_to_blobproto()`: Convert array to BlobProto

Sources: [python/caffe/io.py:18-94](), [python/caffe/io.py:285-344]()

## Data Flow

The following diagram illustrates the typical data flow when using the Python interface:

```mermaid
flowchart LR
    subgraph "Input Processing"
        img["Image Data"]
        arr["NumPy Array"]
        pre["Preprocessed Data"]
    end
    
    subgraph "Network"
        net["Net"]
        fwd["Forward Pass"]
        bwd["Backward Pass"]
    end
    
    subgraph "Output Processing"
        out["Output Blobs"]
        post["Postprocessed Results"]
        res["Final Results"]
    end
    
    img --> |"load_image()"| arr
    arr --> |"Transformer.preprocess()"| pre
    pre --> |"Set blob data"| net
    net --> fwd
    fwd --> out
    out --> |"Extract values"| post
    post --> |"Process results"| res
    
    out --> |"Set diff values"| bwd
    bwd --> |"Net.backward()"| net
```

Sources: [python/caffe/pycaffe.py:88-134](), [python/caffe/io.py:122-162]()

## High-Level Interfaces

### Classifier

The `Classifier` class extends `Net` for image classification tasks, handling preprocessing and prediction.

```python
# Create a classifier
classifier = caffe.Classifier('model.prototxt', 'model.caffemodel',
                             image_dims=(227, 227),
                             mean=mean,
                             channel_swap=(2,1,0))

# Classify images
predictions = classifier.predict([image1, image2], oversample=True)
```

Key methods:
- `predict()`: Classify a batch of images

Sources: [python/caffe/classifier.py:1-98]()

### Detector

The `Detector` class extends `Net` for object detection, handling region proposals and detection.

```python
# Create a detector
detector = caffe.Detector('model.prototxt', 'model.caffemodel',
                          mean=mean, 
                          channel_swap=(2,1,0))

# Detect objects using selective search
detections = detector.detect_selective_search(image_files)
```

Key methods:
- `detect_windows()`: Detect objects in windows
- `detect_selective_search()`: Detect objects using selective search

Sources: [python/caffe/detector.py:1-216]()

## Visualization

Caffe provides tools for visualizing network architectures.

```python
# Draw network architecture to a file
caffe.draw.draw_net_to_file(net, 'network.png')
```

Sources: [python/caffe/draw.py:1-314]()

## Common Usage Patterns

### Training a Network

```python
# Set GPU mode
caffe.set_mode_gpu()
caffe.set_device(0)  # Use GPU 0

# Create a solver and train
solver = caffe.SGDSolver('solver.prototxt')
solver.solve()
```

### Feature Extraction

```python
# Set up network
net = caffe.Net('deploy.prototxt', 'model.caffemodel', caffe.TEST)

# Set up transformer
transformer = caffe.io.Transformer({'data': net.blobs['data'].data.shape})
transformer.set_transpose('data', (2, 0, 1))
transformer.set_mean('data', mean)
transformer.set_raw_scale('data', 255)
transformer.set_channel_swap('data', (2, 1, 0))

# Load and preprocess an image
image = caffe.io.load_image('image.jpg')
net.blobs['data'].data[...] = transformer.preprocess('data', image)

# Extract features
net.forward()
features = net.blobs['fc7'].data[0]
```

### Batch Processing

```python
# Set batch size
batch_size = 10
net.blobs['data'].reshape(batch_size, 3, 227, 227)

# Process images in batches
for i in range(0, len(images), batch_size):
    batch = images[i:i+batch_size]
    for j, image in enumerate(batch):
        net.blobs['data'].data[j] = transformer.preprocess('data', image)
    
    # Forward pass
    output = net.forward()
    
    # Process outputs
    for j in range(len(batch)):
        result = output['prob'][j]
        # Process the result
```

Sources: [examples/net_surgery.ipynb](), [examples/detection.ipynb]()

## Advanced Topics

### Custom Python Layers

You can implement custom layers in Python:

```python
import caffe

class MyCustomLayer(caffe.Layer):
    def setup(self, bottom, top):
        # Initialize layer
        param = eval(self.param_str)
        self.my_param = param.get('my_param', 1)
    
    def reshape(self, bottom, top):
        # Reshape top blobs based on bottom blobs
        top[0].reshape(*bottom[0].data.shape)
    
    def forward(self, bottom, top):
        # Forward pass computation
        top[0].data[...] = bottom[0].data * self.my_param
    
    def backward(self, top, propagate_down, bottom):
        # Backward pass computation
        if propagate_down[0]:
            bottom[0].diff[...] = top[0].diff * self.my_param
```

To use the custom layer in your network definition:

```
layer {
  name: "my_custom_layer"
  type: "Python"
  bottom: "data"
  top: "custom_output"
  python_param {
    module: "my_module"
    layer: "MyCustomLayer"
    param_str: "{'my_param': 2}"
  }
}
```

Sources: [python/caffe/_caffe.cpp:481-487]()

### Multi-GPU Training

Caffe supports training on multiple GPUs using NCCL:

```python
# Import required modules
import caffe
from caffe.proto import caffe_pb2

# Training function
def train(solver_file, gpus):
    # NCCL uses a unique ID to identify a session
    uid = caffe.NCCL.new_uid()
    
    # Create solver processes for each GPU
    solvers = []
    for rank, gpu in enumerate(gpus):
        caffe.set_device(gpu)
        caffe.set_mode_gpu()
        caffe.set_solver_count(len(gpus))
        caffe.set_solver_rank(rank)
        caffe.set_multiprocess(True)
        
        solver = caffe.SGDSolver(solver_file)
        solvers.append(solver)
    
    # Create NCCL for each solver
    nccls = [caffe.NCCL(solver, uid) for solver in solvers]
    
    # Broadcast weights from first solver to all others
    for nccl in nccls:
        nccl.bcast()
    
    # Add NCCL as callback to all solvers
    for solver, nccl in zip(solvers, nccls):
        solver.add_callback(nccl)
        
    # Solve in parallel
    for solver in solvers:
        solver.step(solver.param.max_iter)
```

Sources: [python/train.py:1-100](), [python/caffe/_caffe.cpp:350-377]()

## API Reference

### Utility Functions

| Function | Description |
|----------|-------------|
| `caffe.set_mode_cpu()` | Use CPU mode |
| `caffe.set_mode_gpu()` | Use GPU mode |
| `caffe.set_device(device_id)` | Set GPU device |
| `caffe.set_random_seed(seed)` | Set random seed |
| `caffe.layer_type_list()` | Get list of available layer types |
| `caffe.has_nccl()` | Check if NCCL is available |

Sources: [python/caffe/_caffe.cpp:387-402]()

### Blob Methods

| Method/Property | Description |
|-----------------|-------------|
| `blob.shape` | Blob dimensions |
| `blob.num` | Batch size dimension |
| `blob.channels` | Channel dimension |
| `blob.height` | Height dimension |
| `blob.width` | Width dimension |
| `blob.data` | Data array (numpy) |
| `blob.diff` | Gradient array (numpy) |

Sources: [python/caffe/_caffe.cpp:453-478]()

### Net Methods

| Method | Description |
|--------|-------------|
| `net.forward()` | Forward pass through network |
| `net.backward()` | Backward pass through network |
| `net.forward_all()` | Forward pass in batches |
| `net.forward_backward_all()` | Forward and backward pass in batches |
| `net.save(filename)` | Save network weights to file |
| `net.copy_from(filename)` | Copy weights from file |

Sources: [python/caffe/pycaffe.py:88-258](), [python/caffe/_caffe.cpp:108-165]()

### Solver Methods

| Method | Description |
|--------|-------------|
| `solver.solve()` | Train until stopping criteria |
| `solver.step(iterations)` | Train for specified iterations |
| `solver.restore(filename)` | Restore state from snapshot |
| `solver.snapshot()` | Create snapshot of current state |

Sources: [python/caffe/_caffe.cpp:498-515]()

---

