<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · extra page Unix Builtins & Generic Binding · fetched 2026-11-16 -->

# Unix Builtins & Generic Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/cases/grep.json](conformance/cases/grep.json)
- [integ/cross_commands.py](integ/cross_commands.py)
- [integ/cross_commands.ts](integ/cross_commands.ts)
- [integ/crossmount/pr/readfail.json](integ/crossmount/pr/readfail.json)
- [integ/unix/awk/match.json](integ/unix/awk/match.json)
- [integ/unix/date/d.json](integ/unix/date/d.json)
- [integ/unix/find/empty.json](integ/unix/find/empty.json)
- [integ/unix/find/roots.json](integ/unix/find/roots.json)
- [integ/unix/find/start.json](integ/unix/find/start.json)
- [integ/unix/grep/binary.json](integ/unix/grep/binary.json)
- [integ/unix/ln/flags.json](integ/unix/ln/flags.json)
- [integ/unix/ls/flags.json](integ/unix/ls/flags.json)
- [integ/unix/readfail/dir.json](integ/unix/readfail/dir.json)
- [integ/unix/rg/I.upper.json](integ/unix/rg/I.upper.json)
- [integ/unix/sym/ls.json](integ/unix/sym/ls.json)
- [integ/unix/sym/surface.json](integ/unix/sym/surface.json)
- [integ/unix/tail/f.json](integ/unix/tail/f.json)
- [python/mirage/agents/langchain/backend.py](python/mirage/agents/langchain/backend.py)
- [python/mirage/commands/builtin/discord/grep.py](python/mirage/commands/builtin/discord/grep.py)
- [python/mirage/commands/builtin/discord/head.py](python/mirage/commands/builtin/discord/head.py)
- [python/mirage/commands/builtin/find_parse.py](python/mirage/commands/builtin/find_parse.py)
- [python/mirage/commands/builtin/generic/awk.py](python/mirage/commands/builtin/generic/awk.py)
- [python/mirage/commands/builtin/generic/cp.py](python/mirage/commands/builtin/generic/cp.py)
- [python/mirage/commands/builtin/generic/crossmount/constants.py](python/mirage/commands/builtin/generic/crossmount/constants.py)
- [python/mirage/commands/builtin/generic/crossmount/detect.py](python/mirage/commands/builtin/generic/crossmount/detect.py)
- [python/mirage/commands/builtin/generic/crossmount/relay/mv.py](python/mirage/commands/builtin/generic/crossmount/relay/mv.py)
- [python/mirage/commands/builtin/generic/crossmount/relay/relay.py](python/mirage/commands/builtin/generic/crossmount/relay/relay.py)
- [python/mirage/commands/builtin/generic/crossmount/route.py](python/mirage/commands/builtin/generic/crossmount/route.py)
- [python/mirage/commands/builtin/generic/crossmount/stream/stream.py](python/mirage/commands/builtin/generic/crossmount/stream/stream.py)
- [python/mirage/commands/builtin/generic/crossmount/types.py](python/mirage/commands/builtin/generic/crossmount/types.py)
- [python/mirage/commands/builtin/generic/diff.py](python/mirage/commands/builtin/generic/diff.py)
- [python/mirage/commands/builtin/generic/file.py](python/mirage/commands/builtin/generic/file.py)
- [python/mirage/commands/builtin/generic/find.py](python/mirage/commands/builtin/generic/find.py)
- [python/mirage/commands/builtin/generic/grep.py](python/mirage/commands/builtin/generic/grep.py)
- [python/mirage/commands/builtin/generic/ls.py](python/mirage/commands/builtin/generic/ls.py)
- [python/mirage/commands/builtin/generic/mv.py](python/mirage/commands/builtin/generic/mv.py)
- [python/mirage/commands/builtin/generic/rg.py](python/mirage/commands/builtin/generic/rg.py)
- [python/mirage/commands/builtin/generic/stat.py](python/mirage/commands/builtin/generic/stat.py)
- [python/mirage/commands/builtin/generic/tail.py](python/mirage/commands/builtin/generic/tail.py)
- [python/mirage/commands/builtin/generic/tree.py](python/mirage/commands/builtin/generic/tree.py)
- [python/mirage/commands/builtin/generic/zgrep.py](python/mirage/commands/builtin/generic/zgrep.py)
- [python/mirage/commands/builtin/generic_bind/adapter.py](python/mirage/commands/builtin/generic_bind/adapter.py)
- [python/mirage/commands/builtin/generic_bind/builders/awk.py](python/mirage/commands/builtin/generic_bind/builders/awk.py)
- [python/mirage/commands/builtin/generic_bind/builders/find.py](python/mirage/commands/builtin/generic_bind/builders/find.py)
- [python/mirage/commands/builtin/generic_bind/builders/head.py](python/mirage/commands/builtin/generic_bind/builders/head.py)
- [python/mirage/commands/builtin/generic_bind/builders/sed.py](python/mirage/commands/builtin/generic_bind/builders/sed.py)
- [python/mirage/commands/builtin/generic_bind/builders/tail.py](python/mirage/commands/builtin/generic_bind/builders/tail.py)
- [python/mirage/commands/builtin/generic_bind/builders/wc.py](python/mirage/commands/builtin/generic_bind/builders/wc.py)
- [python/mirage/commands/builtin/generic_bind/factory.py](python/mirage/commands/builtin/generic_bind/factory.py)
- [python/mirage/commands/builtin/gmail/grep.py](python/mirage/commands/builtin/gmail/grep.py)
- [python/mirage/commands/builtin/grep_binary.py](python/mirage/commands/builtin/grep_binary.py)
- [python/mirage/commands/builtin/history/head.py](python/mirage/commands/builtin/history/head.py)
- [python/mirage/commands/builtin/lancedb/__init__.py](python/mirage/commands/builtin/lancedb/__init__.py)
- [python/mirage/commands/builtin/langfuse/grep.py](python/mirage/commands/builtin/langfuse/grep.py)
- [python/mirage/commands/builtin/mongodb/__init__.py](python/mirage/commands/builtin/mongodb/__init__.py)
- [python/mirage/commands/builtin/mongodb/grep.py](python/mirage/commands/builtin/mongodb/grep.py)
- [python/mirage/commands/builtin/mongodb/tail.py](python/mirage/commands/builtin/mongodb/tail.py)
- [python/mirage/commands/builtin/mongodb/wc.py](python/mirage/commands/builtin/mongodb/wc.py)
- [python/mirage/commands/builtin/postgres/__init__.py](python/mirage/commands/builtin/postgres/__init__.py)
- [python/mirage/commands/builtin/postgres/grep.py](python/mirage/commands/builtin/postgres/grep.py)
- [python/mirage/commands/builtin/postgres/head.py](python/mirage/commands/builtin/postgres/head.py)
- [python/mirage/commands/builtin/postgres/tail.py](python/mirage/commands/builtin/postgres/tail.py)
- [python/mirage/commands/builtin/postgres/wc.py](python/mirage/commands/builtin/postgres/wc.py)
- [python/mirage/commands/builtin/qdrant/__init__.py](python/mirage/commands/builtin/qdrant/__init__.py)
- [python/mirage/commands/builtin/slack/grep.py](python/mirage/commands/builtin/slack/grep.py)
- [python/mirage/commands/builtin/utils/formatting.py](python/mirage/commands/builtin/utils/formatting.py)
- [python/mirage/commands/builtin/utils/http.py](python/mirage/commands/builtin/utils/http.py)
- [python/mirage/commands/builtin/utils/operands.py](python/mirage/commands/builtin/utils/operands.py)
- [python/mirage/commands/builtin/utils/paths.py](python/mirage/commands/builtin/utils/paths.py)
- [python/mirage/commands/builtin/utils/strftime.py](python/mirage/commands/builtin/utils/strftime.py)
- [python/mirage/commands/builtin/utils/wrap.py](python/mirage/commands/builtin/utils/wrap.py)
- [python/mirage/commands/spec/builtin_specs/viewing.py](python/mirage/commands/spec/builtin_specs/viewing.py)
- [python/mirage/core/generic/__init__.py](python/mirage/core/generic/__init__.py)
- [python/mirage/core/generic/find.py](python/mirage/core/generic/find.py)
- [python/mirage/utils/errors.py](python/mirage/utils/errors.py)
- [python/mirage/workspace/dispatcher/dispatcher.py](python/mirage/workspace/dispatcher/dispatcher.py)
- [python/mirage/workspace/executor/builtins/links/ln.py](python/mirage/workspace/executor/builtins/links/ln.py)
- [python/mirage/workspace/executor/fanout.py](python/mirage/workspace/executor/fanout.py)
- [python/mirage/workspace/session/manager.py](python/mirage/workspace/session/manager.py)
- [python/tests/agents/langchain/test_backend.py](python/tests/agents/langchain/test_backend.py)
- [python/tests/commands/builtin/discord/test_grep_pushdown.py](python/tests/commands/builtin/discord/test_grep_pushdown.py)
- [python/tests/commands/builtin/gdrive/test_sed.py](python/tests/commands/builtin/gdrive/test_sed.py)
- [python/tests/commands/builtin/generic/test_awk.py](python/tests/commands/builtin/generic/test_awk.py)
- [python/tests/commands/builtin/generic/test_cp.py](python/tests/commands/builtin/generic/test_cp.py)
- [python/tests/commands/builtin/generic/test_find.py](python/tests/commands/builtin/generic/test_find.py)
- [python/tests/commands/builtin/generic/test_grep.py](python/tests/commands/builtin/generic/test_grep.py)
- [python/tests/commands/builtin/generic/test_ls.py](python/tests/commands/builtin/generic/test_ls.py)
- [python/tests/commands/builtin/generic/test_rg.py](python/tests/commands/builtin/generic/test_rg.py)
- [python/tests/commands/builtin/generic/test_stat.py](python/tests/commands/builtin/generic/test_stat.py)
- [python/tests/commands/builtin/generic/test_tail_multi.py](python/tests/commands/builtin/generic/test_tail_multi.py)
- [python/tests/commands/builtin/generic_bind/builders/test_find.py](python/tests/commands/builtin/generic_bind/builders/test_find.py)
- [python/tests/commands/builtin/generic_bind/test_adapter.py](python/tests/commands/builtin/generic_bind/test_adapter.py)
- [python/tests/commands/builtin/postgres/test_pushdown_glob.py](python/tests/commands/builtin/postgres/test_pushdown_glob.py)
- [python/tests/commands/builtin/test_find_parse.py](python/tests/commands/builtin/test_find_parse.py)
- [python/tests/commands/builtin/test_grep_binary.py](python/tests/commands/builtin/test_grep_binary.py)
- [python/tests/commands/builtin/test_net.py](python/tests/commands/builtin/test_net.py)
- [python/tests/commands/builtin/test_read_failure_exit.py](python/tests/commands/builtin/test_read_failure_exit.py)
- [python/tests/commands/builtin/utils/test_formatting.py](python/tests/commands/builtin/utils/test_formatting.py)
- [python/tests/commands/builtin/utils/test_http.py](python/tests/commands/builtin/utils/test_http.py)
- [python/tests/commands/builtin/utils/test_paths.py](python/tests/commands/builtin/utils/test_paths.py)
- [python/tests/commands/builtin/utils/test_strftime.py](python/tests/commands/builtin/utils/test_strftime.py)
- [python/tests/commands/builtin/utils/test_wrap.py](python/tests/commands/builtin/utils/test_wrap.py)
- [python/tests/commands/native/test_diff.py](python/tests/commands/native/test_diff.py)
- [python/tests/core/generic/test_find.py](python/tests/core/generic/test_find.py)
- [python/tests/utils/test_bre.py](python/tests/utils/test_bre.py)
- [python/tests/utils/test_errors.py](python/tests/utils/test_errors.py)
- [python/tests/workspace/dispatcher/test_dispatcher.py](python/tests/workspace/dispatcher/test_dispatcher.py)
- [python/tests/workspace/executor/builtins/links/test_links.py](python/tests/workspace/executor/builtins/links/test_links.py)
- [python/tests/workspace/executor/command/test_flags.py](python/tests/workspace/executor/command/test_flags.py)
- [python/tests/workspace/executor/test_fanout.py](python/tests/workspace/executor/test_fanout.py)
- [python/tests/workspace/session/test_manager.py](python/tests/workspace/session/test_manager.py)
- [python/tests/workspace/test_cross_mount_errors.py](python/tests/workspace/test_cross_mount_errors.py)
- [python/tests/workspace/test_path_axis.py](python/tests/workspace/test_path_axis.py)
- [spec/python/general/curl.json](spec/python/general/curl.json)
- [spec/typescript/browser/general/curl.json](spec/typescript/browser/general/curl.json)
- [spec/typescript/node/general/curl.json](spec/typescript/node/general/curl.json)
- [typescript/packages/agents/src/langchain/backend.ts](typescript/packages/agents/src/langchain/backend.ts)
- [typescript/packages/core/src/cache/context.test.ts](typescript/packages/core/src/cache/context.test.ts)
- [typescript/packages/core/src/commands/builtin/discord/grep.ts](typescript/packages/core/src/commands/builtin/discord/grep.ts)
- [typescript/packages/core/src/commands/builtin/discord/rg.ts](typescript/packages/core/src/commands/builtin/discord/rg.ts)
- [typescript/packages/core/src/commands/builtin/find_parse.ts](typescript/packages/core/src/commands/builtin/find_parse.ts)
- [typescript/packages/core/src/commands/builtin/gdrive/cut.test.ts](typescript/packages/core/src/commands/builtin/gdrive/cut.test.ts)
- [typescript/packages/core/src/commands/builtin/gdrive/sed.test.ts](typescript/packages/core/src/commands/builtin/gdrive/sed.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/awk.test.ts](typescript/packages/core/src/commands/builtin/generic/awk.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/awk.ts](typescript/packages/core/src/commands/builtin/generic/awk.ts)
- [typescript/packages/core/src/commands/builtin/generic/cp.test.ts](typescript/packages/core/src/commands/builtin/generic/cp.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/cp.ts](typescript/packages/core/src/commands/builtin/generic/cp.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/constants.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/constants.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/detect.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/detect.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/relay/mv.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/relay/mv.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/relay/relay.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/relay/relay.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/route.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/route.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/stream/stream.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/stream/stream.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/types.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/types.ts)
- [typescript/packages/core/src/commands/builtin/generic/diff.ts](typescript/packages/core/src/commands/builtin/generic/diff.ts)
- [typescript/packages/core/src/commands/builtin/generic/file.ts](typescript/packages/core/src/commands/builtin/generic/file.ts)
- [typescript/packages/core/src/commands/builtin/generic/find.test.ts](typescript/packages/core/src/commands/builtin/generic/find.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/find.ts](typescript/packages/core/src/commands/builtin/generic/find.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep.ts](typescript/packages/core/src/commands/builtin/generic/grep.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep_count.test.ts](typescript/packages/core/src/commands/builtin/generic/grep_count.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep_warnings.test.ts](typescript/packages/core/src/commands/builtin/generic/grep_warnings.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/ls.test.ts](typescript/packages/core/src/commands/builtin/generic/ls.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/ls.ts](typescript/packages/core/src/commands/builtin/generic/ls.ts)
- [typescript/packages/core/src/commands/builtin/generic/mv.test.ts](typescript/packages/core/src/commands/builtin/generic/mv.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/mv.ts](typescript/packages/core/src/commands/builtin/generic/mv.ts)
- [typescript/packages/core/src/commands/builtin/generic/rg.ts](typescript/packages/core/src/commands/builtin/generic/rg.ts)
- [typescript/packages/core/src/commands/builtin/generic/rg_multipath.test.ts](typescript/packages/core/src/commands/builtin/generic/rg_multipath.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/stat.test.ts](typescript/packages/core/src/commands/builtin/generic/stat.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/stat.ts](typescript/packages/core/src/commands/builtin/generic/stat.ts)
- [typescript/packages/core/src/commands/builtin/generic/tail.test.ts](typescript/packages/core/src/commands/builtin/generic/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/tail.ts](typescript/packages/core/src/commands/builtin/generic/tail.ts)
- [typescript/packages/core/src/commands/builtin/generic/tree.test.ts](typescript/packages/core/src/commands/builtin/generic/tree.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/tree.ts](typescript/packages/core/src/commands/builtin/generic/tree.ts)
- [typescript/packages/core/src/commands/builtin/generic/zgrep.ts](typescript/packages/core/src/commands/builtin/generic/zgrep.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/adapter.test.ts](typescript/packages/core/src/commands/builtin/generic_bind/adapter.test.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts](typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/builders/find.ts](typescript/packages/core/src/commands/builtin/generic_bind/builders/find.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/factory.ts](typescript/packages/core/src/commands/builtin/generic_bind/factory.ts)
- [typescript/packages/core/src/commands/builtin/gmail/grep.ts](typescript/packages/core/src/commands/builtin/gmail/grep.ts)
- [typescript/packages/core/src/commands/builtin/gmail/rg.ts](typescript/packages/core/src/commands/builtin/gmail/rg.ts)
- [typescript/packages/core/src/commands/builtin/grep_binary.test.ts](typescript/packages/core/src/commands/builtin/grep_binary.test.ts)
- [typescript/packages/core/src/commands/builtin/grep_binary.ts](typescript/packages/core/src/commands/builtin/grep_binary.ts)
- [typescript/packages/core/src/commands/builtin/langfuse/grep.ts](typescript/packages/core/src/commands/builtin/langfuse/grep.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/grep.ts](typescript/packages/core/src/commands/builtin/mongodb/grep.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/tail.test.ts](typescript/packages/core/src/commands/builtin/mongodb/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/tail.ts](typescript/packages/core/src/commands/builtin/mongodb/tail.ts)
- [typescript/packages/core/src/commands/builtin/postgres/grep.ts](typescript/packages/core/src/commands/builtin/postgres/grep.ts)
- [typescript/packages/core/src/commands/builtin/postgres/tail.test.ts](typescript/packages/core/src/commands/builtin/postgres/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/postgres/tail.ts](typescript/packages/core/src/commands/builtin/postgres/tail.ts)
- [typescript/packages/core/src/commands/builtin/ram/ls.test.ts](typescript/packages/core/src/commands/builtin/ram/ls.test.ts)
- [typescript/packages/core/src/commands/builtin/ram/rg.test.ts](typescript/packages/core/src/commands/builtin/ram/rg.test.ts)
- [typescript/packages/core/src/commands/builtin/read_failure_exit.test.ts](typescript/packages/core/src/commands/builtin/read_failure_exit.test.ts)
- [typescript/packages/core/src/commands/builtin/slack/grep.ts](typescript/packages/core/src/commands/builtin/slack/grep.ts)
- [typescript/packages/core/src/commands/builtin/slack/rg.ts](typescript/packages/core/src/commands/builtin/slack/rg.ts)
- [typescript/packages/core/src/commands/builtin/slack/search_pushdown_fallback.test.ts](typescript/packages/core/src/commands/builtin/slack/search_pushdown_fallback.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/copy.ts](typescript/packages/core/src/commands/builtin/utils/copy.ts)
- [typescript/packages/core/src/commands/builtin/utils/formatting.ts](typescript/packages/core/src/commands/builtin/utils/formatting.ts)
- [typescript/packages/core/src/commands/builtin/utils/http.test.ts](typescript/packages/core/src/commands/builtin/utils/http.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/http.ts](typescript/packages/core/src/commands/builtin/utils/http.ts)
- [typescript/packages/core/src/commands/builtin/utils/operands.test.ts](typescript/packages/core/src/commands/builtin/utils/operands.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/operands.ts](typescript/packages/core/src/commands/builtin/utils/operands.ts)
- [typescript/packages/core/src/commands/builtin/utils/strftime.test.ts](typescript/packages/core/src/commands/builtin/utils/strftime.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/strftime.ts](typescript/packages/core/src/commands/builtin/utils/strftime.ts)
- [typescript/packages/core/src/core/generic/find.test.ts](typescript/packages/core/src/core/generic/find.test.ts)
- [typescript/packages/core/src/core/generic/find.ts](typescript/packages/core/src/core/generic/find.ts)
- [typescript/packages/core/src/core/lancedb/find.test.ts](typescript/packages/core/src/core/lancedb/find.test.ts)
- [typescript/packages/core/src/utils/bre.test.ts](typescript/packages/core/src/utils/bre.test.ts)
- [typescript/packages/core/src/utils/bre.ts](typescript/packages/core/src/utils/bre.ts)
- [typescript/packages/core/src/utils/errors.test.ts](typescript/packages/core/src/utils/errors.test.ts)
- [typescript/packages/core/src/utils/errors.ts](typescript/packages/core/src/utils/errors.ts)
- [typescript/packages/core/src/workspace/dispatcher/dispatcher.test.ts](typescript/packages/core/src/workspace/dispatcher/dispatcher.test.ts)
- [typescript/packages/core/src/workspace/dispatcher/dispatcher.ts](typescript/packages/core/src/workspace/dispatcher/dispatcher.ts)
- [typescript/packages/core/src/workspace/executor/builtins/links/links.test.ts](typescript/packages/core/src/workspace/executor/builtins/links/links.test.ts)
- [typescript/packages/core/src/workspace/executor/builtins/links/ln.ts](typescript/packages/core/src/workspace/executor/builtins/links/ln.ts)
- [typescript/packages/core/src/workspace/executor/command/flags.test.ts](typescript/packages/core/src/workspace/executor/command/flags.test.ts)
- [typescript/packages/core/src/workspace/executor/cross_mount.test.ts](typescript/packages/core/src/workspace/executor/cross_mount.test.ts)
- [typescript/packages/core/src/workspace/executor/cross_mount.ts](typescript/packages/core/src/workspace/executor/cross_mount.ts)
- [typescript/packages/core/src/workspace/executor/fanout.test.ts](typescript/packages/core/src/workspace/executor/fanout.test.ts)
- [typescript/packages/core/src/workspace/executor/fanout.ts](typescript/packages/core/src/workspace/executor/fanout.ts)
- [typescript/packages/core/src/workspace/path_axis.test.ts](typescript/packages/core/src/workspace/path_axis.test.ts)
- [typescript/packages/core/src/workspace/session/manager.test.ts](typescript/packages/core/src/workspace/session/manager.test.ts)
- [typescript/packages/core/src/workspace/session/manager.ts](typescript/packages/core/src/workspace/session/manager.ts)
- [typescript/packages/node/src/commands/builtin/email/rg.ts](typescript/packages/node/src/commands/builtin/email/rg.ts)
- [typescript/packages/node/src/commands/native_diff.test.ts](typescript/packages/node/src/commands/native_diff.test.ts)

