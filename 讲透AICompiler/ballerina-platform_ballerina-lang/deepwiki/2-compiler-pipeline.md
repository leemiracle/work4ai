<!-- source: DeepWiki mcp.deepwiki.com · repo ballerina-platform/ballerina-lang · page 2 Compiler Pipeline · fetched 2026-11-17 -->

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

