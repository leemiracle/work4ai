# Page: Overview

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

# Page: Compiler Pipeline

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/TreeBuilder.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/TreeBuilder.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/tree/NodeKind.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/tree/NodeKind.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/BIRPackageSymbolEnter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/BIRPackageSymbolEnter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCastGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCastGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCodeGenUtil.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCodeGenUtil.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmConstants.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmConstants.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmDesugarPhase.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmDesugarPhase.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmInstructionGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmInstructionGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmSignatures.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmSignatures.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTerminatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTerminatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmValueGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmValueGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/ExternalMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/ExternalMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/InteropMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/InteropMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ConfigMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ConfigMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/InitMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/InitMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MainMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MainMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGenUtils.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGenUtils.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ModuleStopMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ModuleStopMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmConstantsGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmConstantsGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmCreateTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmCreateTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmMethodsSplitter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmMethodsSplitter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmValueCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmValueCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmErrorCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmErrorCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmObjectCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmObjectCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmRecordCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmRecordCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmErrorTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmErrorTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmObjectTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmObjectTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmRecordTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmRecordTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmTupleTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmTupleTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmUnionTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmUnionTypeGen.java)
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
- [misc/formatter/modules/formatter-core/src/test/java/org/ballerinalang/formatter/core/ParserTestFormatter.java](misc/formatter/modules/formatter-core/src/test/java/org/ballerinalang/formatter/core/ParserTestFormatter.java)

</details>



The Ballerina compiler pipeline is responsible for transforming Ballerina source code into executable JVM bytecode. This document describes the overall structure of the compiler pipeline and explains how source code flows through various stages of transformation. For details about specific compiler components, see the related wiki pages for [Parser and Syntax Analysis](#2.1), [Semantic Analysis and Type Checking](#2.2), [Ballerina Intermediate Representation (BIR)](#2.3), and [Code Generation](#2.4).

## Overall Pipeline Structure

The Ballerina compiler follows a traditional multi-phase compiler design, with each phase building upon the output of the previous phase:

```mermaid
graph TD
    Source["Source Code"] --> Parser["Parser"]
    Parser --> SyntaxTree["Syntax Tree"]
    SyntaxTree --> SymbolEnter["SymbolEnter"]
    SymbolEnter --> SymbolTable["Symbol Table"]
    SyntaxTree --> SemanticAnalyzer["SemanticAnalyzer"]
    SymbolTable --> SemanticAnalyzer
    SemanticAnalyzer --> TypeChecker["TypeChecker"]
    TypeChecker --> Desugar["Desugar"]
    Desugar --> CodeAnalyzer["CodeAnalyzer"]
    CodeAnalyzer --> BIRGen["BIRGen"]
    BIRGen --> BIRPkg["BIR Package"]
    BIRPkg --> JvmPackageGen["JvmPackageGen"]
    JvmPackageGen --> ByteCode["JVM Bytecode"]
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SemanticAnalyzer.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolEnter.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java]()

## Parsing Phase

The parsing phase converts source code into a syntax tree representation. This phase is implemented by the `BallerinaParser` class, which is a recursive-descent LL(k) parser.

```mermaid
graph TD
    SourceCode["Source Code"] --> TokenReader["AbstractTokenReader"]
    TokenReader --> Parser["BallerinaParser"]
    Parser -- "Error Recovery" --> ErrorHandler["BallerinaParserErrorHandler"]
    Parser --> SyntaxTree["Syntax Tree"]
```

The parser reads tokens from the source code, recognizes language constructs according to the Ballerina grammar, and builds a syntax tree. It includes error recovery mechanisms to handle syntax errors and continue parsing.

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:87-104](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParserErrorHandler.java]()

## Symbol Entry and Semantic Analysis Phase

After parsing, the compiler enters symbols into the symbol table and validates the program's semantics. This phase is handled by several components:

```mermaid
graph TD
    SyntaxTree["Syntax Tree"] --> SymbolEnter["SymbolEnter"]
    SymbolEnter --> SymbolTable["Symbol Table"]
    
    SyntaxTree --> SemanticAnalyzer["SemanticAnalyzer"]
    SymbolTable --> SemanticAnalyzer
    SemanticAnalyzer --> TypedTree["Typed Syntax Tree"]
    
    TypedTree --> TypeChecker["TypeChecker"]
    SymbolTable --> TypeChecker
    TypeChecker --> Desugar["Desugar"]
    
    Desugar --> CodeAnalyzer["CodeAnalyzer"]
    SymbolTable --> SymbolResolver["SymbolResolver"]
    TypeChecker -- "uses" --> SymbolResolver
    TypeChecker -- "uses" --> Types["Types"]
```

### SymbolEnter

The `SymbolEnter` class defines symbols for declarations in the program and enters them into the symbol table. It processes package-level declarations, type definitions, functions, variables, and other symbols.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolEnter.java:288-390]()

### SemanticAnalyzer

The `SemanticAnalyzer` class validates the semantics of the program, including variable usage, control flow, and other language-specific rules.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SemanticAnalyzer.java:288-390]()

### TypeChecker

The `TypeChecker` class performs type checking and ensures type compatibility. It validates expressions, statements, and function calls against their expected types.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:326-456]()

### Desugar

The `Desugar` class transforms high-level language constructs (syntactic sugar) into simpler forms that are easier to handle in later stages of compilation.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java:488-492]()

### CodeAnalyzer

The `CodeAnalyzer` class performs additional analyses, including data flow analysis and code validations.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/CodeAnalyzer.java]()

## BIR Generation Phase

After semantic analysis, the compiler generates a Ballerina Intermediate Representation (BIR) of the program:

```mermaid
graph TD
    DesugarAST["Desugared AST"] --> BIRGen["BIRGen"]
    BIRGen --> BIRPackage["BIR Package"]
    BIRPackage --> BIRFunctions["BIR Functions"]
    BIRPackage --> BIRTypes["BIR Types"]
    BIRPackage --> BIRVars["BIR Global Variables"]
    BIRFunctions --> BasicBlocks["Basic Blocks"]
    BasicBlocks --> Instructions["BIR Instructions"]
    BasicBlocks --> Terminators["BIR Terminators"]
```

The `BIRGen` class transforms the typed and desugared syntax tree into BIR, which is closer to the target machine code but still platform-independent. BIR consists of packages, functions, types, variables, and instructions organized into basic blocks.

BIR is stored in a serializable format that can be written to disk and read back later, allowing for separate compilation and linking.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRBinaryWriter.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRInstructionWriter.java]()

## JVM Code Generation Phase

The final phase of the compiler pipeline transforms BIR into JVM bytecode:

```mermaid
graph TD
    BIRPackage["BIR Package"] --> JvmPackageGen["JvmPackageGen"]
    JvmPackageGen --> JvmTypeGen["JvmTypeGen"]
    JvmPackageGen --> JvmValueGen["JvmValueGen"]
    JvmPackageGen --> JvmMethodGen["JvmMethodGen"]
    JvmMethodGen --> JvmInstructionGen["JvmInstructionGen"]
    JvmMethodGen --> JvmTerminatorGen["JvmTerminatorGen"]
    JvmTypeGen --> ClassWriter["ClassWriter"]
    JvmValueGen --> ClassWriter
    JvmInstructionGen --> MethodVisitor["MethodVisitor"]
    JvmTerminatorGen --> MethodVisitor
    ClassWriter --> JarFile["Compiled JAR File"]
    MethodVisitor --> JarFile
```

### JvmPackageGen

The `JvmPackageGen` class coordinates the overall code generation process, working with specialized generators for types, values, methods, and instructions.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java]()

### Specialized Generators

Several specialized generators handle different aspects of code generation:

- `JvmTypeGen`: Generates JVM classes for Ballerina types
- `JvmValueGen`: Generates code for Ballerina values and data structures
- `JvmMethodGen`: Generates JVM methods for Ballerina functions
- `JvmInstructionGen`: Generates JVM bytecode instructions for BIR instructions
- `JvmTerminatorGen`: Generates JVM bytecode for BIR terminators (e.g., return, branch)

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTypeGen.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmValueGen.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmInstructionGen.java](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTerminatorGen.java]()

## Error Handling Throughout the Pipeline

The compiler pipeline includes error handling at each phase to report issues to the user and possibly recover from certain errors:

```mermaid
graph TD
    Source["Source Code"] --> Parser["Parser"]
    Parser -- "Syntax Errors" --> DiagnosticLog["BLangDiagnosticLog"]
    SemanticAnalyzer["SemanticAnalyzer"] -- "Semantic Errors" --> DiagnosticLog
    TypeChecker["TypeChecker"] -- "Type Errors" --> DiagnosticLog
    Desugar["Desugar"] -- "Transformation Errors" --> DiagnosticLog
    CodeAnalyzer["CodeAnalyzer"] -- "Analysis Errors" --> DiagnosticLog
    BIRGen["BIRGen"] -- "BIR Generation Errors" --> DiagnosticLog
    JvmGen["JVM Code Generation"] -- "Code Gen Errors" --> DiagnosticLog
    DiagnosticLog --> User["User"]
```

Error codes and messages are defined in `DiagnosticErrorCode` enum and the `compiler.properties` file.

Sources: [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java](), [compiler/ballerina-lang/src/main/resources/compiler.properties]()

## Key Compiler Components and Their Relationships

The diagram below shows the key compiler components and their relationships:

```mermaid
graph TD
    subgraph "Front End"
        Parser["BallerinaParser"] --> SymbolEnter["SymbolEnter"]
        SymbolEnter --> SymbolTable["SymbolTable"]
        SymbolEnter --> SemanticAnalyzer["SemanticAnalyzer"]
        SemanticAnalyzer --> TypeChecker["TypeChecker"]
        SymbolTable --> SymbolResolver["SymbolResolver"]
        SymbolResolver --> TypeChecker
        TypeChecker --> Desugar["Desugar"]
        Desugar --> CodeAnalyzer["CodeAnalyzer"]
    end
    
    subgraph "Middle End"
        CodeAnalyzer --> BIRGen["BIRGen"]
        BIRGen --> BIRWriter["BIR Writer"]
    end
    
    subgraph "Back End"
        BIRWriter --> JvmPackageGen["JvmPackageGen"]
        JvmPackageGen --> JvmTypeGen["JvmTypeGen"]
        JvmPackageGen --> JvmValueGen["JvmValueGen"]
        JvmPackageGen --> JvmMethodGen["JvmMethodGen"]
        JvmMethodGen --> JvmInstructionGen["JvmInstructionGen"]
        JvmMethodGen --> JvmTerminatorGen["JvmTerminatorGen"]
    end
```

Sources: All previously cited files.

## Compilation Phases and Data Flow

The diagram below illustrates how data flows through the compilation process:

```mermaid
graph LR
    Source["Source Code (.bal)"] --> SyntaxTree["Syntax Tree"]
    SyntaxTree --> TypedTree["Typed Syntax Tree"]
    TypedTree --> DesugarTree["Desugared Tree"]
    DesugarTree --> BIR["BIR (.bir)"]
    BIR --> Bytecode["JVM Bytecode (.class)"]
    Bytecode --> JAR["Compiled JAR"]
```

Each transformation refines the program representation toward the target platform, gradually lowering the abstraction level and adding detail needed for execution.

## Conclusion

The Ballerina compiler pipeline transforms source code through a series of well-defined phases, each building on the output of the previous phase. The pipeline leverages traditional compiler design principles while incorporating features specific to the Ballerina language, such as its type system and concurrency model.

Understanding this pipeline is essential for anyone wanting to modify the compiler, develop tools that interact with the compiler, or gain deeper insight into how Ballerina programs are transformed into executable code.

---

# Page: Parser and Syntax Analysis

# Parser and Syntax Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/ServiceDesugar.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/ServiceDesugar.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/TransactionDesugar.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/TransactionDesugar.java)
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
- [compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/ParserTestUtils.java](compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/ParserTestUtils.java)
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
- [compiler/ballerina-treegen/src/main/resources/syntax_tree_descriptor.json](compiler/ballerina-treegen/src/main/resources/syntax_tree_descriptor.json)
- [misc/formatter/modules/formatter-core/src/test/java/org/ballerinalang/formatter/core/ParserTestFormatter.java](misc/formatter/modules/formatter-core/src/test/java/org/ballerinalang/formatter/core/ParserTestFormatter.java)

</details>



This page provides a comprehensive technical overview of Ballerina's parser and syntax analysis system. It covers the lexical and syntactic analysis stages of the Ballerina compiler pipeline, which transform source code into a structured syntax tree ready for semantic analysis.

For information on semantic analysis and type checking that follows this stage, see [Semantic Analysis and Type Checking](#2.2).

## Overview of the Parser System

The Ballerina parser implements a recursive-descent parsing approach with sophisticated error recovery mechanisms. It transforms source code through multiple stages, from raw text to a well-formed syntax tree.

```mermaid
flowchart LR
    src["Source Code"] --> lexer["BallerinaLexer"]
    lexer --> reader["TokenReader"]
    reader --> parser["BallerinaParser"]
    parser --> tree["Syntax Tree"]
    parser -.-> errorHandler["BallerinaParserErrorHandler"]
    error["Error Recovery"] -.-> errorHandler
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:87-470](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaLexer.java:35-67]()

## Parser Architecture

The parser system follows a multi-tier architecture with distinct components handling different aspects of syntax analysis:

```mermaid
classDiagram
    class AbstractLexer {
        +nextToken()
        #reader: CharReader
        #mode: ParserMode
    }
    
    class BallerinaLexer {
        +nextToken()
        -readToken()
        -processLeadingTrivia()
    }
    
    class AbstractParser {
        +parse()
        #consume()
        #peek()
        #recover()
    }
    
    class BallerinaParser {
        +parse()
        -parseCompUnit()
        -parseTopLevelNode()
        -parseStatement()
        -parseExpression()
    }
    
    class AbstractParserErrorHandler {
        +recover()
        #LOOKAHEAD_LIMIT
    }
    
    class BallerinaParserErrorHandler {
        -static ParserRuleContext[][] PRODUCTIONS
    }
    
    AbstractLexer <|-- BallerinaLexer
    AbstractLexer <|-- RegExpLexer
    AbstractLexer <|-- DocumentationLexer
    
    AbstractParser <|-- BallerinaParser
    AbstractParser <|-- RegExpParser
    AbstractParser <|-- DocumentationParser
    
    AbstractParserErrorHandler <|-- BallerinaParserErrorHandler
    
    BallerinaParser --> BallerinaParserErrorHandler: uses
    BallerinaParser --> AbstractTokenReader: reads tokens from
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:87-103](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaLexer.java:35-67](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractParser.java:37-45]()

### Parsing Modes

The parser operates in different modes depending on the context, allowing it to handle specialized language constructs:

| Mode | Description | Used For |
|------|-------------|----------|
| DEFAULT | Standard parsing mode | Normal Ballerina code |
| TEMPLATE | Template literal parsing | String templates, XML templates |
| INTERPOLATION | Interpolation expression parsing | Expressions inside templates |
| REGEXP | Regular expression parsing | Regular expression literals |
| IMPORT | Import declaration parsing | Import statements |
| DOC_INTERNAL | Documentation parsing | Documentation comments |

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/ParserMode.java:25-50]()

## Lexical Analysis

The lexical analysis phase, implemented by `BallerinaLexer`, converts source code into a stream of tokens that the parser can consume.

### Token Types

Tokens in Ballerina are categorized into several groups:

```mermaid
graph TD
    Token["Token (STToken)"] --> Keywords["Keywords"]
    Token --> Separators["Separators"]
    Token --> Operators["Operators"]
    Token --> Literals["Literals"]
    Token --> Identifiers["Identifiers"]
    Token --> Trivia["Trivia"]
    
    Keywords --> kw1["function/if/while/etc."]
    Separators --> sep1["{, }, (, ), ;, etc."]
    Operators --> op1["+, -, *, /, etc."]
    Literals --> lit1["numeric/string/boolean"]
    Identifiers --> id1["variable/function names"]
    Trivia --> tr1["whitespace/comments"]
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/syntax/tree/SyntaxKind.java:25-134](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaLexer.java:73-200]()

### Lexer Implementation

The `BallerinaLexer` implements token recognition through character-by-character processing:

```mermaid
flowchart TB
    start["Start"] --> eof{"Is EOF?"}
    eof -->|Yes| ret_eof["Return EOF token"]
    eof -->|No| read["Read next character"]
    read --> cat{"Categorize"}
    cat -->|Letter| ident["Process identifier"]
    cat -->|Digit| number["Process number"]
    cat -->|Quote| string["Process string"]
    cat -->|Symbol| symbol["Process symbol"]
    cat -->|Whitespace| ws["Process whitespace"]
    
    ident --> ret["Return token"]
    number --> ret
    string --> ret
    symbol --> ret
    ws --> trivStart["Start trivia collection"]
    trivStart --> nextTok["Continue to next token"]
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaLexer.java:73-200](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractLexer.java:1-30]()

## Syntax Analysis (Parsing)

The `BallerinaParser` implements a recursive descent approach, with methods for each grammar production. It consumes tokens to build a syntax tree.

### Parser Rule Contexts

Parsing is context-sensitive, with the `ParserRuleContext` enum defining possible parsing contexts:

| Context Category | Examples |
|------------------|----------|
| Top-level Contexts | COMP_UNIT, TOP_LEVEL_NODE |
| Declaration Contexts | FUNC_DEF, MODULE_TYPE_DEFINITION |
| Statement Contexts | STATEMENT, BLOCK_STMT |
| Expression Contexts | EXPRESSION, VARIABLE_REF |
| Type Contexts | TYPE_DESCRIPTOR, ARRAY_TYPE_DESCRIPTOR |

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/ParserRuleContext.java:26-666]()

### Syntax Tree Structure

The parser builds a syntax tree with a hierarchical structure, as defined in the syntax descriptor:

```mermaid
classDiagram
    class Node {
        +kind: SyntaxKind
        +width: int
    }
    
    class ModulePartNode {
        +imports: ImportDeclarationNode[]
        +members: ModuleMemberDeclarationNode[]
        +eofToken: Token
    }
    
    class ModuleMemberDeclarationNode {
        <<abstract>>
    }
    
    class FunctionDefinitionNode {
        +metadata: MetadataNode
        +qualifierList: Token[]
        +functionKeyword: Token
        +functionName: IdentifierToken
        +functionSignature: FunctionSignatureNode
        +functionBody: FunctionBodyNode
    }
    
    class StatementNode {
        <<abstract>>
    }
    
    class ExpressionNode {
        <<abstract>>
    }
    
    Node <|-- ModulePartNode
    Node <|-- ModuleMemberDeclarationNode
    Node <|-- StatementNode
    Node <|-- ExpressionNode
    
    ModuleMemberDeclarationNode <|-- FunctionDefinitionNode
    ModuleMemberDeclarationNode <|-- TypeDefinitionNode
    ModuleMemberDeclarationNode <|-- ServiceDeclarationNode
    
    StatementNode <|-- BlockStatementNode
    StatementNode <|-- VariableDeclarationNode
    StatementNode <|-- AssignmentStatementNode
    
    ExpressionNode <|-- BinaryExpressionNode
    ExpressionNode <|-- FunctionCallExpressionNode
    ExpressionNode <|-- LiteralExpressionNode
