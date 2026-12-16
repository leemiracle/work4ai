<!-- source: DeepWiki mcp.deepwiki.com · repo ballerina-platform/ballerina-lang · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/daily_build.yml](.github/workflows/daily_build.yml)
- [.github/workflows/daily_spec_conformance_test_runner.yml](.github/workflows/daily_spec_conformance_test_runner.yml)
- [.github/workflows/nightly_publish_timestamped_release.yml](.github/workflows/nightly_publish_timestamped_release.yml)
- [.github/workflows/observe_package_push.yaml](.github/workflows/observe_package_push.yaml)
- [.github/workflows/publish_release.yml](.github/workflows/publish_release.yml)
- [.github/workflows/publish_timestamped_release.yml](.github/workflows/publish_timestamped_release.yml)
- [.github/workflows/pull_request_full_build.yml](.github/workflows/pull_request_full_build.yml)
- [.github/workflows/pull_request_ubuntu_build.yml](.github/workflows/pull_request_ubuntu_build.yml)
- [.github/workflows/pull_request_windows_build.yml](.github/workflows/pull_request_windows_build.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/trivy-scan.yml](.github/workflows/trivy-scan.yml)
- [build.gradle](build.gradle)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/HandleType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/HandleType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/ShapeAnalyzer.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/ShapeAnalyzer.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/TypeUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/TypeUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/ValueUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/ValueUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BFutureType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BFutureType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BHandleType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BHandleType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypeReferenceType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypeReferenceType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/SimpleTypeCheckFlyweightStore.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/SimpleTypeCheckFlyweightStore.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/TypeWithShape.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/TypeWithShape.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/TreeBuilder.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/TreeBuilder.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/tree/NodeKind.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/tree/NodeKind.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/BIRPackageSymbolEnter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/BIRPackageSymbolEnter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNode.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNode.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNonTerminator.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNonTerminator.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRTerminator.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRTerminator.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRVisitor.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRVisitor.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BirScope.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BirScope.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/InstructionKind.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/InstructionKind.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRBinaryWriter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRBinaryWriter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRInstructionWriter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRInstructionWriter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRTypeWriter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRTypeWriter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/ConstantPropagation.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/ConstantPropagation.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/parser/NodeCloner.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/parser/NodeCloner.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/CodeAnalyzer.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/CodeAnalyzer.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/DataflowAnalyzer.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/DataflowAnalyzer.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SemanticAnalyzer.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SemanticAnalyzer.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolEnter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolEnter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolResolver.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolResolver.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeParamAnalyzer.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeParamAnalyzer.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolTable.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolTable.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/tree/BLangNodeVisitor.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/tree/BLangNodeVisitor.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/ImmutableTypeCloner.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/ImmutableTypeCloner.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/TypeDefBuilderHelper.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/TypeDefBuilderHelper.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/programfile/ProgramFileConstants.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/programfile/ProgramFileConstants.java)
- [compiler/ballerina-lang/src/main/resources/compiler.properties](compiler/ballerina-lang/src/main/resources/compiler.properties)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/diagnostics/DiagnosticErrorCode.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/diagnostics/DiagnosticErrorCode.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/diagnostics/DiagnosticWarningCode.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/diagnostics/DiagnosticWarningCode.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractLexer.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractLexer.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractParser.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractParser.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractParserErrorHandler.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractParserErrorHandler.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaLexer.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaLexer.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParserErrorHandler.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParserErrorHandler.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/DocumentationLexer.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/DocumentationLexer.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/DocumentationParser.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/DocumentationParser.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/ParserMode.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/ParserMode.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/ParserRuleContext.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/ParserRuleContext.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/RegExpLexer.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/RegExpLexer.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/RegExpParser.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/RegExpParser.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/Result.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/Result.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/SyntaxErrors.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/SyntaxErrors.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/XMLParserErrorHandler.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/XMLParserErrorHandler.java)
- [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/syntax/tree/SyntaxKind.java](compiler/ballerina-parser/src/main/java/io/ballerina/compiler/syntax/tree/SyntaxKind.java)
- [compiler/ballerina-parser/src/main/resources/syntax_diagnostic_message.properties](compiler/ballerina-parser/src/main/resources/syntax_diagnostic_message.properties)
- [compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/syntax/expressions/QueryExpressionTest.java](compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/syntax/expressions/QueryExpressionTest.java)
- [compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/syntax/misc/DocumentationTest.java](compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/syntax/misc/DocumentationTest.java)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_39.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_39.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_40.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_40.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_41.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_41.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_42.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_42.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_43.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_43.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_44.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_44.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_45.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_45.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_47.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_47.json)
- [compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_48.json](compiler/ballerina-parser/src/test/resources/expressions/query-expr/query_expr_assert_48.json)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_03.json](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_03.json)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_06.json](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_06.json)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_20.json](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_20.json)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_21.json](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_21.json)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_22.json](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_assert_22.json)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_06.bal](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_06.bal)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_20.bal](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_20.bal)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_21.bal](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_21.bal)
- [compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_22.bal](compiler/ballerina-parser/src/test/resources/misc/documentation/doc_source_22.bal)
- [compiler/ballerina-tools-api/src/main/java/io/ballerina/tools/diagnostics/DiagnosticCode.java](compiler/ballerina-tools-api/src/main/java/io/ballerina/tools/diagnostics/DiagnosticCode.java)
- [docs/bir-spec/src/main/resources/kaitai/bir.ksy](docs/bir-spec/src/main/resources/kaitai/bir.ksy)
- [docs/bir-spec/src/test/java/org/ballerinalang/birspec/BIRSpecTest.java](docs/bir-spec/src/test/java/org/ballerinalang/birspec/BIRSpecTest.java)
- [docs/bir-spec/src/test/java/org/ballerinalang/birspec/BIRTestUtils.java](docs/bir-spec/src/test/java/org/ballerinalang/birspec/BIRTestUtils.java)
- [docs/bir-spec/src/test/resources/test-src/annotations.bal](docs/bir-spec/src/test/resources/test-src/annotations.bal)
- [docs/bir-spec/src/test/resources/test-src/documentations.bal](docs/bir-spec/src/test/resources/test-src/documentations.bal)
- [docs/bir-spec/src/test/resources/test-src/flow_control.bal](docs/bir-spec/src/test/resources/test-src/flow_control.bal)
- [docs/bir-spec/src/test/resources/test-src/functions.bal](docs/bir-spec/src/test/resources/test-src/functions.bal)
- [docs/bir-spec/src/test/resources/test-src/typedefs.bal](docs/bir-spec/src/test/resources/test-src/typedefs.bal)
- [docs/bir-spec/src/test/resources/test-src/types_and_operations.bal](docs/bir-spec/src/test/resources/test-src/types_and_operations.bal)
- [docs/bir-spec/src/test/resources/test-src/values.bal](docs/bir-spec/src/test/resources/test-src/values.bal)
- [gradle.properties](gradle.properties)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/EnsureType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/EnsureType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromBalString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromBalString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonDecimalString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonDecimalString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonFloatString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonFloatString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonStringWithType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonStringWithType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java)
- [langlib/langlib-test/src/test/java/org/ballerinalang/langlib/test/LangLibValueTest.java](langlib/langlib-test/src/test/java/org/ballerinalang/langlib/test/LangLibValueTest.java)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_fromBalString_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_fromBalString_test.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_fromJson_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_fromJson_test.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_test.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_test_negative.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_test_negative.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_toBalString_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_toBalString_test.bal)
- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/ExecuteCommandContext.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/ExecuteCommandContext.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaWorkspaceService.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaWorkspaceService.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/codeaction/providers/imports/PullModuleCodeAction.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/codeaction/providers/imports/PullModuleCodeAction.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/CommandUtil.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/CommandUtil.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddAllDocumentationExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddAllDocumentationExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddDocumentationExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddDocumentationExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/PullModuleExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/PullModuleExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/constants/CommandConstants.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/constants/CommandConstants.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/utils/CommonUtil.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/utils/CommonUtil.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/ExecuteCommandContextImpl.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/ExecuteCommandContextImpl.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/signature/SignatureHelpUtil.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/signature/SignatureHelpUtil.java)
- [language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/codeaction/PullModuleCodeActionTest.java](language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/codeaction/PullModuleCodeActionTest.java)
- [language-server/modules/langserver-core/src/test/resources/testng.xml](language-server/modules/langserver-core/src/test/resources/testng.xml)
- [misc/formatter/modules/formatter-core/src/test/java/org/ballerinalang/formatter/core/ParserTestFormatter.java](misc/formatter/modules/formatter-core/src/test/java/org/ballerinalang/formatter/core/ParserTestFormatter.java)
- [misc/testerina/LICENSE](misc/testerina/LICENSE)
- [misc/testerina/modules/testerina-core/src/main/java/Builder.java](misc/testerina/modules/testerina-core/src/main/java/Builder.java)
- [misc/testerina/modules/testerina-core/src/main/java/org/ballerinalang/testerina/natives/Executor.java](misc/testerina/modules/testerina-core/src/main/java/org/ballerinalang/testerina/natives/Executor.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/JsonValues.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/JsonValues.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/Stream.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/Stream.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/bala/types/UnionTypeWithNullLiteralBalaTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/bala/types/UnionTypeWithNullLiteralBalaTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/any/BAnyTypeSuccessScenariosTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/any/BAnyTypeSuccessScenariosTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/BJSONValueTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/BJSONValueTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONLibraryTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONLibraryTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/string/StringUtilsTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/string/StringUtilsTest.java)
- [tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test.bal](tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test_negative.bal](tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test_negative.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/bala/test_projects/test-union-type-with-null-literal/test_type.bal](tests/jballerina-unit-test/src/test/resources/test-src/bala/test_projects/test-union-type-with-null-literal/test_type.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/expressions/template-expr.bal](tests/jballerina-unit-test/src/test/resources/test-src/expressions/template-expr.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/Ballerina.toml](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/Ballerina.toml)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/main.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/main.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/largeJsonString.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/largeJsonString.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/main.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/main.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/Ballerina.toml](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/Ballerina.toml)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/main.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/main.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/modules/jsons/jsons.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/modules/jsons/jsons.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-test.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-test.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value-negative.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value-negative.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/string/string-utils.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/string/string-utils.bal)

