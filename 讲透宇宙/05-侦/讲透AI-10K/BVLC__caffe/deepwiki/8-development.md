<!-- source: DeepWiki mcp.deepwiki.com · repo BVLC/caffe · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [scripts/build_docs.sh](scripts/build_docs.sh)
- [src/gtest/gtest-all.cpp](src/gtest/gtest-all.cpp)

</details>



This page provides information for developers who want to contribute to the Caffe deep learning framework. It covers the development environment setup, testing framework, continuous integration pipeline, and contribution guidelines.

## Development Environment

Caffe supports two build systems: Make and CMake. Both are tested in the continuous integration pipeline to ensure compatibility across different environments.

### Build Configuration

To configure your build:

1. Copy the example configuration file and customize it for your environment:
   ```bash
   cp Makefile.config.example Makefile.config
   # Edit Makefile.config to match your setup
   ```

2. Key build options include:
   - `CPU_ONLY=1`: Build without GPU support
   - `USE_CUDNN=1`: Enable cuDNN acceleration
   - `WITH_PYTHON_LAYER=1`: Enable Python layers
   - `PYTHON_INCLUDE` and `PYTHON_LIB`: Python paths
   - `BLAS` choice: atlas, open, mkl, etc.

The build system automatically ignores files listed in `.gitignore`, which includes:
- Build outputs (`build`, `.build_debug`, `.build_release`)
- Generated documentation
- Data and model files
- IDE-specific files

Sources: [.gitignore:1-100]()

### Building for Development

```bash
# Build Caffe core
make all -j$(nproc)

# Build and run tests
make test
make runtest

# Build documentation
scripts/build_docs.sh
```

Sources: [scripts/build_docs.sh:1-24]()

## Testing Framework

Caffe uses Google Test for unit testing. The framework is integrated directly into the codebase.

### Test Architecture

```mermaid
graph TD
    subgraph "Test Framework Components"
        GTest["GoogleTest Framework<br>src/gtest/gtest-all.cpp"]
        CaffeTest["CaffeTest Fixtures"]
        UnitTests["Unit Tests"]
        IntegTests["Integration Tests"]
    end
    
    GTest --> CaffeTest
    CaffeTest --> UnitTests
    CaffeTest --> IntegTests
    
    subgraph "Test Categories"
        UnitTests --> LayerTests["Layer Tests<br>test_*_layer.cpp"]
        UnitTests --> SolverTests["Solver Tests<br>test_solver.cpp"]
        UnitTests --> NetTests["Net Tests<br>test_net.cpp"]
        UnitTests --> BlobTests["Blob Tests<br>test_blob.cpp"]
        IntegTests --> GradientTests["Gradient Checks<br>test_gradient_check.cpp"]
        IntegTests --> BackwardTests["Backward Tests"]
    end
```

Sources: [src/gtest/gtest-all.cpp:1-100]()

### Writing Tests

Tests use the Google Test framework with fixtures. A typical test looks like:

```cpp
TEST_F(LayerTest, ForwardPass) {
    // Set up layer parameters
    LayerParameter layer_param;
    // Configuration code...
    
    // Create layer
    SomeLayerType layer(layer_param);
    
    // Set up input data
    Blob<float> input_data;
    // Setup code...
    
    // Execute operation
    vector<Blob<float>*> bottom, top;
    bottom.push_back(&input_data);
    top.push_back(&output_data);
    layer.Forward(bottom, top);
    
    // Verify results
    EXPECT_NEAR(expected_value, actual_value, epsilon);
}
```

### Running Tests

```bash
# Run all tests
make runtest

# Run specific tests
build/test/test_caffe --gtest_filter=LayerTest.ForwardPass

# Run tests with detailed output
build/test/test_caffe --gtest_filter=* --alsologtostderr=1 --v=1
```

Sources: [src/gtest/gtest-all.cpp:1-100]()

## Continuous Integration

Caffe uses Travis CI for automated testing. The CI pipeline ensures that changes don't break functionality across various configurations.

### CI Pipeline Architecture