```

Sources: [compiler/ballerina-treegen/src/main/resources/syntax_tree_descriptor.json:1-50](), [compiler/ballerina-treegen/src/main/resources/syntax_tree_descriptor.json:100-150](), [compiler/ballerina-treegen/src/main/resources/syntax_tree_descriptor.json:200-250]()

### The Parsing Process

The parsing process starts from the entry point method `parse()`, which initiates parsing from a specific context:

```mermaid
flowchart TD
    parse["parse()"] --> ctx{"Context?"}
    ctx -->|COMP_UNIT| parseCompUnit["parseCompUnit()"]
    ctx -->|TOP_LEVEL_NODE| parseTopNode["parseTopLevelNode()"]
    ctx -->|STATEMENT| parseStmt["parseStatement()"]
    ctx -->|EXPRESSION| parseExpr["parseExpression()"]
    
    parseCompUnit --> buildModule["Build ModulePartNode"]
    parseTopNode --> buildTop["Build Top-Level Node"]
    parseStmt --> buildStmt["Build Statement Node"]
    parseExpr --> buildExpr["Build Expression Node"]
    
    buildModule --> syntaxTree["Syntax Tree"]
    buildTop --> syntaxTree
    buildStmt --> syntaxTree
    buildExpr --> syntaxTree
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:400-421](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:432-470]()

### Node Factory

The parser uses factory methods to create syntax tree nodes:

```
parseTopLevelNode()
  ├── parseFunction() → STNodeFactory.createFunctionDefinitionNode()
  ├── parseTypeDefinition() → STNodeFactory.createTypeDefinitionNode()
  ├── parseService() → STNodeFactory.createServiceDeclarationNode()
  └── etc.
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:477-537]()

## Error Recovery and Diagnostics

The parser includes a sophisticated error recovery system that attempts to continue parsing despite syntax errors.

### Error Recovery Strategy

The error recovery process follows these steps:

```mermaid
flowchart TB
    error["Syntax Error"] --> analyze["Analyze Error Context"]
    analyze --> options["Generate Recovery Options"]
    options --> insert["Try Inserting Missing Token"]
    options --> delete["Try Deleting Invalid Token"]
    insert --> evaluate["Evaluate Recovery Quality"]
    delete --> evaluate
    evaluate --> select["Select Best Recovery"]
    select --> apply["Apply Recovery"]
    apply --> continue["Continue Parsing"]
    
    class error,analyze,continue emphasis
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParserErrorHandler.java:50-180](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/AbstractParserErrorHandler.java:33-60]()

### Error Types and Diagnostics

Errors are categorized and tracked with diagnostic codes:

| Error Category | Examples |
|----------------|----------|
| Missing Token | Missing semicolon, missing closing brackets |
| Missing Keyword | Missing function, if, etc. |
| Invalid Syntax | Invalid expressions, incompatible types |
| Structural Errors | Invalid module structure, invalid declarations |

Sources: [compiler/ballerina-parser/src/main/resources/syntax_diagnostic_message.properties:1-50](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/diagnostics/DiagnosticErrorCode.java:30-100]()

### Error Attachment

Errors are attached to the relevant syntax nodes:

```mermaid
flowchart LR
    node["Syntax Node"] --> normal["Normal Node"]
    node --> missing["Missing Node"]
    node --> invalid["Invalid Node"]
    
    normal --> diag["With Diagnostics"]
    missing --> diag
    invalid --> diag
    
    diag --> tree["Final Syntax Tree"]
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/SyntaxErrors.java:47-75]()

## Specialized Parsing Modes

The parser supports specialized modes for different language constructs.

### Documentation Parsing

Documentation comments are parsed with specialized handling:

```mermaid
flowchart TD
    doc["# Documentation"] --> lexer["DocumentationLexer"]
    lexer --> parser["DocumentationParser"]
    parser --> docNode["Documentation Node"]
    
    subgraph "Documentation Structure"
        docNode --> lines["Doc Lines"]
        lines --> content["Content"]
        lines --> params["Parameters"]
        lines --> returns["Returns"]
        lines --> deprecated["Deprecated"]
    end
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/DocumentationLexer.java:37-42](), [compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/syntax/misc/DocumentationTest.java:27-32]()

### Template and Interpolation Parsing

String and XML templates with interpolation require special handling:

```mermaid
flowchart TD
    template["Template Literal"] --> templateMode["Template Mode"]
    templateMode --> content["Parse Template Content"]
    templateMode --> interpolation["Detect Interpolation ${...}"]
    interpolation --> interpMode["Interpolation Mode"]
    interpMode --> expr["Parse Expression"]
    expr --> backToTemplate["Return to Template Mode"]
    backToTemplate --> continue["Continue Parsing Template"]
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaLexer.java:46-63]()

### Regular Expression Parsing

Regular expressions require specialized parsing logic:

```mermaid
flowchart TD
    regexp["RegExp Literal"] --> reLexer["RegExpLexer"]
    reLexer --> reParser["RegExpParser"]
    reParser --> reNode["RegExp Node"]
    
    subgraph "RegExp Structure"
        reNode --> disjunction["Disjunction"]
        disjunction --> alternatives["Alternatives"]
        alternatives --> terms["Terms"]
        terms --> atoms["Atoms"]
        terms --> assertions["Assertions"]
        atoms --> quantifiers["Quantifiers"]
    end
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/RegExpLexer.java:34-71](), [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/RegExpParser.java:36-68]()

## Integration with the Compiler Pipeline

The parser is the second phase in the compiler pipeline, following lexical analysis and preceding semantic analysis.

```mermaid
flowchart LR
    source["Source Code"] --> lexical["Lexical Analysis (BallerinaLexer)"]
    lexical --> syntax["Syntax Analysis (BallerinaParser)"]
    syntax --> semantic["Semantic Analysis"]
    semantic --> intermediate["IR Generation"]
    intermediate --> codegen["Code Generation"]
    
    subgraph "Parser System"
        lexical
        syntax
    end
```

Sources: [compiler/ballerina-parser/src/main/java/io/ballerina/compiler/internal/parser/BallerinaParser.java:87-103]()

## Testing the Parser

The parser's correctness is verified through extensive testing:

```mermaid
flowchart TD
    source["Test Source"] --> parser["BallerinaParser"]
    parser --> actual["Actual Syntax Tree"]
    expected["Expected JSON"] --> compare["Compare"]
    actual --> compare
    compare --> result["Test Result"]
```

Sources: [compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/ParserTestUtils.java:68-130](), [compiler/ballerina-parser/src/test/java/io/ballerinalang/compiler/parser/test/syntax/expressions/QueryExpressionTest.java:25-41]()

## Summary

The Ballerina parser system implements a robust, error-tolerant parsing strategy that converts source code into a well-structured syntax tree. Key features include:

1. A recursive descent parsing approach with context-sensitive productions
2. Sophisticated error recovery mechanisms
3. Support for specialized language constructs (documentation, templates, regular expressions)
4. A detailed diagnostic system for reporting syntax errors
5. An extensible architecture supporting multiple parsing modes

The parser's output—a complete syntax tree with attached diagnostics—serves as the foundation for subsequent compiler phases, particularly semantic analysis and type checking.

---

# Page: Semantic Analysis and Type Checking

# Semantic Analysis and Type Checking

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
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/TreeBuilder.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/TreeBuilder.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/symbols/SymbolKind.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/symbols/SymbolKind.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/model/tree/NodeKind.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/model/tree/NodeKind.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java)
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
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolEnv.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolEnv.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolTable.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolTable.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BAnnotationSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BAnnotationSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BClassSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BClassSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BEnumSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BEnumSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BTypeDefinitionSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BTypeDefinitionSymbol.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/SymTag.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/SymTag.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/types/BTypeReferenceType.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/types/BTypeReferenceType.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/tree/BLangNodeVisitor.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/tree/BLangNodeVisitor.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/ImmutableTypeCloner.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/ImmutableTypeCloner.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/TypeDefBuilderHelper.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/TypeDefBuilderHelper.java)
- [compiler/ballerina-lang/src/main/resources/compiler.properties](compiler/ballerina-lang/src/main/resources/compiler.properties)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/BallerinaCompletionContextImpl.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/BallerinaCompletionContextImpl.java)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config1.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config1.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config2.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config2.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config3.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config3.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config4.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config4.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config5.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config5.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config6.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config6.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source1.bal](language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source1.bal)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source2.bal](language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source2.bal)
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

</details>



The Semantic Analysis and Type Checking phase is a critical component in the Ballerina compiler pipeline, sitting between the Parser (which creates the syntax tree) and the IR Generation phase. This phase validates and ensures the semantic correctness of Ballerina programs, performing type checking, symbol resolution, and preparing the validated AST for further transformations.

## Overview of Semantic Analysis and Type Checking

The semantic analysis and type checking system in Ballerina is responsible for:

1. Validating the semantic correctness of Ballerina code
2. Resolving symbols and checking their validity within the current context
3. Inferring and checking types of expressions and statements
4. Ensuring type compatibility in operations, assignments, and function calls
5. Preparing a semantically valid AST for subsequent compilation phases

```mermaid
graph TD
    subgraph "Semantic Analysis Phase"
        SyntaxTree[("Syntax Tree")] --> SymbolEnter["SymbolEnter<br>Populates symbol tables"]
        SymbolEnter --> SymResolver["SymbolResolver<br>Resolves symbols"]
        SymResolver --> TypeCheck["TypeChecker<br>Validates types & expressions"]
        TypeCheck --> Desugar["Desugar<br>Transforms syntactic sugar"]
        Desugar --> CodeAnalyzer["CodeAnalyzer<br>Final semantic validation"]
    end
    
    Parser[("Parser Phase")] --> SyntaxTree
    CodeAnalyzer --> BIRGen[("IR Generation Phase")]
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:1-248](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SemanticAnalyzer.java:1-258](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolEnter.java:1-222]()

## Core Components

The semantic analysis phase consists of several key components that work together to validate Ballerina programs:

```mermaid
graph TD
    subgraph "Core Components"
        SymTable["SymbolTable<br>Contains predefined types and symbols"] --> SymbolEnter
        SymbolEnter["SymbolEnter<br>Populates symbol tables"] --> SemanticAnalyzer
        SemanticAnalyzer["SemanticAnalyzer<br>Validates program semantics"] --> TypeChecker
        TypeChecker["TypeChecker<br>Checks type correctness"] --> Types
        Types["Types<br>Type utilities and operations"] --> SymResolver
        SymResolver["SymbolResolver<br>Resolves symbol references"] --> CodeAnalyzer
        CodeAnalyzer["CodeAnalyzer<br>Additional validation"] --> Desugar
        Desugar["Desugar<br>Transforms AST to simpler forms"] --> CompilerOutput
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/SymbolTable.java:1-89](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:248-335](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java:1-174]()

### Component Responsibilities

| Component | Primary Responsibility | Key Functions |
|-----------|------------------------|---------------|
| **SymbolTable** | Defines and maintains predefined types and symbols | Initialization of basic types, operations, and standard library |
| **SymbolEnter** | Creates and enters symbols into symbol tables | `defineNode()`, `definePackage()`, `populatePackageNode()` |
| **SymbolResolver** | Resolves symbol references and performs lookups | `lookupSymbol()`, `resolveOperator()`, `checkForUniqueSymbol()` |
| **SemanticAnalyzer** | Analyzes and validates program semantics | `analyze()`, `analyzeFunctionBody()` |
| **TypeChecker** | Checks and infers types of expressions and statements | `checkExpr()`, `checkType()`, `checkBinaryExpr()` |
| **Types** | Provides type utilities and operations | `isAssignable()`, `isSameType()`, `checkType()` |
| **CodeAnalyzer** | Performs additional validation after type checking | `analyze()`, `checkUnreachableCode()` |
| **Desugar** | Transforms AST into simpler forms | `rewrite()`, `rewriteExpr()` |

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolEnter.java:285-320](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:377-456](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SemanticAnalyzer.java:279-313]()

## Symbol Environment and Symbol Resolution

A key aspect of semantic analysis is the management of symbol environments and resolution of symbols.

```mermaid
graph TD
    subgraph "Symbol Environment and Resolution"
        SourceCode[("Source Code")] --> Parser
        Parser --> AST[("Abstract Syntax Tree")]
        AST --> SymEnv["Symbol Environments<br>Context for symbol resolution"]
        SymEnv --> Scope["Scope<br>Symbol containers"]
        Scope --> SymbolTables["Symbol Tables<br>Store symbol definitions"]
        SymbolTables --> SymbolResolver
        SymbolResolver --> TypeChecker
        SymbolResolver --> ResolvedSymbols[("Resolved Symbols")]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/SymbolResolver.java:1-151](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:65-101]()

Symbol environments (`SymbolEnv`) provide the context for symbol resolution. Each environment is associated with a scope that contains symbols defined within that scope. The `SymbolResolver` uses these environments to look up symbols during semantic analysis.

## Type Checking Process

The type checking process is one of the most critical aspects of semantic analysis. It involves checking the types of expressions and statements against expected types and ensuring type compatibility.

```mermaid
flowchart TD
    subgraph "Type Checking Process"
        Start["Start Type Checking"] --> Init["Initialize TypeChecker<br>with Symbol Table and Types"]
        Init --> CheckNode["Check node type"]
        CheckNode --> DetermineActualType["Determine actual type<br>of expression or statement"]
        DetermineActualType --> CompareWithExpectedType["Compare with expected type"]
        CompareWithExpectedType --> IsCompatible{"Is type compatible?"}
        IsCompatible -->|Yes| SetType["Set type on node"]
        IsCompatible -->|No| ReportError["Report type error"]
        SetType --> ImplicitCast{"Need implicit cast?"}
        ImplicitCast -->|Yes| AddCastExpr["Add implicit type cast"]
        ImplicitCast -->|No| ReturnType["Return type"]
        AddCastExpr --> ReturnType
        ReturnType --> End["End Type Checking"]
        ReportError --> End
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:377-456](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java:223-320]()

### Key Type Checking Functions

The core of the type checking mechanism is the `checkExpr` method in the `TypeChecker` class:

```
public BType checkExpr(BLangExpression expr, SymbolEnv env, BType expType, DiagnosticCode diagCode, AnalyzerData data)
```

This method checks an expression's type against an expected type and returns the resulting type. It:

1. Sets the expression's expected type and environment
2. Visits the expression node to determine its actual type
3. Validates the actual type against the expected type
4. Sets the type on the expression node
5. Adds implicit type casts if necessary
6. Reports errors if types are incompatible

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:429-456]()

## Type Compatibility and Assignability

A fundamental aspect of type checking is determining if one type is compatible with or assignable to another type. This is handled by the `Types` class.

```mermaid
graph TD
    subgraph "Type Compatibility Checking"
        IsAssignable["isAssignable()<br>Checks if source type is assignable to target"] --> Cases["Different Cases"]
        Cases --> SameType["Same Type<br>Always assignable"]
        Cases --> Subtype["Subtype<br>Subtype is assignable to supertype"]
        Cases --> Union["Union Type<br>Check each member type"]
        Cases --> Intersection["Intersection Type<br>Check constituent types"]
        Cases --> Conversion["Implicit Conversion<br>Types with implicit conversion"]
        Cases --> NoConversion["No Conversion Possible<br>Not assignable"]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java:303-320](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java:382-418]()

The key methods for checking type compatibility are:

- `isAssignable`: Checks if a value of one type can be assigned to a variable of another type
- `isSameType`: Checks if two types are exactly the same
- `checkType`: Checks a type against an expected type and reports errors if incompatible

## Type Inference

The Ballerina compiler performs type inference to determine types when they are not explicitly specified.

```mermaid
flowchart TD
    subgraph "Type Inference"
        Var["var x = expression"] --> InferFromRHS["Infer type from right-hand side"]
        InferFromRHS --> SetVarType["Set variable type to inferred type"]
        
        Function["function() { return expression; }"] --> InferReturnType["Infer return type from expression"]
        InferReturnType --> SetFuncType["Set function return type"]
        
        Lambda["() => expression"] --> InferLambdaType["Infer lambda return type"]
        InferLambdaType --> SetLambdaType["Set lambda function type"]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:650-738](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:482-559]()

Type inference is particularly important for:

- Variables declared with `var`
- Lambda function return types
- Function return types when not explicitly specified
- Generic types in collections

## Error Handling in Type Checking

When type checking encounters errors, they are reported through the diagnostic logger:

```mermaid
flowchart TD
    subgraph "Error Handling in Type Checking"
        TypeCheck["Check type compatibility"] --> Compatible{"Compatible?"}
        Compatible -->|Yes| Continue["Continue compilation"]
        Compatible -->|No| Report["Report diagnostic error"]
        Report --> ErrorCode["Error code: INCOMPATIBLE_TYPES"]
        ErrorCode --> ErrorMsg["Error message: incompatible types: expected '{0}', found '{1}'"]
        ErrorMsg --> Location["Error location: Source position"]
        Location --> ReturnError["Return semantic error type"]
        ReturnError --> ErrorPropagation["Error propagates up the tree"]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java:303-320](), [compiler/ballerina-lang/src/main/resources/compiler.properties:370-371]()

The type checker reports errors through the `BLangDiagnosticLog`, which collects diagnostic information during compilation. Error codes and messages are defined in `DiagnosticErrorCode` and resource files.

## Implementation Details

### TypeChecker Class Structure

The `TypeChecker` class is a visitor that traverses the AST and checks the types of nodes:

```mermaid
classDiagram
    class TypeChecker {
        -SymbolTable symTable
        -SymbolResolver symResolver
        -Types types
        -BLangDiagnosticLog dlog
        -TypeNarrower typeNarrower
        +checkExpr(expr, env) BType
        +checkExpr(expr, env, expType) BType
        +checkType(node, actualType, expType) BType
        +visit(node) void
    }
    
    class SimpleBLangNodeAnalyzer {
        +analyzeNode(node, data)
    }
    
    SimpleBLangNodeAnalyzer <|-- TypeChecker
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/TypeChecker.java:248-375]()

### Types Class Structure

The `Types` class provides utility methods for working with types:

```mermaid
classDiagram
    class Types {
        -SymbolTable symTable
        -SymbolResolver symResolver
        -BLangDiagnosticLog dlog
        +isAssignable(source, target) boolean
        +isSameType(source, target) boolean
        +checkType(node, actualType, expType) BType
        +getTypeIntersection(context, t1, t2) BType
    }
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/analyzer/Types.java:174-222]()

## Integration with Other Compiler Phases

The semantic analysis and type checking phase sits between the parsing phase and the IR generation phase in the compiler pipeline:

```mermaid
graph LR
    subgraph "Compiler Pipeline"
        Parser[("Parser")] --> SyntaxTree[("Syntax Tree")]
        SyntaxTree --> SemanticAnalysis["Semantic Analysis<br>& Type Checking"]
        SemanticAnalysis --> TypedAST[("Typed AST")]
        TypedAST --> Desugar["Desugar"]
        Desugar --> BIRGen["BIR Generation"]
        BIRGen --> BIR[("Ballerina<br>Intermediate<br>Representation")]
        BIR --> CodeGen["Code Generation"]
        CodeGen --> JarFile[("Compiled<br>JAR File")]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/desugar/Desugar.java:1-60]()

The semantic analysis phase:
1. Takes the syntax tree from the parser
2. Validates and enhances it with type information
3. Passes the typed AST to the desugaring phase
4. Which then transforms it for IR generation

## Error Types and Handling

Ballerina has a sophisticated error handling mechanism, which is integrated into the type system. The type checker verifies proper use of error handling constructs:

```mermaid
graph TD
    subgraph "Error Handling in Type System"
        ErrorType["error Type<br>Base for all errors"] --> ErrorValueConstructor["Error Constructor<br>error(reason, detail)"]
        ErrorType --> CheckedExpr["Checked Expression<br>check expr"]
        CheckedExpr --> ReturnType["Return Type<br>T|error"]
        ErrorType --> TrapExpr["Trap Expression<br>trap expr"]
        ErrorType --> MatchStmt["Match Statement<br>match expr { error => ... }"]
        ErrorType --> ErrorBindingPattern["Error Binding Pattern<br>error(reason, detail)"]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/diagnostic/DiagnosticErrorCode.java:1-28](), [compiler/ballerina-lang/src/main/resources/compiler.properties:102-176]()

## Conclusion

The Semantic Analysis and Type Checking phase is a crucial part of the Ballerina compiler, ensuring the semantic correctness and type safety of Ballerina programs. It involves multiple components working together to validate, resolve symbols, check types, and prepare the AST for subsequent compilation phases.

The key components—SymbolEnter, SymbolResolver, SemanticAnalyzer, TypeChecker, Types, and CodeAnalyzer—provide a comprehensive system for ensuring that Ballerina programs are semantically valid and type-safe before proceeding to code generation.

---

# Page: Ballerina Intermediate Representation (BIR)

# Ballerina Intermediate Representation (BIR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/programfile/ProgramFileConstants.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/programfile/ProgramFileConstants.java)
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

</details>



The Ballerina Intermediate Representation (BIR) is a core component of the Ballerina compiler pipeline. It serves as a language-independent intermediate format between the parsed and semantically analyzed Ballerina source code and the executable target code (typically JVM bytecode). BIR provides a structured representation that simplifies code generation, enables platform-independent optimizations, and forms the foundation for distributing compiled Ballerina modules.

For information about how BIR is used in code generation, see [Code Generation](#2.4).

## Overview of BIR in the Compiler Pipeline

BIR is generated after the semantic analysis phase of the compiler and before code generation. It represents Ballerina programs in a form that preserves semantic information but is closer to the target execution model.

```mermaid
graph TD
    subgraph "Compiler Pipeline"
        Source["Source Code"] --> Parser["Parser"]
        Parser --> SyntaxTree["Syntax Tree"]
        SyntaxTree --> SemanticAnalyzer["Semantic Analyzer"]
        SemanticAnalyzer --> BIRGen["BIR Generator"]
        BIRGen --> BIRPackage["BIR Package"]
        BIRPackage --> Optimizer["BIR Optimizer"]
        Optimizer --> OptimizedBIR["Optimized BIR"] 
        OptimizedBIR --> CodeGen["Code Generator"]
        CodeGen --> Output["Executable Code"]
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:1-312]()

## BIR Structure

BIR models a Ballerina program as a hierarchical structure, starting from packages down to instructions. Each element in this hierarchy contains the necessary information for code generation while maintaining the semantic properties of the source code.

```mermaid
classDiagram
    BIRPackage *-- BIRImportModule : "contains"
    BIRPackage *-- BIRTypeDefinition : "contains"
    BIRPackage *-- BIRGlobalVariableDcl : "contains"
    BIRPackage *-- BIRFunction : "contains"
    BIRPackage *-- BIRAnnotation : "contains"
    BIRPackage *-- BIRConstant : "contains"
    BIRPackage *-- BIRServiceDeclaration : "contains"
    
    BIRFunction *-- BIRBasicBlock : "contains"
    BIRFunction *-- BIRVariableDcl : "contains local vars"
    BIRFunction *-- BIRParameter : "contains params"
    BIRFunction *-- BIRErrorEntry : "contains error table"
    
    BIRBasicBlock *-- BIRInstruction : "contains"
    BIRBasicBlock *-- BIRTerminator : "contains one"
    
    BIRInstruction <|-- BIRNonTerminator : "is a"
    BIRInstruction <|-- BIRTerminator : "is a"
    
    class BIRPackage {
        +PackageID packageID
        +Set~BIRImportModule~ importModules
        +List~BIRTypeDefinition~ typeDefs
        +List~BIRGlobalVariableDcl~ globalVars
        +List~BIRFunction~ functions
        +List~BIRAnnotation~ annotations
        +List~BIRConstant~ constants
        +List~BIRServiceDeclaration~ serviceDecls
    }
    
    class BIRFunction {
        +Name name
        +BInvokableType type
        +List~BIRParameter~ requiredParams
        +BIRParameter restParam
        +List~BIRVariableDcl~ localVars
        +List~BIRBasicBlock~ basicBlocks
        +List~BIRErrorEntry~ errorTable
    }
    
    class BIRBasicBlock {
        +Name id
        +List~BIRNonTerminator~ instructions
        +BIRTerminator terminator
    }
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNode.java:43-108](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNode.java:287-470]()

## BIR Package

A BIR package (`BIRPackage`) is the top-level container in BIR and corresponds to a Ballerina package. It includes all the components needed to represent a Ballerina package, such as imports, type definitions, global variables, functions, and more.

```java
public static class BIRPackage extends BIRNode {
    public final PackageID packageID;
    public final Set<BIRImportModule> importModules;
    public final List<BIRTypeDefinition> typeDefs;
    public final List<BIRGlobalVariableDcl> globalVars;
    public final Set<BIRGlobalVariableDcl> importedGlobalVarsDummyVarDcls;
    public final List<BIRFunction> functions;
    public final List<BIRAnnotation> annotations;
    public final List<BIRConstant> constants;
    public final List<BIRServiceDeclaration> serviceDecls;
    public boolean isListenerAvailable;
}
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNode.java:57-91]()

## BIR Instructions

BIR uses an instruction-based model to represent the operations in a Ballerina program. Instructions are divided into two main categories:

1. **Non-terminating instructions** - Regular operations that don't change the control flow
2. **Terminating instructions** - End a basic block and determine the next basic block to execute

```mermaid
graph TD
    subgraph "BIR Instructions"
        BIRInstruction["BIRInstruction"]
        
        subgraph "Non-Terminators"
            NonTerm["BIRNonTerminator"]
            Move["Move"]
            BinaryOp["BinaryOp"]
            UnaryOP["UnaryOP"]
            ConstantLoad["ConstantLoad"]
            NewStructure["NewStructure"]
            NewArray["NewArray"]
            FieldAccess["FieldAccess"]
            TypeCast["TypeCast"]
            NewError["NewError"]
            FPLoad["FPLoad"]
        end
        
        subgraph "Terminators"
            Term["BIRTerminator"]
            GOTO["GOTO"]
            Call["Call"]
            Return["Return"]
            Branch["Branch"]
            FPCall["FPCall"]
            AsyncCall["AsyncCall"]
            Panic["Panic"]
            Wait["Wait"]
            WaitAll["WaitAll"]
        end
        
        BIRInstruction --> NonTerm
        BIRInstruction --> Term
        
        NonTerm --> Move
        NonTerm --> BinaryOp
        NonTerm --> UnaryOP
        NonTerm --> ConstantLoad
        NonTerm --> NewStructure
        NonTerm --> NewArray
        NonTerm --> FieldAccess
        NonTerm --> TypeCast
        NonTerm --> NewError
        NonTerm --> FPLoad
        
        Term --> GOTO
        Term --> Call
        Term --> Return
        Term --> Branch
        Term --> FPCall
        Term --> AsyncCall
        Term --> Panic
        Term --> Wait
        Term --> WaitAll
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNonTerminator.java:39-80](), [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRTerminator.java:39-92]()

### Common Non-terminating Instructions

| Instruction | Description |
|-------------|-------------|
| `Move` | Copies value from one variable to another |
| `BinaryOp` | Binary operations (add, subtract, etc.) |
| `UnaryOP` | Unary operations (negation, not, etc.) |
| `ConstantLoad` | Loads a constant value |
| `NewStructure` | Creates a new record or map |
| `NewArray` | Creates a new array |
| `FieldAccess` | Accesses a field of a structure |
| `TypeCast` | Performs a type cast |
| `NewError` | Creates a new error value |
| `FPLoad` | Loads a function pointer |

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNonTerminator.java:52-231]()

### Common Terminating Instructions

| Instruction | Description |
|-------------|-------------|
| `GOTO` | Unconditional branch to another basic block |
| `Call` | Calls a function |
| `AsyncCall` | Calls a function asynchronously |
| `Return` | Returns from a function |
| `Branch` | Conditional branch based on a boolean value |
| `FPCall` | Calls a function through a function pointer |
| `Panic` | Throws an error |
| `Wait` | Waits for futures to complete |
| `WaitAll` | Waits for all futures to complete |

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRTerminator.java:57-269]()

## Basic Blocks and Control Flow

In BIR, a function's body is represented as a collection of basic blocks. A basic block is a sequence of non-terminating instructions that ends with exactly one terminating instruction. Basic blocks are the building blocks of a function's control flow graph.

```mermaid
graph TD
    Entry["Entry BB"]
    BB1["Basic Block 1"]
    BB2["Basic Block 2"]
    BB3["Basic Block 3"]
    Exit["Exit BB (Return)"]
    
    Entry -->|"GOTO"| BB1
    BB1 -->|"Branch (condition)"| BB2
    BB1 -->|"Branch (no condition)"| BB3
    BB2 -->|"GOTO"| Exit
    BB3 -->|"GOTO"| Exit
    
    subgraph "Basic Block Structure"
        direction TB
        Inst1["Non-terminator 1"]
        Inst2["Non-terminator 2"]
        Inst3["Non-terminator ..."]
        Term["Terminator Instruction"]
        
        Inst1 --> Inst2
        Inst2 --> Inst3
        Inst3 --> Term
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:702-717]()

Each basic block in BIR has:
1. A unique identifier (name)
2. A list of non-terminating instructions
3. Exactly one terminating instruction which determines the next basic block(s) to execute

## BIR Functions

A BIR function (`BIRFunction`) represents a Ballerina function and contains all the information needed to generate code for it.

```java
public static class BIRFunction extends BIRDocumentableNode {
    public Name name;
    public Name originalName;
    public long flags;
    public SymbolOrigin origin;
    public BInvokableType type;
    public List<BIRParameter> requiredParams;
    public BIRVariableDcl receiver;
    public BIRParameter restParam;
    public int argsCount;
    public List<BIRVariableDcl> localVars;
    public BIRVariableDcl returnVariable;
    public List<BIRFunctionParameter> parameters;
    public List<BIRBasicBlock> basicBlocks;
    public List<BIRErrorEntry> errorTable;
    public Name workerName;
    public ChannelDetails[] workerChannels;
    // More fields...
}
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/model/BIRNode.java:288-393]()

Functions include:
- Parameters (required and rest parameters)
- Local variables
- Basic blocks that form the function body
- Error table for exception handling
- Worker information for concurrency

## BIR Type System

BIR maintains Ballerina's rich type system, representing all the types in the source code. Types in BIR are represented with structures that hold type information necessary for code generation.

```mermaid
graph TD
    BType["BType"] --> BArrayType["BArrayType"]
    BType --> BMapType["BMapType"]
    BType --> BTupleType["BTupleType"]
    BType --> BRecordType["BRecordType"]
    BType --> BObjectType["BObjectType"]
    BType --> BUnionType["BUnionType"]
    BType --> BIntersectionType["BIntersectionType"]
    BType --> BInvokableType["BInvokableType"]
    BType --> BErrorType["BErrorType"]
    BType --> BFiniteType["BFiniteType"]
    BType --> BTypeReferenceType["BTypeReferenceType"]
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRTypeWriter.java:118-543]()

Type definitions (`BIRTypeDefinition`) in BIR include:
- The type name and original name
- Flags (visibility, readonly, etc.)
- The actual type structure
- Attached functions (for classes and records)

## BIR Serialization

BIR can be serialized to a binary format for storage and distribution. The serialized format includes:

1. Magic number and version for identification
2. Constant pool for efficient encoding of repeated values
3. Package details
4. Import declarations
5. Type definitions
6. Global variables
7. Functions
8. Annotations and constants

```mermaid
graph TD
    subgraph "BIR Binary Format"
        Magic["Magic Number (0xBA1DA4CE)"]
        Version["Version Number"]
        CP["Constant Pool"]
        Package["Package Info"]
        Imports["Import Modules"]
        Constants["Constants"]
        TypeDefs["Type Definitions"]
        GlobalVars["Global Variables"]
        TypeDefBodies["Type Definition Bodies"]
        Functions["Functions"]
        Annotations["Annotations"]
        ServiceDecls["Service Declarations"]
    end
    
    Magic --> Version
    Version --> CP
    CP --> Package
    Package --> Imports
    Imports --> Constants
    Constants --> TypeDefs
    TypeDefs --> GlobalVars
    GlobalVars --> TypeDefBodies
    TypeDefBodies --> Functions
    Functions --> Annotations
    Annotations --> ServiceDecls
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRBinaryWriter.java:63-95]()

### Constant Pool

The constant pool stores frequently used values (strings, integers, package references, etc.) to avoid repetition in the serialized format. Each entry in the constant pool has:

1. A tag indicating the entry type
2. The actual value

| Tag | Type | Description |
|-----|------|-------------|
| 1 | Integer | 64-bit integer value |
| 2 | Float | 64-bit floating-point value |
| 3 | Boolean | Boolean value |
| 4 | String | UTF-8 string value |
| 5 | Package | Package reference |
| 6 | Byte | Byte value |
| 7 | Shape | Type shape info |

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/writer/BIRBinaryWriter.java:238-258](), [docs/bir-spec/src/main/resources/kaitai/bir.ksy:42-49]()

## BIR Generation

BIR generation is performed by the `BIRGen` class, which transforms the Ballerina AST into BIR. It traverses the AST using the visitor pattern and creates corresponding BIR nodes.

```mermaid
graph TD
    subgraph "BIR Generation Process"
        AST["AST (BLangPackage)"]
        BIRGen["BIRGen"]
        BIRPackage["BIRPackage"]
        BIROptimizer["BIROptimizer"]
        OptimizedBIR["Optimized BIR"]
        
        AST --> BIRGen
        BIRGen --> BIRPackage
        BIRPackage --> BIROptimizer
        BIROptimizer --> OptimizedBIR
    end
