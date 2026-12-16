<!-- source: DeepWiki mcp.deepwiki.com · repo scala-js/scala-js · page 4 Standard Library Implementation · fetched 2026-11-17 -->

# Standard Library Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/io/PrintStream.scala](javalib/src/main/scala/java/io/PrintStream.scala)
- [javalib/src/main/scala/java/io/PrintWriter.scala](javalib/src/main/scala/java/io/PrintWriter.scala)
- [javalib/src/main/scala/java/io/StringWriter.scala](javalib/src/main/scala/java/io/StringWriter.scala)
- [javalib/src/main/scala/java/io/Writer.scala](javalib/src/main/scala/java/io/Writer.scala)
- [javalib/src/main/scala/java/lang/Character.scala](javalib/src/main/scala/java/lang/Character.scala)
- [javalib/src/main/scala/java/lang/ClassValue.scala](javalib/src/main/scala/java/lang/ClassValue.scala)
- [javalib/src/main/scala/java/lang/StackTrace.scala](javalib/src/main/scala/java/lang/StackTrace.scala)
- [javalib/src/main/scala/java/lang/System.scala](javalib/src/main/scala/java/lang/System.scala)
- [javalib/src/main/scala/java/lang/Utils.scala](javalib/src/main/scala/java/lang/Utils.scala)
- [javalib/src/main/scala/java/lang/_String.scala](javalib/src/main/scala/java/lang/_String.scala)
- [javalib/src/main/scala/java/math/BigInteger.scala](javalib/src/main/scala/java/math/BigInteger.scala)
- [javalib/src/main/scala/java/nio/charset/Charset.scala](javalib/src/main/scala/java/nio/charset/Charset.scala)
- [javalib/src/main/scala/java/nio/charset/CoderResult.scala](javalib/src/main/scala/java/nio/charset/CoderResult.scala)
- [javalib/src/main/scala/java/util/Formatter.scala](javalib/src/main/scala/java/util/Formatter.scala)
- [javalib/src/main/scala/java/util/Timer.scala](javalib/src/main/scala/java/util/Timer.scala)
- [javalib/src/main/scala/java/util/TimerTask.scala](javalib/src/main/scala/java/util/TimerTask.scala)
- [javalib/src/main/scala/java/util/regex/IndicesBuilder.scala](javalib/src/main/scala/java/util/regex/IndicesBuilder.scala)
- [javalib/src/main/scala/java/util/regex/Matcher.scala](javalib/src/main/scala/java/util/regex/Matcher.scala)
- [javalib/src/main/scala/java/util/regex/Pattern.scala](javalib/src/main/scala/java/util/regex/Pattern.scala)
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala](javalib/src/main/scala/java/util/regex/PatternCompiler.scala)
- [javalib/src/main/scala/java/util/regex/README.md](javalib/src/main/scala/java/util/regex/README.md)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarField.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarField.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala](linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexPatternTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexPatternTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala)

</details>



This document describes how Scala.js implements the Java and Scala standard libraries to make them work in JavaScript environments. It covers the core design principles, implementation approaches, and specific details for key libraries like Regular Expressions and Formatting.

