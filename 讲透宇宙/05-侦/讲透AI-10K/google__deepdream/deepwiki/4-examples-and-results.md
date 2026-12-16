<!-- source: DeepWiki mcp.deepwiki.com · repo google/deepdream · page 4 Examples and Results · fetched 2026-11-19 -->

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

