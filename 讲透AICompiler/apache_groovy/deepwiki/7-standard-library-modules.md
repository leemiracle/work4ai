<!-- source: DeepWiki mcp.deepwiki.com · repo apache/groovy · page 7 Standard Library Modules · fetched 2026-11-17 -->

# Standard Library Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/runtime/GroovyCategorySupport.java](src/main/java/org/codehaus/groovy/runtime/GroovyCategorySupport.java)
- [subprojects/groovy-ant/build.gradle](subprojects/groovy-ant/build.gradle)
- [subprojects/groovy-astbuilder/build.gradle](subprojects/groovy-astbuilder/build.gradle)
- [subprojects/groovy-cli-commons/build.gradle](subprojects/groovy-cli-commons/build.gradle)
- [subprojects/groovy-cli-picocli/build.gradle](subprojects/groovy-cli-picocli/build.gradle)
- [subprojects/groovy-console/build.gradle](subprojects/groovy-console/build.gradle)
- [subprojects/groovy-contracts/build.gradle](subprojects/groovy-contracts/build.gradle)
- [subprojects/groovy-docgenerator/build.gradle](subprojects/groovy-docgenerator/build.gradle)
- [subprojects/groovy-groovydoc/build.gradle](subprojects/groovy-groovydoc/build.gradle)
- [subprojects/groovy-groovysh/build.gradle](subprojects/groovy-groovysh/build.gradle)
- [subprojects/groovy-jmx/build.gradle](subprojects/groovy-jmx/build.gradle)
- [subprojects/groovy-json/build.gradle](subprojects/groovy-json/build.gradle)
- [subprojects/groovy-jsr223/build.gradle](subprojects/groovy-jsr223/build.gradle)
- [subprojects/groovy-nio/build.gradle](subprojects/groovy-nio/build.gradle)
- [subprojects/groovy-servlet/build.gradle](subprojects/groovy-servlet/build.gradle)
- [subprojects/groovy-sql/build.gradle](subprojects/groovy-sql/build.gradle)
- [subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy](subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy)
- [subprojects/groovy-swing/build.gradle](subprojects/groovy-swing/build.gradle)
- [subprojects/groovy-templates/build.gradle](subprojects/groovy-templates/build.gradle)
- [subprojects/groovy-test/build.gradle](subprojects/groovy-test/build.gradle)
- [subprojects/groovy-testng/build.gradle](subprojects/groovy-testng/build.gradle)
- [subprojects/groovy-typecheckers/build.gradle](subprojects/groovy-typecheckers/build.gradle)
- [subprojects/groovy-xml/build.gradle](subprojects/groovy-xml/build.gradle)
- [subprojects/groovy-xml/src/main/java/groovy/xml/DOMBuilder.java](subprojects/groovy-xml/src/main/java/groovy/xml/DOMBuilder.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java](subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilderHelper.java](subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilderHelper.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/SerializeOptions.java](subprojects/groovy-xml/src/main/java/groovy/xml/SerializeOptions.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java](subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java)
- [subprojects/groovy-xml/src/main/java/org/apache/groovy/xml/tools/DomToGroovy.java](subprojects/groovy-xml/src/main/java/org/apache/groovy/xml/tools/DomToGroovy.java)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/BuilderTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/BuilderTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/GpathSyntaxTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/GpathSyntaxTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderIllegalCharactersSpec.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderIllegalCharactersSpec.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/MixedMarkupTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/MixedMarkupTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/TraversalTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/TraversalTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlSecurityTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlSecurityTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMCategoryTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMCategoryTest.groovy)

</details>



The Groovy standard library is organized into a modular architecture where specific functionalities (JSON, XML, SQL, etc.) are isolated into subprojects. This design allows users to include only the necessary components in their runtime environment, reducing the footprint of the application. These modules leverage Groovy's dynamic and static features to provide idiomatic APIs, such as builders for generation and "slurpers" for parsing.

### Modular Architecture

Groovy's build system defines these modules as separate Gradle subprojects [subprojects/groovy-json/build.gradle:19-21](). Most modules depend on the `rootProject` (the Groovy core) to utilize fundamental types like `Closure`, `Writable`, and `GroovyObjectSupport` [subprojects/groovy-sql/build.gradle:24-24](), [subprojects/groovy-templates/build.gradle:24-24]().

#### Module Relationships and Dependencies
The following diagram illustrates how standard library modules relate to the core and to each other.

**Standard Library Dependency Map**
```mermaid
graph TD
    subgraph "Core Space"
        CORE["groovy-core (rootProject)"]
    end

    subgraph "Data Format Modules"
        JSON["groovy-json"]
        XML["groovy-xml"]
        DATA_OTHER["groovy-yaml / groovy-toml / groovy-csv"]
    end

    subgraph "Infrastructure Modules"
        SQL["groovy-sql"]
        TEMPLATES["groovy-templates"]
        SERVLET["groovy-servlet"]
        NIO["groovy-nio"]
    end

    JSON --> CORE
    XML --> CORE
    SQL --> CORE
    TEMPLATES --> XML
    SERVLET --> XML
    SERVLET --> TEMPLATES
    NIO --> CORE
```
**Sources:** [subprojects/groovy-json/build.gradle:24-24](), [subprojects/groovy-xml/build.gradle:24-24](), [subprojects/groovy-templates/build.gradle:25-25](), [subprojects/groovy-servlet/build.gradle:31-34](), [subprojects/groovy-sql/build.gradle:24-24]().