</details>



This document provides a comprehensive introduction to the Ballerina programming language repository architecture. It explains the core components of the Ballerina language implementation, their responsibilities, and how they interact to transform Ballerina source code into executable programs. 

Ballerina is a modern programming language designed for integration, with first-class support for distributed systems, network services, and cloud computing. This overview focuses on the internal architecture of the compiler, runtime, and development tools within the Ballerina repository.

## Repository Structure

The Ballerina language repository is organized around several core components:

1. **Compiler Pipeline**: Transforms source code into executable code
2. **Runtime System**: Executes Ballerina programs
3. **Language Services**: Provides IDE support (code completion, diagnostics, etc.)
4. **Build System**: Manages project building and distribution

```mermaid
graph TB
    subgraph "Ballerina Repository"
        Compiler["Compiler Pipeline"]
        Runtime["Runtime System"]
        LangServices["Language Services"]
        BuildSystem["Build and Distribution"]
        
        Compiler --> Runtime
        LangServices --> Compiler
        BuildSystem --> Compiler
        BuildSystem --> Runtime
        BuildSystem --> LangServices
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:1-100](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java:1-100](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:1-100]()

## Compiler Pipeline Architecture

The Ballerina compiler follows a multi-phase design that systematically transforms source code into executable programs.

```mermaid
graph TD
    subgraph "Parsing Phase"
        Source["Source Code"] --> BParser["BallerinaParser"]
        BParser --> SyntaxTree["Syntax Tree"]
    end
    
    subgraph "Semantic Analysis Phase"
        SyntaxTree --> SemanticModel["BallerinaSemanticModel"]
        SemanticModel --> SymbolEnter["SymbolEnter"]
        SymbolEnter --> SymbolTable["SymbolTable"]
        SymbolTable --> SymbolResolver["SymbolResolver"]
        SymbolResolver --> TypeChecker["TypeChecker"]
        TypeChecker --> Desugar["Desugar"]
        Desugar --> CodeAnalyzer["CodeAnalyzer"]
    end
    
    subgraph "IR Generation Phase"
        Desugar --> BIRGen["BIRGen"]
        BIRGen --> BIRPkg["BIR Package"]
    end
    
    subgraph "Code Generation Phase"
        BIRPkg --> JvmCodeGen["JVM Code Generator"]
        JvmCodeGen --> CompiledJarFile["Compiled JAR File"]
    end
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:87-104](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SemanticAnalyzer.java:258-313](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:248-356](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java:360-488](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:18-68]()

