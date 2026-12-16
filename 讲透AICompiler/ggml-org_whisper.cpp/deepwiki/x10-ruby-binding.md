<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page Ruby Binding · fetched 2026-11-17 -->

# Ruby Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bindings-go.yml](.github/workflows/bindings-go.yml)
- [.github/workflows/bindings-ruby.yml](.github/workflows/bindings-ruby.yml)
- [bindings/go/go.sum](bindings/go/go.sum)
- [bindings/go/pkg/whisper/model_test.go](bindings/go/pkg/whisper/model_test.go)
- [bindings/go/pkg/whisper/util_test.go](bindings/go/pkg/whisper/util_test.go)
- [bindings/ruby/.document](bindings/ruby/.document)
- [bindings/ruby/.gitignore](bindings/ruby/.gitignore)
- [bindings/ruby/.rdoc_options](bindings/ruby/.rdoc_options)
- [bindings/ruby/README.md](bindings/ruby/README.md)
- [bindings/ruby/Rakefile](bindings/ruby/Rakefile)
- [bindings/ruby/ext/.gitignore](bindings/ruby/ext/.gitignore)
- [bindings/ruby/ext/dependencies.rb](bindings/ruby/ext/dependencies.rb)
- [bindings/ruby/ext/dependencies_for_windows.rb](bindings/ruby/ext/dependencies_for_windows.rb)
- [bindings/ruby/ext/extconf.rb](bindings/ruby/ext/extconf.rb)
- [bindings/ruby/ext/options.rb](bindings/ruby/ext/options.rb)
- [bindings/ruby/ext/options_for_windows.rb](bindings/ruby/ext/options_for_windows.rb)
- [bindings/ruby/ext/ruby_whisper.c](bindings/ruby/ext/ruby_whisper.c)
- [bindings/ruby/ext/ruby_whisper.h](bindings/ruby/ext/ruby_whisper.h)
- [bindings/ruby/ext/ruby_whisper_context.c](bindings/ruby/ext/ruby_whisper_context.c)
- [bindings/ruby/ext/ruby_whisper_context_params.c](bindings/ruby/ext/ruby_whisper_context_params.c)
- [bindings/ruby/ext/ruby_whisper_model.c](bindings/ruby/ext/ruby_whisper_model.c)
- [bindings/ruby/ext/ruby_whisper_params.c](bindings/ruby/ext/ruby_whisper_params.c)
- [bindings/ruby/ext/ruby_whisper_segment.c](bindings/ruby/ext/ruby_whisper_segment.c)
- [bindings/ruby/ext/ruby_whisper_token.c](bindings/ruby/ext/ruby_whisper_token.c)
- [bindings/ruby/ext/ruby_whisper_transcribe.cpp](bindings/ruby/ext/ruby_whisper_transcribe.cpp)
- [bindings/ruby/ext/ruby_whisper_vad_context.c](bindings/ruby/ext/ruby_whisper_vad_context.c)
- [bindings/ruby/ext/ruby_whisper_vad_context_detect.cpp](bindings/ruby/ext/ruby_whisper_vad_context_detect.cpp)
- [bindings/ruby/ext/ruby_whisper_vad_segment.c](bindings/ruby/ext/ruby_whisper_vad_segment.c)
- [bindings/ruby/extsources.rb](bindings/ruby/extsources.rb)
- [bindings/ruby/lib/whisper/model/uri.rb](bindings/ruby/lib/whisper/model/uri.rb)
- [bindings/ruby/sig/whisper.rbs](bindings/ruby/sig/whisper.rbs)
- [bindings/ruby/test/test_context_params.rb](bindings/ruby/test/test_context_params.rb)
- [bindings/ruby/test/test_package.rb](bindings/ruby/test/test_package.rb)
- [bindings/ruby/test/test_segment.rb](bindings/ruby/test/test_segment.rb)
- [bindings/ruby/test/test_token.rb](bindings/ruby/test/test_token.rb)
- [bindings/ruby/test/test_vad_context.rb](bindings/ruby/test/test_vad_context.rb)
- [bindings/ruby/test/test_whisper.rb](bindings/ruby/test/test_whisper.rb)
- [bindings/ruby/whispercpp.gemspec](bindings/ruby/whispercpp.gemspec)

