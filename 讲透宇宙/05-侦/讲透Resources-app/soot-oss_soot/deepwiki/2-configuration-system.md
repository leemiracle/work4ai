<!-- source: DeepWiki mcp.deepwiki.com · repo soot-oss/soot · page 2 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/soot_options.htm](doc/soot_options.htm)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java)
- [src/main/generated/options/soot/AntTask.java](src/main/generated/options/soot/AntTask.java)
- [src/main/generated/options/soot/options/AETOptions.java](src/main/generated/options/soot/options/AETOptions.java)
- [src/main/generated/options/soot/options/CGGOptions.java](src/main/generated/options/soot/options/CGGOptions.java)
- [src/main/generated/options/soot/options/Options.java](src/main/generated/options/soot/options/Options.java)
- [src/main/generated/options/soot/options/ShimpleOptions.java](src/main/generated/options/soot/options/ShimpleOptions.java)
- [src/main/xml/options/soot_options.xml](src/main/xml/options/soot_options.xml)

</details>



## Purpose and Scope

The Configuration System is Soot's infrastructure for managing all command-line options, phase-specific settings, and runtime configuration. It uses an XML-driven code generation approach to maintain consistency across multiple interfaces (command-line, Eclipse plugin, Ant tasks) from a single source of truth. This document covers the architecture, code generation process, option types, and runtime access patterns.

