# Page: DeepDream Overview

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

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dream.ipynb](dream.ipynb)

</details>



This document provides a detailed technical explanation of the DeepDream implementation, focusing on how the algorithm manipulates neural networks to generate dream-like hallucinogenic images. For a high-level overview of what DeepDream is and its purpose, see [DeepDream Overview](#1). For specific details about the algorithm itself, see [The DeepDream Algorithm](#2.1).

## Core Implementation Structure

The DeepDream implementation resides entirely within a single Jupyter notebook (`dream.ipynb`). This notebook contains all the code necessary to load pre-trained neural networks, process images through these networks, and generate dream-like visualizations by amplifying patterns the network has learned to recognize.

```mermaid
graph TD
    subgraph "dream.ipynb"
        direction TB
        model["Neural Network Loading"]
        config["Parameter Configuration"]
        process["Image Processing Functions"]
        layers["Layer Selection"]
        grad["Gradient Calculation"]
        optimize["Optimization Loop"]
        
        model --> layers
        config --> optimize
        layers --> grad
        grad --> optimize
        process --> optimize
    end
    
    input["Input Image"] --> model
    optimize --> output["DeepDream Output"]
```

Sources: Based on diagrams in the system overview

## Neural Network Utilization

The implementation leverages a pre-trained Convolutional Neural Network (CNN) that was originally trained for image classification. DeepDream repurposes this network by focusing on the learned feature representations rather than the classification output.

```mermaid
flowchart LR
    subgraph "Neural Network Architecture"
        i["Input Layer"] --> c1["Conv Layers 1-2<br>Low-level Features<br>(edges, textures)"]
        c1 --> c2["Conv Layers 3-4<br>Mid-level Features<br>(patterns, motifs)"]
        c2 --> c3["Conv Layers 5+<br>High-level Features<br>(objects, faces)"]
        c3 --> o["Output Layer<br>(not used in DeepDream)"]
    end
    
    subgraph "DeepDream Focus"
        select["Layer Selection<br>for Amplification"]
    end
    
    select -.-> c1
    select -.-> c2
    select -.-> c3
```

Sources: Based on diagrams in the system overview

## Technical Process Flow

The DeepDream process involves a technical workflow that manipulates neural network activations to create visual hallucinations:

1. **Load Neural Network**: The implementation loads a pre-trained CNN
2. **Select Target Layer**: Choose which layer(s) to enhance activations from
3. **Initialize Input**: Start with a user-provided image
4. **Multi-scale Processing**: Process the image at different resolutions (octaves)
5. **Gradient Ascent**: Iteratively modify the image to maximize neural activations
6. **Output Generation**: Combine results to create the final "dreamified" image

```mermaid
sequenceDiagram
    participant Image as Input Image
    participant Network as Neural Network
    participant Processor as DeepDream Processor
    
    Image->>Network: Forward pass
    Network->>Processor: Layer activations
    Processor->>Processor: Set gradient = activations
    Processor->>Network: Backward pass
    Network->>Image: Calculate gradient at input
    Processor->>Image: Apply gradient ascent
    Processor->>Processor: Normalize image
    
    loop Iteration
        Image->>Network: Forward pass (updated image)
        Network->>Processor: New activations
        Processor->>Image: Apply additional gradient steps
    end
    
    Image->>Processor: Final "dreamified" image
```

Sources: Based on diagrams in the system overview

## Core Algorithm Implementation

The core of DeepDream is a gradient ascent algorithm that maximizes the activations of chosen layers. This is fundamentally different from typical neural network training, which uses gradient descent to minimize loss:

```mermaid
flowchart TD
    subgraph "Gradient Ascent Core Algorithm"
        i["Input Image"] --> f["Forward Pass to Layer L"]
        f --> g["Calculate Gradient<br>(∂L/∂image)"]
        g --> u["Update Image<br>image += step_size * gradient"]
        u --> n["Normalize Pixel Values"]
        n --> r["Repeat for N Iterations"]
    end
```

Sources: Based on diagrams in the system overview

## Multi-scale Processing (Octaves)

To enhance patterns at multiple scales, the implementation uses an octave approach:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `octave_n` | Number of scales to process | More scales = more detailed hallucinations |
| `octave_scale` | Ratio between consecutive scales | Controls scale difference between octaves |
| `iter_n` | Number of gradient ascent iterations per scale | More iterations = stronger effect |
| `step_size` | Size of each gradient step | Larger steps = more dramatic changes |

```mermaid
flowchart TD
    subgraph "Octave Processing"
        direction TB
        orig["Original Image"] --> resize1["Resize to Scale 1"]
        orig --> resize2["Resize to Scale 2"]
        orig --> resize3["Resize to Scale 3"]
        
        resize1 --> process1["Apply Gradient Ascent"]
        resize2 --> process2["Apply Gradient Ascent"]
        resize3 --> process3["Apply Gradient Ascent"]
        
        process1 --> upscale1["Upscale Result"]
        process2 --> upscale2["Upscale Result"]
        process3 --> upscale3["Upscale Result"]
        
        upscale1 --> combine["Combine Results"]
        upscale2 --> combine
        upscale3 --> combine
        
        combine --> final["Final Image"]
    end
```

Sources: Based on diagrams in the system overview

## Layer Selection Impact

Different layers in the neural network produce different visual effects when amplified:

| Layer Type | Visual Effect |
|------------|--------------|
| Lower layers (1-2) | Fine-grained textures and edges |
| Middle layers (3-4) | Patterns and recurring motifs |
| Deep layers (5+) | Object-like structures and faces |

## Technical Parameters

The implementation includes several configurable parameters that control the dream effect:

```mermaid
graph TD
    subgraph "DeepDream Parameters"
        direction TB
        layer["target_layer<br>Controls visual patterns"]
        octave_n["octave_n<br>Number of scales"]
        octave_scale["octave_scale<br>Scale ratio between octaves"]
        iter_n["iter_n<br>Iterations per octave"]
        step["step_size<br>Gradient ascent step size"]
        jitter["jitter<br>Random shifting amount"]
    end
    
    subgraph "Effects"
        visual["Visual Pattern Type"]
        detail["Detail Level"]
        variation["Scale Variation"]
        strength["Effect Strength"]
        speed["Convergence Speed"]
        diversity["Pattern Diversity"]
    end
    
    layer --> visual
    octave_n --> detail
    octave_scale --> variation
    iter_n --> strength
    step --> speed
    jitter --> diversity
```

Sources: Based on diagrams in the system overview

## Memory and Computation Considerations

The DeepDream implementation has important technical constraints:

1. **Memory Usage**: Processing larger images requires more memory
2. **Computation Time**: Higher octave counts and iteration numbers increase processing time
3. **GPU Acceleration**: The implementation benefits significantly from GPU acceleration
4. **Numerical Stability**: Proper normalization is essential to prevent pixel value explosion

## Technical Limitations

The implementation has several technical limitations worth noting:

1. **Network Bias**: The generated patterns are limited to features the network was trained to recognize
2. **Single Notebook Design**: The implementation is contained in a single notebook, limiting modularity
3. **Fixed Network Architecture**: The implementation uses a specific pre-trained network
4. **Resolution Constraints**: Very high-resolution images may exceed available memory

This technical documentation provides a comprehensive overview of how DeepDream is implemented. For more detailed information about the specific algorithm, see [The DeepDream Algorithm](#2.1), and for details about the neural network architecture, see [Neural Network Architecture](#2.2).

Sources: Based on diagrams in the system overview

---

# Page: The DeepDream Algorithm

# The DeepDream Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dream.ipynb](dream.ipynb)

</details>



## Purpose and Scope

This document explains the core algorithm behind DeepDream as implemented in the Google DeepDream repository. It covers the technical details of how the algorithm performs gradient ascent optimization, layer selection strategy, and multi-scale (octave) processing to enhance patterns in images and create dream-like visual effects. For information about the specific neural network architecture used, see [Neural Network Architecture](#2.2). For usage instructions and parameter configuration options, see [Parameters and Configuration](#3.2).

## Algorithm Overview

DeepDream works by leveraging a pre-trained convolutional neural network (CNN) to find and enhance patterns in images through an iterative optimization process. Unlike traditional neural network training that uses gradient descent to minimize a loss function, DeepDream uses gradient ascent to maximize the activations of specific network layers, effectively amplifying the patterns that the network has learned to detect.

```mermaid
flowchart TD
    subgraph "DeepDream Algorithm Overview"
        direction LR
        A["Input Image"] --> B["deepdream Function"]
        
        subgraph "Core Process"
            B --> C["Forward Pass \nThrough CNN"]
            C --> D["Calculate Gradients \nto Maximize Activations"]
            D --> E["Update Image"]
            E -->|"Iterate"| C
        end
        
        E --> F["Multi-scale Processing \n(Octaves)"]
        F --> G["Output Dream Image"]
    end
```

Sources: dream.ipynb

## Key Technical Components

### Gradient Ascent Optimization

The core mechanism of DeepDream is gradient ascent optimization, which modifies the input image to maximize the activations of selected layers.

```mermaid
sequenceDiagram
    participant Image as "Input Image"
    participant Net as "Neural Network"
    participant Layer as "Target Layer"
    participant Grad as "Gradient Computation"
    
    Image->>Net: Forward Pass
    Net->>Layer: Calculate Activations
    Layer->>Grad: Set Gradient = Activations
    Grad->>Net: Backward Pass
    Net->>Image: Update Image = Image + Step Size * Gradient
    Note over Image,Net: Repeat for multiple iterations
```

The mathematical process works as follows:

1. For an input image $I$ and selected layer $L$, compute the activations $A_L(I)$
2. Set the gradient at layer $L$ equal to the activations themselves
3. Backpropagate this gradient to compute $\frac{\partial A_L(I)}{\partial I}$
4. Update the image: $I_{t+1} = I_t + \eta \cdot \frac{\partial A_L(I_t)}{\partial I_t}$
5. Apply optional constraints (normalization, clipping)
6. Repeat for multiple iterations

Sources: dream.ipynb

### Layer Selection Strategy

The choice of which CNN layer(s) to enhance has a significant impact on the visual characteristics of the resulting DeepDream image.

```mermaid
graph TD
    subgraph "Layer Selection Effects"
        I["Input Image"] --> L1["Lower Layers \n(e.g., 'conv1/7x7_s2')"]
        I --> L2["Middle Layers \n(e.g., 'inception_3a/output')"]
        I --> L3["Higher Layers \n(e.g., 'inception_5b/output')"]
        L1 --> E1["Fine Textures and Patterns"]
        L2 --> E2["Complex Patterns and Parts"]
        L3 --> E3["Object-like Features"]
    end
```

| Layer Type | Network Location | Visual Effect | Example Layer Name |
|------------|------------------|---------------|------------------|
| Lower Layers | Near input | Fine textures, edges, simple patterns | 'conv1/7x7_s2', 'conv2/3x3' |
| Middle Layers | Intermediate | Complex patterns, object parts | 'inception_3a/output', 'inception_4a/output' |
| Higher Layers | Near output | Complete objects, faces, animals | 'inception_5a/output', 'inception_5b/output' |

Sources: dream.ipynb

### Multi-scale Processing (Octaves)

To enhance patterns at multiple scales efficiently, DeepDream implements octave processing, which applies gradient ascent at different image resolutions.

```mermaid
flowchart TD
    A["Original Image"] --> B["Resize to Smaller Scale"]
    B --> C["Apply Gradient Ascent"]
    C --> D["Resize Back to Larger Scale"]
    A --> E["Extract High-frequency Details"]
    D --> F["Add Details Back"]
    E --> F
    F --> G["Continue to Next Octave"]
```

This approach allows the algorithm to:
1. Process smaller versions of the image efficiently
2. Enhance patterns at different scales
3. Preserve fine details that would otherwise be lost during resizing
4. Create more intricate and coherent dream-like effects

Sources: dream.ipynb

## Implementation Details

### Core Functions

The DeepDream implementation centers around several key functions that work together to process images:

```mermaid
graph TD
    subgraph "DeepDream Function Relationships"
        A["deepdream()"] --> B["make_step()"]
        A --> C["octave_process()"]
        C --> D["resize()"]
        C --> B
        B --> E["objective_L2()"]
        B --> F["calculate_gradient()"]
    end
```

#### Key Function Roles:

- **deepdream()**: The main function that orchestrates the entire process
- **make_step()**: Performs a single gradient ascent step to enhance patterns
- **octave_process()**: Handles multi-scale processing
- **objective_L2()**: Calculates the activation objective to maximize
- **calculate_gradient()**: Computes gradients with respect to input image

Sources: dream.ipynb

### Algorithm Parameters

The behavior of the DeepDream algorithm is controlled through several key parameters:

| Parameter | Description | Default Value | Effect on Output |
|-----------|-------------|---------------|------------------|
| `end` | Target CNN layer to enhance | 'inception_4c/output' | Determines pattern complexity |
| `iter_n` | Number of gradient ascent iterations | 10 | Controls enhancement strength |
| `step_size` | Learning rate for gradient ascent | 1.5 | Controls enhancement speed |
| `octave_n` | Number of scales to process | 4 | Determines range of pattern scales |
| `octave_scale` | Ratio between consecutive scales | 1.4 | Controls scale progression |
| `jitter` | Pixel shift between iterations | 32 | Prevents grid artifacts |

Sources: dream.ipynb

## Algorithm Workflow

The complete DeepDream process follows this workflow:

```mermaid
flowchart TD
    A["Load Input Image"] --> B["Initialize Parameters"]
    B --> C["Preprocess Image"]
    C --> D["Process Through Octaves"]
    
    subgraph "Octave Processing"
        D --> E["Shrink Image to Base Scale"]
        E --> F["Apply Gradient Ascent"]
        F --> G["Resize to Next Scale"]
        G --> H["Add Back Details"]
        H -->|"More Octaves?"| F
    end
    
    H -->|"No"| I["Post-process Result"]
    I --> J["Return Dream Image"]
```

### Implementation Steps

1. **Image Loading and Preprocessing**:
   - Load the input image
   - Resize if necessary
   - Convert to appropriate format for the neural network
   
2. **Main DeepDream Loop**:
   - For each octave (from smallest to largest scale):
     - Resize image to current scale
     - Apply multiple iterations of gradient ascent
     - Upscale the result for the next octave
     - Add back high-frequency details

3. **Gradient Ascent Iteration**:
   - Forward pass through the network to the target layer
   - Set gradient equal to the layer activations
   - Compute the gradient with respect to the input image
   - Update the image with the scaled gradient
   - Apply optional jitter to prevent grid artifacts
   - Normalize pixel values to maintain valid range

4. **Detail Preservation**:
   - Extract high-frequency components from the original image at each scale
   - Add these details back to the processed image after upscaling
   - This preserves fine details that would be lost during the resizing operations

Sources: dream.ipynb

## Visual Characteristics and Outputs

DeepDream produces images with distinctive visual characteristics:

1. **Pattern Enhancement**: Existing patterns in the image are amplified
2. **Pareidolia**: The algorithm tends to see and enhance face-like and animal-like features
3. **Recursion**: Patterns often contain smaller versions of themselves
4. **Layer-Specific Styles**: Different layers produce recognizably different styles of enhancement

```mermaid
graph TD
    subgraph "DeepDream Visual Effects"
        A["Original Image"] --> B["Lower Layer Processing \n(Textures & Patterns)"]
        A --> C["Middle Layer Processing \n(Complex Patterns)"]
        A --> D["Higher Layer Processing \n(Object-like Features)"]
        B & C & D --> E["Characteristic DeepDream Aesthetic"]
        E --> F["Recursive Patterns"]
        E --> G["Enhanced Edges"]
        E --> H["Object Hallucinations"]
    end
```

The resulting dream-like images reveal the patterns and features that the neural network has learned to recognize, providing insight into how deep neural networks perceive and process visual information.

Sources: dream.ipynb

## Summary

The DeepDream algorithm represents an innovative application of neural networks that inverts the typical training process. Instead of modifying network weights to better recognize images, it modifies images to better activate the network. Through its combination of gradient ascent optimization, targeted layer selection, and multi-scale processing, DeepDream creates visually striking images that reveal the patterns learned by deep neural networks.

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dream.ipynb](dream.ipynb)

</details>



This document describes the neural network architecture utilized in the Google DeepDream implementation. It covers the structure of the convolutional neural network (CNN), how image data flows through the network, and which specific layers are typically targeted for generating DeepDream visualizations. For information about how the DeepDream algorithm manipulates this network to create dream-like imagery, see [The DeepDream Algorithm](#2.1).

## 1. Neural Network Model Overview

The Google DeepDream implementation employs a pre-trained convolutional neural network model called GoogLeNet (also known as Inception), which was originally designed for image classification. This network was trained on the ImageNet dataset to classify images into 1000 different categories.

```mermaid
graph TD
    subgraph "Neural Network Architecture"
        input["Input Image"] --> preprocess["Preprocessing"]
        preprocess --> nn["GoogLeNet/Inception Network"]
        nn --> layers["Layer Feature Maps"]
        layers --> selection["Layer Selection for Visualization"]
    end
```

In the DeepDream implementation, this pretrained model is loaded directly without additional training. The network's ability to recognize complex visual patterns forms the foundation for the DeepDream effect.

## 2. Inception Architecture

The GoogLeNet/Inception architecture is characterized by its use of "Inception modules" - specialized building blocks that allow the network to efficiently process and detect features at multiple scales simultaneously.

```mermaid
graph TD
    subgraph "Network Structure"
        input["Input Image"] --> conv1["Initial Convolutions"]
        conv1 --> mp1["Max Pooling"]
        mp1 --> inception3a["inception_3a Module"]
        inception3a --> inception3b["inception_3b Module"]
        inception3b --> mp2["Max Pooling"]
        mp2 --> inception4a["inception_4a Module"]
        inception4a --> inception4b["inception_4b Module"]
        inception4b --> inception4c["inception_4c Module"]
        inception4c --> inception4d["inception_4d Module"]
        inception4d --> inception4e["inception_4e Module"]
        inception4e --> mp3["Max Pooling"]
        mp3 --> inception5a["inception_5a Module"]
        inception5a --> inception5b["inception_5b Module"]
        inception5b --> output["Output Predictions"]
    end
```

Each colored box represents a different depth in the network, with each successive layer building more complex representations from the previous ones.

## 3. Inception Module Structure

The key innovation of the Inception architecture is the Inception module, which processes input using multiple parallel filter sizes to capture features at different scales.

```mermaid
graph TD
    subgraph "Inception Module"
        input["Input Feature Maps"] --> conv1x1["1x1 Convolutions"]
        input --> reduce3x3["1x1 Convolutions<br>(Dimension Reduction)"]
        reduce3x3 --> conv3x3["3x3 Convolutions"]
        input --> reduce5x5["1x1 Convolutions<br>(Dimension Reduction)"]
        reduce5x5 --> conv5x5["5x5 Convolutions"]
        input --> maxpool["3x3 Max Pooling"]
        maxpool --> poolproj["1x1 Convolutions<br>(Projection)"]
        
        conv1x1 --> concat["Concatenation"]
        conv3x3 --> concat
        conv5x5 --> concat
        poolproj --> concat
        
        concat --> output["Output Feature Maps"]
    end
```

This parallel processing architecture is what enables DeepDream to detect and enhance diverse patterns at multiple scales simultaneously, creating the complex, layered visual effects characteristic of DeepDream images.

## 4. Feature Hierarchy

The neural network processes visual information through a hierarchy of increasingly abstract features:

| Layer Level | Representative Layers | Feature Complexity | Visual Elements |
|-------------|------------------------|-------------------|-----------------|
| Lower       | conv1, conv2           | Simple            | Edges, colors, textures |
| Middle      | inception_3a/b, inception_4a/b | Intermediate | Patterns, shapes, textures |
| Higher      | inception_4c/d/e, inception_5a/b | Complex | Objects, parts, faces, structures |

```mermaid
graph LR
    subgraph "Feature Complexity Progression"
        input["Input Image"] --> low["Lower Layers<br>Simple Features"]
        low --> mid["Middle Layers<br>Intermediate Features"]
        mid --> high["Higher Layers<br>Complex Features"]
    end

    subgraph "Examples"
        low -.- lowex["Edges<br>Colors<br>Simple Textures"]
        mid -.- midex["Patterns<br>Shapes<br>Complex Textures"]
        high -.- highex["Object Parts<br>Faces<br>Buildings<br>Animals"]
    end
```

In DeepDream, the layer chosen for enhancement determines the type of visual patterns that emerge in the final image. Lower layers produce simpler, more texture-based effects, while higher layers create more recognizable, object-like features.

## 5. Network Initialization and Data Flow

### 5.1 Model Initialization

The network is loaded from a pre-trained model at the beginning of the DeepDream process:

```mermaid
sequenceDiagram
    participant Notebook as dream.ipynb
    participant TF as TensorFlow
    participant Model as GoogLeNet Model
    
    Notebook->>TF: Import TensorFlow
    Notebook->>TF: Create graph
    TF->>Model: Load model definition
    TF->>Model: Load pre-trained weights
    Model->>Notebook: Return initialized model
```

### 5.2 Image Data Flow

When processing an image through the network, data flows through several transformations:

```mermaid
graph TD
    subgraph "Image Processing Pipeline"
        input["Input Image<br>(RGB, 0-255)"] --> preprocess["Preprocessing<br>- Convert to float<br>- Normalize<br>- Mean adjustment"]
        preprocess --> forward["Forward Pass Through Network"]
        forward --> features["Extract Feature Maps<br>from Target Layer"]
        features --> objective["Calculate Objective<br>(Feature Activation Sum)"]
        objective --> gradient["Calculate Gradients<br>with respect to Image"]
        gradient --> update["Update Input Image<br>using Gradient Ascent"]
        update --> postprocess["Postprocessing<br>- Denormalize<br>- Clip values<br>- Convert to uint8"]
        postprocess --> output["Output Image"]
    end
```

This data flow is repeated iteratively in the DeepDream process, with each iteration enhancing the patterns detected by the network.

## 6. Layer Selection and Its Effect

The choice of which layer to target for enhancement is one of the most critical parameters in DeepDream, as it dramatically affects the visual outcome:

```mermaid
graph TD
    subgraph "Layer Selection Impact"
        input["Input Image"] --> network["Neural Network"]
        network --> layers["Layer Selection"]
        
        layers --> low["Lower Layers<br>mixed3a, mixed3b"]
        layers --> mid["Middle Layers<br>mixed4a, mixed4b"]
        layers --> high["Higher Layers<br>mixed4c, mixed4d, mixed5a"]
        
        low --> lowOut["Fine Textures<br>Simple Patterns"]
        mid --> midOut["Complex Patterns<br>Primitive Shapes"]
        high --> highOut["Object Features<br>Faces, Eyes, Buildings"]
    end
```

When implemented in code, the layer selection typically involves identifying the specific tensor corresponding to the desired layer's output in the neural network graph.

## 7. Octave Processing for Multi-scale Enhancement

To enhance features at different scales, DeepDream employs a technique called "octave processing," which processes the image at multiple resolutions:

```mermaid
graph TD
    subgraph "Octave Processing"
        input["Original Image"] --> octaves["Split into Multiple Scales"]
        octaves --> process["Process Each Scale"]
        process --> recombine["Recombine Scales"]
        recombine --> output["Final Output"]
    end
    
    subgraph "Scale Processing Detail"
        scale["Image at Scale i"] --> dreaming["Apply DeepDream<br>Algorithm"]
        dreaming --> upscale["Upscale Result"]
        upscale --> detail["Add Details<br>from Higher Resolution"]
        detail --> nextScale["Input to Next Scale"]
    end
```

This multi-scale approach allows DeepDream to generate both large-scale structures and fine details, creating more visually complex and interesting outputs.

## 8. Relationship to DeepDream Algorithm

The neural network architecture provides the foundation that the DeepDream algorithm exploits. While this document focuses on the network's structure, the DeepDream algorithm (described in [The DeepDream Algorithm](#2.1)) explains how this architecture is manipulated to generate the distinctive dream-like images.

The key interaction points between the network architecture and algorithm are:

1. **Layer selection** - Choosing which layer's activations to enhance
2. **Feature extraction** - Accessing the internal representations at that layer
3. **Gradient calculation** - Computing how to modify the input to enhance those features
4. **Iteration cycles** - Repeatedly enhancing features across multiple processing steps

## Summary

The neural network architecture used in Google's DeepDream is a deep convolutional network based on the GoogLeNet/Inception model. Its multi-scale processing capabilities, hierarchical feature representation, and complex pattern recognition abilities are what enable the creation of the distinctive DeepDream visual effects. The network processes images through successive layers of increasing abstraction, with each layer detecting and representing more complex visual features than the previous one.

Understanding this architecture helps explain why DeepDream generates the specific types of visual patterns it does and provides the foundation for controlling and customizing the DeepDream output through targeted layer selection and parameter adjustments.

---

# Page: Usage Guide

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dream.ipynb](dream.ipynb)

</details>



This page provides detailed instructions for setting up the Google DeepDream environment, including installing dependencies, configuring the neural network model, and verifying the installation. The focus is on preparing your environment to run the DeepDream notebook successfully.

## Purpose and Scope

The purpose of this guide is to walk you through the complete setup process required to run the Google DeepDream code. This includes installing the necessary dependencies, configuring paths, and preparing the neural network model. For information about how to use DeepDream after installation, see [Parameters and Configuration](#3.2).

## System Requirements

Before beginning the installation process, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (recommended), macOS, or Windows |
| Python | Python 2.7 (the notebook was created for Python 2) |
| Disk Space | At least 1GB for Caffe and models |
| RAM | Minimum 4GB, 8GB+ recommended |
| GPU (optional) | NVIDIA GPU with CUDA support for faster processing |

Sources: [dream.ipynb:26-30]()

## Installation Process

The installation process involves several steps as illustrated in the diagram below:

### DeepDream Installation Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Python Scientific Stack"]
    B --> C["Install Caffe Framework"]
    C --> D["Install Google Protobuf"]
    D --> E["Download GoogLeNet Model"]
    E --> F["Configure Model Paths"]
    F --> G["Verify Installation"]
    
    classDef process fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G process;
```

Sources: [dream.ipynb:26-30](), [README.md:3-8]()

### 1. Clone the Repository

First, clone the DeepDream repository from GitHub:

```
git clone https://github.com/google/deepdream.git
cd deepdream
```

Sources: [README.md:7-8]()

### 2. Install Python Scientific Stack

DeepDream requires the following Python libraries:

| Library | Purpose |
|---------|---------|
| NumPy | Numerical computing in Python |
| SciPy | Scientific computing library |
| PIL (Pillow) | Python Imaging Library for image processing |
| IPython | Interactive computing environment |

You can install these libraries using pip or by installing a scientific Python distribution like Anaconda or Canopy:

```
pip install numpy scipy pillow ipython jupyter
```

Alternatively, install Anaconda which includes all these packages:

```
# Download and install Anaconda from https://www.anaconda.com/download/
```

Sources: [dream.ipynb:26-29](), [dream.ipynb:37-42]()

### 3. Install Caffe Deep Learning Framework

Caffe is the deep learning framework used by DeepDream. Installation can be complex and varies by platform.

### DeepDream and Caffe Architecture

```mermaid
graph TD
    subgraph "DeepDream System"
        A["dream.ipynb"] --> B["Caffe Framework"]
        B --> C["GoogLeNet Model"]
        C --> D["bvlc_googlenet.caffemodel"]
        C --> E["deploy.prototxt"]
    end
    
    A --> F["Python Scientific Stack"]
    F --> G["NumPy"]
    F --> H["SciPy"]
    F --> I["PIL"]
    F --> J["IPython"]
    
    A --> K["Google Protobuf"]
    
    classDef component fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J,K component;
```

Sources: [dream.ipynb:26-30](), [dream.ipynb:83-86]()

#### Linux Installation (Ubuntu):

```
# Install dependencies
sudo apt-get update
sudo apt-get install -y libprotobuf-dev libleveldb-dev libsnappy-dev libopencv-dev libhdf5-serial-dev
sudo apt-get install -y protobuf-compiler gfortran libjpeg62 libfreeimage-dev
sudo apt-get install -y libatlas-base-dev

# Clone Caffe repository
git clone https://github.com/BVLC/caffe.git
cd caffe

# Copy configuration file
cp Makefile.config.example Makefile.config

# Edit Makefile.config to match your setup (enable/disable GPU)

# Compile
make all
make pycaffe
```

#### macOS Installation:

```
# Using Homebrew
brew install -vd snappy leveldb gflags glog szip lmdb
brew install hdf5 opencv

# Clone Caffe repository
git clone https://github.com/BVLC/caffe.git
cd caffe

# Copy configuration file
cp Makefile.config.example Makefile.config

# Edit Makefile.config to match your setup

# Compile
make all
make pycaffe
```

After installation, add the Python Caffe module to your Python path:

```
export PYTHONPATH=/path/to/caffe/python:$PYTHONPATH
```

Sources: [dream.ipynb:29](), [dream.ipynb:45]()

### 4. Install Google Protobuf

Google Protobuf is required for Caffe model manipulation:

```
pip install protobuf
```

Sources: [dream.ipynb:30](), [dream.ipynb:43]()

### 5. Download and Configure the GoogLeNet Model

DeepDream uses a pre-trained GoogLeNet model. You need to download this model and place it in the appropriate location:

```
cd /path/to/caffe
mkdir -p models/bvlc_googlenet
cd models/bvlc_googlenet

# Download model files
wget http://dl.caffe.berkeleyvision.org/bvlc_googlenet.caffemodel
wget https://raw.githubusercontent.com/BVLC/caffe/master/models/bvlc_googlenet/deploy.prototxt
```

Alternatively, you can use another model, such as the MIT Places dataset model that was used for many of the visuals in the original blog post.

Sources: [dream.ipynb:73-76](), [dream.ipynb:83-86]()

## Model Path Configuration

In the DeepDream notebook, you'll need to set the correct path to the GoogLeNet model. Open the notebook and modify the following line:

```python
model_path = '../caffe/models/bvlc_googlenet/' # substitute your path here
```

Replace this with the actual path to your model on your system.

Sources: [dream.ipynb:83]()

## GPU Configuration (Optional)

If you have a CUDA-capable GPU and want to accelerate processing, uncomment these lines in the notebook:

```python
# If your GPU supports CUDA and Caffe was built with CUDA support,
# uncomment the following to run Caffe operations on the GPU.
# caffe.set_mode_gpu()
# caffe.set_device(0) # select GPU device if multiple devices exist
```

Note that you must have built Caffe with CUDA support for this to work.

Sources: [dream.ipynb:47-50]()

## Verifying Installation

To verify that your installation is working correctly:

1. Launch Jupyter Notebook in the DeepDream directory:
   ```
   jupyter notebook
   ```

2. Open the `dream.ipynb` notebook

3. Run the first few cells to test:
   - Python scientific stack imports
   - Caffe imports
   - Model loading

If these cells run without errors, your installation is successful.

## DeepDream Execution Process

```mermaid
sequenceDiagram
    participant User
    participant Notebook as "dream.ipynb"
    participant Caffe as "Caffe Framework"
    participant Model as "GoogLeNet Model"
    participant Image as "Input Image"
    
    User->>Notebook: Open Notebook
    User->>Notebook: Configure Parameters
    Notebook->>Caffe: Initialize Framework
    Notebook->>Model: Load Neural Network
    User->>Image: Select Input Image
    Image->>Notebook: Load Image
    Notebook->>Caffe: Process Image
    Caffe->>Model: Forward Pass
    Model->>Notebook: Layer Activations
    Notebook->>Notebook: Enhance Patterns
    Notebook->>User: Display DeepDream Image
```

Sources: [dream.ipynb:42-46](), [dream.ipynb:83-102](), [dream.ipynb:192-224]()

## Troubleshooting Common Issues

### Model Path Issues

If you encounter errors related to missing model files, ensure that:
- The path in `model_path` is correct
- Both `deploy.prototxt` and `bvlc_googlenet.caffemodel` files exist in that directory

### Import Errors

If you encounter import errors:
- Check that all required libraries are installed
- Ensure Caffe's Python bindings are in your Python path

### Memory Errors

If you encounter memory errors when processing large images:
- Reduce the image size before processing
- If using CPU mode, consider switching to GPU if available
- Increase your system's swap space

### GPU Issues

If GPU acceleration isn't working:
- Verify that Caffe was built with CUDA support
- Make sure your GPU drivers are up to date
- Check that your GPU has enough memory for the operations

Sources: [dream.ipynb:47-50](), [dream.ipynb:192-224]()

## Alternative Models

While the default setup uses GoogLeNet, you can experiment with other models:

| Model | Description | Source |
|-------|-------------|--------|
| GoogLeNet | Default model trained on ImageNet | BVLC Caffe Model Zoo |
| MIT Places | Trained on Places dataset, used in original blog | MIT CSAIL |

The MIT Places model produced many of the visuals shown in the original blog post and may produce different results than the default GoogLeNet model.

Sources: [dream.ipynb:73-76]()

---

# Page: Parameters and Configuration

# Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dream.ipynb](dream.ipynb)

</details>



This document describes the parameters and configuration options available in the Google DeepDream implementation. These parameters control how the neural network enhances patterns in images and determine the characteristics of the output images.

For information about setting up and running the DeepDream notebook, see [Installation and Setup](#3.1). For details about the underlying algorithm, see [The DeepDream Algorithm](#2.1).

## Core Parameters Overview

The DeepDream implementation in `dream.ipynb` provides several parameters that users can adjust to control the visualization process.

```mermaid
graph TD
    subgraph "DeepDream Parameter Categories"
        direction LR
        A["Neural Network Parameters"] --> D["Layer Selection"]
        B["Optimization Parameters"] --> E["Iterations & Step Size"]
        C["Image Processing Parameters"] --> F["Octaves & Scaling"]
    end
```

## Neural Network Configuration

The neural network model is the foundation of the DeepDream visualization. The implementation uses a pre-trained GoogLeNet model, and users can select different layers for visualization.

### Model Loading

The model is initialized in the notebook using the following parameters:

| Parameter | Description |
|-----------|-------------|
| `model_path` | Path to the pre-trained Caffe model |
| `net` | Neural network object loaded with the model weights |

### Layer Selection

The layer selection parameter is critical for determining the types of patterns that will be enhanced:

| Layer Type | Layer Name Example | Visual Effect |
|------------|-------------------|---------------|
| Lower layers | `'conv1/7x7_s2'`, `'conv2/3x3'` | Simple edges and patterns |
| Middle layers | `'inception_3a/output'` | Textures and patterns |
| Higher layers | `'inception_4c/output'`, `'inception_5b/output'` | Complex objects (faces, buildings, etc.) |

Layer Selection Diagram:

```mermaid
graph TD
    img["input_image"] --> net["net (Neural Network)"]
    net --> layers["Layer Selection (end parameter)"]
    layers --> l1["conv1/7x7_s2"]
    layers --> l2["conv2/3x3"]
    layers --> l3["inception_3a/output"]
    layers --> l4["inception_4c/output"]
    layers --> l5["inception_5b/output"]
    
    l1 --> e1["Simple Edges"]
    l2 --> e2["Basic Patterns"]
    l3 --> e3["Complex Textures"]
    l4 --> e4["Simple Objects"]
    l5 --> e5["Complex Objects"]
```

## Gradient Ascent Parameters

DeepDream uses gradient ascent to maximize the activations of specific layers, which enhances the patterns the network detects.

| Parameter | Variable Name | Description | Typical Values |
|-----------|--------------|-------------|----------------|
| Iterations | `iter_n` | Number of gradient ascent steps per octave | 5-20 |
| Step size | `step` | Magnitude of each gradient step | 1.0-3.0 |
| Jitter | `jitter` | Random shift to avoid local minima | 0-32 pixels |

Gradient Ascent Process:

```mermaid
flowchart LR
    img["src (Input Image)"] --> fn["deepdream() Function"]
    
    subgraph fn ["Gradient Ascent Loop"]
        direction TB
        i["iter_n (Iterations)"]
        s["step (Step Size)"]
        j["jitter (Random Shift)"]
        
        i --> loop["for i in range(iter_n):"]
        loop --> g["Calculate Gradient"]
        g --> u["Update Image"]
        s --> u
        j --> g
    end
    
    fn --> out["Output Image"]
```

## Multi-scale Processing (Octaves)

DeepDream processes images at multiple scales to create effects at different levels of detail. This is controlled by octave parameters:

| Parameter | Variable Name | Description | Typical Values |
|-----------|--------------|-------------|----------------|
| Octave count | `octave_n` | Number of scales to process | 3-6 |
| Octave scale | `octave_scale` | Size ratio between consecutive octaves | 1.4-2.0 |

Octave Processing Diagram:

```mermaid
graph TD
    input["img (Input Image)"] --> scales["Multi-scale Processing"]
    
    subgraph scales ["deepdream_multiscale() Function"]
        direction TB
        pyr["Create Image Pyramid"]
        on["octave_n Parameter"]
        os["octave_scale Parameter"]
        
        on --> pyr
        os --> pyr
        
        pyr --> proc["Process Each Scale"]
        proc --> merge["Merge Results"]
    end
    
    scales --> output["Final Image"]
```

## Advanced Configuration Options

### Custom Objective Functions

The notebook allows defining custom objective functions to control which features are enhanced:

| Function | Description |
|----------|-------------|
| `objective_L2` | Default objective, maximizes the L2 norm of activations |
| Custom objectives | Can be defined to target specific features or combine layers |

### Guide Image Configuration

A guide image can be used to direct the dreaming process:

| Parameter | Description |
|-----------|-------------|
| `guide` | Preprocessed guide image |
| `end` | Target layer for the guided dreaming |
| `objective_guide` | Function that incorporates guide influence |

Guided Dreaming Process:

```mermaid
flowchart LR
    input["src (Input Image)"] --> process["guided_dreaming() Function"]
    guide["guide (Guide Image)"] --> process
    
    subgraph process ["Guided Dreaming"]
        direction TB
        target["end (Target Layer)"]
        features["Extract Features"]
        objective["objective_guide() Function"]
        
        target --> features
        features --> objective
    end
    
    process --> output["Guided Output"]
```

## Parameter Effect Reference Table

This table summarizes how adjusting parameters affects the DeepDream output:

| Parameter | Increased Value Effect | Decreased Value Effect |
|-----------|------------------------|------------------------|
| `iter_n` | Stronger pattern enhancement, longer processing time | Subtle effects, faster processing |
| `step` | More pronounced changes per iteration, potential artifacts | Subtler changes, may require more iterations |
| `octave_n` | More detail at multiple scales, longer processing time | Less detailed effects, faster processing |
| `octave_scale` | Larger difference between scales | Smoother transitions between scales |
| Layer depth | More complex objects and features | Simpler patterns and textures |

## Performance Considerations

When configuring parameters, consider these performance implications:

| Parameter | Performance Impact |
|-----------|-------------------|
| `octave_n` | Linear increase in processing time with higher values |
| `iter_n` | Linear increase in processing time with higher values |
| Image size | Quadratic increase in memory usage and processing time |
| `tile_size` | Smaller tiles use less memory but may create visible seams |

## Examples of Parameter Combinations

Common parameter combinations for different effects:

| Effect | Layer | `iter_n` | `octave_n` | `step` |
|--------|-------|---------|-----------|-------|
| Subtle textures | Lower layers | 5-10 | 3-4 | 1.0-1.5 |
| Intense patterns | Middle layers | 10-15 | 4-5 | 1.5-2.0 |
| Surreal objects | Higher layers | 15-20 | 4-6 | 2.0-3.0 |

# Parameters and Configuration

This document provides a comprehensive overview of the parameters and configuration options available in the Google DeepDream implementation. Understanding these parameters is essential for controlling the visual output and achieving desired artistic effects.

For information about setting up your environment to run DeepDream, see [Installation and Setup](#3.1).

## Neural Network Configuration

The neural network model serves as the foundation for DeepDream's pattern recognition and enhancement capabilities.

| Parameter | Description | Notes |
|-----------|-------------|-------|
| Model type | Neural network used for feature visualization | Pre-trained GoogLeNet/Inception model |
| Layer selection | Network layer used for visualization | Different layers produce different visual effects |

Neural Network Layer Diagram:

```mermaid
graph TD
    net["net (Neural Network)"] --> layers["Network Layers"]
    layers --> l1["Lower Layers"]
    layers --> l2["Middle Layers"]
    layers --> l3["Higher Layers"]
    
    l1 --> e1["conv1/7x7_s2, conv2/3x3"]
    l2 --> e2["inception_3a/output"]
    l3 --> e3["inception_4c/output, inception_5b/output"]
```

## Gradient Ascent Parameters

DeepDream uses gradient ascent to enhance patterns in the image:

| Parameter | Variable Name | Description | Typical Range |
|-----------|--------------|-------------|---------------|
| Iterations | `iter_n` | Number of gradient ascent steps per octave | 5-20 |
| Step size | `step` | Magnitude of each gradient step | 0.5-3.0 |
| Objective function | Various | Function defining what features to enhance | Built-in or custom |

Gradient Ascent Process:

```mermaid
flowchart LR
    img["src (Input Image)"] --> process["deepdream() Function"]
    
    subgraph process ["Gradient Ascent Process"]
        iter["iter_n (Iterations)"]
        step["step (Step Size)"]
        obj["objective() Function"]
        
        iter --> loop["Iteration Loop"]
        step --> loop
        obj --> loop
    end
    
    process --> enhanced["Enhanced Image"]
```

## Octave Processing Parameters

DeepDream processes images at multiple scales (octaves) to create effects at different detail levels:

| Parameter | Variable Name | Description | Typical Range |
|-----------|--------------|-------------|---------------|
| Octave count | `octave_n` | Number of different scales to process | 3-6 |
| Octave scale | `octave_scale` | Ratio between consecutive octave sizes | 1.4-2.0 |

Octave Processing Diagram:

```mermaid
graph TD
    input["img (Input Image)"] --> scales["deepdream_multiscale() Function"]
    
    subgraph scales ["Multi-scale Processing"]
        direction LR
        s1["Scale 1 (Original)"]
        s2["Scale 2 (Reduced)"]
        s3["Scale 3 (Further Reduced)"]
        
        s1 --> p1["Process Scale 1"]
        s2 --> p2["Process Scale 2"] 
        s3 --> p3["Process Scale 3"]
    end
    
    scales --> combine["Combine Results"]
    combine --> output["Output Image"]
```

## Image Processing Parameters

Additional parameters control how the image is processed:

| Parameter | Variable Name | Description | Typical Values |
|-----------|--------------|-------------|----------------|
| Jitter | `jitter` | Random shift to avoid local minima | 0-32 pixels |
| Tile size | `tile_size` | Size for tiled processing of large images | 256-512 pixels |

## Advanced Configuration Options

### Custom Layer Combinations

Multiple network layers can be combined for more complex effects:

```mermaid
graph LR
    input["Input Image"] --> custom["Custom Objective Function"]
    
    subgraph custom ["Custom Layer Processing"]
        l1["net.blobs['conv1/7x7_s2'].data"]
        l2["net.blobs['inception_3a/output'].data"]
        l3["net.blobs['inception_5b/output'].data"]
        
        l1 --> w1["Weight 1"]
        l2 --> w2["Weight 2"]
        l3 --> w3["Weight 3"]
        
        w1 --> combine["Weighted Sum"]
        w2 --> combine
        w3 --> combine
    end
    
    custom --> output["Output Image"]
```

### Guide Image Parameters

Guide images can direct the dreaming process:

| Parameter | Description |
|-----------|-------------|
| Guide image | Image that guides the dream effect |
| Guide weight | How strongly the guide influences the output |

Guided Dreaming Process:

```mermaid
flowchart LR
    input["src (Input Image)"] --> process["Guided Dream Process"]
    guide["guide (Guide Image)"] --> process
    
    subgraph process ["objective_guide() Function"]
        feat1["Extract Input Features"]
        feat2["Extract Guide Features"]
        feat2 --> weight["Guide Weight"]
        
        feat1 --> combine["Combine Features"]
        weight --> combine
    end
    
    process --> output["Guided Output Image"]
```

## Parameter Effects Reference

This table summarizes how parameter changes affect the output:

| Parameter | Increased Value Effect | Decreased Value Effect |
|-----------|------------------------|------------------------|
| `iter_n` | Stronger pattern enhancement | Subtle effects |
| `octave_n` | More detail at multiple scales | Less detailed effects |
| `step` | More pronounced changes per iteration | Subtler changes |
| `octave_scale` | Larger difference between scales | Smoother transitions between scales |
| `jitter` | More variety in patterns | More consistent patterns |

---

# Page: Examples and Results

# Examples and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dream.ipynb](dream.ipynb)
- [flowers.jpg](flowers.jpg)
- [sky1024px.jpg](sky1024px.jpg)

</details>



This page showcases the sample images, example outputs, and visual effects produced by Google DeepDream. It demonstrates how different parameters affect the resulting dream-like images and provides guidance on experimenting with your own inputs. For technical details about the algorithm itself, see [The DeepDream Algorithm](#2.1), and for setup instructions, see [Installation and Setup](#3.1).

## Sample Images

The DeepDream repository includes two sample images that serve as starting points for experimentation:

1. **sky1024px.jpg** - A cloud formation image that works well with the neural network's pattern enhancement capabilities
2. **flowers.jpg** - A colorful image of flowers that provides rich textures for the algorithm to enhance

These images were selected because they contain natural textures and patterns that the neural network can effectively amplify into dream-like visuals.

```mermaid
flowchart LR
    classDef sampleImg stroke:#333,stroke-width:1px;
    
    subgraph "Sample Images"
        sky["sky1024px.jpg<br>Cloud formation"]
        flowers["flowers.jpg<br>Colorful flowers"]
    end
    
    subgraph "DeepDream Process"
        deepdream["deepdream() function"]
    end
    
    sky --> deepdream
    flowers --> deepdream
    deepdream --> results["Dreamified Images"]
    
    class sky,flowers sampleImg;
```

Sources: [dream.ipynb:249-250](), [flowers.jpg]()

## DeepDream Process Flow

The example workflow in the notebook demonstrates how to load an image, process it through the neural network, and generate dream-like outputs:

```mermaid
flowchart TD
    input["Input Image<br>(sky1024px.jpg or flowers.jpg)"] --> preprocess["preprocess()"]
    preprocess --> deepdream["deepdream() function"]
    
    subgraph "deepdream processing"
        octaves["Create multiple scales<br>(octaves)"]
        detail["Initialize details tensor"]
        iterate["For each octave:"]
        ascent["Make gradient ascent steps"]
        extract["Extract details"]
        combine["Combine details with next octave"]
        
        octaves --> detail --> iterate
        iterate --> ascent --> extract --> combine
        combine -.-> ascent
    end
    
    deepdream --> deprocess["deprocess()"]
    deprocess --> output["Output Dream Image"]
    
    deepdream -.-> octaves
```

Sources: [dream.ipynb:192-224]()

## Key Parameters and Their Effects

The DeepDream algorithm can be customized through several parameters that significantly affect the resulting images:

| Parameter | Default | Description | Effect on Output |
|-----------|---------|-------------|-----------------|
| `octave_n` | 4 | Number of scales | Higher values create more detailed patterns across different scales |
| `octave_scale` | 1.4 | Scale factor between octaves | Controls the size difference between successive processing scales |
| `iter_n` | 10 | Iterations per octave | More iterations produce stronger, more pronounced patterns |
| `end` | 'inception_4c/output' | Target layer | Different layers produce different types of patterns (higher layers = more abstract features) |
| `jitter` | 32 | Random shift in pixels | Prevents grid-like artifacts by adding randomness to each step |
| `step_size` | 1.5 | Gradient ascent step size | Controls how strongly patterns are enhanced in each iteration |

Sources: [dream.ipynb:192-193](), [dream.ipynb:146-147]()

## Layer Selection and Visual Effects

The choice of neural network layer (`end` parameter) has a profound impact on the resulting images:

```mermaid
flowchart LR
    subgraph "Neural Network Layers"
        direction LR
        lower["Lower Layers<br>(e.g., conv1/*)"] --- middle["Middle Layers<br>(e.g., inception_3*/*)"] --- higher["Higher Layers<br>(e.g., inception_5*/*)"]
    end
    
    lower --> edges["Edge Enhancement<br>Simple Patterns"]
    middle --> textures["Complex Textures<br>Geometric Patterns"]
    higher --> objects["Object Hallucination<br>Dog/Bird-like Features"]
```

The default layer used in the examples is `inception_4c/output`, which produces a good balance of interesting patterns without overwhelming the original image.

Sources: [dream.ipynb:155-156](), [dream.ipynb:192]()

## Example Results

The DeepDream process transforms ordinary images into surreal, dream-like visuals by enhancing and accentuating patterns found by the neural network. Below is a conceptual visualization of how the input images are transformed:

```mermaid
flowchart TD
    sky["sky1024px.jpg<br>(Input)"] --> skyProcess["DeepDream Processing<br>octave_n=4, iter_n=10<br>end='inception_4c/output'"]
    skyProcess --> skyOutput["Sky with enhanced cloud patterns<br>resembling eyes and animals"]
    
    flowers["flowers.jpg<br>(Input)"] --> flowersProcess["DeepDream Processing<br>octave_n=4, iter_n=10<br>end='inception_4c/output'"]
    flowersProcess --> flowersOutput["Flowers with enhanced patterns<br>resembling swirls and animal features"]
```

Sources: [dream.ipynb:249-250]()

## Parameter Effects on Output

Different parameter combinations produce dramatically different visual effects:

```mermaid
graph TD
    subgraph "Parameter Variation"
        p1["Default Parameters<br>octave_n=4, iter_n=10<br>end='inception_4c/output'"]
        p2["Increased Iterations<br>octave_n=4, iter_n=20<br>end='inception_4c/output'"]
        p3["Different Layer<br>octave_n=4, iter_n=10<br>end='inception_5a/output'"]
        p4["More Octaves<br>octave_n=8, iter_n=10<br>end='inception_4c/output'"]
    end
    
    original["Original Image"] --> p1
    original --> p2
    original --> p3
    original --> p4
    
    p1 --> r1["Moderate pattern enhancement"]
    p2 --> r2["Stronger pattern enhancement"]
    p3 --> r3["More abstract/complex features"]
    p4 --> r4["Multi-scale pattern enhancement"]
```

Sources: [dream.ipynb:192-193]()

## The `deepdream()` Function

The core of the example is the `deepdream()` function, which orchestrates the entire process:

```mermaid
flowchart TD
    start["deepdream() Function"] --> prep["Prepare base images for all octaves"]
    prep --> octaves["Process each octave"]
    octaves --> upscale["Upscale details from previous octave"]
    upscale --> resize["Resize network's input image"]
    resize --> steps["Make gradient ascent steps"]
    steps --> extract["Extract details produced on current octave"]
    extract -.-> upscale
    steps --> result["Return resulting image"]
```

This function implements the multi-scale approach described in the [Google Research blog post](http://googleresearch.blogspot.ch/2015/06/inceptionism-going-deeper-into-neural.html) and forms the foundation of all examples in the repository.

Sources: [dream.ipynb:192-224]()

## Creating Your Own Examples

To create your own DeepDream images using the notebook:

1. Replace the image loading code with your own image:
   ```python
   img = np.float32(PIL.Image.open('your_image.jpg'))
   ```

2. Call the `deepdream()` function with your desired parameters:
   ```python
   dream = deepdream(net, img, octave_n=6, iter_n=15, end='inception_4b/output')
   ```

3. View the result:
   ```python
   showarray(dream)
   ```

Sources: [dream.ipynb:249-250](), [dream.ipynb:192-224]()

## Advanced Examples

The notebook supports more advanced techniques, such as:

1. **Targeted dreaming** - Using different objective functions to guide the dream process
2. **Zooming and iterative dreaming** - Creating "infinite zoom" effects by repeatedly:
   - Zooming into a portion of the image
   - Applying the deepdream process
   - Using the result as the next input

These techniques can produce even more intricate and surreal results.

Sources: [dream.ipynb:143-144]()

## Sharing Results

As mentioned in the repository's documentation, users are encouraged to share their DeepDream results with the community using the **#deepdream** hashtag on social media platforms like Google+, Facebook, or Twitter. This allows other researchers and enthusiasts to see the variety of images that can be created with the technique.

```mermaid
flowchart LR
    user["User"] --> create["Create DeepDream Image"]
    create --> share["Share with #deepdream"]
    share --> community["Community Views & Feedback"]
    community --> inspiration["Inspiration for New Experiments"]
    inspiration -.-> user
```

Sources: [dream.ipynb:19-24]()

## Results Interpretation

The DeepDream algorithm enhances patterns that the neural network recognizes from its training on the ImageNet dataset. This often results in:

- Dog-like features (common in many results due to the prevalence of dog breeds in ImageNet)
- Bird features, especially eyes and beaks
- Architectural elements that resemble buildings or towers
- Fractal-like patterns that repeat at different scales

These elements emerge naturally from the gradient ascent process as the network tries to maximize the activations of neurons in the selected layer.

Sources: [dream.ipynb:131-136]()

---

# Page: License and Contribution

# License and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the licensing framework governing the Google DeepDream repository and outlines guidelines for contributing to and sharing work derived from this project. It specifies which licenses apply to different components of the repository and explains the requirements for compliance when using, modifying, or distributing these components.

## License Structure Overview

The Google DeepDream repository employs a dual licensing approach, with separate licenses for code and visual content:

```mermaid
flowchart TD
    subgraph "DeepDream Repository Components"
        code["Code Components<br>dream.ipynb"]
        images["Image Components<br>flowers.jpg<br>sky1024px.jpg"]
    end

    subgraph "License Framework"
        apache["Apache License 2.0"]
        cc["Creative Commons<br>Attribution-ShareAlike 3.0"]
    end

    code --> apache
    images --> cc
```

Sources: [LICENSE:1-5]()

## Code License: Apache License 2.0

All code within the repository is licensed under the Apache License 2.0. This is a permissive free software license that allows users to:

- Use the code for any purpose
- Modify the code
- Distribute the original or modified versions
- Sublicense and/or sell copies

### Key Requirements

When using or modifying code from this repository, you must:

1. Include a copy of the Apache License 2.0
2. Add clear notices stating that you changed the files (if applicable)
3. Retain all copyright, patent, trademark, and attribution notices from the source form

### License Application

The Apache License 2.0 specifically applies to:
- The main implementation file (`dream.ipynb`)
- Any other code elements in the repository

```mermaid
graph TD
    subgraph "Apache License 2.0 Application"
        direction LR
        apache_license["Apache License 2.0"]
        code_file["dream.ipynb"]
        
        apache_license -->|"Governs"| code_file
    end
    
    subgraph "Key Permissions"
        direction TB
        use["Use"]
        modify["Modify"]
        distribute["Distribute"]
        sublicense["Sublicense"]
    end
    
    apache_license -->|"Grants"| use
    apache_license -->|"Grants"| modify
    apache_license -->|"Grants"| distribute
    apache_license -->|"Grants"| sublicense
```

Sources: [LICENSE:7-207]()

## Image License: Creative Commons Attribution-ShareAlike 3.0

All images and derivatives in the repository are licensed under Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0). This license allows users to:

- Share — copy and redistribute the material in any medium or format
- Adapt — remix, transform, and build upon the material for any purpose, even commercially

### Key Requirements

When using or adapting images from this repository, you must:

1. **Attribution** — You must give appropriate credit, provide a link to the license, and indicate if changes were made
2. **ShareAlike** — If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original

### Original Image Attribution

The sky image used in the repository is originally by Mohammed Tawsif Salam, sourced from Wikipedia. When using derivatives of this image, proper attribution should be maintained.

### License Application

The CC BY-SA 3.0 specifically applies to:
- Sample images (`flowers.jpg`, `sky1024px.jpg`)
- Any derivative images generated using the DeepDream algorithm

```mermaid
graph TD
    subgraph "Creative Commons License Application"
        direction LR
        cc_license["CC BY-SA 3.0"]
        sample_images["Sample Images<br>flowers.jpg<br>sky1024px.jpg"]
        derivative_images["Derivative Images<br>Generated with DeepDream"]
        
        cc_license -->|"Governs"| sample_images
        cc_license -->|"Governs"| derivative_images
    end
    
    subgraph "Attribution Requirements"
        direction TB
        credit["Credit Original Author"]
        link_license["Link to License"]
        indicate_changes["Indicate Changes"]
    end
    
    cc_license -->|"Requires"| credit
    cc_license -->|"Requires"| link_license
    cc_license -->|"Requires"| indicate_changes
    cc_license -->|"Requires"| share_alike["Use Same License for Derivatives"]
```

Sources: [LICENSE:221-517]()

## Contribution Guidelines

While the repository does not explicitly outline formal contribution processes, sharing and building upon the DeepDream concept is encouraged.

### Sharing Your Results

If you create images using the DeepDream code, you are encouraged to:

1. Share them on social platforms using the **#deepdream** hashtag
2. Ensure proper attribution of the original code and its authors
3. Apply the appropriate license to your contributions

```mermaid
sequenceDiagram
    participant User
    participant Repository as "DeepDream Repository"
    participant SocialMedia as "Social Media Platforms"
    
    User->>Repository: Clone repository
    User->>Repository: Run dream.ipynb
    Repository->>User: Generate dream-like images
    User->>User: Apply appropriate attribution
    User->>SocialMedia: Share with #deepdream hashtag
    Note over User,SocialMedia: Maintain CC BY-SA 3.0 license for images
```

Sources: [README.md:10]()

### Repository Authors

The DeepDream repository was created by the following authors from Google:

- Alexander Mordvintsev (moralex@google.com)
- Michael Tyka (@mtyka)
- Christopher Olah (colah@google.com)

When referring to the original work, it is appropriate to credit these authors.

Sources: [README.md:12-14]()

## License Compliance Table

| Component | License | Key Requirements |
|-----------|---------|------------------|
| Code (`dream.ipynb`) | Apache License 2.0 | Include license copy, state changes, retain notices |
| Sample Images | CC BY-SA 3.0 | Attribution, ShareAlike |
| Generated Images | CC BY-SA 3.0 | Attribution to original authors, ShareAlike |

## Related Wiki Pages

For technical implementation details of the DeepDream algorithm, see [Technical Implementation](#2).

For usage instructions on how to run the notebook, see [Usage Guide](#3).

Sources: [LICENSE:1-5](), [README.md:10]()