</details>



### Purpose & Scope
This page details Mirage's implementation of standard Unix-like built-in commands (`cat`, `ls`, `tail`, `grep`, `rg`, `find`, `stat`, `awk`, `sed`, `diff`, `cp`, `mv`) and the architectural mechanisms that bind them to heterogeneous backend resources. It covers the generic/generic-bind adapter and factory pattern, per-resource overrides, cross-mount routing, GNU formatting utilities, and error-handling compatibility layers.

---

## 1. The Generic/Generic-Bind Architecture (Adapter & Factory Pattern)

Mirage decouples Unix command execution logic from resource-specific storage mechanics through an adapter-and-factory pattern. Commands are written as pure functions operating over a standardized command input/output interface (`CommandIO`), while resource backends supply bound adapters implementing these operations.

The adapter layer wraps low-level storage primitives with uniform filesystem semantic guards:
- **Directory Guards (`withDirGuard`)**: Intercepts directory reads/writes on file-only slots and raises appropriate POSIX errors like `EISDIR` (`[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:22-32]`, `[python/mirage/commands/builtin/generic_bind/adapter.py:16-40]`).
- **Hidden-Path Guards (`withHiddenGuard`)**: Filters out paths flagged as hidden or restricted by session policies.
- **Abort Guards (`withAbortGuard`)**: Connects operations to workspace abort signals (`[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:28]()`).
- **Policy Guards (`withPolicyGuard`)**: Enforces pre- and post-op admission control policies before dispatching bytes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["Agent Shell Command"]
    end

    subgraph "Code Entity Space"
        UserCmd --> Reg["CommandRegistry"]
        Reg --> Factory["makeGenericCommand (factory.ts)"]
        Factory --> Adapter["CommandIO Adapter (adapter.ts)"]
        Adapter --> Guards["withDirGuard / withHiddenGuard / withPolicyGuard"]
        Guards --> Acc["Accessor / BaseResource"]
    end