For information about the transformation pipeline that consumes these options, see [PackManager and Transformation Pipeline](#3.5). For details on how options control call graph construction, see [Call Graph Construction](#4.1).

## Architecture Overview

Soot's configuration system is based on a unique design where all option definitions live in a single XML file, and XSLT transformations generate multiple interfaces and documentation from this source. This ensures that command-line parsing, Eclipse GUI, Ant integration, and HTML documentation remain synchronized automatically.

**Configuration System Architecture**

```mermaid
graph TB
    XML["soot_options.xml<br/>Single Source of Truth"]
    XSLT["make-soot-options.xsl<br/>XSLT Processor"]
    
    Options["Options.java<br/>CLI Parser"]
    AntTask["AntTask.java<br/>Ant Integration"]
    PhaseDialog["PhaseOptionsDialog.java<br/>Eclipse GUI"]
    HTMLDoc["soot_options.htm<br/>Documentation"]
    PhaseClasses["Phase-Specific Classes<br/>ShimpleOptions.java<br/>SparkOptions.java<br/>CGOptions.java"]
    
    Singleton["Options.v()<br/>Global Singleton"]
    PhaseOpts["PhaseOptions Map<br/>phase → {opt: val}"]
    
    CLI["Command Line"]
    Eclipse["Eclipse Plugin"]
    Ant["Ant Build"]
    API["Programmatic API"]
    
    Consumers["Consumers<br/>PackManager<br/>Scene<br/>Transformers<br/>CallGraphBuilder"]
    
    XML --> XSLT
    XSLT --> Options
    XSLT --> AntTask
    XSLT --> PhaseDialog
    XSLT --> HTMLDoc
    XSLT --> PhaseClasses
    
    Options --> Singleton
    AntTask --> Singleton
    PhaseDialog --> Singleton
    
    Singleton --> PhaseOpts
    
    CLI --> Options
    Eclipse --> PhaseDialog
    Ant --> AntTask
    API --> Singleton
    
    Singleton --> Consumers
    PhaseOpts --> Consumers
```

Sources: [src/main/xml/options/soot_options.xml:1-10](), [src/main/generated/options/soot/options/Options.java:25-43](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19-33](), [src/main/generated/options/soot/AntTask.java:25-37]()

## XML Schema and Source Structure

The `soot_options.xml` file defines all options using a structured schema with different option types. The XML is organized into sections for different categories of options and a separate section for phase options.

**Option Types in XML**

| Option Type | XML Tag | Description | Example |
|-------------|---------|-------------|---------|
| Boolean | `<boolopt>` | True/false flags | `-validate`, `-app` |
| String | `<stropt>` | Arbitrary string values | `-cp <path>`, `-d <dir>` |
| Multi-value | `<multiopt>` | One of predefined values | `-src-prec class\|jimple\|apk` |
| Integer | `<intopt>` | Integer numeric values | `-android-api-version <num>` |
| List | `<listopt>` | Repeated string values | `-process-dir <dir1> -process-dir <dir2>` |
| Phase | `<phaseopt>` | Phase-specific options | `-p jb enabled:true` |

**XML Structure Example**

```mermaid
graph TB
    Root["&lt;options&gt;"]
    Intro["&lt;intro&gt;<br/>Documentation preamble"]
    
    GeneralSec["&lt;section&gt;<br/>General Options"]
    InputSec["&lt;section&gt;<br/>Input Options"]
    OutputSec["&lt;section&gt;<br/>Output Options"]
    
    HelpOpt["&lt;boolopt&gt;<br/>name: Help<br/>alias: h, help"]
    CPOpt["&lt;stropt&gt;<br/>name: Soot Classpath<br/>alias: cp, soot-classpath"]
    SrcPrecOpt["&lt;multiopt&gt;<br/>name: Source Precedence<br/>values: class, jimple, apk"]
    
    PhaseIntro["&lt;phaseintro&gt;<br/>Phase documentation"]
    JBPack["&lt;pack&gt;<br/>name: jb<br/>Jimple Body Creation"]
    JBPhases["&lt;phase&gt; elements<br/>jb.dtr, jb.ese, etc."]
    
    Root --> Intro
    Root --> GeneralSec
    Root --> InputSec
    Root --> OutputSec
    Root --> PhaseIntro
    Root --> JBPack
    
    GeneralSec --> HelpOpt
    InputSec --> CPOpt
    InputSec --> SrcPrecOpt
    JBPack --> JBPhases
```

Sources: [src/main/xml/options/soot_options.xml:1-118](), [src/main/xml/options/soot_options.xml:221-410]()

Each option definition in the XML includes:
- **Name**: Full descriptive name
- **Aliases**: Short command-line flags
- **Description**: `<short_desc>` and `<long_desc>` for documentation
- **Default value**: For options with defaults
- **Allowed values**: For multi-value options

Sources: [src/main/xml/options/soot_options.xml:223-231](), [src/main/xml/options/soot_options.xml:414-454]()

## Code Generation Process

The XSLT stylesheet `make-soot-options.xsl` transforms the XML into multiple Java classes and HTML documentation. Each generated file has a comment indicating it is auto-generated and should not be manually edited.

**Generated Artifacts**

```mermaid
graph LR
    XML["soot_options.xml"]
    XSLT["XSLT Transform<br/>make-soot-options.xsl"]
    
    Options["Options.java<br/>Command-line parser<br/>Field declarations<br/>parse() method"]
    
    OptionsBase["OptionsBase.java<br/>Field storage<br/>Getters/setters"]
    
    AntTask["AntTask.java<br/>Ant task properties<br/>execute() method"]
    
    PhaseDialog["PhaseOptionsDialog.java<br/>SWT widgets<br/>Dialog layout<br/>Event handlers"]
    
    PhaseClasses["Phase Option Classes<br/>ShimpleOptions.java<br/>SparkOptions.java<br/>CGOptions.java"]
    
    HTMLDoc["soot_options.htm<br/>HTML documentation<br/>Tables and examples"]
    
    XML --> XSLT
    XSLT --> Options
    XSLT --> OptionsBase
    XSLT --> AntTask
    XSLT --> PhaseDialog
    XSLT --> PhaseClasses
    XSLT --> HTMLDoc
```

Sources: [src/main/generated/options/soot/options/Options.java:25](), [src/main/generated/options/soot/AntTask.java:25](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19]()

### Generated Options.java Structure

The `Options.java` class contains:

1. **Constants for multi-value options**: Integer constants representing each allowed value
   ```java
   public static final int src_prec_class = 1;
   public static final int src_prec_jimple = 3;
   public static final int src_prec_apk = 4;
   ```

2. **Singleton accessor**: Returns the global Options instance
   ```java
   public static Options v() {
       return G.v().soot_options_Options();
   }
   ```

3. **Parse method**: Processes command-line arguments, handling option aliases and validation

Sources: [src/main/generated/options/soot/options/Options.java:36-43](), [src/main/generated/options/soot/options/Options.java:45-122](), [src/main/generated/options/soot/options/Options.java:125-463]()

### Generated PhaseOptionsDialog.java Structure

The Eclipse plugin dialog is generated with:

1. **Widget creation methods**: One method per phase/section creating SWT UI components
2. **Enable group management**: Tracks dependencies between phase options
3. **Radio group initialization**: For mutually exclusive options (e.g., call graph algorithms)
4. **Event handlers**: Selection listeners for checkbox/radio interactions

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:54-171](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:173-201](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:203-647]()

