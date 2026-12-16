<!-- source: DeepWiki mcp.deepwiki.com · repo LuckyPray/DexKit · page 5 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc-source/src/en/about/about.md](doc-source/src/en/about/about.md)
- [doc-source/src/en/about/contacts.md](doc-source/src/en/about/contacts.md)
- [doc-source/src/en/guide/example.md](doc-source/src/en/guide/example.md)
- [doc-source/src/en/guide/quick-start.md](doc-source/src/en/guide/quick-start.md)
- [doc-source/src/en/index.md](doc-source/src/en/index.md)
- [doc-source/src/zh-cn/guide/example.md](doc-source/src/zh-cn/guide/example.md)
- [doc-source/src/zh-cn/guide/quick-start.md](doc-source/src/zh-cn/guide/quick-start.md)
- [doc-source/src/zh-cn/index.md](doc-source/src/zh-cn/index.md)

</details>



This page provides practical guidance for integrating DexKit into Android projects and performing DEX file analysis. It covers installation, basic query patterns, and advanced techniques for finding obfuscated classes, methods, and fields in compiled APK files.

DexKit is a high-performance runtime DEX parsing library used primarily for Xposed module development and dynamic code analysis. The workflow involves initializing the native engine via `DexKitBridge`, constructing queries with matcher DSL syntax, and converting results to Java reflection objects.

## Overview: DexKit Query Pipeline

DexKit operates by loading DEX files into memory, building internal caches, and executing matcher-based searches using the native C++ engine. Results are returned as metadata objects that can be converted to Java reflection instances.

**DexKit Query Pipeline**

```mermaid
graph LR
    APK["APK/DEX File"] --> Create["DexKitBridge.create(apkPath)"]
    Create --> Bridge["DexKitBridge Instance"]
    Bridge --> FindClass["bridge.findClass{}"]
    Bridge --> FindMethod["bridge.findMethod{}"]
    Bridge --> FindField["bridge.findField{}"]
    
    FindClass --> ClassMatcher["ClassMatcher DSL"]
    FindMethod --> MethodMatcher["MethodMatcher DSL"]
    FindField --> FieldMatcher["FieldMatcher DSL"]
    
    ClassMatcher --> NativeSearch["Native C++ Search Engine"]
    MethodMatcher --> NativeSearch
    FieldMatcher --> NativeSearch
    
    NativeSearch --> ClassData["ClassData"]
    NativeSearch --> MethodData["MethodData"]
    NativeSearch --> FieldData["FieldData"]
    
    ClassData --> GetInstance["getInstance(classLoader)"]
    MethodData --> GetInstance
    FieldData --> GetInstance
    
    GetInstance --> JavaClass["Class<?>"]
    GetInstance --> JavaMethod["Method"]
    GetInstance --> JavaField["Field"]
    
    Bridge --> Close["bridge.close()"]
```

Sources: [README.md:143-168](), [doc-source/src/en/index.md:56-93](), [DexKitBridge.kt]()

**Core API Classes**

| Component | Type | Purpose | Key Methods/Properties |
|-----------|------|---------|----------------------|
| `DexKitBridge` | Entry Point | Main API interface | `create()`, `findClass()`, `findMethod()`, `findField()`, `close()` |
| `FindClass` | Query Builder | Class search configuration | `searchPackages()`, `excludePackages()`, `matcher()` |
| `FindMethod` | Query Builder | Method search configuration | `searchPackages()`, `excludePackages()`, `matcher()` |
| `FindField` | Query Builder | Field search configuration | `searchPackages()`, `excludePackages()`, `matcher()` |
| `ClassMatcher` | Matcher DSL | Class matching criteria | `className`, `fields`, `methods`, `annotations`, `superClass` |
| `MethodMatcher` | Matcher DSL | Method matching criteria | `name`, `returnType`, `paramTypes`, `usingStrings`, `invokeMethods` |
| `FieldMatcher` | Matcher DSL | Field matching criteria | `name`, `type`, `modifiers` |
| `ClassData` | Result Object | Found class metadata | `name`, `descriptor`, `getInstance()`, `toDexClass()` |
| `MethodData` | Result Object | Found method metadata | `name`, `descriptor`, `getMethodInstance()`, `toDexMethod()` |
| `FieldData` | Result Object | Found field metadata | `name`, `descriptor`, `getFieldInstance()`, `toDexField()` |

