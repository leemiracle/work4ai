<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/omniglue · page 4 Demo Walkthrough · fetched 2026-11-24 -->

# Demo Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



This page provides a comprehensive guide to running and understanding the OmniGlue demo script. The demo showcases OmniGlue's feature matching capabilities through a practical example that takes two images as input and produces a visualization of the matched keypoints between them. For details on the API implementation, see [API Reference](#3).

## 1. Demo Overview

The demo script (`demo.py`) demonstrates the core functionality of OmniGlue by:
1. Loading two input images
2. Initializing the OmniGlue model and its dependencies
3. Finding matches between the images
4. Filtering matches based on confidence scores
5. Visualizing and saving the results

```mermaid
flowchart LR
    subgraph "Input"
        img1["Input Image 1"]
        img2["Input Image 2"]
    end
    
    subgraph "OmniGlue Processing"
        load["Load OmniGlue Model"]
        find["FindMatches()"]
        filter["Filter by Confidence"]
    end
    
    subgraph "Output"
        viz["Visualization"]
        save["Save to demo_output.png"]
    end
    
    img1 --> load
    img2 --> load
    load --> find
    find --> filter
    filter --> viz
    viz --> save
```

Sources: [demo.py:18-95](), [README.md:120-133]()

## 2. Running the Demo

The demo can be run from the command line by providing paths to two images:

```bash
python demo.py ./res/demo1.jpg ./res/demo2.jpg
```

The script will process the images and save the visualization to `./demo_output.png`.

### 2.1 Command-Line Arguments

The demo script expects exactly two arguments:
- `<img1_fp>`: Filepath to the first image
- `<img2_fp>`: Filepath to the second image

```mermaid
sequenceDiagram
    participant User
    participant Demo as "demo.py"
    participant OG as "OmniGlue"
    
    User->>Demo: Execute with image paths
    Demo->>Demo: Validate arguments
    Demo->>Demo: Load images
    Demo->>OG: Initialize models
    Demo->>OG: Call FindMatches()
    OG-->>Demo: Return matches & confidences
    Demo->>Demo: Filter by confidence
    Demo->>Demo: Visualize matches
    Demo-->>User: Save visualization
```

Sources: [demo.py:28-36](), [README.md:126-129]()

## 3. Detailed Execution Flow

### 3.1 Loading Images

The demo first loads the input images using PIL and converts them to RGB format:

```python
image0 = np.array(Image.open(argv[1]).convert("RGB"))
image1 = np.array(Image.open(argv[2]).convert("RGB"))
```

Sources: [demo.py:38-41]()

### 3.2 Initializing OmniGlue

The script initializes the OmniGlue model with paths to the required model weights:

```python
og = omniglue.OmniGlue(
    og_export="./models/og_export",
    sp_export="./models/sp_v6",
    dino_export="./models/dinov2_vitb14_pretrain.pth",
)
```

This loads:
- OmniGlue matcher model
- SuperPoint for keypoint detection
- DINOv2 for feature extraction

Sources: [demo.py:44-51]()

### 3.3 Finding Matches

The core function call `FindMatches()` processes the input images and returns:
- `match_kp0`: (N, 2) array of (x,y) coordinates in image0
- `match_kp1`: (N, 2) array of (x,y) coordinates in image1
- `match_confidences`: N-dim array of confidence scores for each match

```python
match_kp0, match_kp1, match_confidences = og.FindMatches(image0, image1)
```

Sources: [demo.py:54-59]()

### 3.4 Filtering Matches by Confidence

Not all matches are of equal quality. The demo filters matches based on a confidence threshold:

```python
match_threshold = 0.02  # Choose any value [0.0, 1.0)
keep_idx = []
for i in range(match_kp0.shape[0]):
    if match_confidences[i] > match_threshold:
        keep_idx.append(i)
```

The default threshold is set to 0.02, but this can be adjusted based on your needs.

Sources: [demo.py:62-72]()

### 3.5 Visualizing Results

Finally, the demo visualizes the filtered matches using a utility function and saves the output:

```python
viz = utils.visualize_matches(
    image0,
    image1,
    match_kp0,
    match_kp1,
    np.eye(num_filtered_matches),
    show_keypoints=True,
    highlight_unmatched=True,
    title=f"{num_filtered_matches} matches",
    line_width=2,
)
plt.imsave("./demo_output.png", viz)
```

Sources: [demo.py:75-91]()

## 4. Understanding the Output

### 4.1 Visualization Interpretation

The output visualization (`demo_output.png`) shows:

1. The two input images side by side
2. Keypoints detected in each image
3. Lines connecting matched keypoints across images
4. A title showing the number of matches found

```mermaid
graph TB
    subgraph "demo_output.png"
        image0["Left Image<br>(Source)"]
        image1["Right Image<br>(Target)"]
        
        subgraph "Key Elements"
            kp0["Keypoints in<br>Source Image"]
            kp1["Keypoints in<br>Target Image"]
            lines["Connection Lines<br>Between Matches"]
            title["Title: Number of Matches"]
        end
    end
    
    kp0 --> image0
    kp1 --> image1
    lines --> image0
    lines --> image1
    title --> image0
```

Sources: [demo.py:75-91](), [README.md:132-133]()

### 4.2 Sample Output

The README includes an example of the expected output:

![demo_output.png](res/demo_output.png)

In this visualization:
- Each colored dot represents a keypoint
- Lines connect corresponding keypoints across images
- The visual pattern of lines provides insight into the geometric relationship between the images

Sources: [README.md:132-133]()

## 5. Demo Customization

### 5.1 Using Custom Images

To use your own images, simply replace the image paths in the command:

```bash
python demo.py /path/to/your/image1.jpg /path/to/your/image2.jpg
```

The images should be:
- Readable by PIL
- Preferably in RGB format
- Of reasonable size (very large images will increase processing time)

Sources: [demo.py:28-36](), [README.md:123-124]()

### 5.2 Adjusting Confidence Threshold

You can modify the confidence threshold by editing line 63 in `demo.py`:

```python
match_threshold = 0.02  # Choose any value [0.0, 1.0)
```

- Higher threshold: Fewer but more reliable matches
- Lower threshold: More matches but potentially lower quality

Sources: [demo.py:63]()

### 5.3 Visualization Parameters

The visualization can be customized by modifying parameters in the `visualize_matches` function call:

```python
viz = utils.visualize_matches(
    image0,
    image1,
    match_kp0,
    match_kp1,
    np.eye(num_filtered_matches),
    show_keypoints=True,       # Show or hide keypoints
    highlight_unmatched=True,  # Highlight keypoints without matches
    title=f"{num_filtered_matches} matches",  # Custom title
    line_width=2,              # Width of connection lines
)
```

Sources: [demo.py:76-86]()

## 6. Relationship to Overall System

The demo script showcases the core functionality of OmniGlue in a simplified workflow. Here's how it relates to the larger system:

```mermaid
graph TD
    subgraph "Demo Script Flow"
        demo["demo.py"]
        --> load_og["Initialize OmniGlue"]
        --> find["FindMatches()"]
        --> viz["Visualize"]
    end
    
    subgraph "OmniGlue Internal Components"
        og["OmniGlue Class"]
        --> sp["SuperPoint<br>Keypoint Detection"]
        --> dino["DINOv2<br>Feature Extraction"]
        --> ogm["OmniGlue Matcher"]
        --> results["Match Results"]
    end
    
    find ==> og
    og ==> results
    results ==> viz
```

The demo provides a straightforward interface to the sophisticated feature matching pipeline that combines SuperPoint for keypoint detection, DINOv2 for rich feature extraction, and the OmniGlue matcher for finding robust correspondences between images.

Sources: [demo.py:44-56](), [README.md:34-56]()

## 7. Troubleshooting

Common issues and solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `ValueError: Incorrect command line usage` | Wrong number of arguments | Provide exactly two image paths |
| `ValueError: Image filepath doesn't exist` | Invalid image path | Check that the file exists and path is correct |
| Missing model files | Models not downloaded | Follow the installation instructions in [Installation Guide](#2) |
| No or few matches found | Images too different | Try images with more visual overlap |
| Slow performance | Large images | Resize images before processing |

Sources: [demo.py:28-36]()

---