For information about how Scala.js interacts with JavaScript libraries, see [JavaScript Interoperability](#3).

## Overview

Scala.js provides implementations of essential Java and Scala standard library classes that run in JavaScript environments. These implementations are written in Scala and compiled to JavaScript along with user code. The implementations are designed to:

1. Maintain API compatibility with JVM implementations
2. Leverage JavaScript native capabilities when possible
3. Work around JavaScript limitations with efficient polyfills
4. Optimize for code size without sacrificing correctness

```mermaid
flowchart TD
    subgraph "Scala.js Standard Library Structure"
        CoreClasses["Core Java Classes
        (String, Character, etc.)"]
        Collections["Collections & Data Structures"]
        RegEx["Regular Expressions
        (Pattern, Matcher)"]
        IO["I/O & Formatting
        (PrintWriter, Formatter)"]
        Numerics["Numeric Classes
        (BigInteger)"]
        Charsets["Character Encodings
        (Charset)"]
        Utilities["Utilities
        (Timer, StackTrace)"]
    end

    CoreClasses --> JavaScript["JavaScript Runtime"]
    Collections --> JavaScript
    RegEx --> JavaScript
    IO --> JavaScript
    Numerics --> JavaScript
    Charsets --> JavaScript
    Utilities --> JavaScript
```

Sources: 
- [javalib/src/main/scala/java/lang/_String.scala:32-51](javalib/src/main/scala/java/lang/_String.scala:32-51)
- [javalib/src/main/scala/java/util/regex/Pattern.scala:13-30](javalib/src/main/scala/java/util/regex/Pattern.scala:13-30)
- [javalib/src/main/scala/java/util/Formatter.scala:13-27](javalib/src/main/scala/java/util/Formatter.scala:13-27)

## Hijacked Classes

Some Java classes are "hijacked," meaning their instances are represented directly by JavaScript primitive values. These include:

- `java.lang.String`: Represented as JavaScript strings
- `java.lang.Character`: Represented as JavaScript numbers (characters are encoded as 16-bit unsigned integers)

For hijacked classes, the Scala.js compiler applies special transformations to replace standard JVM implementations with optimized JavaScript equivalents.

```mermaid
flowchart TD
    subgraph "Scala Code"
        ScalaString["String operations"]
        ScalaChar["Character operations"]
    end

    subgraph "Scala.js Compiler"
        Hijacker["Class Hijacker"]
    end

    subgraph "JavaScript Output"
        JsString["JavaScript String"]
        JsNumber["JavaScript Number"]
    end

    ScalaString --> Hijacker
    ScalaChar --> Hijacker
    Hijacker --> JsString
    Hijacker --> JsNumber
```

Sources:
- [javalib/src/main/scala/java/lang/_String.scala:32-50](javalib/src/main/scala/java/lang/_String.scala:32-50)
- [javalib/src/main/scala/java/lang/Character.scala:25-36](javalib/src/main/scala/java/lang/Character.scala:25-36)

## Regular Expressions

The Java regular expression API (`java.util.regex`) is implemented by translating Java's regex patterns to JavaScript's RegExp. This includes handling differences between Java and JavaScript regex syntax and behavior.

### Key Components

- **PatternCompiler**: Converts Java regex patterns to JavaScript regex patterns
- **Pattern**: Main API class that compiles patterns and creates matchers
- **Matcher**: Provides methods to match patterns against strings and retrieve results
- **IndicesBuilder**: Creates position information for capture groups when not available natively

```mermaid
flowchart TD
    subgraph "Java Regex API"
        JavaPattern["Pattern"]
        JavaMatcher["Matcher"]
    end

    subgraph "Scala.js Implementation"
        PatternCompiler["PatternCompiler"]
        IndicesBuilder["IndicesBuilder (Group Positions)"]
    end

    subgraph "JavaScript"
        JSRegExp["JavaScript RegExp"]
        JSExec["RegExp.exec()"]
    end

    JavaPattern -->|"compile()"| PatternCompiler
    PatternCompiler -->|"creates"| JSRegExp
    JavaPattern -->|"matcher()"| JavaMatcher
    JavaMatcher -->|"execMatches()\nexecFind()"| JSExec
    JSExec -->|"capture groups"| IndicesBuilder
    IndicesBuilder -->|"provides group\npositions"| JavaMatcher
```

Sources:
- [javalib/src/main/scala/java/util/regex/Pattern.scala:13-62](javalib/src/main/scala/java/util/regex/Pattern.scala:13-62)
- [javalib/src/main/scala/java/util/regex/Matcher.scala:13-60](javalib/src/main/scala/java/util/regex/Matcher.scala:13-60)
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala:36-50](javalib/src/main/scala/java/util/regex/PatternCompiler.scala:36-50)
- [javalib/src/main/scala/java/util/regex/IndicesBuilder.scala:24-37](javalib/src/main/scala/java/util/regex/IndicesBuilder.scala:24-37)

### JavaScript RegExp Support

The implementation adapts to different JavaScript environments by feature-detecting support for:

- Unicode flag ('u')
- Sticky flag ('y')
- DotAll flag ('s')
- Indices flag ('d')

RegExp features not supported in older JavaScript engines (like look-behind assertions, \p{} Unicode character classes) are polyfilled or have fallback implementations.

```
// Example translation:
// Java: "\\b[a-z]+\\b"
// JavaScript: "\\b[a-z]+\\b"

// Java: "(?<=A)B"  (look-behind)
// JavaScript: Only works in ECMAScript 2018+ environments
```

Sources:
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146](javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:187-199](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:187-199)

