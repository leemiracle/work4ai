<!-- source: DeepWiki mcp.deepwiki.com · repo peteanderson80/Matterport3DSimulator · page 7 Testing · fetched 2026-11-13 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Catch.hpp](include/Catch.hpp)
- [sim_imgs/.gitkeep](sim_imgs/.gitkeep)
- [src/test/main.cpp](src/test/main.cpp)
- [src/test/rendertest_spec.json](src/test/rendertest_spec.json)

</details>



This document provides an overview of the testing infrastructure for the Matterport3D Simulator. It covers how to run tests, the different test categories, and how to extend the test suite.

## Testing Infrastructure

The Matterport3D Simulator uses the Catch2 C++ testing framework. All tests are defined in a single file (`src/test/main.cpp`) and are organized by categories using tags.

**Test Architecture**

```mermaid
graph TD
    subgraph "Testing Framework"
        Catch2["Catch2 Framework<br>include/Catch.hpp"] --> TestMain["Test Runner<br>src/test/main.cpp"]
        TestMain --> TestCategories["Test Categories"]
        TestCategories --> ActionTests["Action Tests<br>[Actions]"]
        TestCategories --> RenderTests["Rendering Tests<br>[Rendering]"]
    end

    subgraph "Simulator Core"
        MatterSim["MatterSim<br>(C++ Library)"] --> Simulator["Simulator Class"]
        Simulator --> NavGraph["Navigation Graph"]
        Simulator --> Renderer["Rendering Pipeline"]
    end

    subgraph "Test Resources"
        RenderSpec["Test Specification<br>rendertest_spec.json"] --> RefImages["Reference Images"]
        ConnectivityJSON["Connectivity JSONs"] --> NavGraph
    end

    ActionTests --> Simulator
    ActionTests --> NavGraph
    RenderTests --> Renderer
    RenderTests --> RenderSpec
```

Sources: [src/test/main.cpp](), [include/Catch.hpp]()

## Running Tests

The test executable is built during the standard build process and placed in the `build` directory. You can run tests with various options:

```bash
# Run all tests
./build/tests

# Run only specific tagged tests
./build/tests [Actions]

# Exclude certain tests
./build/tests exclude:[Rendering]
```

Note that tests tagged with `[Rendering]` require the Matterport3D dataset to be installed. If you don't have the dataset, exclude these tests:

```bash
./build/tests exclude:[Rendering]
```

Sources: [src/test/main.cpp:25-28]()

## Test Categories

### Action Tests

Tests tagged with `[Actions]` verify the motion and navigation capabilities of the simulator:

```mermaid
graph LR
    subgraph "Action Tests [Actions]"
        CM["Continuous Motion<br>TEST_CASE"] --> |"Tests"| makeAction["sim.makeAction()<br>continuous angles"]
        DM["Discrete Motion<br>TEST_CASE"] --> |"Tests"| discAction["sim.makeAction()<br>discrete angles"]
        RC["Robot Relative Coords<br>TEST_CASE"] --> |"Tests"| relCoords["rel_heading/elevation<br>coordinates"]
        NL["Navigable Locations<br>TEST_CASE"] --> |"Tests"| navLoc["navigableLocations<br>viewpoint connections"]
    end
```

These tests verify:

| Test Case | Description |
|-----------|-------------|
| Continuous Motion | Tests that the simulator correctly handles continuous heading and elevation changes |
| Discrete Motion | Tests the simulator with discretized viewing angles |
| Robot Relative Coords | Ensures coordinate calculations relative to the agent are accurate |
| Navigable Locations | Verifies that navigation between viewpoints works according to connectivity data |

Sources: [src/test/main.cpp:47-339]()

### Rendering Tests

Tests tagged with `[Rendering]` verify the rendering pipeline:

```mermaid
graph TD
    subgraph "Rendering Tests [Rendering]"
        RGB["RGB Image Test<br>TEST_CASE"] --> |"Tests"| Render["Image Rendering"]
        Timing["Timing Test<br>TEST_CASE"] --> |"Tests"| Performance["Rendering Performance"]
    end
    
    subgraph "Test Process"
        Init["1. Initialize Simulator"] --> LoadSpec["2. Load Test Specification"]
        LoadSpec --> RenderImage["3. Render Images"]
        RenderImage --> Compare["4. Compare with Reference"]
    end
    
    Render --> Init
    RenderSpec["rendertest_spec.json"] --> LoadSpec
    RefImages["webgl_imgs/*.png"] --> Compare
    SimImages["sim_imgs/*.png"] --> Compare
```

| Test Case | Description |
|-----------|-------------|
| RGB Image | Compares rendered images with reference images to ensure visual accuracy |
| Timing | Measures performance of the rendering system across different environments |

The RGB Image test:
1. Loads test specifications from `rendertest_spec.json`
2. Renders scenes according to specified parameters
3. Compares rendered images with reference images 
4. Saves rendered images to the `sim_imgs` directory for manual inspection

Sources: [src/test/main.cpp:342-435](), [src/test/rendertest_spec.json]()

## Test Structure

Tests are defined using the Catch2 framework's `TEST_CASE` macro. Each test follows this general structure:

```cpp
TEST_CASE("Test name", "[Tag]") {
    // 1. Setup simulator
    Simulator sim;
    sim.setCameraResolution(width, height);
    // Other configuration...

    // 2. Initialize simulator
    REQUIRE_NOTHROW(sim.initialize());

    // 3. Run test operations
    // ...
    
    // 4. Check results
    CHECK(condition);         // Non-fatal assertion
    REQUIRE(critical_condition); // Fatal assertion

    // 5. Cleanup
    REQUIRE_NOTHROW(sim.close());
}
```

Catch2 provides two main assertion types:
- `CHECK`: Continues test execution if the assertion fails
- `REQUIRE`: Stops test execution if the assertion fails

Sources: [src/test/main.cpp:47-85]()

## Adding New Tests

When adding new features to the simulator, you should add corresponding tests:

1. Add test cases to `src/test/main.cpp` using the `TEST_CASE` macro
2. Tag tests appropriately to allow selective running
3. Use `CHECK` for non-fatal assertions and `REQUIRE` for fatal assertions

For rendering tests:
1. Create reference images for expected outputs
2. Add test specifications to `rendertest_spec.json`
3. Tag the test with `[Rendering]` to indicate dataset dependency

Example test case template:

```cpp
TEST_CASE("My new feature", "[MyTag]") {
    // Setup the simulator
    Simulator sim;
    sim.setCameraResolution(200, 100);
    sim.setRenderingEnabled(false);
    REQUIRE_NOTHROW(sim.initialize());
    
    // Test specific functionality
    // ...
    
    // Assert expectations
    CHECK(result == expectedValue);
    
    // Cleanup
    REQUIRE_NOTHROW(sim.close());
}
```

Sources: [src/test/main.cpp]()

---