```

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:283-312]()

The key steps in BIR generation are:

1. Create a BIR package for the Ballerina package
2. Generate BIR for imports, constants, and type definitions
3. Generate BIR for global variables
4. Generate BIR for functions, including:
   - Parameters and local variables
   - Basic blocks
   - Instructions for each statement and expression
5. Generate BIR for annotations and services
6. Optimize the generated BIR

## BIR and Code Generation

BIR serves as the input for the code generation phase, which translates BIR into executable code (typically JVM bytecode). The code generator traverses the BIR package structure and emits corresponding code for the target platform.

For JVM code generation, the process includes:

1. Generating Java classes and interfaces for Ballerina types
2. Generating Java methods for Ballerina functions
3. Translating BIR instructions to JVM bytecode instructions
4. Adding necessary runtime support for Ballerina features

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:702-717]()

## BIR Optimization

BIR optimization is performed by the `BIROptimizer` to improve the generated code's performance. The optimizer performs various transformations on the BIR, such as:

1. Eliminating dead code
2. Optimizing control flow
3. Simplifying expressions
4. Inlining small functions

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/BIRGen.java:295-303]()

## Additional Resources

For more detailed information on BIR, you can refer to:

1. The BIR binary format specification in [docs/bir-spec/src/main/resources/kaitai/bir.ksy]()
2. BIR tests that validate the BIR against the specification in [docs/bir-spec/src/test/java/org/ballerinalang/birspec/BIRSpecTest.java]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCastGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCastGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCodeGenUtil.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCodeGenUtil.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmConstants.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmConstants.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmDesugarPhase.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmDesugarPhase.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmInstructionGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmInstructionGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmSignatures.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmSignatures.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTerminatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTerminatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmValueGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmValueGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/ExternalMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/ExternalMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/InteropMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/InteropMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ConfigMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ConfigMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/InitMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/InitMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MainMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MainMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGenUtils.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGenUtils.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ModuleStopMethodGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/ModuleStopMethodGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmConstantsGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmConstantsGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmCreateTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmCreateTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmMethodsSplitter.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmMethodsSplitter.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmValueCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmValueCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmErrorCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmErrorCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmObjectCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmObjectCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmRecordCreatorGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/creators/JvmRecordCreatorGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmErrorTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmErrorTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmObjectTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmObjectTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmRecordTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmRecordTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmTupleTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmTupleTypeGen.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmUnionTypeGen.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/types/JvmUnionTypeGen.java)

</details>



The Code Generation phase is the final step in the Ballerina compiler pipeline, responsible for transforming Ballerina Intermediate Representation (BIR) into JVM bytecode. This document explains how the code generation system works to produce executable Java class files from BIR.

For information about the BIR representation that serves as input to this phase, see [Ballerina Intermediate Representation (BIR)](#2.3).

## High-Level Architecture

The code generation process is orchestrated by several key components that work together to convert BIR to JVM bytecode:

```mermaid
graph TD
    BIR["BIR Package"] --> JPkgGen["JvmPackageGen"]
    JPkgGen -- "Map Functions" --> FuncMap["Function Mapping"]
    JPkgGen -- "Map Types" --> TypeMap["Type Mapping"]
    FuncMap --> MethodGen["MethodGen"]
    TypeMap --> TypeGen["JvmTypeGen"]
    TypeMap --> ValueGen["JvmValueGen"]
    MethodGen --> InstGen["Instruction Generation"]
    InstGen --> NonTerm["Non-Terminator Instructions"]
    InstGen --> Term["Terminator Instructions"]
    NonTerm --> JvmInstGen["JvmInstructionGen"]
    Term --> JvmTermGen["JvmTerminatorGen"]
    JvmInstGen --> ByteCode["JVM Bytecode"]
    JvmTermGen --> ByteCode
    TypeGen --> ByteCode
    ValueGen --> ByteCode
```

The key components are:

1. **JvmPackageGen**: Coordinates the overall generation process and orchestrates other components
2. **JvmTypeGen**: Handles the generation of type-related code
3. **JvmValueGen**: Generates value classes for user-defined types
4. **MethodGen**: Generates JVM methods from BIR functions
5. **JvmInstructionGen**: Translates BIR non-terminator instructions to JVM bytecode
6. **JvmTerminatorGen**: Translates BIR terminator instructions to JVM bytecode
7. **JvmCastGen**: Handles type casting operations

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java:139-622](). 

## Generated Class Structure

For each Ballerina module, the code generator produces a set of Java classes organized as follows:

```mermaid
graph TD
    Module["Ballerina Module"] --> InitClass["$_init (Module Initialization)"]
    Module --> TypesClass["$_types (Types Info)"]
    Module --> RecordTypes["types/$_record_types"]
    Module --> ObjectTypes["types/$_object_types"]
    Module --> UnionTypes["types/$_union_types"]
    Module --> Constants["constants/$_constants"]
    Module --> StringConsts["constants/$_string_constants"]
    Module --> RecordCreators["creators/$_records"]
    Module --> ObjectCreators["creators/$_objects"]
    Module --> ErrorCreators["creators/$_errors"]
    Module --> Functions["functions/$_generated"]
```

Each class has a specific purpose:
- `$_init`: Contains module initialization logic and the main method
- `$_types`: Contains type information for the module
- Type-related classes: Store type definitions and implementations
- Creator classes: Implement factory methods for creating values
- Constant classes: Store module constants
- Function classes: Contain implementations of Ballerina functions

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmConstants.java:279-307](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java:365-415]().

## Function and Method Generation

The `MethodGen` class is responsible for generating JVM methods from BIR functions. This process involves several steps:

```mermaid
graph TD
    BFunc["BIR Function"] --> MapSig["Map Signature"]
    BFunc --> MapVars["Map Variables"]
    BFunc --> GenBody["Generate Body"]
    
    MapSig --> JMethod["JVM Method"]
    MapVars --> IndexMap["Variable Index Map"]
    GenBody --> BBs["Translate Basic Blocks"]
    
    IndexMap --> JMethod
    BBs --> NonTerm["Translate Non-Terminators"]
    BBs --> Term["Translate Terminators"]
    
    NonTerm --> JvmInst["JvmInstructionGen"]
    Term --> JvmTerm["JvmTerminatorGen"]
    
    JvmInst --> JMethod
    JvmTerm --> JMethod
```

1. **Signature Mapping**: The Ballerina function signature is mapped to a JVM method signature
2. **Variable Mapping**: Local variables are mapped to JVM local variable indices
3. **Body Generation**: The function body is generated by translating each basic block
4. **Instruction Translation**: BIR instructions are translated to JVM bytecode

Special handling is provided for:
- External functions (implemented in Java)
- Object methods (with `self` parameter)
- Functions with default parameters
- Main functions

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGen.java:146-172](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmDesugarPhase.java:60-72]().

## Instruction Generation

BIR instructions are translated to JVM bytecode by two main classes:

1. **JvmInstructionGen**: Handles non-terminator instructions such as:
   - Variable loads and stores
   - Binary operations (arithmetic, comparison, etc.)
   - Field access
   - Type operations

2. **JvmTerminatorGen**: Handles terminator instructions such as:
   - Return
   - Branch (conditional and unconditional)
   - Function calls
   - Panic (error raising)
   - Worker interactions (send/receive)

The translation process uses the ASM library to generate JVM bytecode instructions directly. For example, a binary addition of integers is translated to the corresponding `LADD` bytecode instruction.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmInstructionGen.java:276-592](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTerminatorGen.java:172-291]().

## Type System Implementation

Ballerina's rich type system is mapped to the JVM through a combination of:

```mermaid
graph TD
    BType["Ballerina Type"] --> TDesc["Type Descriptor"]
    BType --> VClass["Value Class"]
    
    TDesc -- "Record" --> RecordType["BRecordType implementation"]
    TDesc -- "Object" --> ObjectType["BObjectType implementation"]
    TDesc -- "Union" --> UnionType["BUnionType implementation"]
    
    VClass -- "Record" --> RecordImpl["Record implementation class"]
    VClass -- "Object" --> ObjectImpl["Object implementation class"]
    
    RecordImpl --> Fields["Fields + Methods"]
    ObjectImpl --> Methods["Methods"]
    
    Fields --> JImpl["Java Implementation"]
    Methods --> JImpl
```

1. **Type Descriptors**: Java objects that represent types at runtime
2. **Value Classes**: Java classes that implement Ballerina values
3. **Runtime Type Checking**: Mechanisms for checking types at runtime

For user-defined types (records, objects), specialized Java classes are generated:
- Type descriptor classes (implementing `BRecordType`, `BObjectType`, etc.)
- Value classes (implementing `MapValue`, `ObjectValue`, etc.)

These classes include fields, methods, and runtime type information needed for Ballerina semantics.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTypeGen.java:215-381](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmValueGen.java:121-185]().

## Java Interoperability

Ballerina supports interoperability with Java through external functions. The code generation phase handles this interoperability by:

1. Identifying external functions in BIR
2. Generating the appropriate JVM bytecode to call Java methods
3. Converting between Ballerina and Java types as needed

The `ExternalMethodGen` class handles the generation of code for external functions, while the `InteropMethodGen` class handles more complex interoperability scenarios.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/ExternalMethodGen.java:51-77](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/interop/InteropMethodGen.java:132-169]().

## Handling JVM Limitations

The JVM has limitations on method and class sizes that can impact Ballerina programs. The code generation phase addresses these limitations through:

1. **Method Splitting**: Large methods are split into smaller ones
2. **Class Splitting**: Large classes are split into multiple classes
3. **Constant Pool Optimization**: Constants are organized to optimize the constant pool

The `JvmMethodsSplitter` and other classes in the `split` package handle these optimizations.

Additionally, the code generator implements special handling for:
- Large string literals
- Complex type expressions
- Large function bodies

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/split/JvmMethodsSplitter.java](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java:603-627]().

## Type Casting

Type casting in Ballerina is implemented using a combination of Java's cast operator and runtime type checking. The `JvmCastGen` class handles the generation of type casting code, including:

1. Check casts (with runtime validation)
2. Type tests (for type checking)
3. Type conversions (between different types)

The implementation considers Ballerina's type system rules, which differ from Java's, and generates the appropriate bytecode to enforce these rules.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmCastGen.java]().

## Module Initialization

Module initialization is a special part of the code generation process. The `$_init` class for a module includes methods for:

1. **Module Initialization**: Setting up the module state
2. **Module Start**: Starting the module and its dependencies
3. **Module Stop**: Stopping the module cleanly

These methods handle module-level variables, dependencies, and lifecycle management.

For the main module, an additional `main` method is generated to serve as the entry point for the program.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MainMethodGen.java](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/InitMethodGen.java]().

## Summary

The code generation phase is a complex system that translates Ballerina's high-level semantics to JVM bytecode. It handles Ballerina's rich type system, concurrency features, and interoperability needs by generating appropriate Java classes and bytecode.

The end result is a set of Java class files that can be executed on the JVM, providing the runtime behavior specified by the Ballerina source code.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmPackageGen.java](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTypeGen.java](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmValueGen.java](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmInstructionGen.java](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/JvmTerminatorGen.java](). [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/bir/codegen/methodgen/MethodGen.java]().

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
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
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java)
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



The Ballerina Runtime System provides the execution environment for Ballerina programs. It is responsible for managing the Ballerina Virtual Machine (BVM), executing code, performing runtime type checking, handling value conversions, and providing essential utilities for working with Ballerina values. This page explains the core components of the runtime system and how they interact to execute Ballerina code efficiently.

## Overview

The Ballerina Runtime System implements the dynamic behavior of the language at runtime, providing facilities to execute code, check types, and manipulate values. It sits between the compiled bytecode produced by the [Compiler Pipeline](#2) and the actual execution of the program.

```mermaid
graph TD
    subgraph "Ballerina Runtime System"
        BVM["Ballerina Virtual Machine"]
        TC["TypeChecker"]
        TCon["TypeConverter"]
        VU["Value Utilities"]
        JU["JSON Utilities"]
        SU["String Utilities"]
        TS["Type System"]
    end
    
    Bytecode --> BVM
    BVM --> TC
    BVM --> TCon
    BVM --> VU
    BVM --> JU
    BVM --> SU
    TC --> TS
    TCon --> TS
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/ValueUtils.java]()

## Type System

Ballerina's runtime type system is rich and comprehensive, supporting a variety of types including primitive types, structured types, and special types like unions and intersections. The type system is based on a hierarchical structure with `BType` as the base class.

```mermaid
classDiagram
    class Type {
        <<interface>>
        +getTag() int
        +getZeroValue() Object
        +getEmptyValue() Object
        +getName() String
        +getPackage() Module
        +isNilable() boolean
        +getBasicType() BasicTypeBitSet
    }
    
    class BType {
        #String typeName
        #Module pkg
        #Class valueClass
        +getReferredType() Type
        +getImpliedType() Type
    }
    
    class PredefinedTypes {
        <<static>>
        +TYPE_ANY
        +TYPE_ANYDATA
        +TYPE_INT
        +TYPE_FLOAT
        +TYPE_DECIMAL
        +TYPE_STRING
        +TYPE_BOOLEAN
        +TYPE_BYTE
        +TYPE_JSON
        +TYPE_XML
        +TYPE_NULL
    }
    
    Type <|-- BType
    BType <|-- BArrayType
    BType <|-- BMapType
    BType <|-- BRecordType
    BType <|-- BObjectType
    BType <|-- BUnionType
    BType <|-- BIntersectionType
    BType <|-- BTupleType
    BType <|-- BTypedescType
    BType <|-- BFutureType
    BType <|-- BTableType
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java]()

Each type in Ballerina has a unique tag that identifies its kind. These tags are defined in the `TypeTags` class and are used throughout the runtime system for type-based operations.

The type system also includes semantic types (`SemType`) that provide more detailed type information for complex types. These are used extensively in the type checker for accurate type checking.

## Type Checking

The `TypeChecker` class is the heart of runtime type checking in Ballerina. It provides methods to check if values conform to types, compare values, and determine value types.

```mermaid
flowchart TD
    A["Value"] --> B["TypeChecker.checkIsType()"]
    B --> C{"Belongs to\nBasic Type?"}
    C -->|No| D["false"]
    C -->|Yes| E["Check with SemType"]
    E --> F{"Is Subtype?"}
    F -->|Yes| G["true"]
    F -->|No| H{"Can optimize\nInherent Check?"}
    H -->|Yes| D
    H -->|No| I["Check with\nInherent Type"]
    I --> J{"Is Subtype?"}
    J -->|Yes| G
    J -->|No| D
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:263-270](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:304-309]()

Key methods in the `TypeChecker` class include:

1. `checkIsType(Object sourceVal, Type targetType)` - Checks if a value belongs to a given type
2. `checkIsLikeType(Object sourceValue, Type targetType)` - Checks if a value has the same shape as a given type
3. `isEqual(Object lhsValue, Object rhsValue)` - Checks if two values are equal
4. `isReferenceEqual(Object lhsValue, Object rhsValue)` - Checks if two values are reference equal
5. `getType(Object value)` - Gets the type of a value

The type checker uses an optimization technique that first checks basic type compatibility before performing more expensive checks. It maintains caches to improve performance for frequently checked types.

## Value Conversion

The `TypeConverter` class handles converting values between different types in Ballerina. It works closely with the type checker to ensure that conversions are valid.

```mermaid
flowchart TD
    A["Source Value"] --> B["TypeConverter.convertValues()"]
    B --> C{"Target Type?"}
    C -->|int| D["anyToInt()"]
    C -->|float| E["anyToFloat()"]
    C -->|decimal| F["anyToDecimal()"]
    C -->|string| G["anyToString()"]
    C -->|boolean| H["anyToBoolean()"]
    C -->|byte| I["anyToByte()"]
    C -->|other| J["Error"]
    
    D --> K["Converted Value"]
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:117-141]()

The conversion process takes into account numeric conversions (e.g., int to float), type widening, and special conversions like XML to string. The `TypeConverter` also handles casting (preserving the original value when type compatible) as opposed to conversion (changing the representation).

The lang.value module provides higher-level functions that use the `TypeConverter`:

1. `cloneWithType` - Clones a value with a specific type
2. `fromJsonWithType` - Converts JSON to a value with a specific type
3. `toJson` - Converts a value to JSON

Sources: [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java](), [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java](), [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java]()

## JSON Handling

The Ballerina Runtime provides robust support for working with JSON data through the `JsonUtils` class. This class offers methods for parsing JSON from various sources and converting between JSON and Ballerina values.

```mermaid
flowchart TD
    A["JSON String"] --> B["JsonUtils.parse()"]
    B --> C["JSON Value"]
    
    D["Ballerina Value"] --> E["JsonUtils.convertToJson()"]
    E --> F["JSON Value"]
    
    G["JSON Value"] --> H["JsonUtils.fromJsonWithType()"]
    H --> I["Typed Ballerina Value"]
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java]()

The JSON handling in Ballerina is type-aware. JSON values are mapped to appropriate Ballerina types:

- JSON strings → Ballerina strings
- JSON numbers → Ballerina int or float
- JSON boolean → Ballerina boolean
- JSON null → Ballerina nil
- JSON objects → Ballerina maps
- JSON arrays → Ballerina arrays

This mapping facilitates seamless integration between Ballerina and JSON data.

## String Handling

The `StringUtils` class provides utilities for working with strings in the Ballerina runtime. It handles conversion between Java strings and Ballerina strings, string representation of values, and string-related operations.

Key features include:

1. Converting between Java strings and Ballerina strings
2. Getting string representations of Ballerina values
3. Handling JSON string conversion
4. Working with string expressions

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java]()

## Execution Model

The Ballerina runtime uses a strand-based execution model that enables concurrent and asynchronous execution of Ballerina code.

```mermaid
flowchart TD
    A["Ballerina Program"] --> B["BVM"]
    B --> C["Scheduler"]
    C --> D["Strand 1"]
    C --> E["Strand 2"]
    C --> F["Strand N"]
    
    D --> G["Stack Frame 1.1"]
    D --> H["Stack Frame 1.2"]
    
    E --> I["Stack Frame 2.1"]
    
    F --> J["Stack Frame N.1"]
    F --> K["Stack Frame N.2"]
    F --> L["Stack Frame N.3"]
```

A strand is a lightweight execution unit in Ballerina, similar to a lightweight thread. Each strand has its own execution stack of frames, where each frame corresponds to a function call.

The execution model supports:

1. **Concurrent execution**: Multiple strands can execute in parallel
2. **Asynchronous execution**: Strands can yield control to allow other strands to execute
3. **Non-blocking I/O**: I/O operations don't block the entire program

This execution model is particularly well-suited for implementing Ballerina's network-oriented features and handling high concurrency.

## Runtime Type System Implementation

Ballerina's type system is implemented in a way that enables efficient runtime type checking and operations. The type system is based on a hierarchical structure with a sophisticated semantic typing layer on top.

```mermaid
flowchart TD
    A["BType"] --> B["Basic Type\nHandling"]
    A --> C["Type Structure\nHandling"]
    
    B --> D["Primitive Types\n(int, float, boolean, etc.)"]
    C --> E["Structured Types\n(record, object, map, etc.)"]
    C --> F["Union Types"]
    C --> G["Intersection Types"]
    
    H["SemType"] --> I["Type Checking"]
    H --> J["Subtyping"]
    
    A -.-> H
```

The type system implementation includes:

1. **Basic Types**: Primitive types like int, float, boolean, string, etc.
2. **Structured Types**: Complex types like records, objects, maps, arrays, etc.
3. **Union Types**: Types that can be one of several types
4. **Intersection Types**: Types that fulfill multiple type constraints
5. **Semantic Types**: An internal representation for efficient type checking

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java]()

## Standard Library Integration

The Ballerina runtime provides mechanisms for standard library modules to integrate with the core runtime. These libraries make use of the runtime's type system, value conversion, and other utilities to implement their functionality.