```
*Sources: `[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:15-188]`, `[python/mirage/commands/builtin/generic_bind/adapter.py:55-205]`*

### Command IO Interface
The `CommandIO` interface defines the structural contract expected by generic command builders:

| Field / Operation | Type / Signature | Description |
| :--- | :--- | :--- |
| `readdir` | `ReaddirOp<A>` | Lists directory contents. |
| `readBytes` | `ReadBytesOp<A>` | Reads full object payload into memory. |
| `readRange` | `(accessor, path, index, offset, size) => Promise<Uint8Array>` | Optional byte window reader (falls back to whole file slice). |
| `readStream` | `ReadStreamOp<A>` | Streams object content asynchronously. |
| `stat` | `StatOp<A>` | Retrieves `FileStat` metadata for a path. |
| `write` / `append` | `WriteOp<A>` | Modifies or appends data to files. |

*Sources: `[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:148-186]`, `[python/mirage/commands/builtin/generic_bind/adapter.py:55-205]`*

---

## 2. Per-Resource Command Overrides & Cross-Mount Routing

While the generic binding system provides fallbacks for any resource via basic VFS primitives (`readdir`, `readStream`, `stat`), specific resources can override command implementations for performance or API push-down (e.g., executing server-side searches or native bulk operations).

When executing cross-mount commands, Mirage coordinates resolution via glob expanders and namespace traversal:
- **Glob Resolution (`makeResolveGlob`)**: Resolves wildcards across mount boundaries using resource-specific directory listings and owed child mount definitions (`[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:127-136]`).
- **Fan-out Execution**: Commands like `grep` and `find` collect targets from multiple mounts, invoking the appropriate adapter per path segment while preserving uniform `IOResult` exit codes and output channels.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CrossQuery["Cross-Mount Search / Glob"]
    end

    subgraph "Code Entity Space"
        CrossQuery --> Glob["makeResolveGlob (adapter.ts)"]
        Glob --> Readdir["ReaddirOp"]
        Glob --> ChildMounts["ChildMounts Registry"]
        ChildMounts --> Dispatcher["Dispatcher (dispatcher.ts)"]
        Dispatcher --> TargetResource["Resource Accessor"]
    end
```
*Sources: `[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:127-136]`, `[typescript/packages/core/src/workspace/dispatcher/dispatcher.ts:153-175]`*