Sources: [DexKitBridge.kt](), [README.md:170-251]()

## Installation and Setup

This section covers environment requirements, dependency configuration, native library loading, and `DexKitBridge` initialization.

### Environment Requirements

DexKit requires the following development environment:

- **JDK**: Version 11 or higher
- **Kotlin**: Version 1.5 or higher  
- **Android Gradle Plugin (AGP)**: Version 4.2 or higher
- **minSdkVersion**: 21 or higher (23+ recommended)

**minSdkVersion < 23 Compatibility Issue**: Projects targeting API levels below 23 may encounter `UnsatisfiedLinkError` when loading `libdexkit.so` in Xposed modules. This occurs because the Android build system compresses native libraries by default, preventing `System.loadLibrary()` from locating them. Solutions:

1. Disable library compression in `app/build.gradle`:
```groovy
android {
    packagingOptions {
        jniLibs {
            useLegacyPackaging = true
        }
    }
}
```

2. Manually extract and load the library:
```kotlin
System.load("/data/local/tmp/libdexkit.so")
```

Sources: [doc-source/src/en/guide/quick-start.md:5-31]()

### Adding Dependency

Add the DexKit dependency to your project's `build.gradle` or `build.gradle.kts` file:

**Gradle (Groovy)**:
```groovy
repositories {
    mavenCentral()
}
dependencies {
    implementation 'org.luckypray:dexkit:2.0.7'
}
```

**Gradle Kotlin DSL**:
```kotlin
repositories {
    mavenCentral()
}
dependencies {
    implementation("org.luckypray:dexkit:2.0.7")
}
```

