<!-- source: DeepWiki mcp.deepwiki.com · repo easydiffusion/easydiffusion · page 2 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/index.html](ui/index.html)
- [ui/media/css/auto-save.css](ui/media/css/auto-save.css)
- [ui/media/css/main.css](ui/media/css/main.css)
- [ui/media/css/themes.css](ui/media/css/themes.css)
- [ui/media/js/auto-save.js](ui/media/js/auto-save.js)
- [ui/media/js/dnd.js](ui/media/js/dnd.js)
- [ui/media/js/engine.js](ui/media/js/engine.js)
- [ui/media/js/main.js](ui/media/js/main.js)
- [ui/media/js/multi-model-selector.js](ui/media/js/multi-model-selector.js)
- [ui/media/js/parameters.js](ui/media/js/parameters.js)
- [ui/media/js/themes.js](ui/media/js/themes.js)
- [ui/media/js/utils.js](ui/media/js/utils.js)

</details>



The Easy Diffusion User Interface is a web-based front-end that provides an intuitive way to interact with the Stable Diffusion image generation engine. This document describes the structure, components, behavior, and customization options of the user interface. For information about specific workflows like image-to-image conversion or the image editor, see their respective wiki pages ([Text to Image Generation](#2.1), [Image to Image & Inpainting](#2.2), [Image Editor](#2.3)).

## Main UI Structure

The Easy Diffusion UI consists of a top navigation bar and a tabbed interface that allows users to switch between different functional areas. The main workspace is divided into two primary panels - the Editor panel for inputs and the Preview panel for results.

```mermaid
graph TD
    subgraph "Top Layer"
        TopNav["Top Navigation"] --> Logo["Logo & Version"]
        TopNav --> ServerStatus["Server Status Indicator"]
        TopNav --> TabSystem["Tab Navigation"]
    end
    
    TabSystem --> GenerateTab["Generate Tab"]
    TabSystem --> SettingsTab["Settings Tab"]
    TabSystem --> HelpTab["Help & Community Tab"]
    
    subgraph "Main Workspace"
        GenerateTab --> TwoColumnLayout["Two-Column Layout"]
        TwoColumnLayout --> EditorPanel["Editor Panel"]
        TwoColumnLayout --> PreviewPanel["Preview Panel"]
    end
    
    EditorPanel --> PromptInputs["Prompt Inputs"]
    EditorPanel --> InitImageArea["Initial Image Area"]
    EditorPanel --> ModifiersSection["Image Modifiers"]
    EditorPanel --> GenerateButton["Make Image Button"]
    EditorPanel --> SettingsSection["Image Settings"]
    
    PreviewPanel --> PreviewTools["Preview Tools"]
    PreviewPanel --> ResultsArea["Generated Images"]
```

Sources:
- [ui/index.html:33-58]()
- [ui/index.html:59-480]()
- [ui/media/css/main.css:171-177]()
- [ui/media/css/main.css:261-267]()

## Editor Panel

The Editor Panel contains all controls for configuring and generating images, organized into several logical sections:

### Prompt Input Section

This section contains text inputs for describing what you want to generate:

- **Prompt Field**: Main text description for what to generate
- **Negative Prompt**: Text describing elements to avoid in the image
- **Image Modifiers Button**: Opens the modifier selection panel for enhancing prompts
- **Embeddings Button**: Access to textual embeddings (when available)

### Initial Image Section

This section allows users to provide a starting image for img2img and inpainting workflows:

- **Image Upload**: File selection or drag-and-drop area
- **Draw Button**: Opens the drawing interface
- **Inpaint Button**: Enables mask-based inpainting mode
- **Color Correction Option**: Preserves the color profile during img2img
- **Mask Border Option**: Controls mask behavior

### Generation Controls

- **Make Image Button**: Primary action button to start generation
- **Stop/Pause/Resume Buttons**: Control ongoing generation processes

### Image Settings Section

This collapsible panel contains all technical parameters for image generation:

- **Model Selection**: Choose the Stable Diffusion model
- **Image Size**: Width and height controls
- **Inference Steps**: Number of denoising iterations
- **Guidance Scale**: How closely to follow the prompt
- **Prompt Strength**: Control over initial image influence
- **Seed Control**: Random or fixed seed options
- **Advanced Models**: VAE, LoRA, Hypernetwork selection
- **ControlNet Settings**: Model and preprocessing options
- **Output Format Settings**: File format and quality controls
- **Rendering Controls**: Face correction, upscaling options

```mermaid
graph TD
    subgraph "Editor Panel"
        Inputs["User Inputs"] --> PromptArea["Prompt Area"]
        Inputs --> InitImageArea["Initial Image Area"]
        Inputs --> ActionButtons["Action Buttons"]
        Inputs --> SettingsBox["Image Settings Box"]
    end
    
    PromptArea --> Prompt["Prompt Textarea"]
    PromptArea --> NegPrompt["Negative Prompt"]
    PromptArea --> ModifiersBtn["Image Modifiers Button"]
    
    InitImageArea --> ImgUpload["Image Upload/Preview"]
    InitImageArea --> DrawBtn["Draw Button"]
    InitImageArea --> InpaintBtn["Inpaint Button"]
    
    ActionButtons --> MakeBtn["Make Image Button"]
    ActionButtons --> StopBtn["Stop Button"]
    ActionButtons --> PauseBtn["Pause/Resume Buttons"]
    
    SettingsBox --> BasicParams["Basic Parameters"]
    SettingsBox --> ModelSelects["Model Selections"]
    SettingsBox --> RenderOpts["Render Options"]
    
    BasicParams --> Dimensions["Width/Height"]
    BasicParams --> Steps["Inference Steps"]
    BasicParams --> GuidanceScale["Guidance Scale"]
    BasicParams --> Seed["Seed Setting"]
    BasicParams --> Sampler["Sampler Selection"]
    
    ModelSelects --> SDModel["SD Model"]
    ModelSelects --> VAEModel["VAE Model"]
    ModelSelects --> LoRAModel["LoRA Models"]
    ModelSelects --> ControlNet["ControlNet Options"]
```

Sources:
- [ui/index.html:62-89]()
- [ui/index.html:92-128]()
- [ui/index.html:136-141]()
- [ui/index.html:146-399]()
- [ui/media/css/main.css:182-187]()
- [ui/media/css/main.css:215-259]()

## Preview Panel

The Preview Panel displays generated images and provides tools for viewing and interacting with them:

### Preview Tools

A toolbar with actions for managing the preview area:
- **Clear All Button**: Removes all generated images
- **Download Button**: Options for saving images
- **Undo Button**: Restores recently removed images
- **Auto-scroll Toggle**: Automatically scrolls to new images
- **Thumbnail Size Control**: Adjusts preview image size

### Image Display

The area where generated images appear:
- **Initial Text**: Instructions that appear when no images exist
- **Task Containers**: Group images from a single generation task
- **Image Items**: Individual generated images with hover controls

### Image Actions

Each generated image has contextual actions:
- **Expand**: Opens the image in a larger modal view
- **Use as Input**: Sets the image for img2img generation
- **Use for ControlNet**: Sets the image as ControlNet input
- **Download**: Saves the image and/or its generation parameters
- **Make Similar Images**: Creates variations of the image
- **Continue Drawing**: Adds more denoising steps
- **Post-processing**: Options for upscaling, face correction, etc.

```mermaid
graph TD
    subgraph "Preview Panel"
        PreviewContent["Preview Content"] --> InitialText["Initial Instructions"]
        PreviewContent --> PreviewTools["Preview Tools"]
        PreviewContent --> TaskContainers["Task Containers"]
    end
    
    PreviewTools --> ClearAll["Clear All Button"]
    PreviewTools --> DownloadBtn["Download Button"]
    PreviewTools --> UndoBtn["Undo Button"]
    PreviewTools --> DisplaySettings["Display Settings"]
    
    DisplaySettings --> AutoScroll["Auto-scroll Toggle"]
    DisplaySettings --> ThumbnailSize["Thumbnail Size Control"]
    
    TaskContainers --> TaskInfo["Task Information"]
    TaskContainers --> ImageItems["Image Items"]
    
    ImageItems --> ImagePreview["Image Element"]
    ImageItems --> ImageControls["Image Controls"]
    
    ImageControls --> ExpandBtn["Expand Button"]
    ImageControls --> SeedInfo["Seed Display"]
    ImageControls --> ActionMenu["Action Buttons"]
    ImageControls --> ClearBtn["Remove Button"]
    
    ActionMenu --> UseAsInput["Use as Input"]
    ActionMenu --> UseForControl["Use for ControlNet"]
    ActionMenu --> DownloadOptions["Download Options"]
    ActionMenu --> MakeSimilar["Make Similar"]
    ActionMenu --> MoreSteps["Draw More Steps"]
    ActionMenu --> ProcessingOptions["Processing Options"]
```

Sources:
- [ui/index.html:436-478]()
- [ui/media/js/main.js:386-605]()
- [ui/media/css/main.css:123-170]()
- [ui/media/css/main.css:444-474]()

## Input Components and Controls

Easy Diffusion utilizes several specialized UI components for user input:

### Model Selection

The UI provides different types of model selection components:

1. **Single Model Selection**: Used for SD models, VAE, etc.
   - Search functionality
   - Model preview thumbnails (when available)
   - Path browsing

2. **Multi-Model Selection**: Used primarily for LoRA models
   - Multiple models with individual weights
   - Add/remove model entries
   - Weight adjustment via slider

### Parameter Controls

Various specialized controls for parameter input:

1. **Slider with Text Input**: Used for numerical parameters
   - Synchronized slider and text field
   - Used for Guidance Scale, Prompt Strength, etc.
   
2. **Dimension Controls**: Width and height selection
   - Preset dimension options
   - Custom size input
   - Aspect ratio management
   
3. **Seed Control**: Random or fixed seed options
   - Random seed toggle
   - Copy/paste seed values
   - Seed used for reproducibility

```mermaid
graph TD
    InputComponents["UI Input Components"] --> TextInputs["Text Input Components"]
    InputComponents --> NumericInputs["Numeric Input Components"]
    InputComponents --> SelectionInputs["Selection Components"]
    InputComponents --> ToggleInputs["Toggle Components"]
    
    TextInputs --> PromptText["Prompt Textarea"]
    TextInputs --> NegativeText["Negative Prompt"]
    
    NumericInputs --> SliderWithText["Slider with Text Input"]
    NumericInputs --> DimensionInput["Dimension Input"]
    NumericInputs --> SeedInput["Seed Input"]
    
    SliderWithText --> GuidanceScale["Guidance Scale"]
    SliderWithText --> PromptStrength["Prompt Strength"]
    SliderWithText --> AlphaStrength["ControlNet Alpha"]
    
    SelectionInputs --> ModelDropdown["ModelDropdown"]
    SelectionInputs --> MultiModelSelect["MultiModelSelector"]
    SelectionInputs --> SamplerSelect["Sampler Dropdown"]
    
    ToggleInputs --> Checkbox["Checkbox Controls"]
    ToggleInputs --> RadioBtn["Radio Button Groups"]
    
    ModelDropdown --> SDModelSelect["SD Model Selection"]
    ModelDropdown --> VAESelect["VAE Selection"]
    
    MultiModelSelect --> LoRASelect["LoRA Selection"]
    MultiModelSelect --> WeightControls["Weight Controls"]
```

Sources:
- [ui/media/js/multi-model-selector.js:9-256]()
- [ui/index.html:165-169]()
- [ui/index.html:157-168]()
- [ui/index.html:350-351]()
- [ui/index.html:273-346]()

## UI to Backend Flow

The UI connects to the backend server through a set of API calls and event streams. Here's how the front-end and back-end components interact:

```mermaid
sequenceDiagram
    participant User as User
    participant UI as UI Interface
    participant TaskMgr as Task Manager (js)
    participant Server as Server API
    participant SDEngine as SD Engine
    
    User->>UI: Configure settings
    User->>UI: Click "Make Image"
    UI->>TaskMgr: getCurrentUserRequest()
    Note right of TaskMgr: Collects all parameters from UI
    TaskMgr->>TaskMgr: createTask(request)
    Note right of TaskMgr: Creates visual task container
    TaskMgr->>Server: POST /render
    Note right of Server: Task enqueued on server
    
    alt Stream Progress Enabled
        Server->>UI: Stream progress over EventSource
        UI->>User: Show live preview updates
    end
    
    Server->>SDEngine: Generate image
    SDEngine->>Server: Return final image(s)
    Server->>UI: Complete task with results
    UI->>User: Display finished image(s)
    
    User->>UI: Click on image action
    Note right of UI: Actions may trigger new requests
    UI->>Server: Process action request
    Server->>UI: Return action result
    UI->>User: Update UI with result
```

Sources:
- [ui/media/js/main.js:607-675]()
- [ui/media/js/engine.js:17-41]()
- [ui/media/js/engine.js:207-275]()

## Theme System

Easy Diffusion includes a theme system that allows users to customize the visual appearance of the user interface:

### Theme Components

Themes control visual elements through CSS variables:
- Color schemes (background, text, accent colors)
- Input field styling
- Button styles
- Border radius and spacing

### Available Themes

The UI includes several built-in themes:
- Default: Dark purple accent theme
- Light: Light-mode theme
- Discord: Inspired by Discord's dark theme
- Cool Blue: Blue-accented dark theme
- Blurple: Purple-focused theme
- Super Dark: Higher contrast dark theme
- Wild: Green-accented theme
- Gnomie: GNOME-inspired theme

### Theme Selection

Themes can be selected in the Settings tab and are stored in the user's settings.

```mermaid
graph TD
    ThemeSystem["Theme System"] --> ThemeSelector["Theme Selector"]
    ThemeSystem --> ThemeDefinitions["Theme CSS Definitions"]
    ThemeSystem --> ThemeApplication["Theme Application"]
    
    ThemeSelector --> ThemeOption["Theme Option in Settings"]
    ThemeSelector --> SaveTheme["Save in User Settings"]
    
    ThemeDefinitions --> CSSVariables["CSS Variables"]
    ThemeDefinitions --> ThemeClasses["Theme Classes"]
    
    CSSVariables --> Colors["Color Variables"]
    CSSVariables --> InputStyles["Input Style Variables"]
    CSSVariables --> Spacing["Spacing Variables"]
    
    ThemeApplication --> ApplyClass["Apply Class to Body"]
    ThemeApplication --> UpdateMeta["Update Meta Theme Color"]
    ThemeApplication --> StyleTransitions["Style Transitions"]
```

Sources:
- [ui/media/css/themes.css:1-192]()
- [ui/media/js/themes.js:1-86]()
- [ui/media/js/parameters.js:34-51]()

## Settings and Configuration

The UI provides extensive settings and configuration options:

### System Settings

The Settings tab contains system-wide configuration:
- Theme selection
- Auto-save options
- Performance settings (VRAM usage, GPU selection)
- Network configuration
- Output paths and formats

### Settings Persistence

The UI implements a settings persistence system:
- **Auto-Save**: Automatically saves settings to localStorage
- **Configure Saved Settings**: Choose which settings to save
- **Reset Options**: Restore default settings

The settings system handles state persistence between sessions, ensuring user preferences are maintained.

Sources:
- [ui/media/js/auto-save.js:1-335]()
- [ui/media/js/parameters.js:1-457]()
- [ui/index.html:483-501]()

## UI Responsiveness

The user interface adapts to different screen sizes:

### Desktop Layout

On larger screens:
- Two-column layout (Editor + Preview side by side)
- Full parameter display
- Expanded image previews

### Mobile Layout

On smaller screens:
- Stacked layout (Editor above Preview)
- Condensed parameter display
- Adapted controls for touch interaction
- Simplified navigation

The responsive design ensures the UI remains functional across devices with varying screen sizes.

Sources:
- [ui/media/css/main.css:1056-1152]()

## Task UI Representation

The UI visually represents generation tasks in a structured way:

### Task Container

Each generation task has its own container:
- Task information header
- Parameter summary
- Status indicator
- Image results area

### Task Status Visualization

Tasks have visual indicators of their state:
- Waiting tasks show a yellow/orange label
- Active tasks show a green label
- Completed tasks show only their results
- Failed tasks show error information

### Task Controls

Each task has associated controls:
- Stop button for canceling generation
- Use settings button to reuse parameters
- Image-specific action buttons

```mermaid
graph TD
    TaskUI["Task UI Elements"] --> TaskCreation["Task Creation"]
    TaskUI --> TaskVisualization["Task Visualization"]
    TaskUI --> TaskInteraction["Task Interaction"]
    
    TaskCreation --> CollectSettings["Collect UI Settings"]
    TaskCreation --> CreateTaskObject["Create Task Object"]
    TaskCreation --> AddToTaskQueue["Add to Task Queue"]
    
    TaskVisualization --> TaskContainer["Task Container"]
    TaskContainer --> TaskHeader["Task Header"]
    TaskContainer --> TaskContent["Task Content"]
    
    TaskHeader --> TaskStatus["Status Indicator"]
    TaskHeader --> TaskInfo["Parameter Summary"]
    TaskHeader --> TaskControls["Task Controls"]
    
    TaskContent --> TaskProgress["Progress Display"]
    TaskContent --> ImagesContainer["Images Container"]
    ImagesContainer --> ImageItems["Image Items"]
    
    TaskInteraction --> StopButton["Stop Button"]
    TaskInteraction --> UseSettingsButton["Use Settings Button"]
    TaskInteraction --> ImageActions["Image Action Buttons"]
    ImageActions --> DownloadBtn["Download Button"]
    ImageActions --> ReuseBtn["Reuse as Input Button"]
    ImageActions --> MoreActionsBtn["More Actions"]
```

Sources:
- [ui/media/js/main.js:165-191]()
- [ui/media/css/main.css:685-732]()

## Extension Points

The Easy Diffusion UI provides several extension points for adding functionality:

### Image Action Buttons

Custom buttons can be added to the image action menu:
- Allows implementing custom image processing functions
- Extends the available actions for generated images

### Image Modifiers System

The modifiers system can be extended with:
- New modifier categories
- Additional modifier entries
- Custom modifier processing logic

### Plugin System

The UI supports a plugin architecture:
- UI plugins for extending the interface
- Server plugins for adding backend capabilities
- Settings extensions for plugin configuration

For more details on plugins, see [UI Plugins](#2.6).

Sources:
- [ui/media/js/main.js:498-532]()

## Conclusion

The Easy Diffusion User Interface provides a comprehensive set of controls for generating and manipulating images with Stable Diffusion. It balances simplicity with powerful features, presenting users with an accessible way to harness advanced AI image generation capabilities. The interface is extensible through plugins and modifiers, and customizable through themes and saved settings.

The UI architecture supports a wide range of workflows from simple text-to-image generation to complex processes involving multiple models, inpainting, and post-processing—all while maintaining a consistent and intuitive user experience.

---