The `lang.*` libraries, in particular, are tightly integrated with the runtime and provide basic operations on Ballerina values. Examples include:

1. `lang.value`: Operations on anydata values like cloning, conversion, and serialization
2. `lang.string`: String manipulation operations
3. `lang.int`: Integer-specific operations
4. `lang.array`: Array manipulation operations

Sources: [langlib/langlib-test/src/test/java/org/ballerinalang/langlib/test/LangLibValueTest.java](), [langlib/langlib-test/src/test/resources/test-src/valuelib_test.bal]()

## Conclusion

The Ballerina Runtime System provides a flexible, type-safe, and efficient execution environment for Ballerina programs. Its sophisticated type system, efficient type checking, and comprehensive value handling capabilities enable Ballerina to be both powerful and performant. The runtime system works closely with the [Compiler Pipeline](#2) to ensure that Ballerina programs run correctly and efficiently.

For more information on how Ballerina code is compiled into executable form before reaching the runtime system, see the [Compiler Pipeline](#2) page.

---

# Page: Type System and Type Checking

# Type System and Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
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



This page explains the Ballerina type system and type checking mechanisms. It covers the runtime type representation, type checking algorithms, type conversions, and related operations. For information about compile-time type checking, see [Semantic Analysis and Type Checking](#2.2).

## Overview of Ballerina's Type System

Ballerina features a structural type system with nominal extensions. Types describe the shape and behavior of values, and the type system supports a rich set of built-in and user-defined types. Ballerina performs static type checking at compile time and additional verification at runtime when necessary.

```mermaid
graph TD
    subgraph "Ballerina Type Hierarchy"
        Type["Type Interface"]
        
        subgraph "Basic Types"
            BValue["Value Types"]
            BValue --> IntType["Int (& subtypes)"]
            BValue --> FloatType["Float"]
            BValue --> DecimalType["Decimal"]
            BValue --> StringType["String"]
            BValue --> BooleanType["Boolean"]
            BValue --> ByteType["Byte"]
            BValue --> NilType["Nil ()"]
        end
        
        subgraph "Structured Types"
            BRefValue["Reference Types"]
            BRefValue --> ArrayType["Array"]
            BRefValue --> MapType["Map"]
            BRefValue --> RecordType["Record"]
            BRefValue --> TupleType["Tuple"]
            BRefValue --> ObjectType["Object"]
            BRefValue --> TableType["Table"]
            BRefValue --> XmlType["XML"]
            BRefValue --> ErrorType["Error"]
        end
        
        subgraph "Type Constructors"
            TypeCons["Type Constructors"]
            TypeCons --> UnionType["Union"]
            TypeCons --> IntersectionType["Intersection"]
            TypeCons --> FiniteType["Finite"]
            TypeCons --> TypedescType["Typedesc"]
            TypeCons --> FunctionType["Function"]
            TypeCons --> FutureType["Future"]
            TypeCons --> JsonType["JSON"]
            TypeCons --> AnyType["any"]
            TypeCons --> AnydataType["anydata"]
            TypeCons --> ReadonlyType["readonly"]
        end
        
        Type --> BValue
        Type --> BRefValue
        Type --> TypeCons
    end
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/TypeUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/TypeUtils.java), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java)

## Runtime Type Representation

At runtime, Ballerina types are represented through a hierarchy of classes implementing the `Type` interface. The `BType` abstract class serves as the base implementation of this interface. Various concrete type implementations extend `BType` to represent specific types, such as `BArrayType`, `BMapType`, `BRecordType`, etc.

```mermaid
classDiagram
    class Type {
        <<interface>>
        +getTag() int
        +getName() String
        +getPackage() Module
        +isNilable() boolean
        +getZeroValue() Object
        +getEmptyValue() Object
        +getBasicType() BasicTypeBitSet
    }
    
    class BType {
        -typeName String
        -pkg Module
        -valueClass Class
        -typeCheckCache TypeCheckCache
        -typeId int
        +getTag() int
        +isNilable() boolean
        +getZeroValue() Object
        +getEmptyValue() Object
    }
    
    Type <|-- BType
    BType <|-- BArrayType
    BType <|-- BMapType
    BType <|-- BRecordType
    BType <|-- BTupleType
    BType <|-- BUnionType
    BType <|-- BIntersectionType
    BType <|-- BFiniteType
    BType <|-- BObjectType
    BType <|-- BTableType
    BType <|-- BFunctionType
    BType <|-- BXmlType
    BType <|-- BTypedescType
    BType <|-- BErrorType
    BType <|-- BStringType
    BType <|-- BBooleanType
    BType <|-- BAnyType
    BType <|-- BAnydataType
    BType <|-- BJsonType
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java)

### Semantic Type System

Ballerina implements a sophisticated semantic type system (`SemType`) to handle complex type relationships. This system enables efficient type checking and operations like union and intersection.

Each runtime type has a corresponding semantic representation that captures its properties in a way that facilitates type checking and manipulation. Basic types are represented using bit sets (`BasicTypeBitSet`), while more complex types use specialized semantic type representations.

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:279-286](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:279-286)

## Runtime Type Checking

Ballerina performs runtime type checking through the `TypeChecker` class, which provides methods to check if values match certain types, handle equality, and more.

```mermaid
graph TD
    subgraph "Runtime Type Checking Process"
        Start["checkIsType(value, targetType)"]
        BasicCheck["Basic Check<br>couldBelongToType()"]
        SemTypeCheck["Semantic Type Check<br>isSubType()"]
        InherentCheck["Inherent Type Check<br>isSubTypeWithInherentType()"]
        Success["Type Check Success"]
        Failure["Type Check Failure"]
        
        Start --> BasicCheck
        BasicCheck -->|Pass| SemTypeCheck
        BasicCheck -->|Fail| Failure
        SemTypeCheck -->|Pass| Success
        SemTypeCheck -->|Fail| InherentCheck
        InherentCheck -->|Pass| Success
        InherentCheck -->|Fail| Failure
    end
```

The type checking process involves several key steps:

1. **Basic Type Check**: Using `BasicTypeBitSet` to quickly determine if a value could possibly be of a certain type
2. **Semantic Type Check**: Using `SemType` to perform a more detailed check based on semantic type relationships
3. **Inherent Type Check**: For structural typing, checking if the inherent type of a value is compatible with the target type

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:262-309](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:262-309), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:614-621](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:614-621)

### Type Compatibility Rules

Ballerina uses several methods to determine type compatibility:

1. **`checkIsType`**: Checks if a value belongs to a given type
2. **`checkIsLikeType`**: Checks if a value has the same shape as a given type (structural compatibility)
3. **`isSameType`**: Checks if two types are the same

Subtyping relationships are determined using the `isSubType` method, which operates on semantic type representations.

```
// Example of how type checking is performed internally
boolean isCompatible = TypeChecker.checkIsType(sourceVal, targetType);
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:262-270](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:262-270), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:331-356](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:331-356), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:396-399](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:396-399)

### Performance Optimizations

The type checking system implements several performance optimizations:

1. **Caching**: Type check results are cached to avoid redundant checks
2. **Basic Type Bit Sets**: Quick rejection of incompatible types using bit sets
3. **Type Check Flyweight Pattern**: Reuse of type check results for common types

```
// Example of caching type check results
Boolean cachedResult = source.cachedTypeCheckResult(cx, target);
if (cachedResult != null) {
    return cachedResult;
}
boolean result = isSubTypeInner(cx, source, target);
source.cacheTypeCheckResult(target, result);
return result;
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:665-692](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:665-692), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java:45-60](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java:45-60)

## Type Conversion

Ballerina supports conversion between compatible types through the `TypeConverter` class. Type conversions can be either:

1. **Value Conversions**: Converting values between compatible types 
2. **Type Casting**: Explicit casting of values to specific types

```mermaid
graph TD
    subgraph "Type Conversion Process"
        Start["convert(value, targetType)"]
        CheckConvertible["Check Convertibility<br>getConvertibleType()"]
        ConversionBranch["Select Conversion Path"]
        
        NumericConversion["Numeric Conversion<br>anyToInt, anyToFloat, etc."]
        StringConversion["String Conversion<br>anyToString"]
        JsonConversion["JSON Conversion<br>convertToJson"]
        StructuredConversion["Structured Type Conversion<br>arrays, maps, records"]
        
        Success["Conversion Success"]
        Failure["Conversion Failure<br>ConversionError"]
        
        Start --> CheckConvertible
        CheckConvertible -->|Compatible| ConversionBranch
        CheckConvertible -->|Incompatible| Failure
        
        ConversionBranch --> NumericConversion
        ConversionBranch --> StringConversion
        ConversionBranch --> JsonConversion
        ConversionBranch --> StructuredConversion
        
        NumericConversion --> Success
        StringConversion --> Success
        JsonConversion --> Success
        StructuredConversion --> Success
    end
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:116-141](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:116-141), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:178-199](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:178-199)

### Numeric Type Conversion

Ballerina supports conversion between numeric types (int, float, decimal, byte) with specific rules for precision and range.

```
// Example of how numeric conversion is performed internally
Object result = TypeConverter.castValues(PredefinedTypes.TYPE_INT, sourceVal);
```

Conversion rules include:
- Integer to float conversion preserves the numeric value
- Float to integer conversion rounds to the nearest integer
- Conversion to byte requires the value to be in the byte range (0-255)

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:201-214](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:201-214), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:215-225](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:215-225)

### JSON Conversion

Ballerina provides specialized support for JSON conversion through the `JsonUtils` class. This enables conversion between JSON and various Ballerina types.

```
// Example of JSON conversion
Object jsonValue = JsonUtils.convertToJson(value);
```

JSON conversion handles:
- Basic types (int, float, boolean, string)
- Arrays and maps
- Records and objects
- Special values like null

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java:125-144](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java:125-144), [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java:32-36](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java:32-36)

### Structured Type Conversion

Conversion between structured types (arrays, maps, records, etc.) is handled through a recursive process that converts each element or field.

The `getConvertibleType` method determines if a structured value can be converted to a target type, considering the compatibility of element types or field types.

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:282-348](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:282-348)

## Type Operations in Standard Library

Ballerina's standard library provides various operations related to type checking and conversion:

### Clone With Type

The `cloneWithType` function creates a clone of a value with a specified type.

```
// Example of cloneWithType
json j = {name: "John", age: 30};
Person p = check j.cloneWithType(Person);
```

Sources: [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java:41-47](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java:41-47)

### FromJson With Type

The `fromJsonWithType` function converts a JSON value to a specified type.

```
// Example of fromJsonWithType
json j = {name: "John", age: 30};
Person p = check j.fromJsonWithType(Person);
```

Sources: [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java:41-47](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java:41-47)

### FromJsonString With Type

The `fromJsonStringWithType` function parses a JSON string and converts the result to a specified type.

```
// Example of fromJsonStringWithType
string jsonStr = '{"name": "John", "age": 30}';
Person p = check jsonStr.fromJsonStringWithType(Person);
```

Sources: [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonStringWithType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonStringWithType.java)

## Type System Features

### Union Types

Ballerina supports union types that represent values of multiple types.

```
// Example of union type
int|string|boolean value;
```

Union types are represented by the `BUnionType` class and are handled through special type checking logic that considers each member type.

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java:334-349](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java:334-349)

### Intersection Types

Ballerina supports intersection types that represent values that satisfy multiple types simultaneously.

```
// Example of intersection type
readonly & map<string> value;
```

Intersection types are represented by the `BIntersectionType` class and have specialized type checking logic.

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:326-329](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:326-329)

### Finite Types

Ballerina supports finite types that explicitly list all possible values.

```
// Example of finite type
type Status "open"|"closed"|"pending";
```

Finite types are represented by the `BFiniteType` class and use specialized type checking logic.

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:423-442](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:423-442)

### Type Test Expressions

Ballerina provides operators for testing types at runtime:

1. **`is` operator**: Tests if a value belongs to a type
2. **`typeguard`**: Narrows the type of a variable in a conditional block

These operations rely on the `TypeChecker.checkIsType` method for their implementation.

```
// Example of type test
if (value is string) {
    // value is treated as string here
}
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:262-270](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:262-270)

## Summary

Ballerina's type system combines static typing with runtime verification, offering a rich set of built-in and user-defined types. The system supports structural typing, union and intersection types, and provides powerful mechanisms for type checking and conversion.

The runtime implementation uses a combination of:
- Type representation classes (`Type`, `BType`, etc.)
- Semantic type system (`SemType`, `Core`, etc.)
- Type checking algorithms (`TypeChecker`)
- Type conversion utilities (`TypeConverter`)

This comprehensive type system enables both type safety and flexibility, supporting a wide range of programming patterns and use cases.

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java)

---

# Page: Execution Model

# Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java)

</details>



