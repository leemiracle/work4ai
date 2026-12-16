<!-- source: DeepWiki mcp.deepwiki.com · repo google/deepdream · page 1 DeepDream Overview · fetched 2026-11-19 -->

# DeepDream Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dream.ipynb](dream.ipynb)

</details>



DeepDream is a computer vision program created by Google that uses neural networks to find and enhance patterns in images, creating dream-like hallucinogenic appearances. This document provides a technical overview of the DeepDream implementation in the Google DeepDream repository, explaining its core concepts, workflow, and implementation details.

For information about using DeepDream parameters and configuration options, see [Parameters and Configuration](#3.2).

## What is DeepDream?

DeepDream is a technique that uses convolutional neural networks (CNNs) to generate dream-like images. It works by enhancing the patterns that a pre-trained neural network sees in an image. The algorithm essentially performs gradient ascent on the input image to maximize the activations of specific layers in the neural network.

The result is a feedback loop that enhances whatever features the network is trained to recognize, creating surreal, psychedelic images that often feature dog-like faces, eyes, and other patterns, depending on the training data used by the neural network.

Sources: [README.md:3-4](), [dream.ipynb:131-136]()

## DeepDream Architecture

```mermaid
flowchart TD
    subgraph "DeepDream System"
        direction TB
        input["Input Image"] --> preprocess["Preprocess Image"]
        preprocess --> octave["Create Octaves"]
        octave --> iterate["Iterate Through Octaves"]
        
        subgraph "Iteration Process"
            direction TB
            makestep["make_step()
            Gradient Ascent with Jitter"] --> vis["Visualize Result"]
        end
        
        iterate --> detail["Extract Details"]
        detail --> nextOct["Process Next Octave"]
        nextOct -.-> iterate
        iterate --> output["Output Dream Image"]
    end
    
    subgraph "Neural Network"
        direction TB
        caffe["Caffe CNN Framework"]
        googlenet["GoogLeNet Model"]
        layerSel["Layer Selection 
        (e.g., inception_4c/output)"]
    end
    
    preprocess --> caffe
    makestep --> googlenet
    layerSel --> makestep
```

The DeepDream system consists of two main components:

1. **The core DeepDream algorithm** - Implemented in the `deepdream()` function, this orchestrates the overall process of creating dream-like images.
   
2. **Neural Network** - DeepDream uses the Caffe deep learning framework with pre-trained models like GoogLeNet to process images and extract features at different layers.

Sources: [dream.ipynb:192-224](), [dream.ipynb:79-102]()

## Core Functions and Workflow

DeepDream's implementation revolves around three key functions that work together:

```mermaid
flowchart LR
    deepdream["deepdream()
    Main Processing Function"] --> make_step["make_step()
    Basic Gradient Ascent"]
    
    make_step --> objective["objective_L2()
    Optimization Objective"]
    
    subgraph "Helper Functions"
        preprocess["preprocess()
        Convert Image to Network Format"]
        deprocess["deprocess()
        Convert Back to Image Format"]
        showarray["showarray()
        Display Images"]
    end
    
    deepdream --> preprocess
    deepdream --> deprocess
    deepdream --> showarray
```

### 1. The `make_step()` Function

This function performs a basic gradient ascent step on the input image:

- Applies random jitter to offset the image
- Computes activations of the network up to the target layer
- Applies the objective function to set the gradient
- Backpropagates through the network
- Updates the input image with normalized gradient ascent
- Removes jitter by shifting the image back
- Optionally clips the pixel values to valid range

Sources: [dream.ipynb:146-167]()

### 2. The `deepdream()` Function

This is the main function that:

- Creates multiple "octaves" of the input image at different scales
- Processes each octave starting from the smallest
- Calls `make_step()` multiple times for each octave
- Upscales and accumulates details across octaves
- Returns the final processed image

Sources: [dream.ipynb:192-224]()

### 3. Objective Function

The default objective `objective_L2()` simply maximizes the L2 norm of activations in the target layer, enhancing whatever patterns the network detects in the image.

Sources: [dream.ipynb:143-144]()

## DeepDream Process Flow

The DeepDream process follows these steps:

1. **Input Image Preparation**:
   - Load an input image (like 'sky1024px.jpg')
   - Convert it to a format compatible with the neural network using `preprocess()`

2. **Octave Creation**:
   - Create multiple scales (octaves) of the input image
   - Each subsequent octave is downsampled by a factor defined by `octave_scale`

3. **Processing Each Octave**:
   - Start with the smallest octave
   - For each octave:
     - Upscale details from previous octave (if any)
     - Resize network input to match current octave dimensions
     - Apply gradient ascent multiple times using `make_step()`
     - Visualize intermediate results
     - Extract details produced at current octave

4. **Final Output**:
   - Convert the processed image back to RGB format using `deprocess()`
   - Display or save the resulting dream-like image

Sources: [dream.ipynb:192-224](), [dream.ipynb:248-250](), [dream.ipynb:287-287]()

## Neural Network and Layer Selection

DeepDream uses a pre-trained convolutional neural network. The repository's default implementation uses Google's GoogLeNet model trained on the ImageNet dataset.

Different layers in the network recognize different features:

- Lower layers detect simple features like edges and textures
- Middle layers recognize more complex patterns and shapes
- Deeper layers identify high-level features and objects

The choice of layer significantly affects the output imagery. The default implementation uses "inception_4c/output" layer, but this can be changed to target different types of patterns.

Sources: [dream.ipynb:74-76](), [dream.ipynb:83-96](), [dream.ipynb:147]()

## Implementation Details

### Image Processing Functions

Two key utility functions handle image format conversion:

1. **`preprocess()`**: Converts an RGB image to the Caffe framework's expected input format (BGR with channel swap and mean subtraction).

2. **`deprocess()`**: Converts the processed data back to an RGB image by adding back the mean and swapping channels.

Sources: [dream.ipynb:99-102]()

### Random Jitter

To avoid the algorithm getting stuck in local optima and to prevent grid-like artifacts, DeepDream applies random jitter:

- Before each gradient ascent step, the image is shifted by a random amount
- After the step, the image is shifted back to its original position

This technique helps produce smoother, more natural-looking patterns.

Sources: [dream.ipynb:153-154](), [dream.ipynb:163]()

### Octave Processing

The multi-scale approach (octaves) is critical for generating detailed dream effects:

- Smaller octaves capture fine-grained details
- Larger octaves incorporate broader patterns
- Details from each octave are accumulated and enhanced

This technique allows patterns to form at different scales simultaneously, creating the characteristic nested recursive patterns in DeepDream images.

Sources: [dream.ipynb:195-197](), [dream.ipynb:202-206]()

## Dependencies

The DeepDream implementation requires several dependencies:

1. **Standard Python scientific stack**:
   - NumPy for numerical operations
   - SciPy for image processing
   - PIL (Python Imaging Library) for image manipulation
   - IPython for notebook functionality

2. **Deep Learning Framework**:
   - Caffe deep learning framework
   - Pre-trained neural network model (GoogLeNet)

3. **Google Protobuf**:
   - Required for Caffe model manipulation

Sources: [dream.ipynb:26-30](), [dream.ipynb:37-45]()

## Usage Example

The core usage pattern is straightforward:

1. Load an image
2. Run the deepdream function with desired parameters
3. Display or save the resulting image

Example usage from the notebook:

```python
img = np.float32(PIL.Image.open('sky1024px.jpg'))
_=deepdream(net, img)
```

Advanced users can modify parameters such as:
- The target layer (`end`)
- Number of iterations (`iter_n`)
- Number of octaves (`octave_n`)
- Octave scaling factor (`octave_scale`)

Sources: [dream.ipynb:249-250](), [dream.ipynb:287](), [dream.ipynb:192-193]()

---