---

### JSON Support (groovy-json)
The `groovy-json` module provides high-performance JSON parsing and generation. It features `JsonSlurper` for converting JSON strings into Groovy object maps and `JsonBuilder` for creating JSON using a DSL.
*   **Key Entities:** `JsonSlurper`, `JsonBuilder`, `JsonOutput`.
*   **Details:** For details, see [JSON Support (groovy-json)](#7.1).

**Sources:** [subprojects/groovy-json/build.gradle:24-24]().

### XML Support (groovy-xml)
The `groovy-xml` module enables processing of XML documents. It includes `XmlSlurper` for lazy GPath-based navigation and `XmlParser` for eager DOM-like tree processing. Writing XML is handled via `MarkupBuilder`.
*   **Key Entities:** `XmlSlurper` [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:114-114](), `MarkupBuilder`, `DOMCategory`.
*   **Details:** For details, see [XML Support (groovy-xml)](#7.2).

**Sources:** [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:55-113](), [subprojects/groovy-xml/build.gradle:54-58]().

### SQL Support (groovy-sql)
The `groovy-sql` module provides a higher-level abstraction over JDBC. The primary entry point is the `Sql` class, which simplifies resource management and provides closure-based iteration over result sets.
*   **Key Entities:** `groovy.sql.Sql`, `DataSet`, `GroovyRowResult`.
*   **Details:** For details, see [SQL Support (groovy-sql)](#7.3).

**Sources:** [subprojects/groovy-sql/build.gradle:48-52](), [subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy:1-5]().

### Template Engines (groovy-templates)
Groovy provides several template engines for generating text-based formats (HTML, source code, etc.). These range from simple `GString` based templates to the `MarkupTemplateEngine`, which supports static type checking and high-performance rendering.
*   **Key Entities:** `SimpleTemplateEngine`, `MarkupTemplateEngine`, `Template`.
*   **Details:** For details, see [Template Engines (groovy-templates)](#7.4).

**Sources:** [subprojects/groovy-templates/build.gradle:24-25](), [subprojects/groovy-servlet/build.gradle:34-34]().

### Data Format Modules (YAML, TOML, CSV)
Beyond JSON and XML, Groovy supports modern data formats through dedicated modules. These follow the "Slurper/Builder" pattern consistent with the rest of the library.
*   **Key Entities:** `YamlSlurper`, `TomlBuilder`, `CsvSlurper`.
*   **Details:** For details, see [Data Format Modules (YAML, TOML, CSV)](#7.5).

**Sources:** [subprojects/groovy-groovysh/build.gradle:37-38]().

---

### Module Implementation Pattern

Most standard library modules extend the Groovy runtime via **Extension Modules**. This allows the library to add methods to existing classes (like `java.nio.file.Path` or `java.sql.ResultSet`) without modifying their source.

**Extension Registration Logic**
```mermaid
classDiagram
    class "ExtensionModule" {
        +String moduleName
        +String moduleVersion
        +List extensionClasses
    }
    class "SqlExtensions" {
        <<Extension>>
        +execute(Connection, String)
        +eachRow(DataSource, String, Closure)
    }
    class "NioExtensions" {
        <<Extension>>
        +size(Path)
        +eachLine(Path, Closure)
    }
    class "XmlExtensions" {
        <<Extension>>
        +serialize(Element)
    }

    ExtensionModule <|-- "groovy-sql"
    ExtensionModule <|-- "groovy-nio"
    ExtensionModule <|-- "groovy-xml"

    "groovy-sql" ..> "SqlExtensions" : registers
    "groovy-nio" ..> "NioExtensions" : registers
    "groovy-xml" ..> "XmlExtensions" : registers
```
**Sources:** [subprojects/groovy-sql/build.gradle:49-51](), [subprojects/groovy-nio/build.gradle:33-35](), [subprojects/groovy-xml/build.gradle:55-57]().

### Other Notable Modules
*   **groovy-ant:** Integration with Apache Ant, providing the `AntBuilder` for executing Ant tasks within scripts [subprojects/groovy-ant/build.gradle:38-40]().
*   **groovy-swing:** DSL for building Java Swing GUIs using `SwingBuilder` [subprojects/groovy-console/build.gradle:25-25]().
*   **groovy-servlet:** Utilities for writing web servlets using Groovy, including `TemplateServlet` [subprojects/groovy-servlet/build.gradle:34-34]().
*   **groovy-nio:** Extension methods for Java's NIO.2 Path API [subprojects/groovy-nio/build.gradle:34-34]().

**Sources:** [subprojects/groovy-ant/build.gradle:37-50](), [subprojects/groovy-console/build.gradle:25-25](), [subprojects/groovy-servlet/build.gradle:26-34](), [subprojects/groovy-nio/build.gradle:24-36]().

---