### Parsing Phase

The parsing phase transforms source code into a structured syntax tree using the BallerinaParser. This phase handles lexical analysis, syntax recognition, and error recovery.

Key components:
- **BallerinaParser**: A recursive-descent parser that creates the syntax tree
- **BallerinaParserErrorHandler**: Provides error recovery during parsing
- **Syntax Tree**: The output structure representing the source code's syntax

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:87-104](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParserErrorHandler.java:18-30]()

### Semantic Analysis Phase

The semantic analysis phase validates the program's correctness, performs type checking, and resolves symbols. This is the most complex phase of the compiler pipeline.

Key components:
- **SymbolEnter**: Defines symbols for variables, functions, types, etc.
- **SymbolTable**: Stores and manages all symbols
- **SymbolResolver**: Resolves symbol references
- **TypeChecker**: Ensures type correctness and performs type inference
- **Desugar**: Transforms complex language constructs into simpler ones
- **CodeAnalyzer**: Performs additional validity checks

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolEnter.java:222-280](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolTable.java:174-217](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolResolver.java:151-240](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:248-356](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java:360-488](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/CodeAnalyzer.java:18-84]()

### Intermediate Representation (BIR) Generation Phase

After semantic analysis, the compiler transforms the annotated syntax tree into Ballerina Intermediate Representation (BIR), which is a simpler form optimized for code generation.