## Option Categories

Soot options are organized into nine main sections, each addressing different aspects of Soot's operation.

**Main Option Sections**

| Section | Purpose | Key Options |
|---------|---------|-------------|
| General Options | Basic operational flags | `-help`, `-verbose`, `-app`, `-whole-program`, `-validate` |
| Input Options | Classpath and source location | `-cp`, `-soot-modulepath`, `-process-dir`, `-src-prec` |
| Output Options | Output format and location | `-d`, `-f`, `-output-format`, `-xml-attributes` |
| Processing Options | Analysis and transformation control | `-optimize`, `-whole-optimize`, `-via-shimple` |
| Application Mode | Application vs library class designation | `-include`, `-exclude`, `-dynamic-class` |
| Input Attribute | Bytecode attribute handling | `-keep-line-number`, `-keep-offset` |
| Output Attribute | Output attribute generation | `-write-local-annotations` |
| Annotation Options | Enable annotation passes | `-annot-purity`, `-annot-nullpointer` |
| Miscellaneous | Timing and debugging | `-time`, `-subtract-gc` |

Sources: [doc/soot_options.htm:446-526](), [doc/soot_options.htm:527-691](), [doc/soot_options.htm:692-1041]()

### Common Options Examples

**Input Options**:
- `-cp <path>`: Set classpath for finding classes
- `-process-dir <dir>`: Process all classes in directory
- `-src-prec class|jimple|apk`: Set source file precedence

**Output Options**:
- `-d <dir>`: Output directory
- `-f jimple|class|dex`: Output format
- `-output-jar`: Package output in JAR

**Mode Options**:
- `-app`: Application mode (analyze all referenced classes)
- `-w`: Whole-program mode (build call graph)
- `-validate`: Enable internal validation

Sources: [src/main/generated/options/soot/options/Options.java:226-242](), [src/main/generated/options/soot/options/Options.java:393-463](), [src/main/generated/options/soot/options/Options.java:527-541]()

## Phase Option System

Phase options provide fine-grained control over individual transformation passes. The syntax is `-p <phase> <option>:<value>`, where multiple option-value pairs can be comma-separated.

**Phase Option Syntax Examples**

```bash
# Enable original names in Jimple body creation
java -jar soot.jar -p jb use-original-names:true MyClass

# Configure Spark points-to analysis
java -jar soot.jar -p cg.spark verbose:true,on-fly-cg:true MyClass

# Multiple phases
java -jar soot.jar -p jb enabled:true -p jop enabled:true MyClass

# Comma-separated options
java -jar soot.jar -p wjop.si enabled:true,max-inlinee-size:5000 MyClass
```

Sources: [doc/soot_options.htm:119-150](), [src/main/xml/options/soot_options.xml:119-180]()

### Hierarchical Phase Structure

Soot's transformation pipeline is organized into packs (phases) and sub-phases. Each pack represents a collection of related transformations executed in sequence.

**Pack and Phase Hierarchy**

