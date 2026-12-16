<!-- source: DeepWiki mcp.deepwiki.com · repo google/deepdream · page 3 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dream.ipynb](dream.ipynb)

</details>



This document provides instructions for using Google's DeepDream neural network visualization tool implemented in the `dream.ipynb` Jupyter notebook. It covers how to set up the required dependencies, load the neural network model, and apply the DeepDream algorithm to transform input images into dream-like, hallucinogenic outputs. For information about the algorithm's technical implementation details, see [Technical Implementation](#2).

## Overview of DeepDream Process

```mermaid
flowchart TD
    inputImg["Input Image"] --> preprocess["preprocess(net, img)"]
    preprocess --> deepdream["deepdream(net, base_img, iter_n, octave_n, octave_scale)"]
    deepdream --> octaves["Process Multiple Octaves"]
    octaves --> makeStep["make_step(net, step_size, end, jitter)"]
    makeStep --> objective["objective_L2(dst)"]
    makeStep --> gradientAscent["Apply Gradient Ascent"]
    deepdream --> deprocess["deprocess(net, src.data[0])"]
    deprocess --> outputImg["Output Dreamified Image"]
```

Sources: [dream.ipynb:192-224](), [dream.ipynb:99-102](), [dream.ipynb:143-167]()

## Prerequisites

Before running DeepDream, you need to install these dependencies:

- **Standard Python scientific stack**: NumPy, SciPy, PIL, IPython
- **Caffe deep learning framework**
- **Google protobuf library** for Caffe model manipulation

These dependencies can be installed as part of scientific packages like Anaconda or Canopy.

Sources: [dream.ipynb:26-30]()

## Basic Usage

### 1. Set Up the Environment

First, import all the required libraries and define utility functions:

```python
# imports and basic notebook setup
from cStringIO import StringIO
import numpy as np
import scipy.ndimage as nd
import PIL.Image
from IPython.display import clear_output, Image, display
from google.protobuf import text_format

import caffe

# Utility function to display arrays as images
def showarray(a, fmt='jpeg'):
    a = np.uint8(np.clip(a, 0, 255))
    f = StringIO()
    PIL.Image.fromarray(a).save(f, fmt)
    display(Image(data=f.getvalue()))
```

Sources: [dream.ipynb:37-56]()

### 2. Load the Neural Network Model

Load the pre-trained GoogLeNet model:

```python
model_path = '../caffe/models/bvlc_googlenet/' # substitute your path here
net_fn   = model_path + 'deploy.prototxt'
param_fn = model_path + 'bvlc_googlenet.caffemodel'

# Patch model to enable gradient computation
model = caffe.io.caffe_pb2.NetParameter()
text_format.Merge(open(net_fn).read(), model)
model.force_backward = True
open('tmp.prototxt', 'w').write(str(model))

net = caffe.Classifier('tmp.prototxt', param_fn,
                     mean = np.float32([104.0, 116.0, 122.0]), # ImageNet mean
                     channel_swap = (2,1,0)) # BGR instead of RGB
```

Sources: [dream.ipynb:83-96]()

### 3. Define Image Processing Functions

```python
# Functions for converting between Caffe's input image layout and PIL's
def preprocess(net, img):
    return np.float32(np.rollaxis(img, 2)[::-1]) - net.transformer.mean['data']
    
def deprocess(net, img):
    return np.dstack((img + net.transformer.mean['data'])[::-1])
```

Sources: [dream.ipynb:99-102]()

### 4. Load an Input Image

```python
img = np.float32(PIL.Image.open('sky1024px.jpg'))
showarray(img)  # Display the original image
```

Sources: [dream.ipynb:249-250]()

### 5. Apply DeepDream

```python
_=deepdream(net, img)  # Apply with default parameters
```

Sources: [dream.ipynb:286-287]()

## DeepDream Function Architecture

```mermaid
flowchart TD
    deepdream["deepdream(net, base_img, iter_n, octave_n, octave_scale, end, clip)"]
    preprocess["preprocess(net, base_img)"]
    detail["detail = np.zeros_like(octaves[-1])"]
    resize["src.reshape(1,3,h,w)"]
    srcData["src.data[0] = octave_base+detail"]
    makeStep["make_step(net, end, clip)"]
    showVis["showarray(vis)"]
    srcOctave["detail = src.data[0]-octave_base"]
    deprocess["deprocess(net, src.data[0])"]
    
    deepdream --> preprocess
    deepdream --> detail
    deepdream --> resize
    deepdream --> srcData
    deepdream --> makeStep
    deepdream --> showVis
    deepdream --> srcOctave
    deepdream --> deprocess
```

Sources: [dream.ipynb:192-224]()

## Key Parameters

The `deepdream` function accepts several parameters to control the visual effect:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `net` | (required) | Neural network model |
| `base_img` | (required) | Input image to transform |
| `iter_n` | 10 | Number of gradient ascent steps per octave |
| `octave_n` | 4 | Number of scales at which to run gradient ascent |
| `octave_scale` | 1.4 | Ratio between adjacent octaves |
| `end` | 'inception_4c/output' | Layer used for gradient calculations |
| `clip` | True | Whether to clip pixel values to valid range |

Sources: [dream.ipynb:192-194]()

The `make_step` function implements the gradient ascent step with these parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `net` | (required) | Neural network model |
| `step_size` | 1.5 | Size of gradient ascent step |
| `end` | 'inception_4c/output' | Target layer for optimization |
| `jitter` | 32 | Amount of jitter to apply (helps with robustness) |
| `clip` | True | Whether to clip pixel values |
| `objective` | objective_L2 | Function defining the optimization objective |

Sources: [dream.ipynb:146-167]()

## Effects of Different Parameters

### Iterations (`iter_n`)
Higher values produce more pronounced and detailed patterns but take longer to compute. Too many iterations can lead to over-saturation of patterns.

### Octaves (`octave_n` and `octave_scale`)
* `octave_n`: Higher values process the image at more different scales, capturing both fine and coarse features
* `octave_scale`: Controls the ratio between adjacent octaves. Higher values create larger differences between octave scales

### Target Layer (`end`)
Different layers produce significantly different visual effects:
* Lower layers (e.g., 'inception_3a/output'): More geometric patterns and shapes
* Middle layers (e.g., 'inception_4c/output'): Balance of patterns and recognizable features
* Higher layers (e.g., 'inception_5b/output'): More recognizable objects like dogs, birds, or buildings

Sources: [dream.ipynb:76-76](), [dream.ipynb:192-224]()

## Advanced Usage

### GPU Acceleration

For faster processing, enable GPU support if your system supports it:

```python
# If your GPU supports CUDA and Caffe was built with CUDA support,
# uncomment the following to run Caffe operations on the GPU.
# caffe.set_mode_gpu()
# caffe.set_device(0) # select GPU device if multiple devices exist
```

Sources: [dream.ipynb:47-50]()

### Targeting Different Layers

Experiment with different layers to achieve various visual effects:

```python
_=deepdream(net, img, end='inception_3b/output')  # More geometric patterns
```

Sources: [dream.ipynb:76-76]()

### Custom Objective Functions

By default, DeepDream uses the L2 norm as the objective function:

```python
def objective_L2(dst):
    dst.diff[:] = dst.data  # Default L2 objective

# Using a custom objective
def custom_objective(dst):
    dst.diff[:] = dst.data * custom_weight_factor
    
_=deepdream(net, img, objective=custom_objective)
```

Sources: [dream.ipynb:143-144]()

## Implementation Details

The DeepDream algorithm applies these key techniques:

1. **Random jitter**: Offsets the image by random shifts during optimization to improve quality
2. **Normalized gradient ascent**: Normalizes the magnitude of gradient steps
3. **Multi-scale processing (octaves)**: Applies the effect across multiple scales for better detail

Sources: [dream.ipynb:131-137]()

## Troubleshooting

### Memory Issues
If you encounter memory problems:
- Reduce `octave_n` to process fewer scales
- Decrease `iter_n` to perform fewer iterations
- Use smaller input images

### Image Quality Issues
- **Too subtle effects**: Increase `iter_n` or `step_size`
- **Oversaturated patterns**: Decrease `iter_n` or `step_size`, or set `clip=False` and adjust image contrast
- **Visible seams or artifacts**: Increase `jitter` value to improve robustness

### Model Loading Errors
- Ensure the model path is correct
- Download the GoogLeNet model if not already present

Sources: [dream.ipynb:146-167](), [dream.ipynb:215-216]()

## Sharing Results

If you post DeepDream images to social media, tag them with **#deepdream** so other researchers can discover your creations.

Sources: [dream.ipynb:22-24](), [README.md:10]()

---