Key components:
- **BIRGen**: Transforms the desugared syntax tree into BIR
- **BIR Package**: The intermediate representation structure
- **BIR Optimizer**: Performs optimizations on the BIR

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:18-100](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/BIRPackageSymbolEnter.java:18-85]()

### Code Generation Phase

The final compiler phase transforms BIR into executable JVM bytecode. 

Key components:
- **JVM Code Generator**: Transforms BIR into JVM bytecode
- **Binary Writer**: Writes BIR to binary format for cross-compilation
- **Jar File Generator**: Creates executable JAR files

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRBinaryWriter.java:1-20](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRInstructionWriter.java:1-20]()

## Type System

Ballerina's type system is a core component of both the compiler and runtime system, providing static and dynamic type checking.

```mermaid
graph TD
    subgraph "Type System Components"
        TypeChecker["TypeChecker"] --> Types["Types"]
        Types --> SymbolTable["SymbolTable"]
        TypeChecker --> TypeNarrower["TypeNarrower"]
        TypeChecker --> TypeResolver["TypeResolver"]
        RuntimeTypeChecker["RuntimeTypeChecker"] --> TypeConverter["TypeConverter"]
        TypeChecker <-.-> RuntimeTypeChecker
    end
    
    subgraph "Type Hierarchy"
        anyType["any"] --> anydata["anydata"]
        anydata --> primitive["Primitive Types"]
        primitive --> number["number"]
        primitive --> boolean["boolean"]
        primitive --> string["string"]
        primitive --> nil["nil"]
        number --> int["int"]
        number --> float["float"]
        number --> decimal["decimal"]
        anydata --> reference["Reference Types"]
        reference --> map["map"]
        reference --> array["array"]
        reference --> record["record"]
        reference --> xml["xml"]
        reference --> table["table"]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:248-356](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java:174-249](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolTable.java:174-217](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:18-68](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:1-20]()

Key aspects of the type system:
- **Static Type Checking**: Performed by the compiler's `TypeChecker`
- **Dynamic Type Checking**: Performed by the runtime's `TypeChecker`
- **Type Inference**: The compiler can infer types when not explicitly specified
- **Union and Intersection Types**: Support for complex type compositions
- **Type Narrowing**: Ability to narrow types based on context

## Language Server Architecture

The language server provides IDE integration via the Language Server Protocol (LSP), enabling features like code completion, diagnostics, and navigation.

```mermaid
graph TD
    subgraph "Language Server"
        Client["IDE Client"] <--> |"LSP"| BLS["BallerinaLanguageServer"]
        BLS --> BTDS["BallerinaTextDocumentService"]
        BLS --> BWS["BallerinaWorkspaceService"]
        
        BTDS --> CommonUtil["CommonUtil"]
        BTDS --> Completions["Completion Providers"]
        BTDS --> CodeActions["CodeAction Providers"]
        BTDS --> Formatting["Formatter"]
    end
    
    subgraph "Debug Adapter"
        DebugClient["IDE Debug Client"] <--> |"DAP"| BDS["BallerinaDebugServer"]
        BDS --> JDIProc["JDI Event Processor"]
        BDS --> BPProc["Breakpoint Processor"]
    end
    
    BLS --> CompilerFacade["Compiler API"]
    CompilerFacade --> SemanticModel["Semantic Model"]
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:1-50](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:1-100](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/utils/CommonUtil.java:90-140]()