```mermaid
graph TB
    subgraph "Body Creation Packs"
        jb["jb<br/>Jimple Body Creation"]
        jb_dtr["jb.dtr<br/>Duplicate Trap Remover"]
        jb_tr["jb.tr<br/>Type Resolver"]
        jb_cp["jb.cp<br/>Copy Propagator"]
        jb_dae["jb.dae<br/>Dead Assignment Eliminator"]
        
        jb --> jb_dtr
        jb --> jb_tr
        jb --> jb_cp
        jb --> jb_dae
    end
    
    subgraph "Whole-Program Packs"
        cg["cg<br/>Call Graph Constructor"]
        cg_cha["cg.cha<br/>Class Hierarchy Analysis"]
        cg_spark["cg.spark<br/>Spark Points-to Analysis"]
        cg_paddle["cg.paddle<br/>Paddle Analysis"]
        
        wjtp["wjtp<br/>Whole Jimple Transform"]
        wjop["wjop<br/>Whole Jimple Optimize"]
        wjop_smb["wjop.smb<br/>Static Method Binder"]
        wjop_si["wjop.si<br/>Static Inliner"]
        
        cg --> cg_cha
        cg --> cg_spark
        cg --> cg_paddle
        
        wjop --> wjop_smb
        wjop --> wjop_si
    end
    
    subgraph "Intraprocedural Packs"
        jop["jop<br/>Jimple Optimization"]
        jop_cse["jop.cse<br/>Common Subexpression Elim"]
        jop_cp["jop.cp<br/>Copy Propagator"]
        jop_dae["jop.dae<br/>Dead Assignment Elim"]
        
        jap["jap<br/>Jimple Annotation"]
        jap_npc["jap.npc<br/>Null Pointer Checker"]
        jap_abc["jap.abc<br/>Array Bounds Checker"]
        
        jop --> jop_cse
        jop --> jop_cp
        jop --> jop_dae
        
        jap --> jap_npc
        jap --> jap_abc
    end
```

Sources: [doc/soot_options.htm:29-66](), [doc/soot_options.htm:105-151](), [doc/soot_options.htm:164-230]()

### Phase-Specific Option Classes

For major phases with complex options (like Spark and Shimple), Soot generates dedicated option classes that provide typed access to phase options.

**SparkOptions.java Example**

The `SparkOptions` class provides typed accessors for Spark's 40+ configuration options:

- `vta()`: Variable Type Analysis mode (boolean)
- `rta()`: Rapid Type Analysis mode (boolean)
- `on_fly_cg()`: Build call graph on-the-fly (boolean)
- `set_impl()`: Points-to set implementation (multi-value: hash, hybrid, array, etc.)
- `propagator()`: Propagation algorithm (multi-value: iter, worklist, cycle, merge, etc.)

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:29-93](), [src/main/generated/options/soot/options/CGGOptions.java:29-53](), [src/main/generated/options/soot/options/AETOptions.java:29-65]()

### Universal Phase Options

Every phase and sub-phase accepts the `enabled` option to control execution:

```bash
# Disable type resolution in Jimple body creation
java -jar soot.jar -p jb.tr enabled:false MyClass

# Explicitly enable a phase (implicitly enabled when any option is set)
java -jar soot.jar -p jop enabled:true MyClass

# Shorthand: "on" and "off" aliases
java -jar soot.jar -p jop on MyClass
java -jar soot.jar -p jb.tr off MyClass
```

Sources: [src/main/xml/options/soot_options.xml:182-188]()

## Runtime Configuration Access

At runtime, all configuration is accessed through the `Options` singleton. The singleton is initialized when Soot starts and populated by parsing command-line arguments or programmatic API calls.

**Runtime Access Pattern**

```mermaid
graph TB
    Input["Configuration Input<br/>CLI args / API calls"]
    
    Parse["Options.parse(String[] argv)<br/>Processes arguments"]
    
    Singleton["Options.v()<br/>G.v().soot_options_Options()"]
    
    Fields["Option Fields<br/>soot_classpath<br/>output_dir<br/>output_format<br/>app, whole_program"]
    
    PhaseMap["Phase Option Storage<br/>Map&lt;String, Map&lt;String, String&gt;&gt;<br/>pack.phase → {opt: val}"]
    
    Consumers["Consumers"]
    Scene["Scene<br/>uses classpath, app mode"]
    PackMgr["PackManager<br/>uses phase options"]
    Transform["Individual Transforms<br/>query phase options"]
    
    Input --> Parse
    Parse --> Singleton
    Singleton --> Fields
    Singleton --> PhaseMap
    
    Fields --> Scene
    PhaseMap --> PackMgr
    PhaseMap --> Transform
    
    Consumers --> Scene
    Consumers --> PackMgr
    Consumers --> Transform
```

