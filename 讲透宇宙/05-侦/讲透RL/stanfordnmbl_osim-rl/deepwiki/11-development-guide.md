<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 11 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_docs/credits.md](docs/_docs/credits.md)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



This page provides information for developers and contributors working on the osim-rl codebase. It covers the testing infrastructure, documentation system, development setup, and contribution workflows. For information about creating custom environments, see [Creating Custom Environments](#10.2). For details about the core architecture components being tested, see [Core Architecture](#3).

---

## Development Setup

The osim-rl repository follows a standard Python package structure with environment implementations in `osim/env/`, model files in `osim/models/`, and HTTP/Redis clients in `osim/http/` and `osim/redis/` respectively.

### Repository Structure

```
osim-rl/
├── osim/                  # Main package directory
│   ├── env/              # Environment implementations
│   ├── models/           # .osim model files
│   ├── http/             # AIcrowd HTTP client
│   └── redis/            # Redis service for parallel evaluation
├── tests/                # Test suite
├── docs/                 # Jekyll documentation site
└── examples/             # Example scripts
```

### Development Dependencies

In addition to the standard installation dependencies (see [Getting Started](#2)), development requires:

- **Testing**: `unittest` (Python standard library)
- **Documentation**: `bundler`, `jekyll`, Ruby gems
- **Linting/Formatting**: Not specified in repository

Sources: Repository structure inferred from file paths

---

## Testing Infrastructure

The test suite in `tests/` validates core OpenSim integration, environment behavior, and edge case handling. Tests are implemented using Python's `unittest` framework and can be run individually or as a suite.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Categories"
        EnvTests["Environment Tests<br/>test.env.py<br/>test.simulation.py"]
        StateTests["State Management Tests<br/>test.rollback.py"]
        OpenSimTests["OpenSim Integration Tests<br/>test.manager.py<br/>test.obstacles.py"]
        EdgeCaseTests["Edge Case Tests<br/>test.segfault.py"]
    end
    
    subgraph "Core Components Under Test"
        OsimModel["OsimModel<br/>osim/env/osim.py"]
        L2RunEnv["L2RunEnv<br/>osim/env/run.py"]
        OpenSim["opensim module<br/>OpenSim Python API"]
    end
    
    subgraph "Test Targets"
        Reset["reset implementation"]
        Step["step implementation"]
        StateManagement["get_state/set_state"]
        ActionValidation["Action space validation"]
        Integration["opensim.Manager integration"]
        ContactGeometry["Contact geometry handling"]
    end
    
    EnvTests --> L2RunEnv
    StateTests --> OsimModel
    OpenSimTests --> OpenSim
    EdgeCaseTests --> L2RunEnv
    
    L2RunEnv --> Reset
    L2RunEnv --> Step
    L2RunEnv --> ActionValidation
    
    OsimModel --> StateManagement
    
    OpenSim --> Integration
    OpenSim --> ContactGeometry
    
    style EnvTests fill:#f9f9f9
    style StateTests fill:#f9f9f9
    style OpenSimTests fill:#f9f9f9
    style EdgeCaseTests fill:#f9f9f9
```

**Test Architecture Overview**: The test suite is organized into four categories targeting different aspects of the system. Environment tests validate the Gym interface implementation, state management tests verify rollback functionality, OpenSim integration tests exercise low-level physics engine features, and edge case tests catch potential segmentation faults and memory issues.

Sources: [tests/test.env.py:1-24](), [tests/test.rollback.py:1-21](), [tests/test.manager.py:1-88](), [tests/test.obstacles.py:1-65](), [tests/test.segfault.py:1-47](), [tests/test.simulation.py:1-16]()

---

### Environment Tests

#### test.env.py

[tests/test.env.py:1-24]() implements `SimulationTest` class with two test methods:

| Test Method | Purpose | Validation |
|-------------|---------|------------|
| `test_reset()` | Multiple environment resets | Verifies environment can be reset 10 times without errors |
| `test_actions()` | Action space validation | Verifies NaN detection (`action[5] = np.NaN`) raises `ValueError` |

The NaN detection test ensures that invalid actions are caught before being passed to the OpenSim integrator, preventing silent failures or numerical instability.

**Running**: `python tests/test.env.py`

Sources: [tests/test.env.py:5-21]()

---

#### test.simulation.py

[tests/test.simulation.py:1-16]() provides a minimal simulation test (`SimulationTest.test1`) that duplicates the NaN validation from `test.env.py`. This appears to be an earlier version of the same test.

Sources: [tests/test.simulation.py:1-16]()

---

### State Management Tests

#### test.rollback.py

[tests/test.rollback.py:1-21]() validates the state save/restore functionality critical for trajectory replay and error recovery (see [State Management and Rollback](#10.1)).

**Test Flow**:

```mermaid
graph LR
    A["env.reset()"] --> B["Run 30 steps"]
    B --> C["state_old = env.osim_model.get_state()"]
    C --> D["Continue to step 49"]
    D --> E["env.osim_model.set_state(state_old)"]
    E --> F["Continue to step 79"]
    
    C -.saves state at.-> StateT30["State at t=30"]
    E -.restores.-> StateT30
```

**Key Code**:
- [tests/test.rollback.py:12](): `state_old = env.osim_model.get_state()` - Saves state at step 30
- [tests/test.rollback.py:16](): `env.osim_model.set_state(state_old)` - Restores state every 50 steps
- Requires visualization enabled (`visualize=True`) to observe rollback behavior

Sources: [tests/test.rollback.py:1-21]()

---

### OpenSim Integration Tests

#### test.manager.py

[tests/test.manager.py:1-88]() exercises low-level OpenSim functionality required for the osim-rl integration. This test demonstrates proper usage patterns for developers extending the system.

**Tested Components**:

```mermaid
graph TB
    Model["opensim.Model<br/>gait9dof18musc.osim"]
    
    subgraph "Controller Setup"
        Brain["opensim.PrescribedController"]
        Muscles["model.getMuscles()"]
        Constants["opensim.Constant(1.0)<br/>per muscle"]
    end
    
    subgraph "Dynamic Model Modification"
        Body["opensim.Body('blockos')"]
        Joint["opensim.PinJoint('pinblock')"]
        Contact["opensim.ContactSphere(0.4)"]
        Geometry["opensim.Ellipsoid(0.1)"]
    end
    
    subgraph "Simulation Loop"
        Manager["opensim.Manager"]
        Integration["manager.integrate(t)"]
        Realization["model.realizeDynamics(state)"]
    end
    
    subgraph "Runtime Queries"
        Activation["muscle.getActivation(state)"]
        Excitation["muscle.getExcitation(state)"]
        LimitForces["ligament.calcLimitForce(state)"]
    end
    
    Model --> Brain
    Model --> Muscles
    Muscles --> Constants
    Constants --> Brain
    
    Brain --> Model
    Body --> Model
    Joint --> Model
    Contact --> Model
    Geometry --> Body
    
    Model --> Manager
    Manager --> Integration
    Integration --> Realization
    Realization --> Activation
    Realization --> Excitation
    Realization --> LimitForces
```

**Test Sequence**:
1. **Model Loading** [tests/test.manager.py:9-11](): Load `gait9dof18musc.osim` with visualizer
2. **Controller Creation** [tests/test.manager.py:15-28](): Create `PrescribedController`, add all muscles, prescribe constant excitations
3. **Dynamic Body Addition** [tests/test.manager.py:31-48](): Add new body (`blockos`) with `PinJoint` and `ContactSphere` after initial model loading
4. **Re-initialization** [tests/test.manager.py:51-52](): Call `model.initSystem()` again to incorporate modifications
5. **Force Modification** [tests/test.manager.py:55](): Modify `maxIsometricForce` of first muscle
6. **Ligament Access** [tests/test.manager.py:58-60](): Safely downcast `CoordinateLimitForce` elements from `ForceSet`
7. **Integration Loop** [tests/test.manager.py:67-87](): Run 20 steps, updating controller values and querying muscle/ligament states
8. **State Rollback** [tests/test.manager.py:86-87](): Demonstrate state reset every 100 frames

**Key Insights for Developers**:
- Models can be modified after loading but before final `initSystem()` call
- `realizeDynamics(state)` must be called before querying state-dependent quantities
- State rollback uses `opensim.State(state0)` copy constructor
- Controller values can be updated between integration steps via `controllers[j].setValue(value)`

Sources: [tests/test.manager.py:1-88]()

---

#### test.obstacles.py

[tests/test.obstacles.py:1-65]() demonstrates dynamic obstacle creation and repositioning during simulation, useful for understanding how to implement moving obstacles or targets.

**Test Sequence**:
1. **Ball Creation** [tests/test.obstacles.py:14-18](): Create minimal-mass body with ellipsoid geometry
2. **FreeJoint Attachment** [tests/test.obstacles.py:21-29](): Attach ball via `FreeJoint` with 6 DOF
3. **Contact Geometry** [tests/test.obstacles.py:32-33](): Add `ContactSphere` for collision detection
4. **DOF Locking** [tests/test.obstacles.py:38-39](): Lock all 6 coordinates to fix position
5. **Dynamic Repositioning** [tests/test.obstacles.py:50-64](): Every 10 frames:
   - Update ball position via `PhysicalOffsetFrame.set_translation()`
   - Change contact sphere radius
   - Re-initialize state
   - Unlock/re-lock coordinates

This pattern is relevant for implementing dynamic targets in custom environments.

Sources: [tests/test.obstacles.py:1-65]()

---

#### test.segfault.py

[tests/test.segfault.py:1-47]() is a regression test for segmentation faults that occurred with repeated model instantiation and environment creation.

**Test Pattern**:
- Create multiple `opensim.Body` objects before model loading [tests/test.segfault.py:4-5]()
- Call `test()` function twice to detect memory corruption [tests/test.segfault.py:36-37]()
- Create multiple `L2RunEnv` instances and call methods in specific order [tests/test.segfault.py:41-46]()

This test should pass without segfaults. If it fails, indicates issues with OpenSim Python bindings or memory management.

Sources: [tests/test.segfault.py:1-47]()

---

### Running Tests

**Individual Tests**:
```bash
python tests/test.env.py
python tests/test.rollback.py
python tests/test.manager.py
```

**All Tests** (if test discovery configured):
```bash
python -m unittest discover tests/
```

**Test Dependencies**:
- All tests require `opensim` module installed
- Most tests use `L2RunEnv`, requiring `gait9dof18musc.osim` model
- `test.rollback.py` requires display/X server for visualization

Sources: [tests/test.env.py:23-24](), [tests/test.simulation.py:15-16]()

---

## Documentation System

The documentation website is built using Jekyll, a static site generator. The site source lives in `docs/` and is deployed to https://osim-rl.kidzinski.com/.

### Documentation Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        Config["_config.yml<br/>Site configuration"]
        Docs["_docs/<br/>Documentation pages"]
        Posts["_posts/<br/>News items"]
        Tutorials["_tutorials/<br/>Tutorial pages"]
    end
    
    subgraph "Jekyll Processing"
        Bundler["bundle install<br/>Install dependencies"]
        Jekyll["bundle exec jekyll serve<br/>Build + serve"]
    end
    
    subgraph "Output"
        Site["_site/<br/>Generated HTML"]
        LocalServer["localhost:4000<br/>Development server"]
    end
    
    subgraph "Deployment"
        GitHub["GitHub Pages<br/>or static hosting"]
    end
    
    Config --> Jekyll
    Docs --> Jekyll
    Posts --> Jekyll
    Tutorials --> Jekyll
    
    Bundler --> Jekyll
    Jekyll --> Site
    Jekyll --> LocalServer
    Site --> GitHub
    
    style Config fill:#f9f9f9
    style Docs fill:#f9f9f9
    style Posts fill:#f9f9f9
    style Tutorials fill:#f9f9f9
```

**Documentation Build Pipeline**: Jekyll processes Markdown files from three collections (_docs, _posts, _tutorials) along with configuration to generate static HTML. The build process can serve locally for development or generate files for deployment.

Sources: [docs/README.md:1-8](), [docs/_config.yml:1-41]()

---

### Jekyll Configuration

[docs/_config.yml:1-41]() defines the site structure:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `version` | 1.5 | Current documentation version |
| `url` | https://osim-rl.kidzinski.com/ | Deployment URL |
| `repository` | https://github.com/stanfordnmbl/osim-rl | Source repository |
| `google_analytics_id` | UA-118917873-1 | Analytics tracking |

**Collections**:
- `_docs`: Permalink `/:collection/:path/`, used for technical documentation
- `_posts`: Permalink `/news/:year/:month/:day/:title/`, used for announcements
- `_tutorials`: Output-only collection for tutorial content

**Defaults**:
- All `_docs` pages use `layout: docs`
- All `_posts` pages use `layout: news_item` with Twitter card image

Sources: [docs/_config.yml:2-31]()

---

### Building Documentation Locally

**Setup** (one-time):
```bash
gem install bundler jekyll
cd osim-rl/docs
bundle install
```

**Build and Serve**:
```bash
bundle exec jekyll serve
```

The site will be available at `http://localhost:4000`. Jekyll watches for file changes and automatically rebuilds.

**Files to Edit**:
- `_docs/`: Technical documentation in Markdown
- `_posts/`: News items with YYYY-MM-DD-title.md naming
- `_config.yml`: Site-wide settings
- Layout templates (not shown in provided files)

Sources: [docs/README.md:1-8]()

---

### Contributing to Documentation

**Adding Documentation Pages**:
1. Create Markdown file in `docs/_docs/`
2. Add YAML front matter:
   ```yaml
   ---
   title: Page Title
   ---
   ```
3. Write content in Markdown
4. Test locally with `bundle exec jekyll serve`

**Adding News Posts**:
1. Create file `docs/_posts/YYYY-MM-DD-title.md`
2. Add front matter with `layout: news_item`
3. Content appears in news feed automatically

**Style Guidelines** (inferred):
- Technical accuracy over marketing language (see [docs/_docs/credits.md:1-50]())
- Include BibTeX citations for academic references
- Credit dependencies and collaborators

Sources: [docs/_config.yml:12-31](), [docs/_docs/credits.md:1-50]()

---

## Development Workflow

```mermaid
graph TB
    subgraph "1. Local Development"
        Clone["git clone<br/>stanfordnmbl/osim-rl"]
        Install["conda install<br/>dependencies"]
        Code["Edit code in<br/>osim/ or tests/"]
    end
    
    subgraph "2. Testing"
        UnitTest["Run relevant<br/>test files"]
        ManualTest["Manual testing<br/>with visualize=True"]
        EnvTest["Test with<br/>example environments"]
    end
    
    subgraph "3. Documentation"
        DocEdit["Edit _docs/<br/>if needed"]
        DocBuild["bundle exec jekyll serve<br/>Preview changes"]
    end
    
    subgraph "4. Submission"
        Commit["git commit"]
        Push["git push"]
        PR["Create Pull Request"]
    end
    
    Clone --> Install
    Install --> Code
    Code --> UnitTest
    UnitTest --> ManualTest
    ManualTest --> EnvTest
    EnvTest --> DocEdit
    DocEdit --> DocBuild
    DocBuild --> Commit
    Commit --> Push
    Push --> PR
    
    UnitTest -.fails.-> Code
    ManualTest -.issues.-> Code
    EnvTest -.issues.-> Code
    DocBuild -.errors.-> DocEdit
```

**Typical Development Cycle**:

1. **Setup**: Clone repository and install dependencies (see [Getting Started](#2))
2. **Development**: Make changes to environment implementations or core classes
3. **Testing**: 
   - Run relevant unit tests from `tests/`
   - Use `visualize=True` for visual verification
   - Test with example scripts from `examples/`
4. **Documentation**: Update docs if API changes
5. **Submission**: Commit, push, and create pull request

**Best Practices**:
- Always test with visualizer for environment modifications
- Add unit tests for new functionality
- Update documentation for user-facing changes
- Test state rollback if modifying `OsimModel`
- Verify NaN handling in action spaces

Sources: All test files, docs structure

---

## Test Coverage Summary

| Component | Tests | Coverage |
|-----------|-------|----------|
| **Environment Interface** | test.env.py, test.simulation.py | reset(), step(), action validation |
| **State Management** | test.rollback.py | get_state(), set_state() |
| **OpenSim Integration** | test.manager.py | Model loading, controller setup, integration |
| **Dynamic Modifications** | test.obstacles.py | Adding bodies/contacts at runtime |
| **Edge Cases** | test.segfault.py | Memory management, multiple instantiation |

**Coverage Gaps** (based on available files):
- No tests for `L2M2019Env`, `ProstheticsEnv`, `Arm2DEnv` specifically
- No tests for `VTgtField` system
- No tests for HTTP or Redis clients
- No tests for `OsimReflexCtrl` controller
- No integration tests combining multiple components

**Testing Recommendations**:
- Add environment-specific tests for reward calculation
- Test serialization/deserialization of states
- Add tests for submission system components
- Test controller parameter validation
- Add performance benchmarks for integration speed

Sources: All test files

---

## Code Quality Tools

Based on the available files, the repository does not include:
- Linting configuration (`.pylintrc`, `.flake8`)
- Code formatting configuration (`.black`, `.yapf`)
- Pre-commit hooks
- Continuous integration configuration

Contributors should follow existing code style and conventions observed in the codebase.

---

## Summary

This page documented the osim-rl development infrastructure:

- **Test Suite**: 6 test files covering environment behavior, state management, and OpenSim integration
- **Documentation**: Jekyll-based static site in `docs/` with three collections
- **Development Workflow**: Standard clone-develop-test-document-submit cycle

For testing specific features:
- Environment resets and actions: [tests/test.env.py:1-24]()
- State rollback: [tests/test.rollback.py:1-21]()
- OpenSim API usage: [tests/test.manager.py:1-88]()

For documentation contributions:
- Local build: `bundle exec jekyll serve` in `docs/`
- Configuration: [docs/_config.yml:1-41]()

Sources: All provided files

---

