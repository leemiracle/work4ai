<!-- source: DeepWiki mcp.deepwiki.com · repo cyberbotics/webots · page 6 Development Infrastructure · fetched 2026-11-13 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/.gitignore](bin/.gitignore)
- [dependencies/.clang-format-6](dependencies/.clang-format-6)
- [dependencies/.clang-format-9](dependencies/.clang-format-9)
- [projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py](projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py)
- [scripts/converter/convert_forest_flu.py](scripts/converter/convert_forest_flu.py)
- [scripts/converter/convert_nue_to_enu_rub_to_flu.py](scripts/converter/convert_nue_to_enu_rub_to_flu.py)
- [tests/sources/test_clang_format.py](tests/sources/test_clang_format.py)
- [tests/sources/test_cppcheck.py](tests/sources/test_cppcheck.py)
- [tests/sources/test_header_version.py](tests/sources/test_header_version.py)
- [tests/sources/test_license.py](tests/sources/test_license.py)
- [tests/sources/test_pep8.py](tests/sources/test_pep8.py)
- [tests/sources/test_textures.py](tests/sources/test_textures.py)

</details>



## Purpose and Scope

This document describes the development infrastructure supporting the Webots codebase, including code quality assurance tools, automated testing systems, and developer utilities. The infrastructure ensures code consistency, correctness, and maintainability across the project's multi-language codebase (C, C++, Python, Java, MATLAB).