Sources: [src/main/generated/options/soot/options/Options.java:36-43](), [src/main/generated/options/soot/options/Options.java:125-131]()

### Accessing Main Options

Main options are stored as fields in `Options` and accessed directly:

```java
// Check if application mode is enabled
if (Options.v().app()) {
    // Process as application class
}

// Get classpath
String classpath = Options.v().soot_classpath();

// Check output format (multi-value option)
int format = Options.v().output_format();
if (format == Options.output_format_jimple) {
    // Output Jimple
}
```

Sources: [src/main/generated/options/soot/options/Options.java:186-189](), [src/main/generated/options/soot/options/Options.java:226-242](), [src/main/generated/options/soot/options/Options.java:543-563]()

### Accessing Phase Options

Phase options are retrieved using `PhaseOptions.getString()` and related methods. Transformations typically receive their options as a `Map<String, String>` parameter:

```java
// In a transformer's internalTransform method
protected void internalTransform(String phaseName, Map<String, String> options) {
    // Boolean option
    boolean enabled = PhaseOptions.getBoolean(options, "enabled");
    
    // String option
    String mode = PhaseOptions.getString(options, "mode");
    
    // Integer option
    int threshold = PhaseOptions.getInt(options, "threshold");
}
```

Type-safe access using generated option classes:

```java
// Access Shimple options type-safely
ShimpleOptions opts = new ShimpleOptions(options);
if (opts.node_elim_opt()) {
    // Apply node elimination optimization
}
boolean useStandardNames = opts.standard_local_names();
```

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:32-91]()

## Integration Interfaces

The configuration system provides four primary interfaces for setting options, all generated from the same XML source to maintain consistency.

### Command-Line Interface

The `Options.java` class parses command-line arguments in `parse(String[] argv)`. It handles:

1. **Option aliases**: Maps short and long forms (e.g., `-h` and `-help`)
2. **Value extraction**: For options requiring arguments
3. **Validation**: Checks for duplicate values and valid multi-value choices
4. **Class names**: Non-option arguments are treated as target classes

**Command-Line Parsing Flow**

```mermaid
graph TB
    Args["String[] argv"]
    Parse["Options.parse(argv)"]
    
    CheckDash["Starts with '-'?"]
    AddClass["Add to classes list"]
    StripDash["Strip leading '-'"]
    
    MatchOpt["Match against<br/>option aliases"]
    
    BoolOpt["Boolean option<br/>Set field = true"]
    
    HasValue["Has next arg?"]
    GetValue["Extract value"]
    ValidateValue["Validate value<br/>(for multi-value opts)"]
    StoreValue["Store in field"]
    
    PhaseOpt["Phase option '-p'<br/>Extract phase and opts"]
    StorePhase["Add to phaseOptions map"]
    
    Args --> Parse
    Parse --> CheckDash
    CheckDash -->|No| AddClass
    CheckDash -->|Yes| StripDash
    StripDash --> MatchOpt
    
    MatchOpt -->|Boolean| BoolOpt
    MatchOpt -->|String/Multi/Int| HasValue
    MatchOpt -->|Phase '-p'| PhaseOpt
    
    HasValue --> GetValue
    GetValue --> ValidateValue
    ValidateValue --> StoreValue
    
    PhaseOpt --> StorePhase
```

Sources: [src/main/generated/options/soot/options/Options.java:125-147](), [src/main/generated/options/soot/options/Options.java:144-168](), [src/main/generated/options/soot/options/Options.java:226-242](), [src/main/generated/options/soot/options/Options.java:393-463]()

### Eclipse Plugin Interface

The `PhaseOptionsDialog` class creates an interactive GUI dialog in Eclipse with:

1. **Tree navigation**: Hierarchical view of option sections and phases
2. **Widget-based input**: Checkboxes for booleans, text fields for strings, combo boxes for multi-values
3. **Enable groups**: Automatically enable/disable dependent options
4. **Radio groups**: For mutually exclusive choices (e.g., call graph algorithms)

