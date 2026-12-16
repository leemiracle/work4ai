<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · page 5 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compile/build.xml](compile/build.xml)
- [compile/yuicompressor-2.4.8.jar](compile/yuicompressor-2.4.8.jar)
- [test/jasmine/MIT.LICENSE](test/jasmine/MIT.LICENSE)
- [test/jasmine/SpecRunner.html](test/jasmine/SpecRunner.html)

</details>



This guide is intended for developers who want to contribute to or build upon ConvNetJS. It covers the build process, testing framework, and practical information for working with the codebase. For information about the core components of the library, see [Core Components](#2).

## Build Process

ConvNetJS uses a simple build system based on Apache Ant that concatenates source files and minifies the result.

### Build System Overview

The build diagram below illustrates the process flow from source files to distribution:

```mermaid
graph TD
    subgraph "Source Files"
        init["convnet_init.js"]
        util["convnet_util.js"]
        vol["convnet_vol.js"]
        volUtil["convnet_vol_util.js"]
        dotProd["convnet_layers_dotproducts.js"]
        pool["convnet_layers_pool.js"]
        input["convnet_layers_input.js"]
        loss["convnet_layers_loss.js"]
        nonlin["convnet_layers_nonlinearities.js"]
        dropout["convnet_layers_dropout.js"]
        norm["convnet_layers_normalization.js"]
        net["convnet_net.js"]
        trainers["convnet_trainers.js"]
        magic["convnet_magicnet.js"]
        export["convnet_export.js"]
    end
    
    concat["Concatenate Task"]
    minify["Minify Task (YUI Compressor)"]
    
    subgraph "Build Output"
        full["convnet.js"]
        min["convnet-min.js"]
    end
    
    init --> concat
    util --> concat
    vol --> concat
    volUtil --> concat
    dotProd --> concat
    pool --> concat
    input --> concat
    loss --> concat
    nonlin --> concat
    dropout --> concat
    norm --> concat
    net --> concat
    trainers --> concat
    magic --> concat
    export --> concat
    
    concat --> full
    full --> minify
    minify --> min
```

Sources: [compile/build.xml:1-34]()

### Building From Source

To build ConvNetJS from source:

1. Ensure Apache Ant is installed on your system
2. Navigate to the `compile` directory
3. Run one of the following commands:

```bash
# To concatenate and minify (default)
ant

# To concatenate only
ant concatenate
```

The build produces two files in the `build` directory:
- `convnet.js` - Concatenated but unminified version
- `convnet-min.js` - Minified version for production use

Sources: [compile/build.xml:1-34](), [compile/yuicompressor-2.4.8.jar:1-31]()

### Build Configuration

The build process is defined in `compile/build.xml`. The file specifies:

1. The order in which source files are concatenated, which is essential for correct dependency resolution
2. Minification using YUI Compressor

The concatenation order reflects the dependency structure of the library, with core components like `Vol` coming before dependent components like `Net` or layer implementations.

Sources: [compile/build.xml:1-34]()

## Testing

ConvNetJS uses the Jasmine testing framework for unit tests.

### Running Tests

To run the test suite:

1. Open `test/jasmine/SpecRunner.html` in a web browser
2. The browser will execute all tests and display results

The SpecRunner loads both the library and all test specifications defined in the `spec` directory.

Sources: [test/jasmine/SpecRunner.html:1-24](), [test/jasmine/MIT.LICENSE:1-20]()

### Writing Tests

Tests are written using Jasmine's BDD-style syntax. Test files should be placed in the `test/jasmine/spec` directory with the naming convention `*Spec.js`.

To add new tests:

1. Create a new spec file in the `spec` directory
2. Add the file reference to `SpecRunner.html`
3. Write tests using Jasmine's `describe` and `it` functions

Example test structure:

```javascript
describe("Vol", function() {
  it("should initialize with correct dimensions", function() {
    var v = new convnetjs.Vol(5, 4, 3);
    expect(v.sx).toBe(5);
    expect(v.sy).toBe(4);
    expect(v.depth).toBe(3);
  });
  
  // More tests...
});
```

Sources: [test/jasmine/SpecRunner.html:1-24]()

## Code Architecture

Understanding the code architecture is essential for contributing effectively to ConvNetJS.

### Repository Structure

```mermaid
graph TD
    src["src/: Source Code"]
    build["build/: Build Output"]
    test["test/: Test Framework"]
    compile["compile/: Build Scripts"]
    demo["demo/: Demo Applications"]
    
    src --> build
    compile -- "builds" --> build
    src -- "tested by" --> test
    build -- "used by" --> demo
```

Sources: [compile/build.xml:1-34](), [test/jasmine/SpecRunner.html:1-24]()

### Component Architecture

The following diagram illustrates the key components of ConvNetJS and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        Vol["Vol: n-dimensional array"]
        Net["Net: neural network"]
        Trainer["Trainer: optimization"]
    end
    
    subgraph "Layer Types"
        InputLayer["InputLayer"]
        ConvLayer["ConvLayer"]
        PoolLayer["PoolLayer"]
        ReluLayer["ReluLayer"]
        SoftmaxLayer["SoftmaxLayer"]
        DropoutLayer["DropoutLayer"]
        LocalResponseNormLayer["LocalResponseNormLayer"]
    end
    
    subgraph "Advanced Features"
        MagicNet["MagicNet: automatic architecture search"]
    end
    
    Vol -- "used by" --> Net
    Vol -- "updated by" --> Trainer
    Net -- "contains" --> InputLayer
    Net -- "contains" --> ConvLayer
    Net -- "contains" --> PoolLayer
    Net -- "contains" --> ReluLayer
    Net -- "contains" --> SoftmaxLayer
    Net -- "contains" --> DropoutLayer
    Net -- "contains" --> LocalResponseNormLayer
    Net -- "trained by" --> Trainer
    MagicNet -- "uses" --> Net
    MagicNet -- "uses" --> Trainer
```

Sources: [compile/build.xml:3-20]()

## Contribution Guidelines

If you're interested in contributing to ConvNetJS, follow these guidelines:

### Development Workflow

1. **Fork and Clone**: Fork the repository on GitHub and clone it locally
2. **Set Up**: Ensure you have Ant installed for building
3. **Make Changes**: Implement your changes or fixes
4. **Write Tests**: Add tests for new functionality or fixes
5. **Build and Test**: Run `ant` and test your changes
6. **Submit PR**: Create a pull request with a clear description of your changes

### Coding Standards

- Follow the existing coding style in the codebase
- Use meaningful variable and function names
- Add comments for complex logic
- Write tests for new functionality
- Update documentation as needed

## Visualization Tools

ConvNetJS includes utilities for visualizing neural network training and results. These are primarily demonstrated in the demo applications and can be adapted for your own use.

For information about visualization capabilities, see [Visualization Tools](#5.3).

## Further Reading

For more detailed information about specific aspects of ConvNetJS:

- [ConvNetJS Overview](#1)
- [Vol: The Data Structure](#2.1)
- [Net: Neural Network Implementation](#2.2)
- [Layer Types](#2.3)
- [Trainers and Optimization](#2.4)
- [MagicNet: Automated Architecture Search](#3.1)
- [Brain: Deep Q-Learning](#3.2)

---