This document details how Ballerina code executes at runtime, focusing on the Ballerina Virtual Machine (BVM), the execution engine, concurrent execution model, and memory management. For information about the type system that interacts with the runtime execution, see [Type System and Type Checking](#3.1).

## Runtime Architecture

The Ballerina execution model is built on a virtual machine architecture that efficiently processes compiled Ballerina code. It provides abstractions over the underlying platform (primarily JVM) while supporting Ballerina's unique language features.

### Ballerina Runtime Architecture Diagram

```mermaid
graph TD
    subgraph "Ballerina Execution Model"
        CompiledCode["Compiled Code"] --> BVM["Ballerina VM"]
        BVM --> CPU["CPU/Executor"]
        CPU --> Strand["Strand"]
        CPU --> StackFrame["StackFrame"]
        CPU --> Instructions["Instructions"]
        
        Strand --> StrandState["Strand State"]
        Strand --> StrandScheduler["Scheduler"]
        
        StackFrame --> Locals["Local Variables"]
        StackFrame --> Parameters["Parameters"]
        StackFrame --> ReturnValues["Return Values"]
        StackFrame --> PC["Program Counter"]
        
        Instructions --> ValueOps["Value Operations"]
        Instructions --> ControlFlow["Control Flow"]
        Instructions --> ConcurrencyOps["Concurrency Operations"]
        Instructions --> TypeOps["Type Operations"]
    end
```

Sources: Runtime System Architecture diagram from the overview

## Ballerina Virtual Machine (BVM)

The Ballerina Virtual Machine serves as the runtime engine responsible for executing compiled Ballerina code. It manages the execution environment and provides the necessary infrastructure for running Ballerina programs.

Key responsibilities of the BVM include:

1. Loading and verifying compiled code
2. Managing memory for Ballerina values and objects
3. Coordinating execution of concurrent operations
4. Providing runtime type checking and validation
5. Interfacing with standard library modules
6. Error handling and propagation

The BVM interacts with standard library modules like `lang.*`, HTTP, IO, and database libraries to provide the complete runtime capabilities required by Ballerina programs.

Sources: Runtime System Architecture diagram from the overview

## Execution Unit: CPU/Executor

The CPU/Executor component is responsible for the actual execution of Ballerina instructions. It processes the compiled code and performs operations based on the instructions.

Key functions of the executor include:

1. Instruction decoding and dispatch
2. Function invocation handling
3. Expression evaluation
4. Memory operations execution
5. Control flow management
6. Error handling and propagation

The executor interacts closely with the type system to ensure type safety during execution, performing runtime type checking when necessary.

Sources: Runtime System Architecture diagram from the overview

## Concurrent Execution Model: Strands

Ballerina implements a concurrency model based on "strands," which are lightweight execution units similar to coroutines or fibers. This approach provides more efficient concurrency than traditional threads while supporting Ballerina's concurrent programming features.

### Strand-based Concurrency Model Diagram

```mermaid
graph TD
    subgraph "Strand-based Concurrency Model"
        MainStrand["Main Strand"] --> Spawn["spawn"]
        Spawn --> Worker1["Worker Strand 1"]
        Spawn --> Worker2["Worker Strand 2"]
        
        MainStrand --> AsyncCall["async call"]
        AsyncCall --> AsyncStrand["Async Function Strand"]
        
        Worker1 --> Wait["wait"]
        Worker2 --> Wait
        AsyncStrand --> Wait
        
        Wait --> Results["Result Collection"]
        Results --> MainStrand
        
        StrandScheduler["Strand Scheduler"] --> MainStrand
        StrandScheduler --> Worker1
        StrandScheduler --> Worker2
        StrandScheduler --> AsyncStrand
    end
```

Key characteristics of the strand-based concurrency model:

1. **Non-preemptive Scheduling**: Strands cooperatively yield control rather than being preemptively interrupted
2. **Isolation**: Strands can be isolated to prevent data races
3. **Synchronization**: Built-in mechanisms for strand coordination
4. **Worker Interactions**: Support for worker-to-worker communication
5. **Futures and Async**: Support for asynchronous execution and future-based programming

Each strand has its own execution state, including a dedicated stack for managing function calls and local variables.

Sources: Runtime System Architecture diagram from the overview

## Stack and Frame Management

Each strand maintains its own execution stack consisting of stack frames. A stack frame is created whenever a function is invoked and contains the function's execution context.

### Stack Frame Structure Diagram

```mermaid
graph TD
    subgraph "Stack Frame Structure"
        Strand["Strand"] --> Stack["Execution Stack"]
        Stack --> CurrentFrame["Current Frame"]
        Stack --> CallerFrame["Caller Frame"]
        Stack --> PreviousFrames["Previous Frames"]
        
        CurrentFrame --> Locals["Local Variables"]
        CurrentFrame --> Parameters["Function Parameters"]
        CurrentFrame --> OperandStack["Operand Stack"]
        CurrentFrame --> ReturnSlot["Return Value Slot"]
        CurrentFrame --> FrameMetadata["Frame Metadata"]
        
        FrameMetadata --> FunctionInfo["Function Information"]
        FrameMetadata --> ErrorHandlers["Error Handlers"]
        FrameMetadata --> ProgramCounter["Program Counter"]
    end
```

Components of a stack frame:

1. **Local Variables**: Storage for variables defined within the function
2. **Parameters**: Function parameters passed from the caller
3. **Operand Stack**: Temporary storage for operation operands and results
4. **Return Value Slot**: Space for the function's return value
5. **Metadata**: Contains function information, error handlers, and program counter

Stack frames are pushed onto the strand's stack when functions are called and popped when functions return, maintaining the proper execution context throughout program execution.

Sources: Runtime System Architecture diagram from the overview

## Instruction Processing

The BVM processes instructions that represent the operations to be performed during program execution. These instructions are generated during the compilation phase and are executed by the CPU/Executor component.

Ballerina instructions can be categorized into:

1. **Value Operations**: Arithmetic, logical, and comparison operations
2. **Memory Operations**: Variable access, assignments, and array/map operations
3. **Type Operations**: Type checking, casting, and conversion
4. **Control Flow**: Conditional branching, loops, and function calls
5. **Concurrency Operations**: Strand creation, synchronization, and communication

The instruction processor follows a fetch-decode-execute cycle, where it:
- Fetches the next instruction from the program
- Decodes the instruction to determine the operation
- Executes the operation, potentially modifying program state
- Updates the program counter to the next instruction

Sources: Runtime System Architecture diagram from the overview

## Type System Integration

The execution model is tightly integrated with Ballerina's type system to ensure type safety during runtime.

### Type System Integration Diagram

```mermaid
graph TD
    subgraph "Runtime Type System Integration"
        Executor["CPU/Executor"] --> TypeChecker["Runtime TypeChecker"]
        TypeChecker --> TypeConverter["TypeConverter"]
        TypeChecker --> ValueUtils["ValueUtils"]
        TypeChecker --> JsonUtils["JsonUtils"]
        
        TypeConverter --> SemType["Semantic Type"]
        ValueUtils --> BTypeSystem["Ballerina Type System"]
        
        TypeChecker --> TypeValidation["Type Validation"]
        TypeValidation --> Success["Valid: Continue Execution"]
        TypeValidation --> Failure["Invalid: Error Handling"]
    end
```

The runtime type system integration includes:

1. **Runtime Type Checking**: Validating values against expected types during execution
2. **Type Conversions**: Converting values between compatible types
3. **Type Narrowing**: Refining types based on runtime checks
4. **Type-specific Operations**: Executing operations appropriate for specific types

This integration ensures that type errors are caught not just during compilation but also during runtime when dealing with dynamic types or external data.

Sources: Runtime System Architecture diagram from the overview

## Constants in the Execution Model

Constants play a special role in the Ballerina execution model. They are immutable values resolved during compilation and can be directly embedded in the executable code.

In the runtime execution model, constants:

1. Are represented using the `BConstantSymbol` class in the compiler [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java:34-61]()
2. Contain both the constant value and its type information
3. May be inlined during code generation for optimization
4. Can be accessed without requiring memory allocation or variable lookup during execution

The constant values can be of various literal types, as indicated by the `literalType` field in the `BConstantSymbol` class.

Sources: [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java:34-61]()

## Error Handling at Runtime

Ballerina's execution model includes built-in error handling mechanisms that allow programs to detect, propagate, and recover from errors during execution.

Key aspects of runtime error handling:

1. **Error Creation**: Errors can be explicitly created or generated by the runtime system
2. **Error Propagation**: Errors propagate up the call stack until caught
3. **Error Trapping**: The `trap` expression catches errors during execution
4. **Error Matching**: Pattern matching can be used to handle specific error types
5. **Panic**: Fatal errors cause the program to terminate with a stack trace

Each stack frame maintains information about error handlers, enabling the runtime to properly handle errors as they propagate through the call stack.

Sources: Runtime System Architecture diagram from the overview

---

# Page: Development Tools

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

# Page: Language Server

# Language Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



The Ballerina Language Server implements the Language Server Protocol (LSP) to provide IDE features for Ballerina programming language. It serves as the bridge between editor clients (like VS Code) and the Ballerina compiler, providing intelligent code assistance features such as code completion, diagnostics, definition lookups, and more.

For details about the debug adapter which enables debugging Ballerina programs, see [Debug Adapter](#4.2).

## Overview

The Ballerina Language Server follows the [Language Server Protocol](https://microsoft.github.io/language-server-protocol/) specification to implement editor services. It acts as a backend service that analyzes Ballerina code and provides intelligent responses to editor requests.

```mermaid
graph TD
    subgraph "IDE/Editor"
        Editor["IDE Client"]
    end
    
    subgraph "Language Server"
        BLS["BallerinaLanguageServer"]
        BTDS["BallerinaTextDocumentService"]
        BWS["BallerinaWorkspaceService"]
        BNS["BallerinaNotebookDocumentService"]
        Utils["Common Utilities"]
    end

    Editor <--"LSP (JSON-RPC)"--> BLS
    BLS --> BTDS
    BLS --> BWS
    BLS --> BNS
    BTDS --> Utils
    BWS --> Utils
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:88-108](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:123-148]()

## Architecture

The Language Server consists of several key components:

1. **BallerinaLanguageServer** - Main entry point that implements the Language Server Protocol
2. **BallerinaTextDocumentService** - Handles document-related operations like completion, hover, etc.
3. **BallerinaWorkspaceService** - Manages workspace-related operations like command execution
4. **Utility Classes** - Support classes that implement specific language features

```mermaid
classDiagram
    class BallerinaLanguageServer {
        -TextDocumentService textService
        -WorkspaceService workspaceService
        -NotebookDocumentService notebookService
        +initialize(InitializeParams)
        +initialized(InitializedParams)
        +shutdown()
        +exit()
    }
    
    class BallerinaTextDocumentService {
        -BallerinaLanguageServer languageServer
        -BallerinaWorkspaceManagerProxy workspaceManagerProxy
        +completion(CompletionParams)
        +hover(HoverParams)
        +signatureHelp(SignatureHelpParams)
        +definition(DefinitionParams)
        +references(ReferenceParams)
        +documentSymbol(DocumentSymbolParams)
        +codeAction(CodeActionParams)
    }
    
    class BallerinaWorkspaceService {
        -BallerinaLanguageServer languageServer
        -BallerinaWorkspaceManagerProxy workspaceManagerProxy
        +didChangeConfiguration(DidChangeConfigurationParams)
        +didChangeWatchedFiles(DidChangeWatchedFilesParams)
        +executeCommand(ExecuteCommandParams)
    }
    
    BallerinaLanguageServer --> BallerinaTextDocumentService : creates
    BallerinaLanguageServer --> BallerinaWorkspaceService : creates
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:88-108](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:123-148](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaWorkspaceService.java:48-65]()

## Initialization and Capabilities

When the language server starts, it registers with an IDE client and negotiates capabilities. This happens through the `initialize` and `initialized` methods of the `BallerinaLanguageServer` class.

### Client-Server Negotiation Flow

```mermaid
sequenceDiagram
    participant IDE as "IDE Client"
    participant LS as "BallerinaLanguageServer"
    participant CapsReg as "Capability Registration"
    
    IDE->>LS: initialize(InitializeParams)
    LS->>LS: Set server capabilities
    LS->>IDE: InitializeResult
    IDE->>LS: initialized(InitializedParams)
    LS->>CapsReg: registerDynamicCapabilities()
    LS->>LS: startListeningFileChanges()
    LS->>LS: Load modules (if enabled)
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:114-228]()

### Server Capabilities

The language server advertises capabilities during initialization:

```mermaid
graph TD
    subgraph "ServerCapabilities"
        A["TextDocumentSync (Full)"]
        B["SignatureHelpProvider"]
        C["DocumentSymbolProvider"]
        D["DocumentFormattingProvider"]
        E["RangeFormattingProvider"]
        F["FoldingRangeProvider"]
        G["CodeLensProvider"]
        H["InlayHintProvider"]
        I["CodeActionProvider"]
        J["HoverProvider*"]
        K["DefinitionProvider*"]
        L["ReferencesProvider*"]
        M["CompletionProvider*"]
        N["SemanticTokensProvider*"]
        O["RenameProvider"]
        P["ExecuteCommandProvider"]
    end
    
    subgraph "Experimental Capabilities"
        Q["AST Provider"]
        R["Examples Provider"]
        S["API Editor Provider"]
    end
    
    Note["* May be registered dynamically depending on client capabilities"]
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:114-206]()

## Text Document Service

The `BallerinaTextDocumentService` handles all document-related requests. It implements the `TextDocumentService` interface defined by the LSP and provides Ballerina-specific implementations for features like code completion, hover info, and more.

### Feature Request Flow

```mermaid
sequenceDiagram
    participant IDE as "IDE Client"
    participant BTDS as "BallerinaTextDocumentService"
    participant Context as "Context Builder"
    participant Provider as "Feature Provider"
    participant Utils as "Utility Classes"
    
    IDE->>BTDS: Feature request (e.g., completion)
    BTDS->>Context: Build specific context
    BTDS->>Provider: Process request with context
    Provider->>Utils: Use utility methods
    Provider->>BTDS: Return result
    BTDS->>IDE: Send response
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:149-228](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:231-254]()

### Major Document Features

The Text Document Service provides these key features:

1. **Code Completion** - Suggests code completions at cursor position
2. **Hover Information** - Shows documentation and type information on hover
3. **Signature Help** - Displays function signatures during function calls
4. **Go to Definition** - Navigates to symbol definitions
5. **Find References** - Finds all references to a symbol
6. **Code Actions** - Provides quick fixes and refactorings
7. **Document Symbols** - Lists all symbols in a document
8. **Formatting** - Formats Ballerina code
9. **Rename** - Renames symbols across files

Each feature is implemented as a method in the `BallerinaTextDocumentService` class and uses utility classes to handle specific functionality.

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:149-573]()

### Code Completion Implementation

```mermaid
graph TD
    subgraph "Completion Processing"
        CP["CompletionParams"]
        CC["CompletionContext"]
        LGE["LangExtensionDelegator"]
        CI["CompletionItems"]
    end
    
    CP --> CC
    CC --> LGE
    LGE --> CI
    
    subgraph "Context Building"
        UD["URI & Document"]
        WM["Workspace Manager"]
        CB["Context Builder"]
        POS["Cursor Position"]
    end
    
    UD --> CB
    WM --> CB
    POS --> CB
    CB --> CC
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:149-172]()

### Signature Help Implementation

The Signature Help feature provides information about function parameters when typing function calls:

```mermaid
graph TD
    subgraph "Signature Help Flow"
        SP["SignatureHelpParams"]
        SC["SignatureContext"]
        SHU["SignatureHelpUtil"]
        SH["SignatureHelp"]
    end
    
    SP --> SC
    SC --> SHU
    SHU --> SH
    
    subgraph "SignatureHelpUtil"
        FTS["Find Token at Cursor"]
        FI["Find Invocation Node"]
        API["Active Parameter Index"]
        SI["Signature Information"]
        FSS["Function Symbol Search"]
    end
    
    FTS --> FI
    FI --> API
    FI --> FSS
    FSS --> SI
    API --> SH
    SI --> SH
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaTextDocumentService.java:198-229](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/signature/SignatureHelpUtil.java:88-174]()

## Workspace Service

The `BallerinaWorkspaceService` manages workspace-related operations such as handling configuration changes, file changes, and executing commands.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant IDE as "IDE Client"
    participant BWS as "BallerinaWorkspaceService"
    participant Context as "ExecuteCommandContext"
    participant Executor as "LSCommandExecutor"
    participant Provider as "LSCommandExecutorProvidersHolder"
    
    IDE->>BWS: executeCommand(params)
    BWS->>Context: Build command context
    BWS->>Provider: getCommandExecutor(command)
    Provider->>BWS: Return executor
    BWS->>Executor: execute(context)
    Executor->>BWS: Return result
    BWS->>IDE: Send response
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaWorkspaceService.java:108-144](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/ExecuteCommandContextImpl.java:37-119](), [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/ExecuteCommandContext.java:32-61]()

### Command Types

The workspace service supports various command types for different functionalities:

| Command ID | Title | Purpose |
|------------|-------|---------|
| `PULL_MODULE` | Pull Unresolved Modules | Pulls dependencies from Ballerina Central |
| `ADD_DOC` | Document This | Adds documentation to a single construct |
| `ADD_ALL_DOC` | Document All | Adds documentation to all constructs in a file |
| Various others | | Various code actions and refactorings |

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/constants/CommandConstants.java:25-230](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/PullModuleExecutor.java:62-216](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddDocumentationExecutor.java:26-37](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/AddAllDocumentationExecutor.java:49-107]()

### Pull Module Example

One notable command is the `PULL_MODULE` command, which handles resolution of missing Ballerina modules:

```mermaid
graph TD
    subgraph "Pull Module Flow"
        CMD["PULL_MODULE Command"]
        RES["resolveModules() method"]
        TP["Task Progress Notification"]
        PM["DependencyUtils.pullMissingDependencies()"]
        RF["Refresh Project"]
        NTF["Notify Client"]
    end
    
    CMD --> RES
    RES --> TP
    TP --> PM
    PM --> RF
    RF --> NTF
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/PullModuleExecutor.java:93-206](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/codeaction/providers/imports/PullModuleCodeAction.java:45-102]()

## Utility Components

The Language Server includes several utility components that provide common functionality used across different parts of the server.

### CommonUtil

`CommonUtil` is a central utility class that provides functions for various operations:

- Managing imports and module handling
- Type system utilities
- Symbol utilities
- Position and range utilities

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/common/utils/CommonUtil.java:90-809]()

### Command Utilities

The Command Utilities help with executing commands and applying changes:

```mermaid
graph TD
    subgraph "Command Utilities"
        NA["notifyClient()"]
        ASTE["applySingleTextEdit()"]
        AWE["applyWorkspaceEdit()"]
    end
    
    NA --> IDE["IDE Client (Notifications)"]
    ASTE --> WE["WorkspaceEdit"]
    AWE --> WE
    WE --> IDE
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/CommandUtil.java:36-94]()

## Integration with IDE Clients

The Language Server is designed to work with any IDE that supports the Language Server Protocol. It communicates with IDE clients through a standardized JSON-RPC protocol.

```mermaid
graph TD
    subgraph "IDE Client Integration"
        CP["Client Request"]
        LSF["LSP Format"]
        JSRPC["JSON-RPC"]
        LS["Language Server"]
        R["Response"]
    end
    
    CP --> LSF
    LSF --> JSRPC
    JSRPC --> LS
    LS --> JSRPC
    JSRPC --> LSF
    LSF --> R
    R --> CP
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:377-462]()

### Dynamic Registration

The language server supports dynamic registration of capabilities based on client support:

```mermaid
graph TD
    subgraph "Dynamic Registration"
        IC["Initialize Connection"]
        CC["Client Capabilities Check"]
        DR["Dynamic Registration"]
        RC["Register Capabilities"]
    end
    
    IC --> CC
    CC --> DR
    DR --> RC
    
    subgraph "Registered Capabilities"
        TS["Text Synchronization"]
        HP["Hover Provider"]
        DP["Definition Provider"]
        RP["References Provider"]
        CP["Completion Provider"]
        ST["Semantic Tokens"]
    end
    
    RC --> TS
    RC --> HP
    RC --> DP
    RC --> RP
    RC --> CP
    RC --> ST
```

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/BallerinaLanguageServer.java:234-347]()

## Testing Infrastructure

The Language Server includes extensive testing infrastructure to ensure proper functionality:

```mermaid
graph LR
    subgraph "Test Infrastructure"
        TC["Test Classes"]
        TR["Test Runner"]
        TP["Test Packages"]
    end
    
    TC --> TR
    TP --> TR
    
    subgraph "Test Packages"
        AP["apispec"]
        DF["definition"]
        EX["extensions"]
        HO["hover"]
        RF["references"]
        RN["rename"]
        SG["signature"]
        WS["workspace"]
        FM["formatting"]
        RF["rangeformat"]
        CA["codeaction"]
        CL["codelenses"]
        CO["completion"]
        DG["diagnostics"]
        CM["command"]
        FR["foldingrange"]
        UL["common.utils"]
        PK["packages"]
        RN["runner"]
    end
```

Sources: [language-server/modules/langserver-core/src/test/resources/testng.xml:22-69](), [language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/codeaction/PullModuleCodeActionTest.java:31-54]()

## Summary

The Ballerina Language Server is a comprehensive implementation of the Language Server Protocol that provides IDE support for the Ballerina programming language. It offers rich code intelligence features like completion, hover information, code navigation, and more. By following the LSP standard, it enables integration with multiple IDEs and code editors.

The server is built around a modular architecture with separate components for text document operations, workspace operations, and utility functions. This design allows for easy extension and maintenance of the language server features.

---

# Page: Debug Adapter

# Debug Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunContext.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunContext.java)
- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunResult.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/RunResult.java)
- [language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/WorkspaceManager.java](language-server/modules/langserver-commons/src/main/java/org/ballerinalang/langserver/commons/workspace/WorkspaceManager.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/RunExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/RunExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/StopExecutor.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/StopExecutor.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/diagnostic/DiagnosticsHelper.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/diagnostic/DiagnosticsHelper.java)
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/workspace/BallerinaWorkspaceManager.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/workspace/BallerinaWorkspaceManager.java)
- [language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/workspace/TestWorkspaceManager.java](language-server/modules/langserver-core/src/test/java/org/ballerinalang/langserver/workspace/TestWorkspaceManager.java)
- [language-server/modules/langserver-core/src/test/resources/project/long_running/Ballerina.toml](language-server/modules/langserver-core/src/test/resources/project/long_running/Ballerina.toml)
- [language-server/modules/langserver-core/src/test/resources/project/long_running/main.bal](language-server/modules/langserver-core/src/test/resources/project/long_running/main.bal)
- [language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/Ballerina.toml](language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/Ballerina.toml)
- [language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/main.bal](language-server/modules/langserver-core/src/test/resources/project/pkg_with_compilation_errors/main.bal)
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



The Ballerina Debug Adapter implements the Debug Adapter Protocol (DAP) to provide debugging capabilities for Ballerina programs. It serves as a bridge between debugging clients (IDEs like VS Code) and Ballerina programs, allowing developers to set breakpoints, inspect variables, evaluate expressions, and control program execution during debugging sessions.

## Architecture Overview

The Debug Adapter is built on the Java Debug Interface (JDI) to interact with the JVM that executes Ballerina programs. It consists of several key components that work together to provide debugging capabilities.

