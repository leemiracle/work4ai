# DeepWiki 索引 — ZSShen/ProbeDroid

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 25 页 · 全文 203176 字符

- [1 Overview](1-overview.md)
  - [1.1 End-to-End Instrumentation Flow](1.1-end-to-end-instrumentation-flow.md)
  - [1.2 Repository Layout](1.2-repository-layout.md)
- [2 Launcher: Process Capture and Injection](2-launcher-process-capture-and-injection.md)
  - [2.1 EggHunter Lifecycle](2.1-egghunter-lifecycle.md)
  - [2.2 Remote Function Calls (x86 and ARM)](2.2-remote-function-calls-x86-and-arm.md)
  - [2.3 Launcher Entrypoint and Build](2.3-launcher-entrypoint-and-build.md)
- [3 Engine: Native Instrumentation Core](3-engine-native-instrumentation-core.md)
  - [3.1 Bootstrap Sequence](3.1-bootstrap-sequence.md)
  - [3.2 Gadget Architecture](3.2-gadget-architecture.md)
  - [3.3 Architecture-Specific Gadgets](3.3-architecture-specific-gadgets.md)
- [4 Java Instrumentation API](4-java-instrumentation-api.md)
  - [4.1 Instrument Base Class](4.1-instrument-base-class.md)
  - [4.2 MethodBundle Gadgets](4.2-methodbundle-gadgets.md)
  - [4.3 JNI Bridge Internals](4.3-jni-bridge-internals.md)
- [5 Vendored Dependencies and Shared Utilities](5-vendored-dependencies-and-shared-utilities.md)
  - [5.1 AOSP ART Runtime Headers](5.1-aosp-art-runtime-headers.md)
  - [5.2 libffi Integration](5.2-libffi-integration.md)
  - [5.3 Common Utilities](5.3-common-utilities.md)
- [6 Building, Deploying and Examples](6-building-deploying-and-examples.md)
  - [6.1 Build System and auto.py](6.1-build-system-and-auto.py.md)
  - [6.2 Example Instrument Tools](6.2-example-instrument-tools.md)
  - [6.3 Sample Target Applications](6.3-sample-target-applications.md)
  - [6.4 Documentation Assets](6.4-documentation-assets.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [ARM Backend](x1-arm-backend.md)
- [Gadget Composition and Registration](x2-gadget-composition-and-registration.md)
- [MarshallingYard: Argument and Return Marshalling](x3-marshallingyard-argument-and-return-marshalling.md)
- [Type System, Signatures and Exceptions](x4-type-system-signatures-and-exceptions.md)
- [x86 Backend](x5-x86-backend.md)
