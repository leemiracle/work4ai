<!-- source: DeepWiki mcp.deepwiki.com · repo ballerina-platform/ballerina-lang · page 4 Development Tools · fetched 2026-11-17 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/SemanticModel.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/SemanticModel.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/Types.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/Types.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaTypes.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaTypes.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BaseVisitor.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BaseVisitor.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/EnvironmentResolver.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/EnvironmentResolver.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ExpectedTypeFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ExpectedTypeFinder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/LangLibFunctionBinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/LangLibFunctionBinder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/LangLibrary.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/LangLibrary.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/NodeFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/NodeFinder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/PositionUtil.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/PositionUtil.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ReferenceFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ReferenceFinder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/SymbolFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/SymbolFinder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/TypeParamFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/TypeParamFinder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/TypeParamResolver.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/TypeParamResolver.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/type/builders/BallerinaTableTypeBuilder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/type/builders/BallerinaTableTypeBuilder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/type/builders/BallerinaTupleTypeBuilder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/type/builders/BallerinaTupleTypeBuilder.java)
- [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/util/SymbolUtils.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/util/SymbolUtils.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/symbols/SymbolKind.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/symbols/SymbolKind.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolEnv.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolEnv.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BAnnotationSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BAnnotationSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BClassSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BClassSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BEnumSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BEnumSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BTypeDefinitionSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BTypeDefinitionSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/SymTag.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/SymTag.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/types/BTypeReferenceType.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/types/BTypeReferenceType.java)
- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/ExecuteCommandContext.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/ExecuteCommandContext.java)
- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunContext.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunContext.java)
- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunResult.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunResult.java)
- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/WorkspaceManager.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/WorkspaceManager.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaWorkspaceService.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaWorkspaceService.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/codeaction/providers/imports/PullModuleCodeAction.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/codeaction/providers/imports/PullModuleCodeAction.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/CommandUtil.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/CommandUtil.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddAllDocumentationExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddAllDocumentationExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddDocumentationExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddDocumentationExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/PullModuleExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/PullModuleExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/RunExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/RunExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/StopExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/StopExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/constants/CommandConstants.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/constants/CommandConstants.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/utils/CommonUtil.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/utils/CommonUtil.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/BallerinaCompletionContextImpl.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/BallerinaCompletionContextImpl.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/ExecuteCommandContextImpl.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/ExecuteCommandContextImpl.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/diagnostic/DiagnosticsHelper.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/diagnostic/DiagnosticsHelper.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/signature/SignatureHelpUtil.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/signature/SignatureHelpUtil.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/workspace/BallerinaWorkspaceManager.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/workspace/BallerinaWorkspaceManager.java)
- [language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/codeaction/PullModuleCodeActionTest.java](language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/codeaction/PullModuleCodeActionTest.java)
- [language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/workspace/TestWorkspaceManager.java](language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/workspace/TestWorkspaceManager.java)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config1.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config1.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config2.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config2.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config3.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config3.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config4.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config4.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config5.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config5.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config6.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config6.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source1.bal](language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source1.bal)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source2.bal](language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source2.bal)
- [language-server/modules/langserver-core/src/test/resources/project/long_running/Ballerina.toml](language-server/modules/langserver-core/src/test/resources/project/long_running/Ballerina.toml)
- [language-server/modules/langserver-core/src/test/resources/project/long_running/main.bal](language-server/modules/langserver-core/src/test/resources/project/long_running/main.bal)
- [language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/Ballerina.toml](language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/Ballerina.toml)
- [language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/main.bal](language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/main.bal)
- [language-server/modules/langserver-core/src/test/resources/testng.xml](language-server/modules/langserver-core/src/test/resources/testng.xml)
- [misc/debug-adapter/modules/debug-adapter-core/build.gradle](misc/debug-adapter/modules/debug-adapter-core/build.gradle)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/module-info.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/module-info.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BallerinaExtendedDebugServer.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BallerinaExtendedDebugServer.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BallerinaStackFrame.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BallerinaStackFrame.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BreakpointProcessor.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BreakpointProcessor.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugExecutionManager.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugExecutionManager.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugInstruction.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugInstruction.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugOutputLogger.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugOutputLogger.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugProjectCache.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugProjectCache.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugSourceType.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugSourceType.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/ExecutionContext.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/ExecutionContext.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JDIEventProcessor.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JDIEventProcessor.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/SuspendedContext.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/SuspendedContext.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/breakpoint/BalBreakpoint.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/breakpoint/BalBreakpoint.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/completion/util/CommonUtil.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/completion/util/CommonUtil.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientAttachConfigHolder.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientAttachConfigHolder.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientConfigHolder.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientConfigHolder.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientConfigurationException.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientConfigurationException.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientLaunchConfigHolder.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientLaunchConfigHolder.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/evaluation/engine/Modifier.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/evaluation/engine/Modifier.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ClassesByNameProvider.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ClassesByNameProvider.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/JDIUtils.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/JDIUtils.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/JvmtiError.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/JvmtiError.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ObjectReferenceProxyImpl.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ObjectReferenceProxyImpl.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/StackFrameProxyImpl.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/StackFrameProxyImpl.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/StringReferenceProxyImpl.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/StringReferenceProxyImpl.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ThreadGroupReferenceProxyImpl.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ThreadGroupReferenceProxyImpl.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ThreadReferenceProxyImpl.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ThreadReferenceProxyImpl.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ThreeState.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/ThreeState.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/VirtualMachineProxyImpl.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/jdi/VirtualMachineProxyImpl.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/utils/PackageUtils.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/utils/PackageUtils.java)
- [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/utils/ServerUtils.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/utils/ServerUtils.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/DocumentationTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/DocumentationTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/ExpressionTypeTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/ExpressionTypeTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/ExpressionTypeTestNew.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/ExpressionTypeTestNew.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/SymbolAtCursorTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/SymbolAtCursorTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/SymbolLookupTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/SymbolLookupTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/SymbolPositionTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/SymbolPositionTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/TypesTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/TypesTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/AnnotationRefsTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/AnnotationRefsTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/FindAllReferencesTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/FindAllReferencesTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/FindRefsInClassObjectTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/FindRefsInClassObjectTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/FindRefsInExprsTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/allreferences/FindRefsInExprsTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/expressions/QueryExpressionTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/expressions/QueryExpressionTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/typebynode/deprecated/TypeByMiscExprTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/typebynode/deprecated/TypeByMiscExprTest.java)
- [tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/typebynode/newapi/TypeByMiscExprTest.java](tests/ballerina-compiler-api-test/src/test/java/io/ballerina/semantic/api/test/typebynode/newapi/TypeByMiscExprTest.java)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/documentation_symbol_position_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/documentation_symbol_position_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/documentation_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/documentation_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/expressions_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/expressions_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/find-all-ref/find_ref_annotation_context.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/find-all-ref/find_ref_annotation_context.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/find-all-ref/find_refs_in_class_object.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/find-all-ref/find_refs_in_class_object.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/find-all-ref/find_var_ref_in_exprs.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/find-all-ref/find_var_ref_in_exprs.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/module_symbol_alias_import_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/module_symbol_alias_import_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_at_cursor_basic_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_at_cursor_basic_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_at_cursor_quoted_identifiers_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_at_cursor_quoted_identifiers_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_lookup_with_module_alias_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_lookup_with_module_alias_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_position_test.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/symbol_position_test.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/test-module-alias-project/Ballerina.toml](tests/ballerina-compiler-api-test/src/test/resources/test-src/test-module-alias-project/Ballerina.toml)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/test-module-alias-project/mod1.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/test-module-alias-project/mod1.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/Ballerina.toml](tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/Ballerina.toml)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/main.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/main.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/modules/bar/more_typedefs.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/modules/bar/more_typedefs.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/modules/bar/types.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/modules/bar/types.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/modules/foo/type_defs.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/types-project/modules/foo/type_defs.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/typesbir/Ballerina.toml](tests/ballerina-compiler-api-test/src/test/resources/test-src/typesbir/Ballerina.toml)
- [tests/ballerina-compiler-api-test/src/test/resources/test-src/typesbir/type_def.bal](tests/ballerina-compiler-api-test/src/test/resources/test-src/typesbir/type_def.bal)
- [tests/ballerina-compiler-api-test/src/test/resources/testng.xml](tests/ballerina-compiler-api-test/src/test/resources/testng.xml)
- [tests/jballerina-debugger-integration-test/src/main/java/org/ballerinalang/debugger/test/utils/BreakpointEventListener.java](tests/jballerina-debugger-integration-test/src/main/java/org/ballerinalang/debugger/test/utils/BreakpointEventListener.java)
- [tests/jballerina-debugger-integration-test/src/main/java/org/ballerinalang/debugger/test/utils/DebugServerEventHolder.java](tests/jballerina-debugger-integration-test/src/main/java/org/ballerinalang/debugger/test/utils/DebugServerEventHolder.java)
- [tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/BreakpointVerificationTest.java](tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/BreakpointVerificationTest.java)
- [tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/DebugInstructionTest.java](tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/DebugInstructionTest.java)
- [tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/RecursiveDebugTest.java](tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/RecursiveDebugTest.java)
- [tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/completions/DebugCompletionTest.java](tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/completions/DebugCompletionTest.java)
- [tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/breakpoint-verification-tests/Ballerina.toml](tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/breakpoint-verification-tests/Ballerina.toml)
- [tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/breakpoint-verification-tests/main.bal](tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/breakpoint-verification-tests/main.bal)
- [tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/recursive-tests/Ballerina.toml](tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/recursive-tests/Ballerina.toml)
- [tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/recursive-tests/main.bal](tests/jballerina-debugger-integration-test/src/test/resources/project-based-tests/recursive-tests/main.bal)