## String Implementation

The `java.lang.String` class is implemented as a hijacked class where instances are JavaScript strings. The implementation provides Java-compatible methods while leveraging JavaScript's native string operations where possible.

```mermaid
flowchart TD
    subgraph "java.lang.String API"
        charAt["charAt()"]
        substring["substring()"]
        compareTo["compareTo()"]
        indexOf["indexOf()"]
        regex["regex methods"]
    end

    subgraph "JavaScript Implementation"
        jsString["JavaScript String methods"]
        jsRegExp["JavaScript RegExp"]
        patternMatcher["Pattern.matches()"]
    end

    charAt --> jsString
    substring --> jsString
    compareTo --> jsString
    indexOf --> jsString
    regex --> patternMatcher
    patternMatcher --> jsRegExp
```

The implementation optimizes for newer JavaScript environments with feature detection:

```javascript
// Example for startsWith optimization (from _String.scala)
if (LinkingInfo.esVersion >= ESVersion.ES2015) {
  prefix.getClass() // null check
  thisString.asInstanceOf[js.Dynamic].startsWith(prefix)
} else {
  thisString.jsSubstring(0, prefix.length()) == prefix
}
```

Sources:
- [javalib/src/main/scala/java/lang/_String.scala:40-90](javalib/src/main/scala/java/lang/_String.scala:40-90)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60)

## Character Support

Scala.js implements `java.lang.Character` to handle Unicode characters and surrogate pairs, which is essential for correct string processing. It provides methods for:

- Character classification (isDigit, isLetter, etc.)
- Character conversion
- Unicode surrogate pair handling
- Code point operations

```mermaid
flowchart TD
    subgraph "Character Operations"
        classifier["Character Classification"]
        codePoints["Code Point Operations"]
        surrogates["Surrogate Pair Handling"]
        charConversion["Character Conversion"]
    end

    subgraph "Implementation Approaches"
        jsImpl["Direct JavaScript Methods"]
        custom["Custom Scala.js Logic"]
        cached["Cached Tables & Constants"]
    end

    classifier --> cached
    classifier --> custom
    codePoints --> custom
    codePoints --> jsImpl
    surrogates --> custom
    charConversion --> jsImpl
```

Sources:
- [javalib/src/main/scala/java/lang/Character.scala:32-65](javalib/src/main/scala/java/lang/Character.scala:32-65)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50)

## Formatter Implementation

`java.util.Formatter` is implemented to support string formatting operations (like `printf` in C). The implementation handles:

- Format specifiers (%s, %d, %f, etc.)
- Flags and modifiers
- Width and precision
- Argument indexing
- Localization

The implementation is substantial (over 900 lines) to handle all the formatting options and edge cases correctly.

```mermaid
flowchart LR
    subgraph "Formatter API"
        formatMethod["format(String, Args)"]
    end

    subgraph "Format Processing"
        parseSpecs["Parse Format Specifiers"]
        extractArgs["Extract Arguments"]
        formatArgs["Format Arguments"]
        assemble["Assemble Result"]
    end

    formatMethod --> parseSpecs
    parseSpecs --> extractArgs
    extractArgs --> formatArgs
    formatArgs --> assemble
    assemble --> Result["Formatted String"]
```

Sources:
- [javalib/src/main/scala/java/util/Formatter.scala:23-75](javalib/src/main/scala/java/util/Formatter.scala:23-75)
- [javalib/src/main/scala/java/util/Formatter.scala:347-374](javalib/src/main/scala/java/util/Formatter.scala:347-374)

## I/O Classes

Scala.js implements simplified versions of Java's I/O classes suitable for JavaScript environments:

- **PrintWriter**: For text output with formatting support
- **StringWriter**: Writer implementation that collects output in a string
- **PrintStream**: Output stream that implements System.out and System.err

These classes maintain API compatibility with Java but are adapted to work in JavaScript's single-threaded environment.

Sources:
- [javalib/src/main/scala/java/io/PrintWriter.scala:17-40](javalib/src/main/scala/java/io/PrintWriter.scala:17-40)
- [javalib/src/main/scala/java/io/StringWriter.scala:15-35](javalib/src/main/scala/java/io/StringWriter.scala:15-35)
- [javalib/src/main/scala/java/io/PrintStream.scala:18-25](javalib/src/main/scala/java/io/PrintStream.scala:18-25)