</details>



## Purpose and Scope

The Ruby binding provides a high-performance native extension for interfacing with `whisper.cpp` and Parakeet ASR models from Ruby applications [bindings/ruby/whispercpp.gemspec:1-7](). The gem (`whispercpp`) encapsulates C/C++ core routines, exposes a comprehensive object-oriented Ruby API [bindings/ruby/sig/whisper.rbs:1-183](), handles automatic model downloading and caching [bindings/ruby/lib/whisper/model/uri.rb:1-165](), and maps CMake build flags to Ruby-style installation parameters [bindings/ruby/README.md:155-191]().

Sources: [bindings/ruby/whispercpp.gemspec:1-7](), [bindings/ruby/README.md:155-191](), [bindings/ruby/sig/whisper.rbs:1-183](), [bindings/ruby/lib/whisper/model/uri.rb:1-165]()

---

## Native Extension and Build Architecture

The build system integrates Ruby's `mkmf` extension builder with CMake to compile the underlying C++ libraries (`whisper`, `common`, and `parakeet`) [bindings/ruby/ext/extconf.rb:1-35](). The Rakefile manages local file staging from the repository root into `ext/sources/` using `extsources.rb` definitions [bindings/ruby/Rakefile:1-29]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Build & Task Space"]
    user_task["rake test / bundle install"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    rake_task["Rakefile: task :build"] --> copy_src["Rakefile: SOURCES staging"]
    copy_src --> extconf["bindings/ruby/ext/extconf.rb"]
    extconf --> opts_class["Options.new / Dependencies.new"]
    opts_class --> makefile["ext/Makefile"]
    makefile --> cmake_exec["cmake -S sources -B build"]
    cmake_exec --> cmake_targets["CMakeLists.txt: whisper, common, parakeet"]
    cmake_targets --> shared_so["ext/whisper.so"]
    end

    user_task --> rake_task
```
*Figure 1: Bridging Rake task and CMake execution space to the compiled C++ extension objects.*

Sources: [bindings/ruby/ext/extconf.rb:1-35](), [bindings/ruby/Rakefile:1-29](), [bindings/ruby/whispercpp.gemspec:1-36]()

---

## Configuration Options and Dependency Generation

The `Options` class (`bindings/ruby/ext/options.rb`) inspects CMake build targets by executing CMake with cache-listing parameters (`-L`), parses available cache definitions, and exposes them as Ruby install configurations [bindings/ruby/ext/options.rb:3-51]() (e.g., translating `-DGGML_CUDA=1` into `--enable-ggml-cuda`) [bindings/ruby/README.md:166-191](). It writes a forced cache configuration to `sources/Options.cmake` during initialization [bindings/ruby/ext/options.rb:104-116]().

Platform-specific properties (such as Apple Accelerate, Metal frameworks, and CoreML linkage) are injected directly into compiler linker flags (`$LDFLAGS`) based on active feature flags [bindings/ruby/ext/options.rb:60-83]().

Sources: [bindings/ruby/ext/options.rb:3-125](), [bindings/ruby/README.md:166-191]()

---

## Model URI Handling and Caching

Model resolution supports local paths, pre-converted model nicknames (e.g., `"base.en"`), and remote HTTP/HTTPS URIs [bindings/ruby/README.md:33-88](). The `Whisper::Model::URI` and `Whisper::Model::ZipURI` classes manage downloading, progress bars, and platform-specific cache directories [bindings/ruby/lib/whisper/model/uri.rb:7-165]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Model Request Space"]
    user_req["Whisper::Context.new('base.en')"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    user_req --> init_fn["ruby_whisper_initialize (ruby_whisper_context.c)"]
    init_fn --> norm_path["ruby_whisper_normalize_model_path"]
    norm_path --> pre_conv["Whisper::Model.pre_converted_models"]
    pre_conv --> uri_cls["Whisper::Model::URI"]
    pre_conv --> zip_cls["Whisper::Model::ZipURI"]
    uri_cls --> cache_dir["Whisper::Model::URI#base_cache_dir"]
    cache_dir --> net_http["Net::HTTP.start / download"]
    net_http --> cached_file["Cached .bin Model File"]
    zip_cls --> zip_cache["Whisper::Model::ZipURI#cache"]
    zip_cache --> unzip_sys["System unzip execution"]
    unzip_sys --> mlmodelc["Unzipped .mlmodelc Directory"]
    end
```
*Figure 2: Model URI resolution mapping user shorthand strings and remote URIs to local disk caches.*

Cached files are stored in `XDG_CACHE_HOME` on Linux, `~/Library/Caches` on macOS, and `LOCALAPPDATA` on Windows [bindings/ruby/lib/whisper/model/uri.rb:30-40](). CoreML models utilize `ZipURI` to fetch and unpack zipped `.mlmodelc` bundles [bindings/ruby/lib/whisper/model/uri.rb:129-165]().

Sources: [bindings/ruby/lib/whisper/model/uri.rb:7-237](), [bindings/ruby/README.md:33-88](), [bindings/ruby/ext/ruby_whisper_context.c:115-146]()

---

## C Extension Implementation and Concurrency

The native C extension is initialized via `Init_whisper()` in `bindings/ruby/ext/ruby_whisper.c` [bindings/ruby/ext/ruby_whisper.c:122-198](). It registers module constants, logging facilities (`LogSettable`), VAD submodules, and context classes [bindings/ruby/ext/ruby_whisper.c:141-198]().

### Threading and GVL Handling
Long-running transcription routines (`whisper_full` and `whisper_full_parallel`) release the Ruby Global Interpreter Lock (GVL) using Ruby thread helpers. Callbacks triggered during transcription (such as `new_segment_callback`, `progress_callback`, and `encoder_begin_callback`) reacquire the GVL via `rb_thread_call_with_gvl()` to safely invoke Ruby blocks from C threads [bindings/ruby/ext/ruby_whisper_params.c:111-210]().

### Memory Views
Audio sample inputs accept standard arrays, custom objects responding to `:length` and `:each`, or Ruby `MemoryView` exports (32-bit float PCM data) [bindings/ruby/sig/whisper.rbs:140-148]().

Sources: [bindings/ruby/ext/ruby_whisper.c:1-198](), [bindings/ruby/ext/ruby_whisper_params.c:1-210](), [bindings/ruby/ext/ruby_whisper_context.c:1-941]()

---

## RBS Type Signatures

Type definitions for the gem are provided in `bindings/ruby/sig/whisper.rbs` [bindings/ruby/sig/whisper.rbs:1-183](). The type signatures cover:
* Module-level constants (`VERSION`, log levels, aheads presets) [bindings/ruby/sig/whisper.rbs:13-35]().
* Interfaces like `_Samples` and callback function types (`log_callback`, `new_segment_callback`, `progress_callback`, `abort_callback`) [bindings/ruby/sig/whisper.rbs:2-12]().
* Class definitions for `Whisper::Context`, `Whisper::Context::Params`, `Whisper::Segment`, and `Whisper::Model` [bindings/ruby/sig/whisper.rbs:55-183]().

Sources: [bindings/ruby/sig/whisper.rbs:1-183]()

---

## Test Suite and Fixtures

The test suite is defined within the `Rakefile` using `Rake::TestTask` [bindings/ruby/Rakefile:70-71](). Prior to running tests, Rake ensures required test fixtures are present [bindings/ruby/Rakefile:111]():
* `test/fixtures/jfk.wav`: Audio sample sourced from repository samples or downloaded via HTTP [bindings/ruby/Rakefile:72-85]().
* `test/fixtures/for-tests-ggml-parakeet-tdt.bin`: Parakeet model fixture used for validating ASR extensions [bindings/ruby/Rakefile:87-100]().
* `test/jfk_reader/jfk_reader.so`: A compiled test extension verifying `MemoryView` audio streaming [bindings/ruby/Rakefile:102-109]().

Sources: [bindings/ruby/Rakefile:1-111]()

---