## Build and Distribution System

The Ballerina project uses a Gradle-based build system with GitHub Actions for CI/CD.

```mermaid
graph TD
    subgraph "Build System"
        GradleProps["gradle.properties"] --> BuildGradle["build.gradle"]
        BuildGradle --> JBalTools["jballerina-tools"]
        BuildGradle --> JBal["jballerina"]
        
        GithubActions["GitHub Actions"] --> PR_Build["PR Build Workflow"]
        GithubActions --> Daily_Build["Daily Build"]
        GithubActions --> Release["Release Workflow"]
    end
    
    subgraph "Distribution Components"
        JBalTools --> LangServer["Language Server"]
        JBalTools --> DebugAdapter["Debug Adapter"]
        JBalTools --> Docs["Documentation"]
        JBalTools --> CLI["Ballerina CLI"]
        JBal --> Runtime["Runtime"]
        JBal --> CoreLibs["Core Libraries"]
    end
    
    Release --> PackagedDist["Packaged Distribution"]
```

Sources: [gradle.properties:1-14](), [.github/workflows/pull_request_ubuntu_build.yml:1-14]()

Key version information:
- Ballerina version: `2201.13.0-SNAPSHOT` (from gradle.properties)
- API docs version: `1.0.0`
- Specification version: `2024R1`

## Integration Between Major Systems

The following diagram shows how the major components of the Ballerina repository interact with each other:

```mermaid
graph TD
    subgraph "Development Tools"
        IDE["IDE/Editor"] --> LS["Language Server"]
        IDE --> DA["Debug Adapter"]
        IDE --> CLI["Ballerina CLI"]
    end
    
    subgraph "Compiler Pipeline"
        SRC["Source Code"] --> Parser["Parser"]
        Parser --> SemAnalysis["Semantic Analysis"]
        SemAnalysis --> BIR["BIR Generator"]
        BIR --> CodeGen["Code Generator"]
        CodeGen --> Executable["Executable"]
    end
    
    subgraph "Runtime Environment"
        Executable --> BVM["Ballerina VM"]
        BVM --> RTTypeCheck["Runtime Type Checking"]
        BVM --> StdLib["Standard Libraries"]
    end
    
    LS --> Parser
    LS --> SemAnalysis
    DA --> BVM
    CLI --> Parser
    CLI --> SemAnalysis
    CLI --> BIR
    CLI --> CodeGen
    
    SemAnalysis -.-> RTTypeCheck
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:248-356](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:18-68](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:1-50]()

## Error Handling

Ballerina's error handling is integrated throughout the compiler and runtime:

- **Compiler Diagnostics**: Errors and warnings are handled by `BLangDiagnosticLog` and reported using error codes defined in `DiagnosticErrorCode`
- **Parser Error Recovery**: The parser has sophisticated error recovery to continue parsing despite errors
- **Runtime Error Handling**: The runtime has error types and mechanisms for error propagation

Sources: [compiler/ballerina-lang/src/main/resources/compiler.properties:1-100](), [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java:28-65](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParserErrorHandler.java:18-30]()

## Conclusion

The Ballerina repository implements a sophisticated programming language with an advanced compiler, runtime system, and development tools. The modular architecture enables clear separation of concerns while allowing integration between components. This design supports Ballerina's core features like first-class concurrency, network awareness, and strong type checking.

For more details about specific components:
- Compiler Pipeline [2]
- Runtime System [3]
- Development Tools [4]
- Build System and Distribution [5]

---

