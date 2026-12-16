<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 9 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/Modules/NSIS.template.in](cmake/Modules/NSIS.template.in)
- [cmake/uninstall_target.cmake.in](cmake/uninstall_target.cmake.in)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/advanced/CMakeLists.txt](doc/advanced/CMakeLists.txt)
- [doc/advanced/content/compiler_optimizations.rst](doc/advanced/content/compiler_optimizations.rst)
- [doc/advanced/content/conf.py](doc/advanced/content/conf.py)
- [doc/advanced/content/single_compile_unit.rst](doc/advanced/content/single_compile_unit.rst)
- [doc/doxygen/CMakeLists.txt](doc/doxygen/CMakeLists.txt)
- [doc/doxygen/doxyfile.in](doc/doxygen/doxyfile.in)
- [doc/doxygen/doxygen_layout.xml](doc/doxygen/doxygen_layout.xml)
- [doc/tutorials/CMakeLists.txt](doc/tutorials/CMakeLists.txt)
- [doc/tutorials/content/conf.py](doc/tutorials/content/conf.py)
- [doc/tutorials/content/depth_sense_grabber.rst](doc/tutorials/content/depth_sense_grabber.rst)
- [doc/tutorials/content/images/PCD_icon.png](doc/tutorials/content/images/PCD_icon.png)
- [doc/tutorials/content/images/concatenate_data.jpg](doc/tutorials/content/images/concatenate_data.jpg)
- [doc/tutorials/content/images/concatenate_fields.jpg](doc/tutorials/content/images/concatenate_fields.jpg)
- [doc/tutorials/content/images/read_pcd.jpg](doc/tutorials/content/images/read_pcd.jpg)
- [doc/tutorials/content/images/write_pcd.jpg](doc/tutorials/content/images/write_pcd.jpg)
- [doc/tutorials/content/index.rst](doc/tutorials/content/index.rst)
- [doc/tutorials/content/pcd_file_format.rst](doc/tutorials/content/pcd_file_format.rst)
- [doc/tutorials/content/sources/CMakeLists.txt](doc/tutorials/content/sources/CMakeLists.txt)
- [test/outofcore/CMakeLists.txt](test/outofcore/CMakeLists.txt)
- [test/people/CMakeLists.txt](test/people/CMakeLists.txt)
- [visualization/include/pcl/visualization/simple_buffer_visualizer.h](visualization/include/pcl/visualization/simple_buffer_visualizer.h)

</details>



PCL maintains a comprehensive documentation infrastructure that provides both API reference documentation and user-facing tutorials. The system combines Doxygen for automated API documentation from C++ source code with Sphinx for narrative tutorials and advanced topics. This dual-system approach ensures developers can access low-level API details while users can follow structured learning paths.

