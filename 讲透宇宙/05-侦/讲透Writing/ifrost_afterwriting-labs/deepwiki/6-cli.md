<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · page 6 CLI · fetched 2026-11-12 -->

# CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/clients.md
- js/client/client-controller.js
- js/client/config-loader.js
- js/client/options.js
- js/core/controller/pdf-controller.js
- js/utils/courier-prime-font.js
- js/utils/font-utils.js

</details>



This page documents the Command Line Interface (CLI) component of afterwriting-labs, which allows users to generate PDF files from Fountain screenplay files using Node.js. The CLI provides a non-graphical way to access the PDF generation capabilities of afterwriting-labs, making it suitable for automation, batch processing, and server-side use cases.

## Overview

The afterwriting CLI enables scriptwriters and developers to convert Fountain-formatted screenplay files to professionally formatted PDF documents without using the web interface. It supports customization of PDF output through configuration files and command-line options.

### CLI Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        AWC["awc.js"]
    end

    subgraph "Core Components"
        CC["ClientController"]
        OPS["Options"]
        CL["ConfigLoader"]
    end

    subgraph "PDF Generation"
        PC["PDFController"]
        PM["PDFMaker"]
        FP["FountainParser"]
    end

    subgraph "Models"
        SM["ScriptModel"]
        SET["Settings"]
    end

    AWC --> OPS
    AWC --> CC
    CC --> CL
    CC --> PC
    CC --> SM
    CL --> SET
    PC --> PM
    PM --> FP
    FP --> SM
```

Sources: [js/client/client-controller.js](), [js/client/options.js](), [js/client/config-loader.js](), [js/core/controller/pdf-controller.js]()

### CLI Workflow

```mermaid
sequenceDiagram
    participant User
    participant awc as "awc.js"
    participant Options as "Options"
    participant ClientController as "ClientController"
    participant ConfigLoader as "ConfigLoader"
    participant ScriptModel as "ScriptModel"
    participant PDFController as "PDFController"
    participant PDFMaker as "PDFMaker"
    
    User->>awc: Execute with arguments
    awc->>Options: Parse command-line options
    Options->>awc: Return parsed options
    awc->>ClientController: Initialize with options
    ClientController->>ClientController: Read source file
    ClientController->>ConfigLoader: Load configuration
    ConfigLoader->>ClientController: Return configuration
    ClientController->>ScriptModel: Set script text
    ClientController->>PDFController: Generate PDF
    PDFController->>PDFMaker: Create PDF document
    PDFMaker->>ClientController: Return PDF data
    ClientController->>User: Save PDF file