```mermaid
flowchart TD
    subgraph "Client Side"
        IDE["IDE/Debug Client"]
    end
    
    subgraph "Ballerina Debug Adapter"
        JBallerinaServer["JBallerinaDebugServer"]
        JDIProcessor["JDIEventProcessor"]
        BPProcessor["BreakpointProcessor"]
        ExecContext["ExecutionContext"]
        SuspContext["SuspendedContext"]
        OutputLogger["DebugOutputLogger"]
    end
    
    subgraph "Target JVM"
        DebuggeeVM["Ballerina Program VM"]
    end
    
    IDE <-->"Debug Adapter Protocol (DAP)" JBallerinaServer
    JBallerinaServer --> JDIProcessor
    JBallerinaServer --> BPProcessor
    JBallerinaServer --> ExecContext
    JBallerinaServer --> OutputLogger
    JBallerinaServer -- "Suspended State" --> SuspContext
    JDIProcessor <-->"Java Debug Interface (JDI)" DebuggeeVM
    BPProcessor <-->"JDI Event Requests" DebuggeeVM
    ExecContext -- "Config & State" --> JDIProcessor
```

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java](), [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JDIEventProcessor.java](), [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/ExecutionContext.java]()

## Core Components

### JBallerinaDebugServer

The `JBallerinaDebugServer` is the primary implementation of the Debug Adapter Protocol. It handles client requests for launching or attaching to Ballerina programs, setting breakpoints, stepping through code, inspecting variables, and evaluating expressions.

```mermaid
classDiagram
    class JBallerinaDebugServer {
        -IDebugProtocolClient client
        -ClientConfigHolder clientConfigHolder
        -DebugExecutionManager executionManager
        -JDIEventProcessor eventProcessor
        -ExecutionContext context
        -SuspendedContext suspendedContext
        -DebugOutputLogger outputLogger
        +initialize()
        +launch()
        +attach()
        +setBreakpoints()
        +threads()
        +stackTrace()
        +variables()
        +continue_()
        +next()
        +stepIn()
        +stepOut()
        +evaluate()
    }
    
    JBallerinaDebugServer --|> BallerinaExtendedDebugServer
    BallerinaExtendedDebugServer --|> IDebugProtocolServer
```

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:150-766]()

### JDIEventProcessor

The `JDIEventProcessor` listens for JDI events from the target VM, processes these events, and notifies the debug server when significant events occur (like breakpoint hits). It also manages stepping operations and filtering stack frames to show only Ballerina frames.

```java
// Main event processing loop
while (isRemoteVmAttached && !interruptFlag) {
    try {
        EventSet eventSet = context.getDebuggeeVM().eventQueue().remove();
        EventIterator eventIterator = eventSet.eventIterator();
        while (eventIterator.hasNext() && isRemoteVmAttached && !interruptFlag) {
            processEvent(eventSet, eventIterator.next());
        }
    } catch (Exception e) {
        LOGGER.error("Error occurred while processing JDI events.", e);
    }
}
```

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JDIEventProcessor.java:63-138]()

### BreakpointProcessor

The `BreakpointProcessor` handles the management of breakpoints, including user-defined breakpoints, conditional breakpoints, and logpoints. It's responsible for activating breakpoints, evaluating conditions, and executing logpoint actions.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BreakpointProcessor.java:66-433]()

### ExecutionContext

The `ExecutionContext` stores global debug session state, including the target VM connection, project information, and execution configuration. It maintains the state throughout the debugging session.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/ExecutionContext.java:33-189]()

### SuspendedContext

The `SuspendedContext` maintains the state when a program is suspended at a breakpoint. It provides information about the current frame, thread, and access to the semantic model for expression evaluation.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/SuspendedContext.java:50-269]()

### DebugExecutionManager

The `DebugExecutionManager` manages the connection to the target VM using JDI, handling both launch and attach scenarios.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugExecutionManager.java:36-130]()

## Debug Session Workflow

A typical debugging session follows these steps:

```mermaid
sequenceDiagram
    participant Client as "IDE/Debug Client"
    participant Server as "JBallerinaDebugServer"
    participant EventProc as "JDIEventProcessor"
    participant BPProc as "BreakpointProcessor"
    participant VM as "Ballerina Program VM"
    
    Client->>Server: initialize()
    Server-->>Client: capabilities
    
    alt Launch Mode
        Client->>Server: launch(config)
        Server->>VM: start program
    else Attach Mode
        Client->>Server: attach(config)
        Server->>VM: connect to running program
    end
    
    Client->>Server: setBreakpoints(source, breakpoints)
    Server->>BPProc: addSourceBreakpoints(className, breakpoints)
    BPProc->>VM: activate breakpoints
    
    Client->>Server: configurationDone()
    
    loop Program Execution
        VM->>EventProc: emits breakpoint event
        EventProc->>BPProc: processBreakpointEvent(event)
        
        alt Is Conditional Breakpoint
            BPProc->>BPProc: evaluate condition
            alt Condition True
                BPProc->>EventProc: notifyStopEvent()
                EventProc->>Client: stopped event (reason: "breakpoint")
            else Condition False
                BPProc->>VM: resume()
            end
        else Is Logpoint
            BPProc->>BPProc: printLogMessage()
            BPProc->>VM: resume()
        else Regular Breakpoint
            BPProc->>EventProc: notifyStopEvent()
            EventProc->>Client: stopped event (reason: "breakpoint")
        end
        
        Client->>Server: threads()
        Server-->>Client: threads response
        
        Client->>Server: stackTrace(threadId)
        Server-->>Client: stackTrace response
        
        Client->>Server: scopes(frameId)
        Server-->>Client: scopes response
        
        Client->>Server: variables(variablesReference)
        Server-->>Client: variables response
        
        Client->>Server: evaluate(expression, frameId)
        Server-->>Client: evaluate response
        
        alt Continue Execution
            Client->>Server: continue(threadId)
            Server->>VM: resume()
            Server-->>Client: continued event
        else Step Execution
            Client->>Server: next/stepIn/stepOut(threadId)
            Server->>EventProc: sendStepRequest(threadId, stepType)
            EventProc->>VM: configure step request
            VM->>EventProc: step complete event
            EventProc->>Client: stopped event (reason: "step")
        end
    end
    
    Client->>Server: disconnect/terminate
    Server->>VM: terminate program
```

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:196-618](), [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JDIEventProcessor.java:99-181]()

## Launch and Attach Modes

The debug adapter supports two main operating modes:

### Launch Mode

In launch mode, the debug adapter starts a new Ballerina program and attaches to it for debugging. This can be initiated using:

1. **Direct Process Launch**: The adapter starts the Ballerina program directly as a child process
2. **Terminal Launch**: The adapter uses the client's terminal to launch the program (better for interactive programs)
3. **Fast Run Mode**: A specialized mode where the client handles program launching and the adapter just attaches

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:470-496](), [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/config/ClientLaunchConfigHolder.java:29-92]()

### Attach Mode

In attach mode, the debug adapter connects to an already running Ballerina program. This is particularly useful for debugging long-running services or remote applications.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:286-308]()

## Breakpoint Management

The debug adapter supports several types of breakpoints:

| Breakpoint Type | Description | Implementation Class |
|----------------|-------------|---------------------|
| Standard Breakpoints | Basic line breakpoints | `BalBreakpoint` |
| Conditional Breakpoints | Execute only when a condition is true | `BalBreakpoint` with condition |
| Logpoints | Print messages without stopping execution | `BalBreakpoint` with logMessage |
| Dynamic Breakpoints | Internal temporary breakpoints used for stepping | Created by `BreakpointProcessor` |

The `BreakpointProcessor` is responsible for:

1. Managing user-defined breakpoints
2. Activating breakpoints in loaded classes
3. Evaluating conditional breakpoints
4. Processing logpoint messages
5. Creating dynamic breakpoints for step operations

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BreakpointProcessor.java:99-219](), [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/breakpoint/BalBreakpoint.java:1-50]()

## Variable Inspection and Evaluation

When a program is suspended, the debug adapter provides capabilities to inspect variables and evaluate expressions in the current context.

### Variable Inspection

Variables are organized into two main scopes:

1. **Local Scope**: Contains local variables in the current stack frame
2. **Global Scope**: Contains global variables accessible in the current context

The debug adapter traverses the JDI object model to extract variables, their types, and values, converting them to a format that can be displayed in the IDE.

```mermaid
flowchart TD
    ScopeReq["scopes request"]-->LocalScope["Create Local Scope"]
    ScopeReq-->GlobalScope["Create Global Scope"]
    
    LocalScope-->VarRef1["variables reference: N"]
    GlobalScope-->VarRef2["variables reference: M"]
    
    VarReq["variables request"]-->CheckFrameId{"frameId present?"}
    CheckFrameId-->|Yes|CheckSign{"frameId < 0?"}
    CheckFrameId-->|No|LoadChild["Compute Child Variables"]
    
    CheckSign-->|Yes|LoadGlobal["Compute Global Variables"]
    CheckSign-->|No|LoadLocal["Compute Local Variables"]
    
    LoadLocal-->CreateVars["Create DAP Variables"]
    LoadGlobal-->CreateVars
    LoadChild-->CreateVars
```

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:364-414]()

### Expression Evaluation

The debug adapter supports evaluating Ballerina expressions in the current debug context. This is used for:

1. Watch expressions
2. Debug console evaluations
3. Conditional breakpoint evaluation
4. Logpoint message interpolation

It uses a combination of JDI method invocation and Ballerina semantic analysis to evaluate expressions safely.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:504-547]()

## Code Completion in Debug Console

The debug adapter provides code completion support in the debug console, making it easier to write expressions for evaluation. This includes:

1. Auto-completion for visible variables
2. Field and method completion for objects
3. Support for trigger characters (like `.` and `:`)

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:550-602]()

## Advanced Features

### Runtime Breakpoint Verification

The debug adapter can verify if breakpoints are set at valid locations in the code and provide this information to the IDE, which can then visually indicate invalid breakpoints.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BreakpointProcessor.java:414-433](), [tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/BreakpointVerificationTest.java:43-210]()

### External Source Debugging

The debug adapter can handle debugging across multiple sources, including:

1. Project source files
2. Standard library sources
3. External dependency sources

For external source files (like dependencies in `.bala` files), the adapter can present them as read-only files using a custom URI scheme (`bala://`).

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/BallerinaStackFrame.java:100-130](), [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/utils/PackageUtils.java:327-333]()

### Program Restart

The debug adapter supports restarting a debug session, which terminates the current program and starts a new debugging session with the same configuration.

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/JBallerinaDebugServer.java:451-468](), [tests/jballerina-debugger-integration-test/src/test/java/org/ballerinalang/debugger/test/adapter/DebugInstructionTest.java:158-182]()

## Integration with IDE and Language Server

The Ballerina Debug Adapter integrates with the broader Ballerina development ecosystem:

```mermaid
flowchart TD
    subgraph "IDE Client"
        EditorClient["Language Client"]
        DebugClient["Debug Client"]
    end
    
    subgraph "Ballerina Tools"
        LSP["Language Server Protocol"]
        DAP["Debug Adapter Protocol"]
        
        LanguageServer["BallerinaLanguageServer"]
        WorkspaceManager["BallerinaWorkspaceManager"]
        DebugAdapter["JBallerinaDebugServer"]
        
        SemanticModel["Semantic Model"]
        PackageCompilation["Package Compilation"]
    end
    
    EditorClient <-->"LSP" LanguageServer
    DebugClient <-->"DAP" DebugAdapter
    
    LanguageServer --> WorkspaceManager
    DebugAdapter -- "Source Analysis" --> WorkspaceManager
    
    WorkspaceManager --> SemanticModel
    WorkspaceManager --> PackageCompilation
```

The Debug Adapter can:

1. Access semantic information from the Ballerina project model
2. Resolve source files across project boundaries
3. Support run and debug from the Language Server's workspace functions
4. Share project compilation results with the Language Server

Sources: [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/workspace/BallerinaWorkspaceManager.java:618-692](), [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/command/executors/RunExecutor.java:57-201]()

## Error Handling and Logging

The debug adapter provides detailed error handling and logging capabilities to help diagnose issues during debugging:

1. **Output Logger**: Manages different output channels (stdout, stderr, console) for debugging information
2. **Diagnostics**: Reports compilation errors and runtime exceptions
3. **Error Recovery**: Handles VM disconnection and reconnection scenarios

Sources: [misc/debug-adapter/modules/debug-adapter-core/src/main/java/org/ballerinalang/debugadapter/DebugOutputLogger.java:29-146]()

## Limitations and Considerations

- Stepping into external sources may not work as expected in certain client configurations
- Dynamic code execution (hot code replace) is not supported during a debug session
- Some advanced JVM features may not be fully supported in the Ballerina debugging context

## Conclusion

The Ballerina Debug Adapter is a powerful tool that enables developers to efficiently debug Ballerina programs. It implements the Debug Adapter Protocol to provide a wide range of debugging features and integrates seamlessly with the Ballerina development environment.

---

# Page: Semantic API

# Semantic API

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
- [language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/BallerinaCompletionContextImpl.java](language-server/modules/langserver-core/src/main/java/org/ballerinalang/langserver/contexts/BallerinaCompletionContextImpl.java)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config1.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config1.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config2.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config2.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config3.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config3.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config4.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config4.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config5.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config5.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config6.json](language-server/modules/langserver-core/src/test/resources/completion/expression_context/config/lang_lib_func_expr_ctx_config6.json)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source1.bal](language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source1.bal)
- [language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source2.bal](language-server/modules/langserver-core/src/test/resources/completion/expression_context/source/lang_lib_func_expr_ctx_source2.bal)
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

</details>



The Semantic API provides programmatic access to semantic information within the Ballerina language, enabling developers to build powerful tools like language servers, code analyzers, and refactoring utilities. This API sits on top of the compiler's semantic analysis phase and offers a clean interface to query information about symbols, types, references, and diagnostics in Ballerina code.

## Purpose and Architecture

The Semantic API serves as a bridge between the compiler's internal semantic analysis and external tools that need to understand Ballerina code at a deep level. Its main entry point is the `SemanticModel` interface, which provides a comprehensive set of methods to explore and analyze Ballerina programs.

```mermaid
graph TD
    subgraph "Client Code"
        Client["Tool/IDE Code"]
    end

    subgraph "Semantic API"
        SemanticModel["SemanticModel Interface"] --> BSemanticModel["BallerinaSemanticModel"]
        BSemanticModel --> SymbolFinder["SymbolFinder"]
        BSemanticModel --> NodeFinder["NodeFinder"]
        BSemanticModel --> ReferenceFinder["ReferenceFinder"]
        BSemanticModel --> EnvironmentResolver["EnvironmentResolver"]
        BSemanticModel --> TypesAPI["Types API"]
    end

    subgraph "Compiler Internals"
        SymbolTable["Symbol Table"]
        BLangPackage["BLangPackage"]
        TypeChecker["Type Checker"]
    end

    Client -- "Calls" --> SemanticModel
    BSemanticModel -- "Uses" --> SymbolTable
    BSemanticModel -- "Analyzes" --> BLangPackage
    BSemanticModel -- "Queries" --> TypeChecker
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/SemanticModel.java](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:102-101](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/SymbolFinder.java](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/NodeFinder.java](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ReferenceFinder.java](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/EnvironmentResolver.java]()

## Core Components

### SemanticModel Interface

The `SemanticModel` interface is the primary entry point for accessing semantic information in Ballerina code. It provides methods for:

- Looking up symbols at specific positions
- Finding all references to a symbol
- Retrieving type information
- Accessing diagnostics
- Determining expected types at a given position

```mermaid
classDiagram
    class SemanticModel {
        +types() Types
        +visibleSymbols(Document, LinePosition) List~Symbol~
        +visibleSymbols(Document, LinePosition, DiagnosticState...) List~Symbol~
        +symbol(Document, LinePosition) Optional~Symbol~
        +symbol(Node) Optional~Symbol~
        +moduleSymbols() List~Symbol~
        +references(Symbol) List~Location~
        +references(Document, LinePosition) List~Location~
        +type(LineRange) Optional~TypeSymbol~
        +type(Node) Optional~TypeSymbol~
        +typeOf(LineRange) Optional~TypeSymbol~
        +typeOf(Node) Optional~TypeSymbol~
        +diagnostics() List~Diagnostic~
        +diagnostics(LineRange) List~Diagnostic~
        +expectedType(Document, LinePosition) Optional~TypeSymbol~
    }
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/SemanticModel.java:38-284]()

### BallerinaSemanticModel Implementation

`BallerinaSemanticModel` is the concrete implementation of the `SemanticModel` interface. It uses various utility classes and the Ballerina compiler's internal components to provide the functionality defined in the interface.

```java
// Example of creating a BallerinaSemanticModel
public BallerinaSemanticModel(BLangPackage bLangPackage, CompilerContext context) {
    this.compilerContext = context;
    this.bLangPackage = bLangPackage;
    this.symbolFactory = SymbolFactory.getInstance(context);
    this.typesFactory = TypesFactory.getInstance(context);
    this.symbolTable = SymbolTable.getInstance(context);
    this.types = new BallerinaTypes(bLangPackage, compilerContext);
}
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:111-118]()

### Types API

The Types API provides access to Ballerina's type system, offering:

- Built-in types (int, string, boolean, etc.)
- Type construction and manipulation
- Type querying and validation
- Type parsing from string representation

```java
// Example of using the Types API
Types types = semanticModel.types();
TypeSymbol stringType = types.STRING;
TypeSymbol intType = types.INT;
TypeBuilder builder = types.builder();
UnionTypeSymbol stringOrInt = builder.UNION_TYPE.withMemberTypes(stringType, intType).build();
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/Types.java:40-145]()

### Utility Classes

Several utility classes support the implementation of the Semantic API:

1. **SymbolFinder**: Locates symbols at specific positions in the source code
2. **NodeFinder**: Finds AST nodes at specific positions
3. **ReferenceFinder**: Finds all references to a given symbol
4. **EnvironmentResolver**: Resolves the environment (scope) at a given position
5. **PositionUtil**: Provides utilities for working with source positions

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/SymbolFinder.java:244-1162](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/NodeFinder.java:218-304](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ReferenceFinder.java:229-328](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/EnvironmentResolver.java:121-276](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/PositionUtil.java:30-118]()

## Key Features and Usage

### Symbol Lookup

