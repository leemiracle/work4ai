<!-- source: DeepWiki mcp.deepwiki.com · repo paazmaya/shuji · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/shuji.js](bin/shuji.js)
- [package.json](package.json)
- [tests/cli_test.js](tests/cli_test.js)

</details>



This document provides step-by-step instructions for installing, configuring, and using shuji to extract original JavaScript and CSS source files from sourcemaps. It covers both command-line usage and programmatic integration patterns.

For detailed information about the internal architecture and processing pipeline, see [Architecture](#3). For comprehensive documentation of individual library modules, see [Core Library Modules](#4).

## System Requirements

shuji requires Node.js version 22.11.0 or higher, which corresponds to the current Long Term Support (LTS) release. This requirement is enforced in [package.json:38]().

**Supported Platforms:**
- Linux (primary development platform)
- Windows (tested via AppVeyor CI)
- macOS (Node.js LTS compatible)

**Dependencies:**
The tool relies on three core external libraries as defined in [package.json:41-44]():
- `source-map` (0.7.4) - Mozilla's sourcemap parsing library
- `fs-extra` (11.3.0) - Enhanced file system operations
- `optionator` (0.9.4) - Command-line argument parsing

Sources: [package.json:37-44](), [README.md:31]()

## Installation

### Global Installation (Recommended for CLI Usage)

Install shuji globally to use it as a command-line tool:

```bash
npm install --global shuji
```

This makes the `shuji` command available system-wide. The binary is configured in [package.json:7-9]() and points to [bin/shuji.js]().

### Local Installation (For Programmatic Usage)

Install shuji as a project dependency:

```bash
npm install shuji
```

This allows you to import and use shuji programmatically in your Node.js applications via the main entry point defined in [package.json:5]().

Sources: [README.md:18-23](), [package.json:5,7-9]()

## Usage Patterns

### CLI Interface Flow

```mermaid
graph TB
    subgraph "Input Sources"
        FILES["Input Files/Directories"]
        MAPS[".map files"]
        JS[".js files with inline sourcemaps"]
        CSS[".css files with sourcemaps"]
    end
    
    subgraph "CLI Processing"
        BINARY["bin/shuji.js"]
        OPTIONATOR["optionator parser"]
        FINDFILES["findFiles()"]
        SHUJI["shuji()"]
        WRITESOURCES["writeSources()"]
    end
    
    subgraph "Output"
        EXTRACTED["Extracted Source Files"]
        FOLDER["Output Directory Structure"]
    end
    
    FILES --> BINARY
    MAPS --> BINARY
    JS --> BINARY  
    CSS --> BINARY
    
    BINARY --> OPTIONATOR
    OPTIONATOR --> FINDFILES
    FINDFILES --> SHUJI
    SHUJI --> WRITESOURCES
    WRITESOURCES --> EXTRACTED
    WRITESOURCES --> FOLDER
```

Sources: [bin/shuji.js:15-21,137-148]()

### Programmatic API Flow

```mermaid
graph LR
    subgraph "Application Code"
        IMPORT["import shuji"]
        CALL["await shuji(filepath, options)"]
    end
    
    subgraph "Core Processing"
        FINDMAP["findMap()"]
        READSOURCES["readSources()"]
    end
    
    subgraph "Return Value"
        ARRAY["Array of [filename, content] tuples"]
    end
    
    IMPORT --> CALL
    CALL --> FINDMAP
    FINDMAP --> READSOURCES
    READSOURCES --> ARRAY
```

Sources: [index.js](), [bin/shuji.js:142]()

## Command Line Usage

### Basic File Processing

Process a single sourcemap file:

```bash
shuji file.js.map -o output-folder
```

Process all `.map` files in a directory:

```bash
shuji src/ -o extracted-sources/
```

### Common Command Line Options

The CLI options are defined in [bin/shuji.js:26-73]() using the `optionator` library:

| Option | Alias | Default | Description |
|--------|-------|---------|-------------|
| `--output-dir` | `-o` | `.` | Output directory for extracted sources |
| `--preserve` | `-p` | `false` | Preserve original folder structure |
| `--match` | `-M` | `\.map$` | RegExp pattern for file filtering |
| `--verbose` | `-v` | `false` | Enable detailed processing output |
| `--help` | `-h` | - | Display usage instructions |
| `--version` | `-V` | - | Show version number |

### Advanced Usage Examples

**Filter specific file types:**
```bash
shuji build/ --match "\.min\.js$" -o sources/
```

**Preserve directory structure:**
```bash
shuji webpack-output/ --preserve -o reconstructed/ -v
```

**Process with verbose output:**
```bash
shuji dist/ -v -o extracted/
```

The CLI processing flow begins at [bin/shuji.js:103-111]() where input arguments are validated and file lists are generated using `findFiles()`.

Sources: [README.md:25-51](), [bin/shuji.js:26-73,103-148]()

## Programmatic Usage

### Basic API Usage

The main programmatic interface is exposed through [index.js]():

```javascript
import shuji from 'shuji';

// Process a sourcemap file
const sourceFiles = await shuji('path/to/file.js.map', options);

// sourceFiles is an array of [filename, content] tuples
sourceFiles.forEach(([filename, content]) => {
  console.log(`Extracted: ${filename}`);
  // Handle the extracted source content
});
```

### Options Object

The options parameter accepts the same configuration used by the CLI:

```javascript
const options = {
  verbose: true,      // Enable detailed logging
  preserve: false,    // Preserve folder structure
  match: '\\.map$'    // File matching pattern
};

const sources = await shuji(inputPath, options);
```

### Integration Example

```javascript
import shuji from 'shuji';
import { writeFileSync } from 'fs';
import { join } from 'path';

async function extractSources(sourcemapPath, outputDir) {
  try {
    const sources = await shuji(sourcemapPath, { verbose: true });
    
    for (const [filename, content] of sources) {
      const outputPath = join(outputDir, filename);
      writeFileSync(outputPath, content);
      console.log(`Extracted: ${filename}`);
    }
  } catch (error) {
    console.error('Extraction failed:', error.message);
  }
}
```

The programmatic API internally uses the same core modules as the CLI: `findMap()` from [lib/find-map.js]() and `readSources()` from [lib/read-sources.js]().

Sources: [index.js](), [bin/shuji.js:142-146]()

## Common Use Cases

### Development Workflow Integration

**Build Process Integration:**
```bash
# Extract sources after build for debugging
npm run build && shuji dist/ -o debug-sources/ -v
```

**CI/CD Pipeline Usage:**
```bash
# Validate sourcemap integrity in CI
shuji build/*.map -o /tmp/validation/
```

### Debugging Minified Code

**Extract from inline sourcemaps:**
```bash
shuji production.min.js -o debug/ -M "\.min\.js$"
```

**Batch processing webpack bundles:**
```bash
shuji webpack-bundles/ --preserve -o original-sources/ -v
```

### Programmatic Integration Patterns

**Webpack Plugin Integration:**
```javascript
class SourceExtractionPlugin {
  apply(compiler) {
    compiler.hooks.afterEmit.tapAsync('SourceExtraction', async (compilation, callback) => {
      const sources = await shuji('dist/bundle.js.map');
      // Process extracted sources...
      callback();
    });
  }
}
```

**Build Tool Integration:**
```javascript
import shuji from 'shuji';
import { glob } from 'glob';

async function processAllSourcemaps() {
  const maps = await glob('**/*.map');
  
  for (const mapFile of maps) {
    const sources = await shuji(mapFile, { verbose: true });
    // Handle extracted sources...
  }
}
```

Sources: [tests/cli_test.js:59-96](), [README.md:25-29]()

## Error Handling

### Common CLI Errors

The CLI validates inputs at [bin/shuji.js:103-111]() and provides specific error messages:

- **File not found:** `Error: File "filename" not found`
- **No valid input files:** `Error: No valid input files given`
- **Invalid arguments:** Handled by `optionator` parser

### Programmatic Error Handling

```javascript
try {
  const sources = await shuji('invalid-file.map');
} catch (error) {
  if (error.message.includes('ENOENT')) {
    console.error('Sourcemap file not found');
  } else if (error.message.includes('Invalid sourcemap')) {
    console.error('Malformed sourcemap data');
  } else {
    console.error('Unexpected error:', error.message);
  }
}
```

Sources: [bin/shuji.js:77-83,104-121]()

## Next Steps

- For detailed architecture information, see [Architecture](#3)
- For CLI-specific documentation, see [CLI Interface](#3.2)  
- For programmatic API details, see [Programmatic API](#3.3)
- For development and testing, see [Development](#6)

Sources: [README.md:16-96](), [package.json](), [bin/shuji.js]()

---