For information about the core data structures that underpin PCL, see [Core Data Structures](#3). For details about the build system that generates documentation, see [Build System](#2).

## Documentation Architecture

PCL's documentation system consists of two parallel pipelines that generate different types of documentation from different sources. Both systems are built through CMake and produce HTML output that is deployed together.

**Documentation System Architecture**

```mermaid
flowchart TB
    subgraph "Source Code"
        headers["C++ Header Files<br/>.h, .hpp"]
        rst_tutorials["Tutorial reStructuredText<br/>doc/tutorials/content/*.rst"]
        rst_advanced["Advanced reStructuredText<br/>doc/advanced/content/*.rst"]
        tutorial_examples["Tutorial C++ Examples<br/>doc/tutorials/content/sources/"]
    end
    
    subgraph "Configuration"
        doxyfile["doxyfile.in<br/>Doxygen Configuration"]
        conf_tutorials["conf.py<br/>Sphinx Config (Tutorials)"]
        conf_advanced["conf.py<br/>Sphinx Config (Advanced)"]
        doxygen_layout["doxygen_layout.xml<br/>Layout Definition"]
    end
    
    subgraph "Build Tools"
        doxygen["Doxygen<br/>API Documentation Generator"]
        sphinx["Sphinx<br/>Tutorial Generator"]
        cmake["CMake Build System"]
    end
    
    subgraph "Intermediate"
        pcl_tag["pcl.tag<br/>Doxygen Tag File"]
    end
    
    subgraph "Output"
        api_html["HTML API Reference<br/>doc/doxygen/html/"]
        tutorial_html["HTML Tutorials<br/>doc/tutorials/html/"]
        advanced_html["HTML Advanced Docs<br/>doc/advanced/html/"]
    end
    
    headers --> doxygen
    doxyfile --> doxygen
    doxygen_layout --> doxygen
    
    doxygen --> api_html
    doxygen --> pcl_tag
    
    rst_tutorials --> sphinx
    rst_advanced --> sphinx
    conf_tutorials --> sphinx
    conf_advanced --> sphinx
    pcl_tag -.->|doxylink| sphinx
    
    sphinx --> tutorial_html
    sphinx --> advanced_html
    
    cmake --> doxygen
    cmake --> sphinx
```

Sources: [doc/doxygen/doxyfile.in:1-378](), [doc/doxygen/CMakeLists.txt:1-80](), [doc/tutorials/CMakeLists.txt:1-20](), [doc/tutorials/content/conf.py:1-132](), [doc/CMakeLists.txt:1-15]()

## Doxygen API Documentation

Doxygen generates comprehensive API reference documentation directly from C++ header files and inline comments. The configuration is managed through `doxyfile.in`, which is processed by CMake to generate the final `doxyfile`.

**Key Doxygen Configuration Settings**

| Setting | Value | Purpose |
|---------|-------|---------|
| `PROJECT_NAME` | Point Cloud Library (PCL) | Project identifier |
| `PROJECT_NUMBER` | `@PCL_VERSION_PRETTY@` | Version from CMake |
| `INPUT` | `@PCL_SOURCE_DIR@` | Source code directory |
| `FILE_PATTERNS` | `*.h`, `*.hpp`, `*.doxy` | Files to process |
| `RECURSIVE` | `YES` | Process subdirectories |
| `EXTRACT_ALL` | `YES` | Document all entities |
| `GENERATE_HTML` | `YES` | Generate HTML output |
| `GENERATE_LATEX` | `YES` | Generate LaTeX output |
| `GENERATE_TAGFILE` | `pcl.tag` | Create tag file for Sphinx |
| `SOURCE_BROWSER` | `YES` | Include source code |
| `LAYOUT_FILE` | `doxygen_layout.xml` | Custom layout |

Sources: [doc/doxygen/doxyfile.in:1-104](), [doc/doxygen/doxyfile.in:155-240]()

**Doxygen Exclusions**

Doxygen excludes certain directories to reduce build time and avoid documenting third-party code:

```
EXCLUDE = @PCL_SOURCE_DIR@/cmake
          @PCL_SOURCE_DIR@/3rdparty
          @PCL_SOURCE_DIR@/test
          @PCL_SOURCE_DIR@/android
          @PCL_SOURCE_DIR@/apps
          @PCL_SOURCE_DIR@/tools
          @PCL_SOURCE_DIR@/surface/include/pcl/surface/poisson
          @PCL_SOURCE_DIR@/surface/include/pcl/surface/impl/poisson
          @PCL_SOURCE_DIR@/surface/include/pcl/surface/on_nurbs
          @PCL_SOURCE_DIR@/surface/include/pcl/surface/openNURBS
          @PCL_SOURCE_DIR@/surface/include/pcl/surface/impl/nurbs
          @PCL_SOURCE_DIR@/simulation
```

Sources: [doc/doxygen/doxyfile.in:129-141]()

**Doxygen Build Process**

```mermaid
flowchart LR
    subgraph "Input"
        doxyfile_in["doxyfile.in"]
        headers["PCL Header Files"]
        doxy_files[".doxy Documentation Files"]
    end
    
    subgraph "CMake Processing"
        configure["configure_file()"]
        variables["PCL_VERSION_PRETTY<br/>PCL_SOURCE_DIR<br/>CMAKE_CURRENT_BINARY_DIR"]
    end
    
    subgraph "Doxygen Execution"
        doxygen_exe["doxygen doxyfile"]
        stamp["doc.stamp<br/>Timestamp File"]
    end
    
    subgraph "Output"
        html["html/ Directory<br/>API Reference"]
        latex["latex/ Directory<br/>PDF Generation"]
        tag["pcl.tag<br/>Cross-reference File"]
    end
    
    doxyfile_in --> configure
    variables --> configure
    configure --> doxygen_exe
    headers --> doxygen_exe
    doxy_files --> doxygen_exe
    
    doxygen_exe --> html
    doxygen_exe --> latex
    doxygen_exe --> tag
    doxygen_exe --> stamp
```

Sources: [doc/doxygen/CMakeLists.txt:1-80](), [doc/doxygen/doxyfile.in:1-378]()

## Sphinx Tutorial System

Sphinx generates user-facing tutorials and advanced documentation from reStructuredText (`.rst`) files. The system uses the `sphinx_rtd_theme` for consistent styling and integrates with Doxygen through the `sphinxcontrib.doxylink` extension.

**Sphinx Configuration**

Both tutorial and advanced documentation use similar Sphinx configurations:

| Setting | Value | Purpose |
|---------|-------|---------|
| `extensions` | `['sphinx.ext.imgmath', 'sphinxcontrib.doxylink']` | Enable math and Doxygen linking |
| `source_suffix` | `.rst` | File extension for sources |
| `master_doc` | `index` | Root document |
| `html_theme` | `sphinx_rtd_theme` | Read the Docs theme |
| `html_show_sourcelink` | `False` | Hide RST source links |
| `doxylink` | `{'pcl': ('../../../s/doc/doxygen/pcl.tag', 'https://pointclouds.org/documentation/')}` | Link to Doxygen API |

Sources: [doc/tutorials/content/conf.py:1-132](), [doc/advanced/content/conf.py:1-130]()

**Sphinx to Doxygen Cross-Referencing**

The `doxylink` extension enables tutorials to link directly to API documentation using the `pcl.tag` file generated by Doxygen. This creates a seamless experience where narrative documentation can reference specific classes, functions, and types.

```mermaid
flowchart LR
    subgraph "Sphinx Documentation"
        rst["Tutorial RST Files"]
        doxylink_ext["sphinxcontrib.doxylink<br/>Extension"]
    end
    
    subgraph "Doxygen Output"
        pcl_tag["pcl.tag<br/>Tag File"]
        api_docs["API Documentation<br/>HTML Files"]
    end
    
    subgraph "Generated Links"
        tutorial_html["Tutorial HTML<br/>with API Links"]
    end
    
    pcl_tag --> doxylink_ext
    rst --> doxylink_ext
    doxylink_ext --> tutorial_html
    tutorial_html -.->|hyperlinks| api_docs
```

Sources: [doc/tutorials/content/conf.py:130-132](), [doc/advanced/content/conf.py:128-130]()

**Tutorial Build Process**

```mermaid
flowchart TB
    subgraph "Tutorial Sources"
        index_rst["index.rst<br/>Tutorial Index"]
        tutorial_rst["Individual Tutorial .rst Files"]
        images["images/<br/>Tutorial Images"]
        sources["sources/<br/>C++ Example Code"]
    end
    
    subgraph "Sphinx Build"
        sphinx_exe["sphinx-build<br/>-b html"]
        cache["_doctrees/<br/>Doctree Cache"]
        conf["conf.py<br/>Configuration"]
    end
    
    subgraph "CMake Targets"
        tutorials_target["tutorials (ALL)<br/>CMake Target"]
        doc_dep["Depends on: doc"]
    end
    
    subgraph "Output"
        html_output["html/<br/>Tutorial HTML"]
        sources_install["sources/<br/>Installed Examples"]
    end
    
    index_rst --> sphinx_exe
    tutorial_rst --> sphinx_exe
    images --> sphinx_exe
    conf --> sphinx_exe
    
    sphinx_exe --> cache
    sphinx_exe --> html_output
    
    tutorials_target --> sphinx_exe
    doc_dep -.-> tutorials_target
    
    sources --> sources_install
```

Sources: [doc/tutorials/CMakeLists.txt:1-20](), [doc/tutorials/content/conf.py:1-132]()

## CMake Build Integration

The documentation build process is integrated into the main PCL CMake build system through `doc/CMakeLists.txt`. The build is controlled by the `WITH_DOCS` option.

**Documentation Build Hierarchy**

```mermaid
flowchart TD
    subgraph "Top-Level"
        root_cmake["PCL Root CMakeLists.txt"]
        with_docs["WITH_DOCS Option"]
    end
    
    subgraph "doc/CMakeLists.txt"
        doc_cmake["doc/CMakeLists.txt"]
        with_tutorials["WITH_TUTORIALS Option"]
        find_sphinx["find_package(Sphinx)"]
    end
    
    subgraph "Subdirectories"
        doxygen_dir["doc/doxygen/<br/>Doxygen Build"]
        tutorials_dir["doc/tutorials/<br/>Sphinx Tutorials"]
        advanced_dir["doc/advanced/<br/>Sphinx Advanced"]
    end
    
    subgraph "Build Targets"
        doc_target["doc (ALL)<br/>Doxygen Target"]
        tutorials_target["tutorials (ALL)<br/>Sphinx Target"]
        advanced_target["advanced (ALL)<br/>Sphinx Target"]
    end
    
    root_cmake --> with_docs
    with_docs --> doc_cmake
    doc_cmake --> with_tutorials
    doc_cmake --> find_sphinx
    
    doc_cmake --> doxygen_dir
    doc_cmake --> tutorials_dir
    doc_cmake --> advanced_dir
    
    doxygen_dir --> doc_target
    tutorials_dir --> tutorials_target
    advanced_dir --> advanced_target
    
    doc_target -.->|dependency| tutorials_target
    doc_target -.->|dependency| advanced_target
```

Sources: [doc/CMakeLists.txt:1-15](), [doc/doxygen/CMakeLists.txt:1-80](), [doc/tutorials/CMakeLists.txt:1-20](), [doc/advanced/CMakeLists.txt:1-20]()

**CMake Build Logic**

The documentation system uses CMake's dependency mechanism to ensure proper build order:

1. **Doxygen First**: The `doc` target must complete before Sphinx targets, generating `pcl.tag` for cross-referencing
2. **Parallel Sphinx**: Tutorial and advanced documentation can build in parallel after Doxygen
3. **Conditional Build**: Sphinx documentation only builds if `WITH_TUTORIALS` is enabled and Sphinx is found

Key CMake code patterns:

```cmake
# Check for Doxygen
find_package(Doxygen REQUIRED)

# Custom command with stamp file
add_custom_command(
    OUTPUT ${STAMP_FILE}
    COMMAND "${DOXYGEN_EXECUTABLE}" "${doxyfile}"
    COMMAND ${CMAKE_COMMAND} -E touch ${STAMP_FILE}
    DEPENDS "${doxyfile}"
)

# Create target that depends on stamp
add_custom_target(doc ALL DEPENDS ${STAMP_FILE})

# Sphinx targets depend on Doxygen
add_dependencies(tutorials doc)
add_dependencies(advanced doc)
```

Sources: [doc/doxygen/CMakeLists.txt:45-62](), [doc/tutorials/CMakeLists.txt:5-12](), [doc/advanced/CMakeLists.txt:5-12]()

## Documentation Installation

The generated documentation is installed as part of the PCL installation process. The installation targets vary based on the documentation format.

**Installation Paths**

| Documentation Type | Source Directory | Install Destination |
|-------------------|------------------|---------------------|
| Doxygen HTML | `doc/doxygen/html/` | `${DOC_INSTALL_DIR}/html/` |
| Doxygen CHM (Windows) | `doc/doxygen/html/*.chm` | `${DOC_INSTALL_DIR}/` |
| Tutorial HTML | `doc/tutorials/html/` | `${DOC_INSTALL_DIR}/tutorials/html/` |
| Tutorial Sources | `doc/tutorials/content/sources/` | `${DOC_INSTALL_DIR}/tutorials/sources/` |
| Advanced HTML | `doc/advanced/html/` | `${DOC_INSTALL_DIR}/advanced/html/` |
| Advanced Files | `doc/advanced/content/files/` | `${DOC_INSTALL_DIR}/advanced/files/` |

Sources: [doc/doxygen/CMakeLists.txt:63-79](), [doc/tutorials/CMakeLists.txt:14-19](), [doc/advanced/CMakeLists.txt:14-19]()

**Uninstall Process**

The documentation system includes special handling in the uninstall script to remove documentation directories:

```cmake
# Remove documentation directory during uninstall
if(@WITH_DOCS@)
  message(STATUS "Uninstalling \"@CMAKE_INSTALL_PREFIX@/@DOC_INSTALL_DIR@\"")
  if(EXISTS "@CMAKE_INSTALL_PREFIX@/@DOC_INSTALL_DIR@")
    exec_program("@CMAKE_COMMAND@"
                 ARGS "-E remove_directory \"@CMAKE_INSTALL_PREFIX@/@DOC_INSTALL_DIR@\""
                 OUTPUT_VARIABLE rm_out RETURN_VALUE rm_retval)
  endif()
endif()
```

Sources: [cmake/uninstall_target.cmake.in:53-66]()

## Documentation Workflow Summary

The complete documentation generation workflow coordinates multiple tools and processes:

**End-to-End Documentation Generation**

```mermaid
flowchart TB
    subgraph "Developer Actions"
        write_code["Write C++ Code<br/>with Doxygen Comments"]
        write_rst["Write Tutorial RST Files"]
        commit["Commit to Repository"]
    end
    
    subgraph "CI/CD Build"
        cmake_config["CMake Configuration<br/>-DWITH_DOCS=ON"]
        make_doc["make doc<br/>(Doxygen)"]
        make_tutorials["make tutorials<br/>(Sphinx)"]
        make_advanced["make advanced<br/>(Sphinx)"]
    end
    
    subgraph "Generated Artifacts"
        api_ref["API Reference HTML"]
        tutorial_pages["Tutorial HTML Pages"]
        advanced_pages["Advanced Documentation"]
        tag_file["pcl.tag<br/>Cross-reference"]
    end
    
    subgraph "Deployment"
        install["make install"]
        deploy_web["Deploy to pointclouds.org"]
    end
    
    write_code --> commit
    write_rst --> commit
    commit --> cmake_config
    
    cmake_config --> make_doc
    make_doc --> api_ref
    make_doc --> tag_file
    
    tag_file --> make_tutorials
    tag_file --> make_advanced
    
    cmake_config --> make_tutorials
    cmake_config --> make_advanced
    
    make_tutorials --> tutorial_pages
    make_advanced --> advanced_pages
    
    api_ref --> install
    tutorial_pages --> install
    advanced_pages --> install
    
    install --> deploy_web
```

Sources: [doc/CMakeLists.txt:1-15](), [doc/doxygen/CMakeLists.txt:1-80](), [doc/tutorials/CMakeLists.txt:1-20]()

**Key Documentation Files**

| File Path | Purpose |
|-----------|---------|
| `doc/doxygen/doxyfile.in` | Doxygen configuration template |
| `doc/doxygen/doxygen_layout.xml` | Custom Doxygen HTML layout |
| `doc/tutorials/content/conf.py` | Sphinx configuration for tutorials |
| `doc/tutorials/content/index.rst` | Tutorial table of contents |
| `doc/advanced/content/conf.py` | Sphinx configuration for advanced docs |
| `doc/CMakeLists.txt` | Top-level documentation build script |

Sources: [doc/doxygen/doxyfile.in:1-378](), [doc/doxygen/doxygen_layout.xml:1-184](), [doc/tutorials/content/conf.py:1-132](), [doc/tutorials/content/index.rst:1-100](), [doc/advanced/content/conf.py:1-130](), [doc/CMakeLists.txt:1-15]()

## Doxygen Layout Customization

PCL uses a custom Doxygen layout defined in `doxygen_layout.xml` to control the structure and appearance of the generated API documentation. This layout file specifies which tabs appear in the navigation, what sections are shown for each documentation type, and their ordering.

**Navigation Tabs Configuration**

```xml
<navindex>
  <tab type="mainpage" visible="yes" title=""/>
  <tab type="pages" visible="yes" title=""/>
  <tab type="modules" visible="yes" title=""/>
  <tab type="namespaces" visible="yes" title="">
    <tab type="namespaces" visible="yes" title=""/>
    <tab type="namespacemembers" visible="yes" title=""/>
  </tab>
  <tab type="classes" visible="yes" title="">
    <tab type="classes" visible="yes" title=""/>
    <tab type="classindex" visible="$ALPHABETICAL_INDEX" title=""/> 
    <tab type="hierarchy" visible="yes" title=""/>
    <tab type="classmembers" visible="yes" title=""/>
  </tab>
  <tab type="files" visible="no" title=""/>
  <tab type="examples" visible="no" title=""/>  
</navindex>
```

The layout disables the "Files" tab to focus on classes and namespaces rather than file structure, and hides "Examples" since those are covered in Sphinx tutorials.

Sources: [doc/doxygen/doxygen_layout.xml:1-184]()

## Recommended Learning Path

For new PCL users, we recommend following the tutorials in this order:

1. **Basic Usage**
   - PCL Functionality Walkthrough
   - Basic Structures
   - Using PCL in your own project

2. **I/O and Visualization**
   - PCD File Format
   - Reading and Writing Point Clouds
   - Visualizing Point Clouds

3. **Filtering and Processing**
   - PassThrough Filter
   - VoxelGrid Downsampling
   - Statistical Outlier Removal

4. **Feature Extraction**
   - Normal Estimation
   - FPFH Features
   - Keypoint Extraction

5. **Applications**
   - Registration using ICP
   - Segmentation techniques
   - Surface reconstruction

Advanced users can explore more specialized tutorials based on their specific application requirements.

Sources: [doc/tutorials/content/index.rst:1-1285]()

---