</details>



The Ballerina programming language is complemented by a rich set of development tools designed to enhance developer productivity. This document provides an overview of the key development tools available in the Ballerina ecosystem, their architecture, and how they interact with each other to provide a seamless development experience.

For more detailed information about specific tools, see the respective dedicated pages: [Language Server](#4.1), [Debug Adapter](#4.2), and [Semantic API](#4.3).

## Overview of Development Tools

Ballerina's development tools ecosystem consists of three primary components:

1. **Language Server**: Implements the Language Server Protocol (LSP) to provide IDE features such as code completion, hover information, diagnostics, and code navigation
2. **Debug Adapter**: Implements the Debug Adapter Protocol (DAP) to enable debugging Ballerina programs directly from IDEs
3. **Semantic API**: Provides programmatic access to semantic information about Ballerina code for tools and extensions

These tools are designed to work together and integrate with modern IDEs to create a comprehensive development environment for Ballerina.

## Architecture Overview

The following diagram illustrates the high-level architecture of Ballerina's development tools and their integration with IDEs:

```mermaid
graph TD
    subgraph "IDE Environment"
        IDE["IDE/Editor"]
    end
    
    subgraph "Ballerina Development Tools"
        IDE <--> |"LSP"| LS["Language Server"]
        IDE <--> |"DAP"| DA["Debug Adapter"]
        
        LS --> SM["Semantic Model"]
        LS --> WSM["Workspace Manager"]
        
        DA --> DExec["Debug Execution Manager"]
        DA --> BPProc["Breakpoint Processor"]
        DA --> EVProc["JDI Event Processor"]
        
        subgraph "Compiler Infrastructure"
            SM --> Compiler
            WSM --> Project
            Project --> Package
            Package --> Module
            Module --> Document
        end
    end
    
    DA <--> |"JDI"| JVM["Debuggee JVM"]
```

Sources: 
- [BallerinaLanguageServer.java:88-110](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java)
- [JBallerinaDebugServer.java:150-195](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java)
- [BallerinaSemanticModel.java:102-118](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java)

## Language Server

The Ballerina Language Server implements the Language Server Protocol to provide IDE features. It processes requests from IDEs and responds with appropriate information by leveraging the Semantic API and Workspace Manager.

```mermaid
graph TD
    subgraph "Language Server Components"
        LSClient["IDE Client"] <--> |"LSP"| BLS["BallerinaLanguageServer"]
        BLS --> BTDS["BallerinaTextDocumentService"]
        BLS --> BWS["BallerinaWorkspaceService"]
        
        BTDS --> CommonUtil["CommonUtil"]
        BTDS --> TypeChecker["TypeChecker"]
        BTDS --> CodeActions["CodeAction Providers"]
        BTDS --> SignatureHelpUtil["SignatureHelpUtil"]
        BTDS --> BWorkspace["BallerinaWorkspaceManager"]
        
        BWS --> CommandUtil["CommandUtil"]
        BWS --> DiagnosticsHelper["DiagnosticsHelper"]
    end
```

The Language Server provides features such as:

- Code completion with context-aware suggestions
- Hover information for symbols, types, and functions
- Go to definition and find references
- Signature help for function calls
- Diagnostics for syntax and semantic errors
- Code actions for quick fixes and refactoring
- Document formatting
- Workspace symbol search
- Semantic tokens for syntax highlighting

Sources:
- [BallerinaLanguageServer.java:115-206](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java)
- [BallerinaTextDocumentService.java:123-148](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java)
- [CommonUtil.java:90-105](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/utils/CommonUtil.java)

## Debug Adapter

The Ballerina Debug Adapter implements the Debug Adapter Protocol to enable debugging Ballerina programs from IDEs. It connects to the Java Debug Interface (JDI) to control and monitor the execution of Ballerina programs.

```mermaid
graph TD
    subgraph "Debug Adapter Architecture"
        DebugClient["IDE Debug Client"] <--> |"DAP"| JDS["JBallerinaDebugServer"]
        JDS --> JDIProc["JDIEventProcessor"]
        JDS --> BPProc["BreakpointProcessor"]
        JDS --> OutputLogger["DebugOutputLogger"]
        
        JDIProc --> StepRequests["Step Requests"]
        JDIProc --> ThreadManager["Thread Management"]
        JDIProc --> EventHandler["Event Handler"]
        
        BPProc --> BreakpointManager["Breakpoint Management"]
        BPProc --> SourceMapper["Source Mapping"]
        
        JDIProc <--> |"JDI"| DebuggeeJVM["Debuggee JVM"]
    end
```

The Debug Adapter supports:

- Launching and attaching to Ballerina programs
- Setting breakpoints, including conditional breakpoints and logpoints
- Stepping through code (step in, step over, step out)
- Inspecting variables and evaluating expressions
- Run in terminal integration
- Auto-completion in debug console
- Thread and stack frame navigation

Sources:
- [JBallerinaDebugServer.java:150-228](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java)
- [JDIEventProcessor.java:63-110](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JDIEventProcessor.java)
- [BreakpointProcessor.java](misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BreakpointProcessor.java)

## Semantic API

The Semantic API provides programmatic access to semantic information about Ballerina code. It is used by both the Language Server and Debug Adapter to analyze code and provide features.

```mermaid
graph TD
    subgraph "Semantic API Components"
        Client["API Consumer"] --> BSM["BallerinaSemanticModel"]
        
        BSM --> SymbolFinder["SymbolFinder"]
        BSM --> TypesFinder["Types"]
        BSM --> ReferenceFinder["ReferenceFinder"]
        
        SymbolFinder --> NodeFinder["NodeFinder"]
        SymbolFinder --> EnvironmentResolver["EnvironmentResolver"]
        
        ReferenceFinder --> SymbolVisitor["SymbolVisitor"]
        
        TypesFinder --> TypeParamResolver["TypeParamResolver"]
        TypesFinder --> TypeBuilder["TypeBuilder"]
    end
```

The Semantic API provides capabilities such as:

- Symbol lookup at a specific position
- Finding references to symbols
- Type information and type checking
- Retrieving all visible symbols in a given scope
- Diagnostics retrieval
- Expected type resolution
- Workspace symbol search

Sources:
- [BallerinaSemanticModel.java:102-118](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java)
- [SymbolFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/SymbolFinder.java)
- [ReferenceFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ReferenceFinder.java)
- [NodeFinder.java](compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/NodeFinder.java)

## Workspace Manager

The Workspace Manager handles project-related operations and provides access to Ballerina projects, modules, and documents.

```mermaid
graph TD
    subgraph "Workspace Manager"
        WSM["BallerinaWorkspaceManager"] --> ProjectContext["ProjectContext"]
        WSM --> PathResolver["Path Resolution"]
        
        ProjectContext --> Project["Project"]
        ProjectContext --> SourceRoot["Source Root"]
        
        Project --> Modules["Modules"]
        Project --> Package["Package"]
        Project --> Compilation["Compilation"]
        
        Modules --> Documents["Documents"]
        Documents --> SyntaxTree["Syntax Tree"]
        Documents --> SemanticModel["Semantic Model"]
    end
```

The Workspace Manager provides:

- Project loading and management
- Document creation, update, and tracking
- Source root and module path resolution
- Compilation of projects
- Access to semantic information through the Semantic API

Sources:
- [BallerinaWorkspaceManager.java:119-170](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/workspace/BallerinaWorkspaceManager.java)
- [BallerinaWorkspaceService.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaWorkspaceService.java)

## Integration with IDEs

Ballerina's development tools are designed to integrate with modern IDEs through standard protocols:

| Tool | Protocol | Integration Points |
|------|----------|-------------------|
| Language Server | Language Server Protocol (LSP) | Code editing features like completion, hover, navigation |
| Debug Adapter | Debug Adapter Protocol (DAP) | Debugging features like breakpoints, stepping, variable inspection |
| Semantic API | Internal API | Used by extensions and custom tools to analyze Ballerina code |

The integration allows IDEs like VS Code, IntelliJ IDEA, and others to provide a rich development experience for Ballerina without having to implement language-specific features directly.

```mermaid
graph TD
    subgraph "IDE Integration"
        VSCode["VS Code"] --> VSCodeExt["Ballerina Extension"]
        IntelliJ["IntelliJ IDEA"] --> IntelliJPlugin["Ballerina Plugin"]
        OtherIDE["Other IDEs"] --> LSPClient["LSP/DAP Client"]
        
        VSCodeExt --> LSP["LSP Connection"]
        VSCodeExt --> DAP["DAP Connection"]
        
        IntelliJPlugin --> LSP
        IntelliJPlugin --> DAP
        
        LSPClient --> LSP
        LSPClient --> DAP
        
        LSP --> LS["Language Server"]
        DAP --> DA["Debug Adapter"]
    end
```

Sources:
- [BallerinaLanguageServer.java:232-297](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java)
- [CommandUtil.java:36-94](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/CommandUtil.java)

## Conclusion

Ballerina's development tools provide a comprehensive suite of capabilities to enhance developer productivity. By implementing standard protocols like LSP and DAP, these tools integrate seamlessly with modern IDEs. The Language Server, Debug Adapter, and Semantic API work together to provide a cohesive development experience, from code editing to debugging and analysis.

These tools are built on top of the Ballerina compiler infrastructure, leveraging its capabilities for syntax parsing, semantic analysis, and code generation. Together, they form a powerful ecosystem that makes developing Ballerina applications more efficient and enjoyable.

---

