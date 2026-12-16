<!-- source: DeepWiki mcp.deepwiki.com · repo gka/chroma.js · page 6 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/index.html](docs/index.html)
- [docs/libs/chroma-light.cjs](docs/libs/chroma-light.cjs)
- [docs/libs/chroma-light.min.cjs](docs/libs/chroma-light.min.cjs)
- [docs/libs/chroma.cjs](docs/libs/chroma.cjs)
- [docs/libs/chroma.min.cjs](docs/libs/chroma.min.cjs)
- [docs/libs/codemirror/mode/shell/shell.js](docs/libs/codemirror/mode/shell/shell.js)
- [docs/src/footer.inc.html](docs/src/footer.inc.html)
- [docs/src/index.css](docs/src/index.css)
- [docs/src/index.md](docs/src/index.md)
- [index.umd.js](index.umd.js)
- [src/utils/contrastAPCA.js](src/utils/contrastAPCA.js)
- [test/contrast.test.js](test/contrast.test.js)

</details>



The chroma.js documentation system provides interactive API documentation with live code examples, color previews, and responsive design. This page explains how the documentation is structured, generated, and displayed to users. For information about the actual API methods and color functionality, see [API Reference](#5).

## Overview

The chroma.js documentation system combines Markdown content with interactive JavaScript examples that demonstrate the library's functionality. The documentation automatically evaluates code examples and displays their results, including visual previews of colors and gradients.

```mermaid
flowchart TB
    subgraph "Documentation Components"
        A["Markdown Source"] --> B["HTML Documentation"]
        C["Interactive Examples"] --> B
        D["CSS Styling"] --> B
        E["JavaScript Libraries"] --> C
    end

    subgraph "User Interaction"
        B --> F["View Documentation"]
        F --> G["Run Live Examples"]
        G --> H["Visualize Colors"]
        G --> I["Manipulate Parameters"]
        I --> G
    end
```

Sources: [docs/index.html:1-47](), [docs/src/index.md:1-30](), [docs/src/footer.inc.html:1-20]()

## Documentation Structure

The documentation is organized in a hierarchical structure with major API sections and subsections. Each section typically includes explanations, code examples, and visual demonstrations of the API functionality.

### Content Source

The primary documentation content is written in Markdown format, which provides a clean, human-readable source that is then converted to HTML. Code examples are embedded within Markdown code blocks with appropriate language tags.

```mermaid
flowchart LR
    A["index.md"] --> B["HTML Processing"]
    B --> C["index.html"]
    D["footer.inc.html"] --> C
    E["index.css"] --> C
    
    subgraph "Markdown Sections"
        F["API Introduction"]
        G["Color Creation"]
        H["Color Operations"]
        I["Color Scales"]
        J["Color Spaces"]
    end
    
    A --- F
    A --- G
    A --- H
    A --- I
    A --- J
```

Sources: [docs/src/index.md:1-30](), [docs/index.html:10-48]()

### File Organization

The documentation system files are organized in a specific structure:

| Directory/File | Purpose |
|----------------|---------|
| `docs/index.html` | Main documentation page entry point |
| `docs/src/index.md` | Markdown source for documentation content |
| `docs/src/footer.inc.html` | JavaScript for interactive features |
| `docs/src/index.css` | CSS styling for documentation |
| `docs/libs/` | External libraries and dependencies |
| `docs/libs/chroma.min.cjs` | Minified chroma.js used in examples |
| `docs/libs/codemirror/` | CodeMirror code editor library |

Sources: [docs/index.html:1-10](), [docs/src/index.md:1-5](), [docs/src/footer.inc.html:1-7](), [docs/src/index.css:1-10]()

## Interactive Examples System

One of the most distinctive features of the chroma.js documentation is its interactive code examples. These examples allow users to see the results of color operations in real-time and explore different parameter values.

```mermaid
sequenceDiagram
    participant User
    participant CodeMirror as "CodeMirror Editor"
    participant Evaluator as "JavaScript Evaluator"
    participant ChromaJS as "chroma.js Library"
    participant Display as "Result Display"
    
    User->>CodeMirror: Edit code example
    CodeMirror->>Evaluator: Send updated code
    Evaluator->>ChromaJS: Execute code with chroma.js
    ChromaJS->>Evaluator: Return color objects/values
    Evaluator->>Display: Format and display results
    Display->>User: Show color visualizations
```

Sources: [docs/src/footer.inc.html:20-90]()

### Code Execution Pipeline

The interactive example system works through the following process:

1. **Code Entry**: Each code example is wrapped in a CodeMirror editor instance
2. **Automatic Evaluation**: When code changes, it is automatically evaluated
3. **Result Processing**: The results are formatted and processed for display
4. **Visual Rendering**: Colors are displayed with appropriate visual representations
5. **Interactive Controls**: Numeric values can be adjusted with sliders

```mermaid
flowchart LR
    A["Code Block in Markdown"] --> B["CodeMirror Instance"]
    B --> C["JavaScript Evaluation"]
    C --> D["Result Processing"]
    D --> E["DOM Result Rendering"]
    E --> F["Color Visualization"]
    
    subgraph "Result Types"
        G["Color Swatches"]
        H["Gradient Previews"]
        I["Numeric Values"]
        J["Arrays/Objects"]
    end
    
    F --- G
    F --- H
    E --- I
    E --- J
```

Sources: [docs/src/footer.inc.html:37-162]()

### Interactive Features

The documentation implements several interactive features to enhance the learning experience:

1. **Live Color Previews**: Color values (hex, RGB, HSL, etc.) are displayed with their visual representation
2. **Gradient Visualization**: Color scales and gradients are shown with visual previews
3. **Parameter Sliders**: Numeric values can be adjusted with sliders for immediate feedback
4. **Automatic Reevaluation**: Code is automatically reevaluated as changes are made

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Color Previews | CSS background-color | Shows visual representation of colors |
| Gradient Display | Series of colored spans | Visualizes color scales and transitions |
| Value Sliders | HTML range inputs | Allows interactive parameter adjustment |
| Result Formatting | DOM manipulation | Presents results in readable format |

Sources: [docs/src/footer.inc.html:57-162](), [docs/src/index.css:168-310]()

## Code Syntax Highlighting and Editing

The documentation uses CodeMirror to provide syntax highlighting and a mini code editor for each example. This helps users understand the API usage better and allows them to experiment with the code.

```mermaid
classDiagram
    class CodeMirrorEditor {
        +value: String
        +mode: String
        +lineWrapping: Boolean
        +scrollbarStyle: String
        +initialize()
        +onChange()
        +getDoc()
    }
    
    class ChromaIntegration {
        +evaluateCode()
        +formatResults()
        +visualizeColors()
        +createSliders()
    }
    
    class ResultDisplay {
        +displayResult()
        +renderColors()
        +renderGradients()
        +showNumericValues()
    }
    
    CodeMirrorEditor --> ChromaIntegration: sends code
    ChromaIntegration --> ResultDisplay: sends processed results
    ChromaIntegration ..> "chroma.js Library": uses
```

Sources: [docs/src/footer.inc.html:20-50](), [docs/libs/codemirror/mode/shell/shell.js:1-20]()

### Styling Integration

The documentation system includes careful styling to ensure the code examples and their results are visually appealing and easy to understand. The styling includes:

1. **Code Editor Styling**: Custom CodeMirror themes for code blocks
2. **Result Formatting**: Styled displays for different types of results
3. **Color Visualization**: Visual representation of colors with appropriate contrast
4. **Responsive Design**: Adaptation to different screen sizes

Sources: [docs/src/index.css:130-370]()

## How Chroma Color Visualization Works

The documentation system has specialized handling for color values to provide immediate visual feedback. This is critical for a color library like chroma.js.

```mermaid
flowchart TD
    A["Code Execution"] --> B["Result Identification"]
    B --> C{"Is Color Value?"}
    C -->|Yes| D["Parse Color"]
    C -->|No| E["Standard Display"]
    D --> F["Create Color Swatch"]
    F --> G["Apply Background Color"]
    F --> H["Set Text Color for Contrast"]
    
    subgraph "Color Detection"
        I["Hex String"] --> D
        J["RGB Object"] --> D
        K["Named Color"] --> D
        L["chroma() Object"] --> D
    end
```

Sources: [docs/src/footer.inc.html:63-85](), [docs/src/footer.inc.html:164-190]()

### Color Parsing and Display

When a color value is detected in a result, the documentation system:

1. Parses the color using chroma.js
2. Creates a visual swatch with the appropriate background color
3. Sets a contrasting text color based on the lightness of the background
4. Handles transparency through special CSS

```javascript
// Example of color visualization logic
try {
    if (chroma.valid(val)) {
        const col = chroma(val);
        const l = col.oklch()[0];
        span.attr(
            'style',
            [
                'background-color:' + col.hex(),
                'color:' + (l < 0.7 ? 'white' : 'black'),
                'opacity:' + col.alpha()
            ].join(';')
        );
    }
}
```

Sources: [docs/src/footer.inc.html:174-185]()

## Mobile Responsiveness

The documentation system includes responsive design features that adapt the display for different screen sizes, particularly for mobile devices.

```mermaid
flowchart TB
    A["CSS Media Queries"] --> B["Layout Adaptations"]
    B --> C["Simplified Code Display"]
    B --> D["Adjusted Result Positioning"]
    B --> E["Navigation Menu Changes"]
    
    subgraph "Mobile Adaptations"
        F["Stack Elements Vertically"]
        G["Toggle Menu Button"]
        H["Adjust Font Sizes"]
        I["Simplify CodeMirror View"]
    end
    
    C --- F
    C --- I
    D --- F
    E --- G
    E --- H
```

Sources: [docs/src/index.css:325-385](), [docs/src/footer.inc.html:9-17]()

### Mobile Menu System

For mobile devices, the documentation implements a toggle menu system to conserve screen space:

```javascript
function toggleMenu() {
    const menu = document.querySelector('.toc-container');
    menu.classList.toggle('open');
    menu.addEventListener('click', function (e) {
        if (e.target.tagName === 'A') {
            menu.classList.remove('open');
        }
    });
}
```

Sources: [docs/src/footer.inc.html:9-17](), [docs/src/index.css:325-350]()

## Documentation Content Management

The documentation content is primarily maintained in the `docs/src/index.md` Markdown file, which contains all the API descriptions, examples, and explanations. This approach makes it easier to update and maintain the documentation compared to direct HTML editing.

### Updates and Release Process

When new features are added to chroma.js, the documentation is updated by:

1. Adding new sections to the Markdown file
2. Providing examples that demonstrate the new functionality
3. Updating version numbers and change information
4. Rebuilding the documentation HTML

This process is evident from the changelog entries that correspond to documentation updates.

Sources: [CHANGELOG.md:1-30](), [docs/src/index.md:1-67]()

## Conclusion

The chroma.js documentation system combines straightforward Markdown content with sophisticated interactive features to create an engaging and informative developer experience. By allowing immediate visualization and experimentation with color operations, it helps users understand and effectively use the library's capabilities.

The system serves as both reference documentation and an interactive playground, making it easier for developers to explore color manipulations and understand how different parameters affect the results.

---