The Semantic API allows looking up symbols at specific positions in the source code:

```java
// Look up a symbol at a specific position
Optional<Symbol> symbol = semanticModel.symbol(document, LinePosition.from(16, 7));
// symbol represents 'aString' variable

// Get all visible symbols at a position
List<Symbol> visibleSymbols = semanticModel.visibleSymbols(document, LinePosition.from(26, 12));
// Includes 'a', local variables, and module-level symbols
```

The symbol lookup process:

```mermaid
sequenceDiagram
    participant Client
    participant SM as SemanticModel
    participant SF as SymbolFinder
    participant AST as BLangNode
    participant SymTab as SymbolTable

    Client->>SM: symbol(document, position)
    SM->>SF: lookup(compilationUnit, position)
    SF->>AST: accept(visitor)
    AST->>SF: visitNode()
    SF->>SymTab: getSymbol()
    SymTab-->>SF: return BSymbol
    SF-->>SM: return symbolAtCursor
    SM-->>Client: return wrapped Symbol
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:174-197](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/SymbolFinder.java:249-262]()

### Finding References

The API provides functionality to find all references to a symbol within a module:

```java
// Find all references to a symbol
Optional<Symbol> symbol = semanticModel.symbol(document, LinePosition.from(16, 7));
if (symbol.isPresent()) {
    List<Location> references = semanticModel.references(symbol.get());
    // References contains locations where 'aString' is used
}
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:222-264](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ReferenceFinder.java:229-251]()

### Type Information

The API allows retrieving type information for expressions and nodes:

```java
// Get type of an expression
Optional<TypeSymbol> type = semanticModel.type(lineRange);
// Type might be 'string', 'int', etc.

// Get the runtime type of an expression
Optional<TypeSymbol> runtimeType = semanticModel.typeOf(lineRange);
// For operations that determine type at runtime
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:324-396]()

### Expected Type Resolution

The API can determine the expected type at a given position, which is useful for code completion:

```java
// Get expected type at position
Optional<TypeSymbol> expectedType = semanticModel.expectedType(document, position);
// Returns the type expected at that position based on context
```

This uses the `ExpectedTypeFinder` to traverse the syntax tree and determine what type would be valid at the given position.

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:429-453](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/ExpectedTypeFinder.java:146-354]()

### Diagnostics

The API provides access to diagnostic information about the code:

```java
// Get all diagnostics
List<Diagnostic> allDiagnostics = semanticModel.diagnostics();

// Get diagnostics for a specific range
List<Diagnostic> rangeDiagnostics = semanticModel.diagnostics(lineRange);
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:402-423]()

## Use Cases

The Semantic API is designed to support a variety of tools and use cases, including:

| Use Case | API Methods | Description |
|----------|-------------|-------------|
| Code Completion | `visibleSymbols()`, `expectedType()` | Determine valid symbols and expected types at a position |
| Go to Definition | `symbol()` | Find the definition of a symbol at cursor position |
| Find References | `references()` | Find all references to a symbol in the codebase |
| Rename Refactoring | `symbol()`, `references()` | Identify all occurrences to rename |
| Hover Information | `symbol()`, `type()` | Display type and documentation information |
| Error Checking | `diagnostics()` | Show errors and warnings in the editor |
| Code Analysis | All methods | Build static analysis tools |

## Integration with Compiler Pipeline

The Semantic API integrates with the Ballerina compiler pipeline by providing a layer of abstraction over the compiler's internal semantic analysis:

```mermaid
graph TD
    subgraph "Compiler Pipeline"
        Source["Source Code"] --> Parser["Parser"]
        Parser --> SyntaxTree["Syntax Tree"]
        SyntaxTree --> SemanticAnalyzer["Semantic Analyzer"]
        SemanticAnalyzer --> SymbolTable["Symbol Table"]
        SemanticAnalyzer --> TypedAST["Typed AST"]
    end

    subgraph "Semantic API"
        SymbolTable --> SemanticModel["Semantic Model"]
        TypedAST --> SemanticModel
        SemanticModel --> SymbolAPI["Symbol API"]
        SemanticModel --> TypeAPI["Type API"]
        SemanticModel --> ReferenceAPI["Reference API"]
        SemanticModel --> DiagnosticAPI["Diagnostic API"]
    end

    subgraph "Tools"
        SymbolAPI --> LanguageServer["Language Server"]
        TypeAPI --> LanguageServer
        ReferenceAPI --> LanguageServer
        DiagnosticAPI --> LanguageServer
        SymbolAPI --> CodeAnalyzer["Code Analyzer"]
        TypeAPI --> CodeAnalyzer
    end
```

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java:102-118]()

## Summary

The Semantic API provides a comprehensive interface for accessing semantic information about Ballerina code. It enables a wide range of tools and use cases, from code completion and navigation to refactoring and static analysis. The API is designed to be easy to use, with a clean and consistent interface that abstracts away the complexity of the compiler's internal representations.

Through the `SemanticModel` interface, developers can access symbols, types, references, and diagnostics in a structured and type-safe manner. The implementation leverages the compiler's semantic analysis phase to provide accurate and up-to-date information about the code.

Sources: [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/SemanticModel.java](), [compiler/ballerina-lang/src/main/java/io/ballerina/compiler/api/impl/BallerinaSemanticModel.java]()

---

# Page: Build System and Distribution

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [bvm/ballerina-rt/build.gradle](bvm/ballerina-rt/build.gradle)
- [bvm/ballerina-runtime/build.gradle](bvm/ballerina-runtime/build.gradle)
- [bvm/ballerina-runtime/src/main/java/module-info.java](bvm/ballerina-runtime/src/main/java/module-info.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/BootstrapRunner.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/util/BootstrapRunner.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/BLangDiagnosticLocation.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/BLangDiagnosticLocation.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/DiagnosticComparator.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/DiagnosticComparator.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/diagnotic/DiagnosticPos.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/diagnotic/DiagnosticPos.java)
- [distribution/zip/jballerina-tools/LICENSE](distribution/zip/jballerina-tools/LICENSE)
- [distribution/zip/jballerina-tools/build.gradle](distribution/zip/jballerina-tools/build.gradle)
- [distribution/zip/jballerina/LICENSE](distribution/zip/jballerina/LICENSE)
- [distribution/zip/jballerina/build.gradle](distribution/zip/jballerina/build.gradle)
- [gradle.properties](gradle.properties)
- [language-server/modules/langserver-core/build.gradle](language-server/modules/langserver-core/build.gradle)
- [misc/lib-creator/build.gradle](misc/lib-creator/build.gradle)
- [misc/lib-creator/spotbugs-exclude.xml](misc/lib-creator/spotbugs-exclude.xml)
- [misc/testerina/modules/testerina-core/build.gradle](misc/testerina/modules/testerina-core/build.gradle)
- [misc/testerina/modules/testerina-core/src/main/java/module-info.java](misc/testerina/modules/testerina-core/src/main/java/module-info.java)
- [project-api/ballerina-projects/src/main/java/module-info.java](project-api/ballerina-projects/src/main/java/module-info.java)
- [settings.gradle](settings.gradle)
- [tests/ballerina-spec-conformance-tests/build.gradle](tests/ballerina-spec-conformance-tests/build.gradle)
- [tests/ballerina-test-utils/build.gradle](tests/ballerina-test-utils/build.gradle)
- [tests/ballerina-test-utils/src/main/java/org/ballerinalang/test/util/BFileUtil.java](tests/ballerina-test-utils/src/main/java/org/ballerinalang/test/util/BFileUtil.java)
- [tests/ballerina-tools-integration-test/build.gradle](tests/ballerina-tools-integration-test/build.gradle)
- [tests/jballerina-integration-test/build.gradle](tests/jballerina-integration-test/build.gradle)
- [tests/jballerina-integration-test/src/test/java/org/ballerinalang/test/util/SQLDBUtils.java](tests/jballerina-integration-test/src/test/java/org/ballerinalang/test/util/SQLDBUtils.java)
- [tests/jballerina-unit-test/build.gradle](tests/jballerina-unit-test/build.gradle)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/lock/TestThreadPool.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/lock/TestThreadPool.java)
- [tests/jballerina-unit-test/src/test/resources/testng.xml](tests/jballerina-unit-test/src/test/resources/testng.xml)

</details>



This document provides a comprehensive overview of the Ballerina build system architecture and distribution processes. It covers how the codebase is built, tested, packaged, and distributed.

## Build System Architecture

The Ballerina project uses Gradle as its build system, with a comprehensive multi-project structure. The build configuration is defined by several key files:

```mermaid
graph TD
    subgraph "Core Build Configuration"
        GradleProps["gradle.properties\n(version, dependencies)"]
        Settings["settings.gradle\n(project structure)"]
        BuildGradle["build.gradle\n(common configuration)"]
        Plugins["gradle/plugins\n(custom build logic)"]
    end
    
    GradleProps --> BuildGradle
    Settings --> BuildGradle
    Plugins --> BuildGradle
```

The build system defines two main distribution packages:
1. **jballerina** - Core runtime and standard libraries
2. **jballerina-tools** - Full distribution with development tools

Sources: [gradle.properties:1-14](), [settings.gradle:1-289](), [build.gradle:1-150]()

## Project Structure

The Ballerina repository is organized into a modular structure with over 150 subprojects defined in the settings.gradle file:

```mermaid
graph TD
    Root["ballerina-parent"]
    
    Root --> Compiler["compiler/\n(parser, tools-api)"]
    Root --> BVM["bvm/\n(runtime, rt)"]
    Root --> LangLib["langlib/\n(lang libraries)"]
    Root --> Distribution["distribution/\n(packaging)"]
    Root --> Tests["tests/\n(unit, integration)"]
    Root --> CLI["cli/\n(cli, central-client)"]
    Root --> LS["language-server/\n(core, modules)"]
    Root --> Misc["misc/\n(tools, utilities)"]
    
    Distribution --> JBallerina["jballerina\n(core runtime)"]
    Distribution --> JBallerinaTools["jballerina-tools\n(full distribution)"]
```

Each subproject has a specific role in the overall build process and contributes components to the final distribution packages.

Sources: [settings.gradle:10-274]()

## Distribution Packages

### jballerina (Core Runtime)

The `jballerina` distribution contains the core runtime components and standard libraries. It's defined in `distribution/zip/jballerina/build.gradle` and includes:

```mermaid
graph TD
    JBallerina["jballerina distribution"]
    
    JBallerina --> BRE["bre/\n(runtime environment)"]
    JBallerina --> Lib["lib/\n(libraries)"]
    JBallerina --> Bin["bin/\n(executables)"]
    
    BRE --> RuntimeJARs["Runtime JARs\n(ballerina-rt, etc.)"]
    Lib --> LangLibs["Language Libraries\n(lang.array, lang.string, etc.)"]
    Bin --> BallerinaCmd["ballerina command"]
```

The jballerina distribution is assembled through specific copy tasks defined in its build file, including:

- `copyJarSpec` - Copies JAR files to the bre/lib directory
- `copyBalaSpec` - Copies Ballerina archives to the lib directory
- `copyBinSpec` - Copies executable scripts to the bin directory
- `copyStaticSpec` - Copies static files like LICENSE and README

Sources: [distribution/zip/jballerina/build.gradle:1-171]()

### jballerina-tools (Full Distribution)

The `jballerina-tools` distribution extends the core runtime with development tools. It's defined in `distribution/zip/jballerina-tools/build.gradle` and includes:

```mermaid
graph TD
    JBallerinaTools["jballerina-tools distribution"]
    
    JBallerinaTools --> CoreComponents["jballerina components\n(runtime, libraries)"]
    JBallerinaTools --> DevTools["Development Tools"]
    JBallerinaTools --> Docs["API Documentation"]
    
    DevTools --> LanguageServer["Language Server\n(IDE integration)"]
    DevTools --> DebugAdapter["Debug Adapter\n(debugging support)"]
    DevTools --> FormatterCore["Formatter\n(code formatting)"]
    DevTools --> BindGen["Bindgen\n(Java binding generator)"]
    DevTools --> Profiler["Profiler\n(performance analysis)"]
    
    Docs --> ApiDocs["API Documentation\n(generated from code)"]
```

The jballerina-tools distribution adds several components beyond the core runtime, including:
- Language server for IDE integration
- Debug adapter for debugging Ballerina programs
- Documentation tools and pre-generated API docs
- Various command-line utilities

Sources: [distribution/zip/jballerina-tools/build.gradle:17-536]()

## Build Process and Tasks

The build process consists of several key steps orchestrated by Gradle tasks:

```mermaid
graph LR
    Compile["Compile Code"] --> Test["Run Tests"]
    Test --> Package["Package Libraries"]
    Package --> Assemble["Assemble Distribution"]
    Assemble --> CreateZip["Create Distribution ZIPs"]
```

### Key Build Tasks

| Task | Description | Defined In |
|------|-------------|------------|
| `build` | Main build task | build.gradle |
| `createZip` | Creates distribution ZIP files | distribution build.gradle files |
| `createDistribution` | Creates extracted distribution for testing | distribution build.gradle files |
| `createCodeCoverageReport` | Generates code coverage reports | build.gradle |
| `generateDocs` | Generates API documentation | jballerina-tools build.gradle |
| `test` | Runs unit tests | subproject build.gradle files |

Sources: [build.gradle:110-148](), [distribution/zip/jballerina-tools/build.gradle:427-503]()

## Dependency Management

Ballerina uses Gradle's dependency management system to handle both internal project dependencies and external libraries. Dependencies are declared in various build.gradle files:

```mermaid
graph TD
    subgraph "Dependencies"
        ProjectDeps["Project Dependencies\n(internal modules)"]
        ExternalDeps["External Dependencies\n(third-party libraries)"]
        DistDeps["Distribution Dependencies\n(components to include)"]
    end
    
    ProjectDeps --> BuildProcess["Build Process"]
    ExternalDeps --> BuildProcess
    DistDeps --> DistPackaging["Distribution Packaging"]
    
    BuildProcess --> DistPackaging
```

For distribution packaging, dependencies are collected through specific configurations:
- `dist` - Core distribution dependencies
- `distBal` - Ballerina archives
- `langserverLib` - Language server libraries
- `debugAdapterLib` - Debug adapter libraries

Sources: [distribution/zip/jballerina-tools/build.gradle:23-229](), [bvm/ballerina-rt/build.gradle:25-131]()

## Continuous Integration

Ballerina uses GitHub Actions for CI/CD, with workflows defined in the `.github/workflows/` directory:

```mermaid
graph TD
    subgraph "CI/CD Workflows"
        PR["Pull Request Builds"]
        Daily["Daily Builds"]
        Release["Release Publishing"]
    end
    
    PR --> UbuntuBuild["Ubuntu Build\n(full tests)"]
    PR --> WindowsBuild["Windows Build\n(partial tests)"]
    PR --> SonarScan["Sonar Analysis\n(code quality)"]
    
    Daily --> DailyUbuntu["Ubuntu Build\n(all tests)"]
    Daily --> DailySonar["Sonar Analysis"]
    
    Release --> BuildRelease["Build Release"]
    BuildRelease --> PublishArtifacts["Publish Artifacts"]
    PublishArtifacts --> CreateTag["Create Git Tag"]
    CreateTag --> CreateRelease["Create GitHub Release"]
```

The CI workflows perform various checks and builds depending on the context:
- **PR Builds**: Run tests on both Ubuntu and Windows
- **Daily Builds**: Run all tests on Ubuntu with additional analysis
- **Release Workflows**: Build and publish official releases

Sources: [.github/workflows/pull_request_ubuntu_build.yml:1-146](), [.github/workflows/daily_build.yml:1-127](), [.github/workflows/publish_release.yml:1-65]()

## Versioning and Release Management

Version information is stored in `gradle.properties` following a specific format:

```
version=2201.13.0-SNAPSHOT
```

The project uses several different versioning approaches:
1. **Regular releases**: Fixed versions (e.g., 2201.13.0)
2. **Snapshots**: Development versions with -SNAPSHOT suffix
3. **Timestamped releases**: Versions with timestamp and commit hash (for nightly builds)

During the release process, the version is extracted from gradle.properties, and appropriate Git tags and GitHub releases are created.

Sources: [gradle.properties:9-13](), [.github/workflows/publish_timestamped_release.yml:32-41]()

## Building Locally

To build Ballerina locally:

1. Clone the repository and initialize submodules:
   ```
   git clone https://github.com/ballerina-platform/ballerina-lang.git
   git submodule update --init
   ```

2. Ensure JDK 21 is installed

3. Build with Gradle:
   ```
   ./gradlew build
   ```

4. Find distribution packages in:
   - `distribution/zip/jballerina/build/distributions/`
   - `distribution/zip/jballerina-tools/build/distributions/`

The build process supports multiple environments, with special handling for Windows to address path length limitations.

Sources: [.github/workflows/pull_request_ubuntu_build.yml:28-64](), [distribution/zip/jballerina-tools/build.gradle:390-399]()

## Testing Framework

The build system includes comprehensive testing capabilities:

```mermaid
graph TD
    subgraph "Test Types"
        UnitTests["Unit Tests\n(jballerina-unit-test)"]
        IntegrationTests["Integration Tests\n(jballerina-integration-test)"]
        ToolsTests["Tools Tests\n(ballerina-tools-integration-test)"]
        DebuggerTests["Debugger Tests\n(jballerina-debugger-integration-test)"]
    end
    
    UnitTests --> TestNG["TestNG Framework"]
    IntegrationTests --> TestNG
    ToolsTests --> TestNG
    DebuggerTests --> TestNG
    
    TestNG --> Reports["Test Reports"]
```

The test framework uses TestNG and is configured in subproject build files. Test configuration files define the test suites and packages to include.

Sources: [tests/jballerina-unit-test/src/test/resources/testng.xml:1-154](), [tests/jballerina-unit-test/build.gradle:1-81]()

## Runtime and Distribution License

The Ballerina distributions include license files that detail the licenses for all included components:

- `LICENSE` - Main license file (Apache 2.0)
- List of third-party libraries and their respective licenses

The distribution build process includes these license files as part of the static resources copied to the distribution packages.

Sources: [distribution/zip/jballerina-tools/LICENSE:1-16](), [distribution/zip/jballerina/LICENSE:1-16]()