## Numeric Classes

Scala.js implements large numeric types like `java.math.BigInteger` to handle numbers beyond JavaScript's native number range. These implementations:

- Maintain precision and correctness
- Support all Java arithmetic operations
- Optimize for JavaScript where possible

Sources:
- [javalib/src/main/scala/java/math/BigInteger.scala:42-76](javalib/src/main/scala/java/math/BigInteger.scala:42-76)

## Character Encodings (Charsets)

Scala.js provides charset implementations to handle character encoding/decoding:

- Standard charsets (UTF-8, UTF-16, ISO-8859-1, etc.)
- Charset lookup by name
- Character encoding/decoding operations

```mermaid
flowchart TD
    subgraph "Charset API"
        forName["forName(String)"]
        decode["decode(ByteBuffer)"]
        encode["encode(CharBuffer)"]
    end

    subgraph "Standard Charsets"
        UTF8["UTF_8"]
        UTF16["UTF_16"]
        ISO8859["ISO_8859_1"]
        ASCII["US_ASCII"]
    end

    forName --> CharsetMap["Charset Name Map"]
    CharsetMap --> UTF8
    CharsetMap --> UTF16
    CharsetMap --> ISO8859
    CharsetMap --> ASCII
    
    decode --> Implementation["Charset-specific implementation"]
    encode --> Implementation
```

Sources:
- [javalib/src/main/scala/java/nio/charset/Charset.scala:22-45](javalib/src/main/scala/java/nio/charset/Charset.scala:22-45)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala:38-90](test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala:38-90)

## Utilities

### Timer Implementation

Scala.js implements `java.util.Timer` and `java.util.TimerTask` using JavaScript's timing functions:

- `setTimeout` for one-time scheduled tasks
- Custom scheduling for periodic tasks
- Task cancellation support

Sources:
- [javalib/src/main/scala/java/util/Timer.scala:15-45](javalib/src/main/scala/java/util/Timer.scala:15-45)
- [javalib/src/main/scala/java/util/TimerTask.scala:19-40](javalib/src/main/scala/java/util/TimerTask.scala:19-40)

### Stack Trace Handling

Scala.js implements stack trace collection and formatting to provide Java-like exception stack traces in JavaScript environments:

- Captures JavaScript stack traces
- Formats them as Java stack traces
- Extracts class and method names from JavaScript function names

Sources:
- [javalib/src/main/scala/java/lang/StackTrace.scala:24-50](javalib/src/main/scala/java/lang/StackTrace.scala:24-50)

## Size Optimization

The standard library implementation is carefully optimized for size while maintaining correctness:

```scala
// Size test example from LibrarySizeTest.scala
@Test
def juRegexSize(): AsyncResult = await {
  val PatternClass = ClassName("java.util.regex.Pattern")
  val MatcherClass = ClassName("java.util.regex.Matcher")

  /* ... */

  testLinkedSizes(
    expectedFastLinkSize = 147046,
    expectedFullLinkSizeWithoutClosure = 85355,
    expectedFullLinkSizeWithClosure = 21492,
    classDefs,
    moduleInitializers = MainTestModuleInitializers
  )
}
```

The implementation is tested to ensure it meets size targets when linked with different optimization levels.

Sources:
- [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala:36-50](linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala:36-50)

## Implementation Challenges and Workarounds

The standard library implementation handles several challenges:

1. **JavaScript Feature Detection**: Code adapts to different JavaScript environments
2. **Surrogate Pair Handling**: Special handling for Unicode characters outside the BMP
3. **Regular Expression Differences**: Handling differences between Java and JavaScript regex
4. **Performance Optimization**: Balancing performance with correctness

Many implementation details use feature detection to provide optimal implementations on newer platforms while maintaining compatibility with older environments.

Sources:
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146](javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146)
- [javalib/src/main/scala/java/lang/_String.scala:317-338](javalib/src/main/scala/java/lang/_String.scala:317-338)

## Testing Approach

The standard library implementation includes extensive test suites to ensure compatibility with JVM behavior:

- Regular expression tests with complex patterns
- String manipulation and character handling tests
- Formatting tests with various format specifiers
- Unicode character handling tests

Tests are designed to verify both normal operation and edge cases, ensuring the JavaScript implementation behaves like the JVM as much as possible.

Sources:
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:24-60](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:24-60)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50)

---