The artifact ID changed from `DexKit` to `dexkit` starting with version 2.0. Check Maven Central for the latest version: [![Maven Central](https://img.shields.io/maven-central/v/org.luckypray/dexkit.svg?label=Maven%20Central)](https://central.sonatype.com/search?q=dexkit&namespace=org.luckypray)

Sources: [README.md:44-59](), [doc-source/src/en/guide/quick-start.md:33-60]()

### Loading Native Library

DexKit's native engine is implemented in C++ and distributed as `libdexkit.so`. Load it once per process before creating a `DexKitBridge` instance:

**Kotlin**:
```kotlin
companion object {
    init {
        System.loadLibrary("dexkit")
    }
}
```

**Java**:
```java
static {
    System.loadLibrary("dexkit");
}
```

Sources: [README.md:146-148](), [doc-source/src/en/index.md:59-60]()

### Creating DexKitBridge Instance

`DexKitBridge` is the primary API entry point. Create it with the path to the target APK or DEX file. The constructor is expensive (parses entire DEX files), so create only one instance and reuse it for multiple queries.

**Automatic Resource Management** (recommended):

**Kotlin** - use `use` extension:
```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // Perform all queries here
    val classData = bridge.findClass { /* ... */ }
    val methodData = bridge.findMethod { /* ... */ }
} // bridge.close() automatically called
```

**Java** - use try-with-resources:
```java
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // Perform all queries here
    ClassData classData = bridge.findClass(/* ... */);
    MethodData methodData = bridge.findMethod(/* ... */);
} // bridge.close() automatically called
```

**Manual Management** (not recommended):
```kotlin
val bridge = DexKitBridge.create(apkPath)
try {
    // Queries
} finally {
    bridge.close() // Required to prevent memory leaks
}
```

`DexKitBridge.create()` loads all DEX files from the APK, initializes the native `DexKit` orchestrator, and returns a handle. Always call `close()` when finished to release native resources.

Sources: [README.md:160-168](), [doc-source/src/en/index.md:67-75](), [doc-source/src/en/index.md:107-114]()

## Basic Usage Examples

This section demonstrates simple queries for finding classes, methods, and fields using basic matcher criteria.

### Finding Methods by String Usage

A common pattern for locating obfuscated methods is searching for unique string constants they use. Consider this obfuscated method:

```java
// Obfuscated method in target app:
public class abc {
    public boolean xyz() {
        Log.d("VipCheckUtil", "userInfo: xxxx");
        return false;
    }
}
```

Find it using `usingStrings()`:

**Kotlin**:
```kotlin
val methodData = bridge.findMethod {
    matcher {
        modifiers = Modifier.PUBLIC
        returnType = "boolean"
        paramCount = 0
        usingStrings("VipCheckUtil", "userInfo:")
    }
}.single()

// Convert to Java Method for Xposed hooking
val method: Method = methodData.getMethodInstance(hostClassLoader)
XposedBridge.hookMethod(method, XC_MethodReplacement.returnConstant(true))
```

**Java**:
```java
MethodData methodData = bridge.findMethod(FindMethod.create()
    .matcher(MethodMatcher.create()
        .modifiers(Modifier.PUBLIC)
        .returnType("boolean")
        .paramCount(0)
        .usingStrings("VipCheckUtil", "userInfo:")
    )
).single();

Method method = methodData.getMethodInstance(hostClassLoader);
XposedBridge.hookMethod(method, XC_MethodReplacement.returnConstant(true));
```

The `usingStrings()` matcher searches method bytecode for string constant references. Multiple strings can be provided; by default, methods must use **all** specified strings.

Sources: [doc-source/src/en/index.md:23-89](), [README.md:70-132]()

### Finding Classes by Field Types

Locate classes by matching their field declarations. Example target class:

```java
public class PlayActivity extends AppCompatActivity {
    private static final String TAG = "PlayActivity";
    private TextView textView;
    private Handler handler;
}
```

Find it using `FieldsMatcher`:

**Kotlin**:
```kotlin
val classData = bridge.findClass {
    searchPackages("org.luckypray.dexkit.demo")
    matcher {
        fields {
            add {
                modifiers = Modifier.PRIVATE or Modifier.STATIC or Modifier.FINAL
                type = "java.lang.String"
                name = "TAG"
            }
            addForType("android.widget.TextView")
            addForType("android.os.Handler")
            count = 3
        }
    }
}.single()

println(classData.name) // org.luckypray.dexkit.demo.PlayActivity
val clazz: Class<*> = classData.getInstance(hostClassLoader)
```

**Java**:
```java
ClassData classData = bridge.findClass(FindClass.create()
    .searchPackages("org.luckypray.dexkit.demo")
    .matcher(ClassMatcher.create()
        .fields(FieldsMatcher.create()
            .add(FieldMatcher.create()
                .modifiers(Modifier.PRIVATE | Modifier.STATIC | Modifier.FINAL)
                .type("java.lang.String")
                .name("TAG")
            )
            .addForType("android.widget.TextView")
            .addForType("android.os.Handler")
            .count(3)
        )
    )
).single();

System.out.println(classData.getName());
Class<?> clazz = classData.getInstance(hostClassLoader);
```

- `searchPackages()` limits the search scope for performance
- `addForType()` matches fields by type without specifying names
- `count` ensures the class has exactly 3 fields

Sources: [README.md:170-251](), [doc-source/src/zh-cn/guide/example.md:86-170]()

### Finding Fields by Type and Modifiers

Locate specific fields within a known class:

**Kotlin**:
```kotlin
val fieldData = bridge.findField {
    searchPackages("org.luckypray.dexkit.demo")
    matcher {
        declaredClass = "org.luckypray.dexkit.demo.PlayActivity"
        type = "android.widget.TextView"
        modifiers = Modifier.PRIVATE
    }
}.single()

val field: Field = fieldData.getFieldInstance(hostClassLoader)
val textView = field.get(activityInstance) as TextView
```

**Java**:
```java
FieldData fieldData = bridge.findField(FindField.create()
    .searchPackages("org.luckypray.dexkit.demo")
    .matcher(FieldMatcher.create()
        .declaredClass("org.luckypray.dexkit.demo.PlayActivity")
        .type("android.widget.TextView")
        .modifiers(Modifier.PRIVATE)
    )
).single();

Field field = fieldData.getFieldInstance(hostClassLoader);
TextView textView = (TextView) field.get(activityInstance);
```

Sources: [README.md:170-195]()

### Converting Results to Java Instances

Query results are metadata objects (`ClassData`, `MethodData`, `FieldData`) that must be converted to Java reflection objects for use:

| Result Type | Conversion Method | Java Type |
|-------------|------------------|-----------|
| `ClassData` | `getInstance(classLoader)` | `Class<?>` |
| `MethodData` | `getMethodInstance(classLoader)` | `Method` |
| `FieldData` | `getFieldInstance(classLoader)` | `Field` |

**Example**:
```kotlin
val classData: ClassData = bridge.findClass { /* ... */ }.single()
val clazz: Class<*> = classData.getInstance(hostClassLoader)

val methodData: MethodData = bridge.findMethod { /* ... */ }.single()
val method: Method = methodData.getMethodInstance(hostClassLoader)
method.isAccessible = true
method.invoke(instance, args)
```

The `classLoader` parameter should be the target application's `ClassLoader` (e.g., from `LoadPackageParam.classLoader` in Xposed).

Sources: [README.md:255-256](), [doc-source/src/en/guide/example.md:275-285]()

### Handling Multiple Results

Query methods return `List<T>` where `T` is the result type. Use standard collection operations to extract results:

```kotlin
// Get single result (throws if 0 or >1 results)
val single: ClassData = bridge.findClass { /* ... */ }.single()

// Get single or null (returns null if 0 results, throws if >1)
val singleOrNull: ClassData? = bridge.findClass { /* ... */ }.singleOrNull()

// Get all results
val all: List<ClassData> = bridge.findClass { /* ... */ }
all.forEach { classData ->
    println(classData.name)
}

// Filter results
val filtered = bridge.findMethod { /* ... */ }
    .filter { it.name.startsWith("on") }
    .map { it.getMethodInstance(hostClassLoader) }
```

Sources: [doc-source/src/en/guide/example.md:171-178](), [README.md:251-253]()

## Advanced Query Techniques

This section covers complex matcher patterns for handling difficult obfuscation scenarios.

### Nested Matchers: Matching Superclass Hierarchy

DexKit supports recursive matcher nesting to traverse inheritance hierarchies. Useful when immediate parent classes are obfuscated but distant ancestors are known.

**Example**: Find all Activity subclasses by traversing through obfuscated parent classes:

```kotlin
bridge.findClass {
    matcher {
        // Target: androidx.appcompat.app.AppCompatActivity
        superClass {
            // Parent: androidx.fragment.app.FragmentActivity
            superClass {
                // Grandparent: androidx.activity.ComponentActivity
                superClass {
                    // Great-grandparent: androidx.core.app.ComponentActivity
                    superClass {
                        // Known ancestor: android.app.Activity
                        superClass = "android.app.Activity"
                    }
                }
            }
        }
    }
}.forEach { classData ->
    println(classData.name)
    // Output: org.luckypray.dexkit.demo.MainActivity
    //         org.luckypray.dexkit.demo.PlayActivity
}
```

Each `superClass { }` block creates a nested `ClassMatcher`. This pattern allows matching classes based on deep inheritance chains without knowing intermediate class names.

Sources: [doc-source/src/en/guide/example.md:181-218]()

### Method Invocation Patterns

Match methods by the methods they call. Useful for finding event handlers that invoke specific utility methods.

**Example**: Find methods that call a static utility method using specific strings:

```kotlin
bridge.findMethod {
    matcher {
        paramTypes("boolean")
        invokeMethods {
            add {
                modifiers = Modifier.PUBLIC or Modifier.STATIC
                returnType = "int"
                usingStrings(listOf("getRandomDice: "), StringMatchType.Equals)
            }
            // Only require containing the above method call
            matchType = MatchType.Contains
        }
    }
}
```

Target code:
```java
public void e(boolean z) {
    int i = RandomUtil.a(); // Static method call
    // RandomUtil.a() uses string "getRandomDice: "
}
```

- `invokeMethods` matches methods based on what they call
- Nested `MethodMatcher` defines criteria for called methods
- `matchType = MatchType.Contains` requires at least one match (vs. `MatchType.Full` requiring all)

Sources: [README.md:211-228](), [doc-source/src/zh-cn/guide/example.md:132-145]()

### Annotation Matching

Find classes, methods, or fields by their annotations and annotation element values.

**Example**: Find classes with custom `@Router` annotation:

```kotlin
bridge.findClass {
    matcher {
        annotations {
            add {
                type = "org.luckypray.dexkit.demo.annotations.Router"
                addElement {
                    name = "path"
                    stringValue("/play")
                }
            }
        }
    }
}
```

Target class:
```java
@Router(path = "/play")
public class PlayActivity extends AppCompatActivity {
    // ...
}
```

- `annotations` accepts an `AnnotationsMatcher`
- `type` specifies the annotation class
- `addElement` matches annotation elements by name and value
- Supports `stringValue`, `intValue`, `booleanValue`, etc.

Sources: [README.md:233-247](), [doc-source/src/zh-cn/guide/example.md:149-163]()

### Fuzzy Parameter Matching

When parameter types are unknown or obfuscated, use `null` as a wildcard to match any type:

```kotlin
bridge.findMethod {
    matcher {
        modifiers = Modifier.PUBLIC or Modifier.STATIC
        returnType = "void"
        // Second parameter type unknown - use null
        paramTypes("android.view.View", null)
        // paramCount implicitly set to 2
        usingStrings("onClick")
    }
}.single()
```

This matches methods like:
```java
public static void onClick(View view, SomeObfuscatedClass obj)
public static void onClick(View view, int flags)
```

`null` in `paramTypes()` matches any single parameter type. The array length still determines parameter count.

Sources: [doc-source/src/en/guide/example.md:223-243]()

### Batch Queries: Finding Methods by String Groups

`BatchFindMethodUsingStrings` enables efficient multi-query searches. Instead of multiple `findMethod()` calls, define multiple string groups and execute a single batch query.

**Example**:
```kotlin
val results: Map<String, List<MethodData>> = bridge.batchFindMethodsUsingStrings {
    searchPackages("com.example.app")
    
    addGroup("loginMethods") {
        addStrings("username", "password")
        addStrings("login_success")
        matchType = MatchType.Contains
    }
    
    addGroup("paymentMethods") {
        addStrings("payment_amount")
        addStrings("transaction_id")
        matchType = MatchType.Contains
    }
}

val loginMethods = results["loginMethods"] ?: emptyList()
val paymentMethods = results["paymentMethods"] ?: emptyList()
```

**Performance Optimization**: Batch queries use Aho-Corasick multi-pattern string search, scanning DEX files once for all groups. Adding more groups does not linearly increase execution time.

Sources: [README.md:30-36]()

### Using Numbers for Matching

Match methods by numeric constants (integers, floats, doubles) used in bytecode:

```kotlin
bridge.findMethod {
    matcher {
        paramTypes("android.view.View")
        // Match methods using these specific numbers
        usingNumbers(0.01, -1, 0.987, 0, 114514)
    }
}
```

Target method:
```java
public void d(View view) {
    float nextFloat = new Random().nextFloat();
    if (nextFloat < 0.01d) {
        handler.sendEmptyMessage(-1);
    } else if (nextFloat < 0.987f) {
        handler.sendEmptyMessage(0);
    } else {
        handler.sendEmptyMessage(114514);
    }
}
```

`usingNumbers()` matches Byte, Short, Int, Long, Float, or Double constants in method bytecode. Useful for magic numbers or threshold values.

Sources: [README.md:213-214](), [doc-source/src/zh-cn/guide/example.md:128-131]()

### Matching Methods by Parameter Count and Modifiers

Combine multiple simple criteria for precise matching:

```kotlin
bridge.findMethod {
    matcher {
        modifiers = Modifier.PROTECTED
        name = "onCreate"
        returnType = "void"
        paramCount = 1 // Or implicitly via paramTypes("android.os.Bundle")
        usingStrings("onCreate")
    }
}
```

**Modifier Flags**:
- `Modifier.PUBLIC`, `Modifier.PRIVATE`, `Modifier.PROTECTED`
- `Modifier.STATIC`, `Modifier.FINAL`, `Modifier.ABSTRACT`
- Combine with bitwise OR: `Modifier.PUBLIC or Modifier.STATIC`

Sources: [README.md:196-210](), [doc-source/src/zh-cn/guide/example.md:114-126]()

### Result Serialization and Caching

Query results can be serialized for caching between app sessions, avoiding repeated expensive searches.

**Serialization**:
```kotlin
val methodData = bridge.findMethod { /* ... */ }.single()
val dexMethod: DexMethod = methodData.toDexMethod()
val serialized: String = dexMethod.serialize()

// Save to SharedPreferences
val sp = getSharedPreferences("dexkit_cache", Context.MODE_PRIVATE)
sp.edit().putString("target_method", serialized).apply()
```

**Deserialization**:
```kotlin
val sp = getSharedPreferences("dexkit_cache", Context.MODE_PRIVATE)
val serialized = sp.getString("target_method", null)

if (serialized != null) {
    val dexMethod = DexMethod(serialized)
    // Or: DexMethod.deserialize(serialized)
    // Or: ISerializable.deserializeAs<DexMethod>(serialized)
    
    val method: Method = dexMethod.getMethodInstance(hostClassLoader)
    // Use method directly without re-querying
}
```

`DexClass`, `DexMethod`, and `DexField` wrapper classes implement `ISerializable`, enabling string-based serialization of DEX descriptors. The serialized format contains class names, signatures, and descriptors but not bytecode.

Sources: [doc-source/src/en/guide/example.md:245-286]()

## Result Processing and Lifecycle Management

Query results are returned as data objects containing metadata about found elements. These must be converted to Java reflection objects for actual usage:

### Result Data Flow

```mermaid
graph LR
    NativeResult["Native Search Results"] --> DataObject["ClassData/MethodData/FieldData"]
    DataObject --> Metadata["name, modifiers, descriptor"]
    DataObject --> Instance["getInstance(classLoader)"]
    Instance --> JavaObject["Class<?>/Method/Field"]
    JavaObject --> Usage["Reflection/Hooking"]
    
    DataObject --> Wrapper["toDexClass/Method/Field()"]
    Wrapper --> Serialization["serialize()"]
    Serialization --> Storage["SharedPreferences/Cache"]
```

**Result Processing Pipeline**

### Resource Management

DexKit creates native resources that require explicit cleanup. Always use try-with-resources or Kotlin's `use` extension:

```kotlin
// Kotlin (recommended)
DexKitBridge.create(apkPath).use { bridge ->
    // All operations
} // Automatically calls bridge.close()

// Java alternative  
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // All operations
} // Automatically calls bridge.close()

// Manual management (not recommended)
val bridge = DexKitBridge.create(apkPath)
try {
    // Operations
} finally {
    bridge.close() // Required to prevent memory leaks
}
```

Sources: [README.md:160-167](), [doc-source/src/en/index.md:47-51]()

## Performance Considerations

DexKit is optimized for batch operations and repeated queries. Key performance patterns include:

- **Single Bridge Instance**: Create one `DexKitBridge` per APK and reuse for multiple queries
- **Batch Queries**: Combine related searches in single session rather than multiple bridge creations  
- **Package Filtering**: Use `searchPackages()` and `excludePackages()` to limit search scope
- **Result Caching**: Serialize and cache results using `toDexMethod().serialize()` for subsequent app launches

The native engine uses multi-threading and optimized algorithms, making complex queries complete in minimal time even on large APK files.

Sources: [README.md:35-36](), [doc-source/src/en/index.md:14-16]()

---