---

## 3. Implementations of Core Unix Builtins

Mirage provides feature-complete implementations of standard coreutils. Each builtin mimics GNU option parsing, exit codes, and error messages.

### Grep & Ripgrep (`grep`, `rg`)
The generic grep engine handles pattern compilation (`compilePattern`), flag processing (`parseFlags`), binary file handling (`binaryMode`), and context line collection (`-A`, `-B`, `-C`).
- **Flag Parsing**: Processes options such as `-i`, `-v`, `-n`, `-c`, `-w`, `-F`, `-E`, and `-m` (`[typescript/packages/core/src/commands/builtin/generic/grep.ts:92-128]`, `[python/mirage/commands/builtin/grep.py:95-137]`).
- **Stream Guarding**: Wraps file streams with cache-aware bound readers (`cacheAwareStream`) to optimize repeated searches (`[typescript/packages/core/src/commands/builtin/generic/grep.ts:148-149]`, `[python/mirage/commands/builtin/generic/grep.py:151-153]`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        GrepCmd["grep -rn pattern /path"]
    end

    subgraph "Code Entity Space"
        GrepCmd --> GrepGeneric["grepGeneric (grep.ts)"]
        GrepGeneric --> ParseFlags["parseFlags (FlagView)"]
        GrepGeneric --> ResolvePat["resolvePattern / compilePattern"]
        GrepGeneric --> CacheStream["cacheAwareStream"]
        CacheStream --> IORes["IOResult (exitCode / stderr)"]
    end
```
*Sources: `[typescript/packages/core/src/commands/builtin/generic/grep.ts:39-181]`, `[python/mirage/commands/builtin/grep.py:32-167]`*

### Tail (`tail`)
Supports line/byte counts (`-n`, `-c`), multi-file headers, and follow mode (`-f`, `-F`, `--retry`) with configurable sleep intervals (`-s`).
- **Follow & CatchUp**: Polls remote files via `stat` and reads incremental byte ranges using `readRange` or full-stream fallback (`[typescript/packages/core/src/commands/builtin/generic/tail.ts:116-139]`, `[python/mirage/commands/builtin/generic/tail.py:61-122]`).

### Listing (`ls`)
Implements recursive walks (`-R`), long-format attributes (`-l`), sorting (`-t`, `-S`), class suffixes (`-F`), and hyperlinks (`--hyperlink`) (`[typescript/packages/core/src/commands/builtin/generic/ls.ts:57-89]`, `[python/mirage/commands/builtin/generic/ls.py]`).

### Other Builtins
- **`cat` / `stat` / `awk` / `sed` / `diff`**: Stream-oriented file processors utilizing memory-mapped buffers and cache-through iterators.
- **`cp` / `mv`**: High-performance copy and rename operations supporting directory trees, metadata preservation, and inter-mount transfers.
- **`find`**: Filter-based traversal engine supporting `-name`, `-type`, `-size`, and custom execution callbacks.

*Sources: `[typescript/packages/core/src/commands/builtin/generic/tail.ts:42-169]`, `[typescript/packages/core/src/commands/builtin/generic/ls.ts:57-952]`, `[python/mirage/commands/builtin/generic/tail.py:28-122]`*

---

## 4. Formatting Utilities & GNU Parity

To ensure agent outputs match standard expectations, Mirage includes robust formatting modules:
- **`strftime`**: Implements GNU `date` and `ls` format directives, including extensions like `%q` (quarter) and `%N` (nanoseconds) with precise flag, width, and timezone padding rules (`[typescript/packages/core/src/commands/builtin/utils/strftime.ts:62-195]`).
- **Error Translation**: Translates VFS and access errors into GNU-compatible error strings (`fsStrerror`, `gnuStrerror`) (`[typescript/packages/core/src/commands/builtin/generic/grep.ts:88-90]`, `[typescript/packages/core/src/commands/builtin/generic/ls.ts:102-107]`).

| Utility Module | Key Functions / Classes | Purpose |
| :--- | :--- | :--- |
| `strftime.ts` | `strftime()`, `isoWeekParts()` | GNU-compliant date/time formatting. |
| `formatting.ts` | `formatLsLong()`, `parseBlockSize()` | Column layout and human-readable size rendering. |
| `identity.ts` | `identityOf()` | User/Group ID resolution for `ls -l`. |

*Sources: `[typescript/packages/core/src/commands/builtin/utils/strftime.ts:62-195]`, `[typescript/packages/core/src/commands/builtin/generic/ls.ts:22-30]`*

---