```mermaid
graph TD
    subgraph "Travis CI Workflow"
        Push["Code Push/PR"]
        Travis["Travis CI<br>.travis.yml"]
        Setup["Environment Setup<br>scripts/travis/defaults.sh"]
        Install["Install Dependencies<br>scripts/travis/install-deps.sh"]
        Configure["Configure Build<br>scripts/travis/configure.sh"]
        Build["Build Caffe<br>scripts/travis/build.sh"]
        Test["Run Tests<br>scripts/travis/test.sh"]
        Report["Report Results"]
    end
    
    Push --> Travis
    Travis --> Setup
    Setup --> Install
    Install --> Configure
    Configure --> Build
    Build --> Test
    Test --> Report
    
    subgraph "Build Matrix"
        CPU["CPU Build"]
        CUDA["CUDA Build"]
        CUDNN["CUDNN Build"]
        NoIO["No IO Build"]
        Python3["Python3 Build"]
    end
    
    Travis --> CPU
    Travis --> CUDA
    Travis --> CUDNN
    Travis --> NoIO
    Travis --> Python3
```

### Build Matrix

The Travis CI pipeline tests the following configurations:

| Build Configuration | Description |
|---------------------|-------------|
| default-make | Standard build using Make |
| no-io-make | Build without IO features |
| cuda-make | CUDA-enabled build |
| cudnn-make | CUDA with cuDNN build |
| default-cmake | Standard build using CMake |
| python3-cmake | CMake build with Python 3 |
| no-io-cmake | CMake build without IO |
| cuda-cmake | CMake build with CUDA |
| cudnn-cmake | CMake build with CUDA and cuDNN |

Sources: [.travis.yml:1-68]()

### CI Pipeline Flow

The CI pipeline executes the following steps:

1. Set default environment variables (`scripts/travis/defaults.sh`)
2. Install dependencies (`scripts/travis/install-deps.sh`)
3. Set up Python virtualenv (`scripts/travis/setup-venv.sh`)
4. Install Python dependencies (`scripts/travis/install-python-deps.sh`)
5. Configure the build based on build type (`scripts/travis/configure.sh`)
6. Build Caffe (`scripts/travis/build.sh`)
7. Run tests (`scripts/travis/test.sh`)

Sources: [.travis.yml:35-49]()

## Contribution Workflow

The development workflow for contributing to Caffe follows standard open-source practices.

```mermaid
graph LR
    subgraph "Development Workflow"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Write Tests"]
        D --> E["Run Tests Locally"]
        E --> F["Submit PR"]
        F --> G["Travis CI Checks"]
        G --> H["Code Review"]
        H --> I["Merge"]
    end
```

### Coding Standards

- Follow Google C++ Style Guide
- Use 2-space indentation
- Write clear comments
- Document public API
- Include tests for new functionality

### Pre-Commit Checklist

1. All tests pass: `make runtest`
2. Code follows style guidelines
3. New features are documented
4. Changes don't break existing functionality
5. Documentation is updated if necessary

### Pull Request Process

1. Create a new branch for your feature or fix
2. Make the necessary changes
3. Add appropriate tests
4. Ensure all tests pass locally
5. Submit a pull request
6. Address feedback from reviewers
7. Once approved, changes will be merged

## Documentation

The documentation is built using Jekyll and can be generated with the `scripts/build_docs.sh` script.

```mermaid
graph TD
    subgraph "Documentation Generation"
        Sources["Source Files<br>*.md, *.doxygen"]
        GatherDocs["Gather Documentation<br>scripts/gather_examples.sh"]
        SplitProto["Split Protocol Buffer<br>scripts/split_caffe_proto.py"]
        GenDeveloperDocs["Generate Developer Docs<br>make docs"]
        Jekyll["Jekyll Processing"]
        Output["Generated Documentation<br>docs/_site"]
    end
    
    Sources --> GatherDocs
    GatherDocs --> SplitProto
    SplitProto --> GenDeveloperDocs
    GenDeveloperDocs --> Jekyll
    Jekyll --> Output
```

Sources: [scripts/build_docs.sh:1-24]()

### Documentation Guidelines

- Document all public APIs
- Use clear and concise language
- Include examples for complex features
- Update existing documentation when changing functionality
- Generate API documentation with appropriate Doxygen comments

## Best Practices

### Memory Management

- Use appropriate `Blob` operations for tensor operations
- Manage GPU memory correctly with `SyncedMem`
- Watch for memory leaks when implementing custom layers
- Use CUDA error checking when working with GPU code

### Performance Considerations

- Utilize BLAS operations when possible
- Batch operations for better GPU utilization
- Profile code to identify bottlenecks
- Consider memory access patterns

### Debugging Tips

- Use `LOG(INFO)`, `LOG(WARNING)`, `LOG(ERROR)` appropriately
- Turn on verbose logging with `--v=1` command line flag
- Use CUDA-specific debugging tools for GPU code
- Isolate components with unit tests

---