For information about:
- CI/CD pipelines and continuous integration workflows: see [CI/CD Pipeline](#6.2)
- Test suite architecture and test execution: see [Testing Framework](#6.3)
- Build configuration and package generation: see [Build System](#6.4)

---

## Infrastructure Overview

The development infrastructure consists of three primary layers:

```mermaid
graph TB
    subgraph "Code Quality Layer"
        ClangFormat["clang-format<br/>C/C++ Style Enforcement"]
        Cppcheck["cppcheck<br/>Static Analysis"]
        LicenseCheck["License Checker<br/>Apache 2.0 Headers"]
        PEP8["Python Style<br/>pycodestyle + pyflakes"]
        TextureVal["Texture Validator<br/>Image Properties"]
        HeaderCheck["Header Version<br/>VRML Version Checking"]
    end
    
    subgraph "Automation Layer"
        GHA["GitHub Actions<br/>Multi-platform CI"]
        AppVeyor["AppVeyor<br/>Windows CI"]
        TestRunner["Test Runner<br/>Automated Execution"]
    end
    
    subgraph "Developer Tools"
        Converters["Conversion Scripts<br/>Coordinate Systems"]
        BuildScripts["Build Scripts<br/>Cross-platform Compilation"]
        Utilities["Developer Utilities<br/>Code Maintenance"]
    end
    
    ClangFormat --> TestRunner
    Cppcheck --> TestRunner
    LicenseCheck --> TestRunner
    PEP8 --> TestRunner
    TextureVal --> TestRunner
    HeaderCheck --> TestRunner
    
    TestRunner --> GHA
    TestRunner --> AppVeyor
    
    GHA --> Utilities
    AppVeyor --> Utilities
    Converters --> Utilities
    BuildScripts --> Utilities
```

**Sources:** [tests/sources/test_cppcheck.py:1-208](), [tests/sources/test_clang_format.py:1-166](), [tests/sources/test_license.py:1-199](), [tests/sources/test_pep8.py:1-190](), [tests/sources/test_textures.py:1-161](), [tests/sources/test_header_version.py:1-98]()

---

## Code Quality Assurance Tools

### Overview

Code quality is enforced through automated validation tools integrated into the test suite. Each tool validates specific aspects of code correctness, style, and licensing compliance.

```mermaid
graph LR
    Sources["Source Files<br/>C/C++/Python/Java"]
    
    subgraph "Validation Pipeline"
        Style["Style Validation<br/>clang-format<br/>pycodestyle"]
        Static["Static Analysis<br/>cppcheck<br/>pyflakes"]
        License["License Check<br/>Apache 2.0"]
        Resources["Resource Validation<br/>Textures<br/>Headers"]
    end
    
    Report["Test Report<br/>Pass/Fail + Details"]
    
    Sources --> Style
    Sources --> Static
    Sources --> License
    Sources --> Resources
    
    Style --> Report
    Static --> Report
    License --> Report
    Resources --> Report
```

**Sources:** [tests/sources/test_cppcheck.py:25-67](), [tests/sources/test_clang_format.py:28-51](), [tests/sources/test_license.py:85-163]()

---

### clang-format: C/C++ Code Style Enforcement

The `test_clang_format.py` module enforces consistent code formatting for C, C++, and shader files using LLVM's ClangFormat tool.

**Test Class:** `TestClangFormat`

**Key Methods:**
- `test_clang_format_is_correctly_installed()` - Verifies ClangFormat installation and configuration file presence
- `test_sources_are_clang_format_compliant()` - Validates all source files against style rules

**Configuration Files:**
- `dependencies/.clang-format-9` - ClangFormat 9 configuration
- `dependencies/.clang-format-6` - ClangFormat 6 configuration (legacy)

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| `ColumnLimit` | 128 | Maximum line length |
| `IndentWidth` | 2 | Indentation size |
| `PointerAlignment` | Right | Pointer/reference alignment (`int *ptr`) |
| `NamespaceIndentation` | All | Indent all namespace content |
| `AllowShortFunctionsOnASingleLine` | InlineOnly | Only inline functions on single line |
| `BreakBeforeBraces` | Attach | Opening brace on same line |

**Validated Directories:**
```python
directories = [
    'include/controller',
    'projects',
    'resources/projects',
    'resources/wren/shaders',
    'tests',
    'include/wren',
    'src/controller/c',
    'src/controller/cpp',
    'src/controller/launcher',
    'src/license/sign',
    'src/webots',
    'src/wren'
]
```

**Skipped Directories:**
```python
skippedPaths = [
    'projects/robots/gctronic/e-puck/transfer',
    'projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba',
    'projects/robots/robotis/darwin-op/libraries',
    'src/webots/external'
]
```

**Validation Process:**

```mermaid
sequenceDiagram
    participant Test as "test_clang_format.py"
    participant ClangFmt as "clang-format"
    participant File as "Source File"
    
    Test->>Test: "Walk directory tree"
    Test->>Test: "Filter by extension<br/>[c, h, cpp, hpp, vert, frag]"
    Test->>Test: "Skip excluded paths"
    
    loop "For each source file"
        Test->>ClangFmt: "_runClangFormat(file)"
        ClangFmt-->>Test: "Formatted output"
        Test->>File: "Read original content"
        File-->>Test: "Original content"
        Test->>Test: "Generate diff"
        alt "Diff exists"
            Test->>Test: "FAIL: Report diff"
        else "No diff"
            Test->>Test: "PASS"
        end
    end
```

**Sources:** [tests/sources/test_clang_format.py:28-166](), [dependencies/.clang-format-9:1-89](), [dependencies/.clang-format-6:1-88]()

---

### cppcheck: Static Analysis

The `test_cppcheck.py` module performs comprehensive static analysis on C and C++ code using Cppcheck.

**Test Class:** `TestCppCheck`

**Key Methods:**
- `setUp()` - Configures platform-specific defines and version information
- `test_cppcheck_is_correctly_installed()` - Verifies Cppcheck installation
- `run_cppcheck()` - Executes Cppcheck and validates output
- `add_source_files()` - Builds list of files to check
- `test_sources_with_cppcheck()` - Validates core Webots sources
- `test_projects_with_cppcheck()` - Validates project sources

**Platform Configuration:**

```python
if (sys.platform.startswith('linux')):
    self.platformOptions = ' -D__linux__'
elif (sys.platform.startswith('win32')):
    self.platformOptions = ' -D_WIN32'
else:
    self.platformOptions = ' -D__APPLE__'
```

**Core Sources Analysis:**

| Source Directory | Purpose |
|-----------------|---------|
| `src/webots` | Main application code |
| `src/wren` | WREN rendering engine |
| `src/controller/c` | C controller API |
| `src/controller/cpp` | C++ controller API |
| `src/controller/launcher` | Controller launcher |
| `resources/projects` | Built-in project resources |

**Cppcheck Command Structure:**

```bash
cppcheck 
  --platform=native 
  --enable=warning,style,performance,portability 
  --inconclusive 
  -q 
  --library=qt 
  -j [CPU_COUNT]
  --inline-suppr 
  --suppress=invalidPointerCast 
  --suppress=useStlAlgorithm 
  --suppress=uninitMemberVar
  --suppress=noCopyConstructor 
  --suppress=noOperatorEq 
  --check-level=exhaustive  # CI only
  --output-file="cppcheck_report.txt"
  -I[INCLUDE_DIRS]
  [SOURCE_FILES]
```

**Suppressed Warnings:**

| Suppression ID | Reason |
|---------------|--------|
| `invalidPointerCast` | Intentional low-level casts in ODE integration |
| `useStlAlgorithm` | Code clarity preference over STL algorithms |
| `uninitMemberVar` | False positives in Qt initialization |
| `noCopyConstructor` | Not required for all classes |
| `noOperatorEq` | Not required for all classes |
| `strdupCalled` | POSIX function usage is intentional |
| `unknownMacro` | Qt and custom macros |
| `duplInheritedMember` | Intentional overriding |
| `constParameterCallback` | Callback signatures dictated by APIs |

**Modified Files Optimization:**

When `tests/sources/modified_files.txt` exists, only modified files are checked, significantly reducing CI execution time:

```python
modified_files = os.path.join(self.WEBOTS_HOME, 'tests', 'sources', 'modified_files.txt')
if os.path.isfile(modified_files):
    with open(modified_files, 'r') as file:
        for line in file:
            line = line.strip()
            extension = os.path.splitext(line)[1][1:].lower()
            if extension not in self.extensions:
                continue
            # Process only modified files
```

**Sources:** [tests/sources/test_cppcheck.py:25-208]()

---

### License Checker: Apache 2.0 Compliance

The `test_license.py` module ensures all source files contain the correct Apache 2.0 license header with the current year.

**Test Class:** `TestLicense`

**License Templates:**

The checker validates three license header formats:

**C/C++ Block Comment Format:**
```c
/*
 * Copyright 1996-20XX Cyberbotics Ltd.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     https://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
```

**C++ Line Comment Format:**
```cpp
// Copyright 1996-20XX Cyberbotics Ltd.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     https://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.
```

**Python/Makefile Hash Comment Format:**
```python
# Copyright 1996-20XX Cyberbotics Ltd.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
```

**Year Calculation:**

The year is automatically calculated from the version string:

```python
with open(os.path.join(WEBOTS_HOME, 'resources', 'version.txt'), 'r') as file:
    version = file.readlines()[0].strip()

year = int(version[1:5])
if version[-1] == 'a':  # Alpha version
    year -= 1
```

**File Extension Mapping:**

| Extension | License Format |
|-----------|---------------|
| `.c`, `.h` | C block comment |
| `.cpp`, `.hpp`, `.java` | C++ line comment |
| `.py`, `Makefile` | Python hash comment |

**Python Shebang Handling:**

The checker handles optional Python shebangs:

```python
PYTHON_OPTIONAL_HEADERS = [
    '#!/usr/bin/env python2',
    '#!/usr/bin/env python3',
    '#!/usr/bin/env python',
]

# Shebang is stripped before license validation
for pythonHeader in PYTHON_OPTIONAL_HEADERS:
    if content.startswith(pythonHeader + '\n'):
        content = content[len(pythonHeader):].lstrip('\n')
```

**Excluded Files:**

| File | Reason |
|------|--------|
| `src/controller/c/sha1.c` | Third-party implementation |
| `src/controller/c/sha1.h` | Third-party implementation |
| `projects/robots/robotis/darwin-op/plugins/remote_controls/robotis-op2_tcpip/stb_image.h` | Third-party library |
| `projects/robots/gctronic/e-puck/controllers/e-puck2_server/play_melody.*` | Third-party code |
| `scripts/packaging/iscc_formatter.c` | Tool-specific file |

**Sources:** [tests/sources/test_license.py:1-199]()

---

### Python Style Checker: PEP8 Compliance

The `test_pep8.py` module validates Python code against PEP8 style guidelines and performs static analysis using `pycodestyle` and `pyflakes`.

**Test Class:** `TestCodeFormat`

**Validation Tools:**

| Tool | Purpose | Error Codes |
|------|---------|-------------|
| `pycodestyle` | Style checking | `W*` (warnings), `E*` (errors) |
| `pyflakes` | Static analysis | `F*` (flakes) |

**Configuration:**

```python
checker = pycodestyle.StyleGuide(
    quiet=True,
    paths=self.files,
    reporter=CustomReport,
)
checker.options.max_line_length = 128
```

**Custom Reporter:**

The `CustomReport` class extends `pycodestyle.StandardReport` to collect and format errors:

```python
class CustomReport(pycodestyle.StandardReport):
    results = []
    
    def get_file_results(self):
        if self._deferred_print:
            self._deferred_print.sort()
            for line_number, offset, code, text, _ in self._deferred_print:
                self.results.append({
                    'path': self.filename,
                    'row': self.line_offset + line_number,
                    'col': offset + 1,
                    'code': code,
                    'text': text,
                })
        return self.file_errors
```

**Flakes Reporter:**

The `FlakesReporter` class handles syntax errors and flake warnings:

```python
class FlakesReporter(Reporter):
    def __init__(self):
        self.error = ''
    
    def syntaxError(self, filename, msg, lineno, offset, text):
        line = text.splitlines()[-1]
        if offset is not None:
            offset = offset - (len(text) - len(line))
        self.error += '%s:%d: %s\n' % (filename, lineno, msg)
        self.error += line + '\n'
        if offset is not None:
            self.error += ' ' * (offset + 1) + '^\n'
    
    def flake(self, message):
        self.error += str(message) + '\n'
```

**Python Version Handling:**

```python
if sys.version_info[0] < 3:
    with open(filePath) as file:
        if file.readline().startswith('#!/usr/bin/env python3'):
            continue  # Skip Python 3 files when running Python 2
```

**Excluded Directories:**

```python
skippedDirectories = [
    '.git',
    'dependencies',
    'projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba',
    'projects/robots/robotis/darwin-op/libraries/python'
]
```

**Sources:** [tests/sources/test_pep8.py:1-190]()

---

### Texture Validator

The `test_textures.py` module validates texture image files for correct dimensions, profiles, and uniqueness.

**Test Class:** `TestTextures`

**Validation Rules:**

```mermaid
graph TD
    Texture["Texture Image<br/>.png or .jpg"]
    
    DimCheck["Dimension Check<br/>Power of 2"]
    ProfileCheck["ICC Profile Check<br/>No profile allowed"]
    UniqueCheck["Uniqueness Check<br/>No duplicates"]
    
    Pass["✓ Valid Texture"]
    Fail["✗ Validation Error"]
    
    Texture --> DimCheck
    Texture --> ProfileCheck
    Texture --> UniqueCheck
    
    DimCheck -->|"Width & Height<br/>are powers of 2"| Pass
    DimCheck -->|"Not power of 2"| Fail
    
    ProfileCheck -->|"No ICC profile"| Pass
    ProfileCheck -->|"Has ICC profile"| Fail
    
    UniqueCheck -->|"Unique content"| Pass
    UniqueCheck -->|"Duplicate found"| Fail
```

**Test Methods:**

1. **`test_textures_dimensions_are_power_of_two()`**

Validates that texture dimensions are powers of two for GPU compatibility:

```python
def is_perfect_power_of_two(a):
    assert isinstance(a, int)
    while a % 2 == 0:
        a = a / 2
    if a == 1:
        return True
    return False

for texture in self.textures:
    im = Image.open(texture)
    self.assertTrue(
        is_perfect_power_of_two(im.size[0]) and is_perfect_power_of_two(im.size[1]),
        msg='texture "%s": dimension is not a power of two: (%d, %d)' % 
            (texture, im.size[0], im.size[1])
    )
```

2. **`test_textures_profile()`**

Ensures textures do not contain ICC color profiles to reduce file size:

```python
for texture in self.textures:
    im = Image.open(texture)
    self.assertTrue(
        im.info.get("icc_profile") is None,
        msg='texture "%s" contains an ICC profile' % (texture)
    )
```

3. **`test_textures_uniqueness()`**

Prevents duplicate textures to minimize repository size:

```python
for texture in self.textures:
    for comparedTexture in toCompare:
        self.assertTrue(
            # filecmp is fast but gives false positive, check hash too
            (filecmp.cmp(texture, comparedTexture) and 
             cmpHash(texture, comparedTexture)) is False,
            msg='texture "%s" and "%s" are equal' % 
                (texture, comparedTexture)
        )
```

**Hash Comparison Function:**

```python
def cmpHash(file1, file2):
    """Compare the hash of two files."""
    hash1 = hashlib.md5()
    with open(file1, 'rb') as f:
        hash1.update(f.read())
        hash1 = hash1.hexdigest()
    hash2 = hashlib.md5()
    with open(file2, 'rb') as f:
        hash2.update(f.read())
        hash2 = hash2.hexdigest()
    return hash1 == hash2
```

**Allowed Duplicate Textures:**

```python
duplicatedTextures = [
    'mybot.png',
    'soccer_quarter.jpg',
    'pingpong_logo.jpg',
    'conveyor_belt.png',
    'line.png',
    'floor.png',
    'small_residential_tower_balcony_base_color.jpg',
    # ... specific building textures
]
```

**Excluded Paths:**

```python
duplicatedTexturePaths = [
    'projects/samples/robotbenchmark',  # Don't modify robotbenchmark
    'projects/objects/buildings/protos/textures/colored_textures'
]
```

**Texture Collection:**

Textures are collected from specific directories, excluding non-texture images:

```python
for directory in ['projects', 'resources']:
    for rootPath, dirNames, fileNames in os.walk(os.path.join(WEBOTS_HOME, directory)):
        for fileName in fnmatch.filter(fileNames, '*.png'):
            image = os.path.join(rootPath, fileName)
            if not ('controllers' in image or 'docs' in image or 
                    'icons' in image or 'libraries' in image or 
                    'plugins' in image):
                self.textures.append(image)
```

**Sources:** [tests/sources/test_textures.py:1-161]()

---

### Header Version Checker

The `test_header_version.py` module validates that PROTO files, world files, and project files contain the correct version header matching the current Webots release.

**Test Class:** `TestHeaderVersion`

**Validated File Types:**

| File Type | Extension | Expected Header Format |
|-----------|-----------|------------------------|
| PROTO files | `.proto` | `#VRML_SIM [VERSION] utf8` |
| World files | `.wbt` | `#VRML_SIM [VERSION] utf8` |
| Project files | `.wbproj` | `Webots Project File version [VERSION]` |

**Version Extraction:**

```python
with open(os.path.join(WEBOTS_HOME, 'resources', 'version.txt')) as file:
    content = file.read()
    self.version = content.splitlines()[0].strip().split()[0]
```

**Git Integration:**

For `.wbproj` files, the checker only validates files tracked by Git:

```python
for fileName in fnmatch.filter(fileNames, '*.wbproj'):
    projFile = os.path.join(rootPath, fileName)
    # Only check files that aren't ignored by git
    if subprocess.run(['git', 'check-ignore', '-q', projFile]).returncode != 0:
        self.files.append((projFile, 'Webots Project File version %s' % self.version))
```

**Ignored Files:**

```python
IGNORED_PROTOS = [
    'projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba/aseba/clients/studio/plugins/ThymioVPL/UsageProfile.proto',
    'projects/samples/tutorials/protos/FourWheelsRobot.proto',
    'tests/protos/protos/Bc21bCameraProto.proto',
    'resources/templates/protos/template.proto'
]

IGNORED_WORLDS = [
    'tests/protos/worlds/backward_compability_enu_flu.wbt',
    'tests/cache/worlds/backwards_compatibility.wbt'
]
```

**Validation Process:**

```python
def test_header_version(self):
    for currentFile in self.files:
        fileToTest = currentFile[0]
        with open(fileToTest) as file:
            content = file.read()
            if content == '':
                continue
            line = content.splitlines()[0].strip()
            self.assertTrue(
                line.startswith(currentFile[1]),
                msg='Wrong header in file: "%s"' % fileToTest
            )
```

**Sources:** [tests/sources/test_header_version.py:1-98]()

---

## Developer Utilities

### Coordinate System Conversion Scripts

Webots provides conversion scripts for migrating content between different coordinate system conventions.

#### NUE/RUB to ENU/FLU Converter

The `convert_nue_to_enu_rub_to_flu.py` script converts world files from NUE (North-Up-East) to ENU (East-North-Up) coordinate system and PROTO files from RUB (x-Right, y-Up, z-Back) to FLU (x-Forward, y-Left, z-Up).

**Purpose:** Ensures compatibility between R2021a and R2022b releases.

**Conversion Operations:**

| Field Type | Original (RUB/NUE) | Converted (FLU/ENU) |
|------------|-------------------|---------------------|
| `translation` | `[Vx, Vy, Vz]` | `[-Vz, -Vx, Vy]` |
| `rotation` | `[Rx, Ry, Rz, Ra]` | `[-Rz, -Rx, Ry, Ra]` |
| `position` (Viewpoint) | `[Px, Py, Pz]` | `[-Pz, -Px, Py]` |
| `size` | `[Vx, Vy, Vz]` | `[Vz, Vx, Vy]` |
| `corners` | `[Vx, Vy]` | `[Vy, Vx]` |
| `startingAngle` | `Angle` | `Angle - π*sign(Angle)` |

**Object Rotation Lists:**

Objects requiring specific rotations on z-axis:

```python
objects_pi = [
    'StraightRoadSegment', 'WoodenChair', 'Fork', 'Door', 
    'Television', 'CardboardBox', 'Cabinet', 'BusStop', 
    'AdvertisingBoard', 'Bench', 'TrashBin', ...
]

objects_pi_2 = [
    'Floor', 'Bed', 'PedestrianCrossing', 'RectangleArena', 
    'PlatformCart', 'Crossroad', 'Auditorium', ...
]

objects_minus_pi_2 = [
    'Forest', 'HighwayPole', 'Knife', 'Fridge', 'Oven', 
    'Armchair', 'FastFoodRestaurant', 'Sofa', ...
]
```

**Rotation Conversion:**

```python
def convert_orientation(rotation_angle_axis, ROTATION):
    ROTATION_MATRIX = transforms3d.euler.euler2mat(
        ROTATION[0], ROTATION[1], ROTATION[2], 'rxyz'
    )
    
    rotation_angle_axis = [float(value) for value in rotation_angle_axis]
    orientation = transforms3d.axangles.axangle2mat(
        rotation_angle_axis[:3], rotation_angle_axis[3]
    )
    
    new_rotation = ROTATION_MATRIX @ orientation
    new_rotation_axis, new_rotation_angle = transforms3d.axangles.mat2axangle(
        new_rotation
    )
    vector = new_rotation_axis.tolist()
    vector.append(new_rotation_angle)
    return vector
```

**Mesh Geometry Conversion:**

```python
def convert_mesh(geometry_points, ROTATION):
    ROTATION_MATRIX = transforms3d.euler.euler2mat(
        ROTATION[0], ROTATION[1], ROTATION[2], 'rxyz'
    )
    
    for i in range(0, len(geometry_points), 3):
        translation = geometry_points[i:i + 3]
        translation = [float(value) for value in translation]
        new_point = (ROTATION_MATRIX @ np.array(translation)).flatten()
        new_point_cleaned = clean_vector(new_point, decimals=6, round_option=True)
        geometry_points[i:i + 3] = new_point_cleaned
    return geometry_points
```

**Vector Cleaning:**

```python
def clean_vector(vector, decimals=4, zero_one_decimals=None, round_option=False):
    if zero_one_decimals is None:
        zero_one_decimals = int(0.7 * decimals)
    
    for id, value in enumerate(vector):
        if abs(value) < 1 / (10**zero_one_decimals):
            vector[id] = 0
        elif abs(value - 1) < 1 / (10**zero_one_decimals):
            vector[id] = 1
        elif abs(value + 1) < 1 / (10**zero_one_decimals):
            vector[id] = -1
        elif round_option:
            vector[id] = round(vector[id], decimals)
        
        if id == 3 and vector[id] == 0:
            vector = None  # Remove rotation with angle 0
    
    return vector
```

**Manual Conversion Requirements:**

The script provides warnings for fields requiring manual conversion:

- **JointParameters without axis:** Must add default axis values
  - `SliderJoint`: `axis 1 0 0`
  - `HingeJoint`: `axis 0 -1 0`
- **inertiaMatrix:** Transform from `[I11, I22, I33, I12, I13, I23]` to `[I33, I11, I22, I13, -I23, -I12]`
- **Extrusion:** May require manual crossSection field adjustment
- **Plane:** Requires z-axis rotation of -π/2
- **ElevationGrid:** Requires y-translation and height line inversion

**Usage Modes:**

| Mode | Description |
|------|-------------|
| `all` | Convert and clean files from RUB to FLU |
| `clean` | Delete useless lines (zero rotations, excessive precision) |
| `specific` | Convert only specific fields (customizable) |

**Sources:** [scripts/converter/convert_nue_to_enu_rub_to_flu.py:1-484]()

---

#### Forest FLU Converter

The `convert_forest_flu.py` script converts `.forest` files to FLU coordinate system for compatibility with the R2022a Forest PROTO.

**Conversion:**

```python
def convert_forest(filename):
    for line in fileinput.input(filename, inplace=True):
        vector = [float(x) for x in re.compile('\n|,| ').split(line) if is_number(x)]
        vector = [vector[0], vector[2], vector[1]]  # Swap Y and Z
        
        vector_str = [str(i) for i in vector]
        line = ','.join(vector_str) + '\n'
        print('{}'.format(line), end='')
```

**Usage:**

```bash
# Single file
python convert_forest_flu.py path/to/file.forest

# Directory (set foldername variable)
python convert_forest_flu.py
```

**Sources:** [scripts/converter/convert_forest_flu.py:1-70]()

---

## Integration with CI/CD

The code quality tools are integrated into the CI/CD pipeline through test execution:

```mermaid
graph TB
    PR["Pull Request"] --> ModifiedFiles["Generate modified_files.txt"]
    Schedule["Nightly Schedule"] --> FullScan["Full Source Scan"]
    
    ModifiedFiles --> SourceTests["tests_sources.yml"]
    FullScan --> SourceTests
    
    subgraph "Source Tests Execution"
        SourceTests --> ClangFormat["test_clang_format.py"]
        SourceTests --> Cppcheck["test_cppcheck.py"]
        SourceTests --> License["test_license.py"]
        SourceTests --> PEP8["test_pep8.py"]
        SourceTests --> Textures["test_textures.py"]
        SourceTests --> HeaderVersion["test_header_version.py"]
    end
    
    ClangFormat --> Report["Test Report"]
    Cppcheck --> Report
    License --> Report
    PEP8 --> Report
    Textures --> Report
    HeaderVersion --> Report
    
    Report --> Pass["✓ All Checks Passed"]
    Report --> Fail["✗ Checks Failed<br/>Block Merge"]
```

**Modified Files Optimization:**

When testing pull requests, the system generates `tests/sources/modified_files.txt` containing only changed files, allowing selective validation:

```python
modified_files = os.path.join(self.WEBOTS_HOME, 'tests', 'sources', 'modified_files.txt')
if os.path.isfile(modified_files):
    # Only process modified files
    with open(modified_files, 'r') as file:
        for line in file:
            line = line.strip()
            # Process only relevant files
```

This optimization significantly reduces CI execution time for large pull requests.

**Sources:** [tests/sources/test_cppcheck.py:70-97](), [tests/sources/test_clang_format.py:92-123]()

---

## Quality Metrics Summary

| Tool | Validated Files | Primary Checks | Skipped Patterns |
|------|----------------|----------------|------------------|
| **clang-format** | C/C++/Shaders | Style compliance | External libraries, build dirs |
| **cppcheck** | C/C++ sources | Static analysis warnings | External code, platform-specific |
| **License Checker** | All source files | Apache 2.0 header + year | Third-party code |
| **PEP8** | Python files | Style + static analysis | Python 3 files in Py2, third-party |
| **Texture Validator** | PNG/JPG textures | Dimensions, profiles, uniqueness | Icons, docs, controllers |
| **Header Version** | PROTO/WBT/WBPROJ | Version string match | Template files, test fixtures |

**Sources:** [tests/sources/test_cppcheck.py:99-203](), [tests/sources/test_clang_format.py:52-161](), [tests/sources/test_license.py:164-194](), [tests/sources/test_pep8.py:164-185](), [tests/sources/test_textures.py:103-156](), [tests/sources/test_header_version.py:81-93]()

---