```

Sources: [js/client/client-controller.js:31-68](), [js/client/options.js:8-49](), [js/core/controller/pdf-controller.js:21-56]()

## Installation

The CLI can be installed in two ways:

### Using npm

```
npm install afterwriting -g
```

After installing, you can verify the installation by running:

```
afterwriting --help
```

### From sources

```
git clone https://github.com/ifrost/afterwriting-labs.git
cd afterwriting-labs
npm install
node awc.js --help
```

Sources: [docs/clients.md:5-25]()

## Basic Usage

The most basic usage is to convert a Fountain file to PDF:

```
node awc.js --source screenplay.fountain --pdf screenplay.pdf
```

If you only want to specify the input file and use the same name (with .pdf extension) for output:

```
node awc.js --source screenplay.fountain --pdf
```

Sources: [docs/clients.md:30-40]()

## Command Line Options

The CLI supports the following command-line options:

| Option | Description | Required |
|--------|-------------|----------|
| `--source` | Fountain screenplay to load | Yes |
| `--pdf` | Output PDF filename | No |
| `--config` | Configuration file | No |
| `--overwrite` | Overwrite existing files | No |
| `--fonts` | Custom font JSON file | No |
| `--setting` | Override config setting (can be used multiple times) | No |

Sources: [js/client/options.js:8-43](), [docs/clients.md:30-55]()

### Option Handling Details

The CLI intelligently handles option values:

1. If `--pdf` is specified without a value, it uses the source filename with a .pdf extension
2. The `--overwrite` flag skips confirmation when overwriting existing files
3. Multiple `--setting` options can be specified to override individual configuration values

Sources: [js/client/options.js:46-54](), [js/client/client-controller.js:90-100]()

## Configuration

You can customize the PDF output using a configuration file specified with the `--config` option. The configuration file should be a JSON file with various formatting options.

### Example Configuration File

```json
{
    "embolden_scene_headers": false,
    "show_page_numbers": true,
    "split_dialogue": true,
    "print_title_page": true,
    "print_profile": "a4",
    "double_space_between_scenes": false,
    "print_sections": false,
    "print_synopsis": false,
    "print_actions": true,
    "print_headers": true,
    "print_dialogues": true,
    "number_sections": false,
    "use_dual_dialogue": true,
    "print_notes": false,
    "print_header": "",
    "print_footer": "",
    "print_watermark": "",
    "scenes_numbers": "none",
    "each_scene_on_new_page": false
}
```

Sources: [docs/clients.md:56-78]()

### Configuration Options

The configuration supports numerous options to control the PDF output format. Key options include:

| Option | Values | Description |
|--------|--------|-------------|
| embolden_scene_headers | true/false | Bold scene headers |
| show_page_numbers | true/false | Show page numbers |
| split_dialogue | true/false | Split dialogue between pages |
| print_title_page | true/false | Include title page |
| print_profile | "a4"/"usletter" | Paper size |
| print_header | string | Text to put at top of page |
| print_footer | string | Text to put at bottom of page |
| print_watermark | string | Watermark text |
| scenes_numbers | "none"/"left"/"right"/"both" | Scene number position |
| font_family | "Courier", "CourierPrime", etc. | Font to use |

Sources: [docs/clients.md:80-103](), [js/core/controller/pdf-controller.js:33-52]()

### Overriding Configuration Options

You can override individual configuration options using the `--setting` parameter:

```
node awc.js --source screenplay.fountain --pdf --config config.json --setting print_title_page=false --setting scenes_numbers=both
```

The format is `--setting NAME=VALUE`, and you can specify multiple settings.

Sources: [docs/clients.md:107-110](), [js/client/config-loader.js:6-29]()

## Advanced Features

### Snippets

Snippets allow you to define reusable text blocks in your configuration file. When you use a snippet in your script, it will be replaced with the specified text.

```json
{
    "snippets": {
        "protagonist": "$bond.last",
        "antagonist": "Dr. Julius No",
        "location": "room",
        "bond": {
            "first": "James",
            "last": "Bond",
            "name": "$bond.first $bond.last"
        }
    }
}
```

In your script, you can use snippets with:
- `$snippet` - snippet as defined
- `$SNIPPET` - uppercase
- `$Snippet` - capitalized

Sources: [docs/clients.md:114-202]()

### Custom Fonts

You can use custom fonts with the CLI:

1. Generate a font JS file:

```
afterwriting-fonts --regular MyFontRegular.ttf --italic MyFontItalic.ttf --bold MyFontBold.ttf --bolditalic MyFontBoldItalic.ttf --output my-font.js
```

2. Use the font file with the `--fonts` parameter:

```
node awc.js --source screenplay.fountain --pdf --fonts ./my-font.js
```

Sources: [docs/clients.md:205-222](), [js/client/client-controller.js:48-58]()

## Implementation Details

### Core Components

The CLI implementation consists of several key components:

1. **Options** - Parses command-line arguments using the `stdio` package
2. **ClientController** - Coordinates the overall process
3. **ConfigLoader** - Handles loading and merging configuration
4. **PDFController** - Manages PDF generation

Sources: [js/client/options.js](), [js/client/client-controller.js](), [js/client/config-loader.js](), [js/core/controller/pdf-controller.js]()

### File Processing Flow

When you run the CLI, the following steps take place:

1. The command-line arguments are parsed by the Options module
2. The ClientController reads the source script file
3. The ConfigLoader loads and processes configuration
4. The Settings model is updated with configuration values
5. The script text is set in the ScriptModel
6. The PDFController generates the PDF using the current settings and script
7. The resulting PDF is saved to the specified output file

Sources: [js/client/client-controller.js:31-68]()

### Configuration Loading Process

The ConfigLoader handles merging configuration from multiple sources:

1. Default values in the Settings model
2. Configuration file specified by `--config`
3. Individual overrides specified by `--setting` parameters

When processing overrides, it handles nested properties using dot notation (e.g., `parent.child.property=value`).

Sources: [js/client/config-loader.js:6-53]()

## Common Use Cases

### Basic PDF Generation

```
node awc.js --source screenplay.fountain --pdf screenplay.pdf
```

### PDF Generation with Custom Settings

```
node awc.js --source screenplay.fountain --pdf --setting print_profile=usletter --setting scenes_numbers=both
```

### Batch Processing Multiple Scripts

```bash
for script in *.fountain; do
  node awc.js --source "$script" --pdf --overwrite
done
```

## Troubleshooting

Common issues and solutions:

1. **File already exists**: Use the `--overwrite` flag to skip confirmation
2. **Cannot open script file**: Verify the file path and permissions
3. **Custom font issues**: Monospaced fonts are recommended for best results
4. **FDX files**: Direct conversion from FDX files does not work via CLI (use the web app instead)

Sources: [docs/clients.md:224-227]()

## Related Pages

For information about the PDF generation engine used by the CLI, see [PDF Generation](#3.2).

For details about the Fountain parser that processes screenplay files, see [Fountain Parser](#3.1).

---