The dialog is generated with hundreds of widget creation methods like:

```java
protected void initializePageContainer() {
    Composite General_OptionsChild = General_OptionsCreate(getPageContainer());
    Composite Input_OptionsChild = Input_OptionsCreate(getPageContainer());
    Composite jbChild = jbCreate(getPageContainer());
    Composite cgChild = cgCreate(getPageContainer());
    // ... many more composites for each section
    
    addOtherPages(getPageContainer());
    initializeRadioGroups();
    initializeEnableGroups();
}
```

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:44-171](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:173-201](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:203-647]()

### Ant Task Interface

The `AntTask` class enables Soot invocation from Ant build scripts. It extends `MatchingTask` and provides:

1. **Setter methods**: One for each option (e.g., `sethelp()`, `setsoot_classpath()`)
2. **Path handling**: For multi-value path options like `process_dir`
3. **Phase option objects**: Nested classes for phase-specific configuration
4. **Execute method**: Converts Ant properties to command-line arguments and invokes `soot.Main`

**Ant Usage Example**:

```xml
<taskdef name="soot" classname="soot.AntTask">
    <classpath>
        <pathelement location="sootclasses.jar"/>
    </classpath>
</taskdef>

<soot verbose="true" 
      app="true"
      soot_classpath="${java.class.path}"
      output_dir="sootOutput">
    <process_dir dir="${build.dir}"/>
</soot>
```

Sources: [src/main/generated/options/soot/AntTask.java:37-113](), [src/main/generated/options/soot/AntTask.java:115-242](), [src/main/generated/options/soot/AntTask.java:684-749]()

### Programmatic API Interface

Options can be set directly via the singleton without parsing command-line arguments:

```java
// Set options programmatically
Options.v().set_soot_classpath(System.getProperty("java.class.path"));
Options.v().set_output_dir("./output");
Options.v().set_output_format(Options.output_format_jimple);
Options.v().set_whole_program(true);
Options.v().set_app(true);

// Set phase options
PhaseOptions.v().setPhaseOption("jb", "use-original-names:true");
PhaseOptions.v().setPhaseOption("cg.spark", "on-fly-cg:true,verbose:true");

// Add classes to process
Options.v().classes().add("com.example.MyClass");

// Run Soot
soot.Main.main(new String[0]);
```

The `OptionsBase` class (base class of `Options`) provides setter methods for all fields, following the naming convention `set_<field_name>()`.

Sources: [src/main/generated/options/soot/options/Options.java:36-43]()

## Option Validation and Error Handling

The configuration system performs several types of validation:

1. **Missing required values**: Options requiring arguments check `hasMoreOptions()` before extracting values
2. **Duplicate values**: String and path options reject duplicate specifications
3. **Invalid multi-values**: Multi-value options validate against allowed choices
4. **Type checking**: Integer options parse and validate numeric strings

**Validation Example from parse() method**:

```java
// Check for missing value
if (!hasMoreOptions()) {
    G.v().out.println("No value given for option -" + option);
    return false;
}

// Check for duplicate
if (!soot_classpath.isEmpty()) {
    G.v().out.println("Duplicate values " + soot_classpath + 
                      " and " + value + " for option -" + option);
    return false;
}

// Validate multi-value choice
if (src_prec != 0 && src_prec != src_prec_class) {
    G.v().out.println("Multiple values given for option " + option);
    return false;
}
```

Sources: [src/main/generated/options/soot/options/Options.java:159-168](), [src/main/generated/options/soot/options/Options.java:230-242](), [src/main/generated/options/soot/options/Options.java:407-420]()

## Summary

Soot's Configuration System achieves maintainability through XML-driven code generation:

- **Single Source**: `soot_options.xml` defines all options once
- **Multiple Interfaces**: CLI, Eclipse, Ant, and API all stay synchronized
- **Type Safety**: Generated constants and classes provide compile-time checking
- **Hierarchical Organization**: Main options and phase-specific options are cleanly separated
- **Runtime Access**: Global singleton pattern with both field-based and map-based retrieval

This architecture ensures that adding new options or modifying existing ones requires changes in only one place, with all interfaces automatically updated through the build process.

---

