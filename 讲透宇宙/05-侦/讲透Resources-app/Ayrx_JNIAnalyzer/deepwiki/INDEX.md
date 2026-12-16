# DeepWiki 索引 — Ayrx/JNIAnalyzer

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 17 页 · 全文 98430 字符

- [1 Overview](1-overview.md)
  - [1.1 Installation and Getting Started](1.1-installation-and-getting-started.md)
  - [1.2 Analysis Workflow and Concepts](1.2-analysis-workflow-and-concepts.md)
- [2 Ghidra Scripts](2-ghidra-scripts.md)
  - [2.1 JNIAnalyzer.java — Signature Application](2.1-jnianalyzer.java-signature-application.md)
  - [2.2 RegisterNatives.java — P-Code Analysis](2.2-registernatives.java-p-code-analysis.md)
  - [2.3 TraceRegisterNatives.java — Trace Ingestion](2.3-traceregisternatives.java-trace-ingestion.md)
- [3 Core Library (me.ayrx)](3-core-library-me.ayrx.md)
  - [3.1 JNIUtils and the jni_all Data Type Archive](3.1-jniutils-and-the-jni-all-data-type-archive.md)
  - [3.2 APK Parsing with jadx (ParseJNIMethods, MethodInformation)](3.2-apk-parsing-with-jadx-parsejnimethods-methodinformation.md)
  - [3.3 DecompilerHelper and Error Handling](3.3-decompilerhelper-and-error-handling.md)
- [4 Build, Packaging and Module Layout](4-build-packaging-and-module-layout.md)
  - [4.1 Gradle Build and Wrapper](4.1-gradle-build-and-wrapper.md)
  - [4.2 Bundled Dependencies (lib/)](4.2-bundled-dependencies-lib.md)
  - [4.3 data/ Directory: Archives, Sleigh Skeletons and Ant Build](4.3-data-directory-archives-sleigh-skeletons-and-ant-build.md)
  - [4.4 Repository Hygiene, Resources and Tests](4.4-repository-hygiene-resources-and-tests.md)
- [5 Glossary](5-glossary.md)

## 附：结构清单外的页
- [JNI Name Mangling and Overload Resolution](x1-jni-name-mangling-and-overload-resolution.md)
