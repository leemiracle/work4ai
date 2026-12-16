<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 9 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/sd_samplers_kdiffusion.py](modules/sd_samplers_kdiffusion.py)
- [scripts/custom_code.py](scripts/custom_code.py)
- [scripts/img2imgalt.py](scripts/img2imgalt.py)
- [scripts/loopback.py](scripts/loopback.py)
- [scripts/outpainting_mk_2.py](scripts/outpainting_mk_2.py)
- [scripts/poor_mans_outpainting.py](scripts/poor_mans_outpainting.py)
- [scripts/prompt_matrix.py](scripts/prompt_matrix.py)
- [scripts/prompts_from_file.py](scripts/prompts_from_file.py)
- [scripts/sd_upscale.py](scripts/sd_upscale.py)
- [scripts/xyz_grid.py](scripts/xyz_grid.py)
- [test/test_img2img.py](test/test_img2img.py)

</details>



This page documents the advanced features and scripts available in the Stable Diffusion Web UI for power users. These features extend the basic functionality of the interface, allowing for parameter exploration, batch processing, and specialized image generation techniques. For basic UI functionality, see [Web UI Guide](#3), and for information about the extension system itself, see [Extension System](#6).

## 1. X/Y/Z Plot

The X/Y/Z Plot script is one of the most powerful tools in the Stable Diffusion Web UI, enabling users to explore parameter spaces systematically by generating grids of images with varying parameters.

### 1.1 Overview

The X/Y/Z Plot creates a grid where each axis can represent different parameters. This allows you to visualize the impact of changing multiple parameters simultaneously, discovering optimal settings without manual trial and error.

```mermaid
flowchart TD
    Input[User Parameter Selection] --> Setup[Parameter Grid Setup]
    Setup --> Iterate[Iterate Through Parameter Combinations]
    Iterate --> Generate[Process Images]
    Generate --> Grid[Construct Grid Display]
    Grid --> Output[Final Grid Image]
    
    subgraph "Parameter Processing"
        Parse[Parse Parameter Values]
        Ranges[Process Range Notations]
        Apply[Apply Parameters to Processing]
        Parse --> Ranges --> Apply
    end
    
    Setup --> Parameter Processing
    Parameter Processing --> Iterate
```

Sources: [scripts/xyz_grid.py:286-396](), [scripts/xyz_grid.py:537-793]()

### 1.2 Available Parameters

The script supports a wide range of parameters for each axis:

| Parameter Category | Examples | Description |
|-------------------|----------|-------------|
| Basic Parameters | Seed, Steps, CFG Scale | Fundamental generation parameters |
| Sampling Methods | Sampler name, Scheduler | Controls the sampling algorithm |
| Model Settings | Checkpoint name, VAE | Switch between different models |
| Advanced Controls | Sigma adjustments, token merging | Fine-tuning of generation process |
| Size Controls | Width/height | Change dimensions of generated images |

The full list of available parameters is defined in the `axis_options` list in the xyz_grid.py file.

Sources: [scripts/xyz_grid.py:238-283]()

### 1.3 Parameter Syntax

The X/Y/Z Plot script supports several special notations for parameter values:

1. **Ranges**: Use `start-end` to generate a range of values
   - Example: `1-5` generates values 1, 2, 3, 4, 5
   - With step: `1-10(2)` generates 1, 3, 5, 7, 9

2. **Range with count**: Use `start-end[count]` to generate a specific number of values in the range
   - Example: `0.5-1.5[5]` generates 0.5, 0.75, 1.0, 1.25, 1.5

3. **Comma-separated values**: List individual values separated by commas
   - Example: `DPM++ 2M Karras, Euler a, LMS`

```mermaid
flowchart LR
    Input[Raw Input String] --> Parse[Parse Input Format]
    Parse --> Ranges{Contains Range?}
    Parse --> CSV{Contains Comma?}
    Parse --> Value{Single Value}
    
    Ranges --> RangeProc[Process Range]
    RangeProc --> RangeWithStep{Has Step?}
    RangeProc --> RangeWithCount{Has Count?}
    
    RangeWithStep --> GenStep[Generate with Step]
    RangeWithCount --> GenCount[Generate N Values]
    
    CSV --> SplitCSV[Split by Comma]
    Value --> SingleVal[Use as-is]
    
    GenStep --> ConvertType[Convert to Target Type]
    GenCount --> ConvertType
    SplitCSV --> ConvertType
    SingleVal --> ConvertType
    
    ConvertType --> ValidateValues[Validate Values]
    ValidateValues --> ParameterList[Final Parameter List]
```

Sources: [scripts/xyz_grid.py:408-615]()

### 1.4 Usage Examples

**Example 1: Exploring Samplers and CFG Scale**
- X axis: Sampler name
- X values: `Euler a, DPM++ 2M Karras, DPM++ SDE Karras`
- Y axis: CFG Scale
- Y values: `5-9(1)` (generates 5, 6, 7, 8, 9)

**Example 2: Comparing Models and Steps**
- X axis: Checkpoint name
- X values: Select from dropdown or enter names manually
- Y axis: Steps
- Y values: `10-30[5]` (generates 5 evenly spaced values)

**Example 3: Three-dimensional exploration**
- X axis: Sampler name
- Y axis: CFG Scale
- Z axis: Steps
- This will generate separate grids for each Z value

Sources: [scripts/xyz_grid.py:767-777]()

### 1.5 Performance Considerations

The script automatically optimizes the generation order based on resource costs. Parameters that are expensive to change (like switching models) are placed on axes that change less frequently to minimize the overhead.

```mermaid
flowchart TD
    Setup[Process Setup] --> CostCheck{Check Parameter Costs}
    CostCheck --> OrderAxes[Determine Processing Order]
    OrderAxes --> Checkpoint{Contains Checkpoint Change?}
    
    Checkpoint -->|Yes| PlaceOuter[Place as Outermost Loop]
    Checkpoint -->|No| CheckNext[Check Next Expensive Param]
    
    PlaceOuter --> ProcessSamples[Process Images]
    CheckNext --> ProcessSamples
    
    ProcessSamples --> CreateGrid[Assemble Grid]
```

Sources: [scripts/xyz_grid.py:680-704]()

## 2. Prompt-based Scripts

Several advanced scripts focus on manipulating prompts to generate variations systematically.

### 2.1 Prompt Matrix

The Prompt Matrix script allows you to explore combinations of prompt elements by using the `|` delimiter in your prompt.

```mermaid
flowchart TD
    InputPrompt[Prompt with | Delimiters] --> Parse[Parse Prompt Parts]
    Parse --> GenerateCombinations[Generate All Combinations]
    GenerateCombinations --> CreateBatch[Create Processing Batch]
    CreateBatch --> ProcessImages[Process Images]
    ProcessImages --> CreateGrid[Arrange Results in Grid]
    
    subgraph "Example"
        example["a cat | sitting | striped | in garden"]
        combinations["a cat
                      a cat sitting
                      a cat striped
                      a cat in garden
                      a cat sitting striped
                      etc..."]
    end
```

Key features:
- Allows testing multiple prompt elements in combination
- Can place variables at start or end of prompt
- Supports both positive and negative prompts
- Can use different seeds for each variation

Sources: [scripts/prompt_matrix.py:40-108]()

### 2.2 Prompts from File

This script allows batch processing of multiple prompts from a text file or input box.

Key capabilities:
- Process a list of prompts in sequence
- Optionally iterate seed for each prompt
- Support for command-line style arguments within prompts
- Can insert prompt at beginning or end of base prompt

```mermaid
flowchart TD
    Input[File or Textbox Input] --> Parse[Parse Lines]
    Parse --> CommandArgs{Contains --args?}
    
    CommandArgs -->|Yes| ParseArgs[Parse Command Arguments]
    CommandArgs -->|No| UseAsPrompt[Use Line as Prompt]
    
    ParseArgs --> MergeWithBase[Merge with Base Settings]
    UseAsPrompt --> MergeWithBase
    
    MergeWithBase --> ProcessImage[Process Image]
    ProcessImage --> CollectResults[Collect Results]
```

Example file format:
```
a beautiful landscape with mountains
a futuristic city --steps 30 --cfg_scale 8
--prompt "a cat" --negative_prompt "ugly, deformed" --seed 123456
```

Sources: [scripts/prompts_from_file.py:102-191]()

## 3. Image Manipulation Scripts

These scripts provide advanced ways to process and manipulate images.

### 3.1 Loopback

The Loopback script iteratively processes an image through img2img multiple times, feeding each output back as input for the next iteration.

```mermaid
flowchart TD
    InitialImage[Initial Image] --> SetParams[Set Initial Parameters]
    SetParams --> Loop[Process Loop]
    Loop --> Generate[Generate Image]
    Generate --> AdjustStrength[Adjust Denoising Strength]
    AdjustStrength --> NextIteration{More Iterations?}
    
    NextIteration -->|Yes| UpdateInput[Use Output as New Input]
    UpdateInput --> Loop
    
    NextIteration -->|No| FinalResult[Final Result]
```

Key features:
- Control number of iterations
- Adjustable denoising strength curve (Aggressive, Linear, Lazy)
- Option to use different seeds for each iteration
- Can append interrogated prompts at each step (CLIP or DeepBooru)

This is particularly useful for gradually transforming an image while maintaining its overall structure.

Sources: [scripts/loopback.py:10-140]()

### 3.2 SD Upscale

SD Upscale provides an intelligent way to upscale images while maintaining fine detail using Stable Diffusion.

```mermaid
flowchart TD
    InputImage[Input Image] --> InitialUpscale[Initial Upscale]
    InitialUpscale --> SplitTiles[Split Into Tiles]
    SplitTiles --> ProcessTiles[Process Each Tile]
    ProcessTiles --> CombineTiles[Recombine Tiles]
    CombineTiles --> FinalImage[Final Upscaled Image]
```

Key features:
- Initial upscaling with traditional methods (Lanczos, etc.)
- Processes image in overlapping tiles
- Reprocesses each tile through Stable Diffusion
- Seamlessly recombines tiles for final result

This produces higher quality upscales than traditional methods alone, especially for artistic images.

Sources: [scripts/sd_upscale.py:12-101]()

### 3.3 Outpainting

Two implementations of outpainting are available:

1. **Outpainting mk2**: Advanced implementation with noise matching for seamless expansion
   - Analyzes existing image to match noise statistics
   - Controls for color variation and noise detail
   - Multiple expansion directions simultaneously

2. **Poor Man's Outpainting**: Simpler implementation
   - Expands canvas in selected directions
   - Uses standard inpainting to fill new areas
   - Various options for masked content filling

```mermaid
flowchart TD
    InputImage[Input Image] --> ExpandCanvas[Expand Canvas]
    ExpandCanvas --> CreateMask[Create Mask for New Areas]
    CreateMask --> PrepareNoise{Implementation Type}
    
    PrepareNoise -->|Outpainting mk2| MatchNoise[Match Noise to Original]
    PrepareNoise -->|Poor Man's| SimpleMask[Simple Masked Inpainting]
    
    MatchNoise --> ProcessOutpaint[Process Through SD]
    SimpleMask --> ProcessOutpaint
    
    ProcessOutpaint --> CombineResults[Combine with Original]
```

Both methods allow expansion of images beyond their original boundaries, useful for extending backgrounds or adding content around existing images.

Sources: [scripts/outpainting_mk_2.py:15-295](), [scripts/poor_mans_outpainting.py:12-146]()

### 3.4 Img2img Alternative

This script provides an alternative approach to img2img that offers more control over the noise used in the denoising process.

Key features:
- Attempts to find the "correct" noise for an image
- Allows blending between matched noise and random noise
- Controls for CFG scale during noise matching
- Option for sigma adjustment in noise finding

This can produce more predictable results when trying to maintain specific aspects of the original image.

Sources: [scripts/img2imgalt.py:14-218]()

## 4. Custom Scripting

### 4.1 Custom Code Script

For the ultimate flexibility, the Custom Code script allows running Python code directly within the web UI.

```mermaid
flowchart TD
    Code[Custom Python Code] --> Parse[Parse Code]
    Parse --> Wrap[Wrap in Function]
    Wrap --> Execute[Execute Code]
    Execute --> ReturnResults[Return Results]
    
    subgraph "Safety"
        note["Requires --allow-code flag
              to be enabled"]
    end
```

Example usage:
```python
from modules.processing import process_images

p.width = 768
p.height = 768
p.batch_size = 2
p.steps = 10

return process_images(p)
```

The script has access to the processing object `p` and can modify any parameters before processing.

Sources: [scripts/custom_code.py:10-90]()

### 4.2 Creating Custom Scripts

Users can create their own scripts by extending the `Script` class from `modules.scripts`.

A minimal script requires:
1. A `title()` method that returns the script name
2. A `ui()` method that defines the user interface
3. A `run()` method that executes the script logic

```mermaid
flowchart TD
    Create[Create Script Class] --> Implement[Implement Required Methods]
    Implement --> Title[title(): Return Script Name]
    Implement --> UI[ui(): Define Interface Components]
    Implement --> Run[run(): Implement Logic]
    Implement --> Show[show(): Control Visibility]
    
    UI --> Components[Create Gradio Components]
    Run --> Process[Process Images with Modified Parameters]
    Show --> Context{Show in txt2img, img2img, or both}
```

Scripts are automatically detected and loaded from the `scripts` directory when the web UI starts.

Sources: [scripts/xyz_grid.py:415-536](), [scripts/prompt_matrix.py:40-59]()

## 5. Advanced Sampler Settings

Many advanced scripts allow fine-tuning of the sampling process through specialized parameters.

```mermaid
flowchart TD
    Samplers[Available Samplers] --> Standard[Standard Parameters]
    Samplers --> Advanced[Advanced Parameters]
    
    Standard --> Steps[Steps]
    Standard --> CFG[CFG Scale]
    Standard --> Seed[Seed]
    
    Advanced --> SigmaMin[Sigma Min/Max]
    Advanced --> SChurn[S Churn]
    Advanced --> SNoise[S Noise]
    Advanced --> Scheduler[Scheduler Type]
    Advanced --> ETA[ETA Value]
```

Key advanced parameters:
- **Sigma parameters**: Control noise schedule
- **S Churn, S Noise**: Fine-tune noise behavior in certain samplers
- **Scheduler type**: Different noise scheduling algorithms
- **CLIP skip**: Controls how many layers of CLIP to skip

These parameters are particularly accessible through the X/Y/Z plot script, allowing systematic exploration of their effects.

Sources: [scripts/xyz_grid.py:238-283](), [modules/sd_samplers_kdiffusion.py:36-46]()

## Conclusion

The advanced features in Stable Diffusion Web UI provide powerful tools for experienced users to push the capabilities of image generation beyond basic usage. By combining these scripts with an understanding of the underlying parameters, users can achieve highly specific and controlled results.

---

