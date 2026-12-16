<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 16 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test/common.sh](scripts/test/common.sh)
- [scripts/test/test-global.sh](scripts/test/test-global.sh)
- [scripts/test/test-python.sh](scripts/test/test-python.sh)

</details>



The text-to-cad codebase employs a dual-language testing strategy to verify the integrity of geometry generation, assembly composition, and viewer state management. The test suites are divided between Python (powering the CAD and URDF skills) and JavaScript (powering the React-based viewer).

### Testing Philosophy
Testing focuses on verifying invariants across the transformation pipeline:
1.  **Python Suite**: Ensures that geometry kernels produce valid STEP/GLB files, assemblies maintain correct hierarchy, and URDF sources follow kinematic constraints.
2.  **JavaScript Suite**: Validates that the viewer correctly parses these assets, applies world transforms for assemblies, solves forward kinematics for URDFs, and maintains UI state consistency.
3.  **Global Policy**: Enforces architectural rules such as skill self-containment, ensuring that skills do not have forbidden cross-imports [scripts/test/test-global.sh:9-10]().

---

## Python Test Suite (skills/cad and skills/urdf)

The Python test suite covers the core CAD generation logic, the URDF skill, and global repository policies. These tests are executed via `scripts/test/test-python.sh` and `scripts/test/test-global.sh`, which utilize a common test runner `run_python_unittest` [scripts/test/common.sh:18-47]().

### Key Coverage Areas
*   **Skill Self-Containment**: A global policy test that ensures each skill's Python and JavaScript files do not import from forbidden roots like other skills or the viewer.
*   **Assembly Composition**: Verifies that `build_native_assembly_composition` correctly declares self-contained meshes and preserves hierarchy labels.
*   **Assembly Export**: Ensures that `export_assembly_step_scene` maintains distinct occurrence names for repeated parts and handles color suppression.
*   **CAD References**: Tests the `cadref inspect` logic, ensuring that topology tables (faces, edges, vertices) are correctly indexed from STEP files.
*   **URDF Validation**: The `read_urdf_source` function is tested to ensure it catches duplicate links or missing mesh files.
*   **Generation Locks**: The suite enforces strict lock checks in CI via `CADGEN_STRICT_LOCKS=1`, ensuring that concurrent generation processes do not collide [scripts/test/test-python.sh:14-14]().
*   **Viewer Backend**: Covers the Python-based viewer server and its interaction with the `cadgen` package [scripts/test/test-python.sh:31-39]().

For details, see [Python Test Suite (skills/cad and skills/urdf)](#16.1).

**Sources:** [scripts/test/common.sh:1-47](), [scripts/test/test-python.sh:1-40](), [scripts/test/test-global.sh:1-10]().

---

## JavaScript Test Suite (viewer/lib)

The viewer library tests are written using the Node.js native test runner (`node:test`). They verify the data processing layer that sits between the raw assets and the Three.js renderer, as well as the persistence layer for the workbench.

### Key Coverage Areas
*   **File Session State**: Tests the `readFileSessionState` and `writeFileSessionState` logic to ensure per-file records are stored in isolated namespaces.
*   **Mesh Composition**: `buildAssemblyMeshData` is tested to ensure it correctly applies `worldTransform` matrices to source mesh vertices.
*   **Kinematics**: Tests for `solveUrdfLinkWorldTransforms` verify that rotating a parent joint correctly updates the entire subtree in the 3D scene.
*   **URDF Parsing**: Validates that `parseUrdf` correctly extracts custom `texttocad:` namespace extensions, such as pose presets.
*   **Look Settings**: Ensures that `normalizeLookSettings` correctly migrates legacy settings and that presets like `workbench` have the expected defaults.

For details, see [JavaScript Test Suite (viewer/lib)](#16.2).

---

## System Integration Mapping

The following diagrams illustrate how the test suites bridge the gap between Natural Language requirements and the Code Entities that implement and verify them.

### Assembly Data Flow and Validation
This diagram shows how the Python `AssemblySpec` is verified before being consumed by the JS `buildAssemblyMeshData`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create an assembly with two brackets'"]
    end

    subgraph "Code Entity Space (Python)"
        B["AssemblySpec"]
        C["run_python_unittest"]
        D["build_native_assembly_composition"]
    end

    subgraph "Code Entity Space (JavaScript)"
        E["buildAssemblyMeshData"]
        F["assemblyCompositionMeshRequests"]
        G["npm_run_test_node"]
    end

    A --> B
    B -- "Validated by" --> C
    B --> D
    D -- "JSON Output" --> E
    E -- "Verified by" --> G
    E -- "Triggers" --> F
```
**Sources:** [scripts/test/common.sh:18-20](), [scripts/test/test-python.sh:11-12]().

### Policy and Self-Containment Verification
This diagram shows how repository-wide rules are enforced to ensure skill isolation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["'Keep the CAD skill independent from the URDF skill'"]
    end

    subgraph "Code Entity Space (Python)"
        I["test_skill_self_containment.py"]
        J["run_python_unittest"]
        K["list-skills.sh"]
        L["test-global.sh"]
    end

    H --> I
    I -- "Executed by" --> J
    J -- "Called by" --> L
    L -- "Scans via" --> K
```
**Sources:** [scripts/test/test-global.sh:9-10](), [scripts/test/test-python.sh:7-7](), [scripts/test/common.sh:18-47]().

---

## Running Tests

### Global and Policy Tests
Run repository-wide policy checks (e.g., self-containment):
```bash
./scripts/test/test-global.sh
```

### Python Tests
Run the CAD, URDF, and package tests using the provided wrapper script:
```bash
./scripts/test/test-python.sh
```
This script automatically discovers tests in `tests/python/skills/` and package directories using `list-skills.sh` [scripts/test/test-python.sh:7-27]().

### JavaScript Tests
Run the Node.js library tests from the viewer directory:
```bash
cd viewer
npm run test:node
```
This command executes all `*.test.js` files using the `node --test` runner.

**Sources:** [scripts/test/test-global.sh:1-10](), [scripts/test/test-python.sh:1-40](), [scripts/test/common.sh:1-47]().

---

