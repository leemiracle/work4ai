<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 3 Core C++ Implementation · fetched 2026-11-19 -->

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/cpp_build.sh](ci/scripts/cpp_build.sh)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/CMakePresets.json](cpp/CMakePresets.json)
- [cpp/build-support/trim-boost.sh](cpp/build-support/trim-boost.sh)
- [cpp/cmake_modules/BuildUtils.cmake](cpp/cmake_modules/BuildUtils.cmake)
- [cpp/cmake_modules/DefineOptions.cmake](cpp/cmake_modules/DefineOptions.cmake)
- [cpp/cmake_modules/SetupCxxFlags.cmake](cpp/cmake_modules/SetupCxxFlags.cmake)
- [cpp/cmake_modules/ThirdpartyToolchain.cmake](cpp/cmake_modules/ThirdpartyToolchain.cmake)
- [cpp/examples/minimal_build/CMakeLists.txt](cpp/examples/minimal_build/CMakeLists.txt)
- [cpp/examples/minimal_build/run.sh](cpp/examples/minimal_build/run.sh)
- [cpp/examples/minimal_build/run_static.bat](cpp/examples/minimal_build/run_static.bat)
- [cpp/examples/parquet/CMakeLists.txt](cpp/examples/parquet/CMakeLists.txt)
- [cpp/examples/parquet/parquet_arrow/CMakeLists.txt](cpp/examples/parquet/parquet_arrow/CMakeLists.txt)
- [cpp/src/arrow/CMakeLists.txt](cpp/src/arrow/CMakeLists.txt)
- [cpp/src/arrow/compute/api_scalar.cc](cpp/src/arrow/compute/api_scalar.cc)
- [cpp/src/arrow/compute/api_scalar.h](cpp/src/arrow/compute/api_scalar.h)
- [cpp/src/arrow/compute/api_vector.cc](cpp/src/arrow/compute/api_vector.cc)
- [cpp/src/arrow/compute/api_vector.h](cpp/src/arrow/compute/api_vector.h)
- [cpp/src/arrow/compute/function_test.cc](cpp/src/arrow/compute/function_test.cc)
- [cpp/src/arrow/compute/kernels/CMakeLists.txt](cpp/src/arrow/compute/kernels/CMakeLists.txt)
- [cpp/src/arrow/compute/kernels/codegen_internal.cc](cpp/src/arrow/compute/kernels/codegen_internal.cc)
- [cpp/src/arrow/compute/kernels/codegen_internal.h](cpp/src/arrow/compute/kernels/codegen_internal.h)
- [cpp/src/arrow/compute/kernels/codegen_internal_test.cc](cpp/src/arrow/compute/kernels/codegen_internal_test.cc)
- [cpp/src/arrow/compute/kernels/copy_data_internal.h](cpp/src/arrow/compute/kernels/copy_data_internal.h)
- [cpp/src/arrow/compute/kernels/scalar_arithmetic.cc](cpp/src/arrow/compute/kernels/scalar_arithmetic.cc)
- [cpp/src/arrow/compute/kernels/scalar_arithmetic_test.cc](cpp/src/arrow/compute/kernels/scalar_arithmetic_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_compare.cc](cpp/src/arrow/compute/kernels/scalar_compare.cc)
- [cpp/src/arrow/compute/kernels/scalar_compare_test.cc](cpp/src/arrow/compute/kernels/scalar_compare_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else.cc](cpp/src/arrow/compute/kernels/scalar_if_else.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else_benchmark.cc](cpp/src/arrow/compute/kernels/scalar_if_else_benchmark.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else_test.cc](cpp/src/arrow/compute/kernels/scalar_if_else_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_ascii.cc](cpp/src/arrow/compute/kernels/scalar_string_ascii.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_internal.h](cpp/src/arrow/compute/kernels/scalar_string_internal.h)
- [cpp/src/arrow/compute/kernels/scalar_string_test.cc](cpp/src/arrow/compute/kernels/scalar_string_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_utf8.cc](cpp/src/arrow/compute/kernels/scalar_string_utf8.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_binary.cc](cpp/src/arrow/compute/kernels/scalar_temporal_binary.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_test.cc](cpp/src/arrow/compute/kernels/scalar_temporal_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_unary.cc](cpp/src/arrow/compute/kernels/scalar_temporal_unary.cc)
- [cpp/src/arrow/compute/kernels/temporal_internal.h](cpp/src/arrow/compute/kernels/temporal_internal.h)
- [cpp/src/arrow/compute/kernels/vector_replace.cc](cpp/src/arrow/compute/kernels/vector_replace.cc)
- [cpp/src/arrow/compute/kernels/vector_replace_test.cc](cpp/src/arrow/compute/kernels/vector_replace_test.cc)
- [cpp/src/arrow/compute/registry.cc](cpp/src/arrow/compute/registry.cc)
- [cpp/src/arrow/compute/registry_internal.h](cpp/src/arrow/compute/registry_internal.h)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc-patch.xml](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc-patch.xml)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc.wxs](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc.wxs)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-wix-banner.bmp](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-wix-banner.bmp)
- [cpp/src/arrow/flight/sql/odbc/install/windows/versioninfo.rc.in](cpp/src/arrow/flight/sql/odbc/install/windows/versioninfo.rc.in)
- [cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.cc](cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.cc)
- [cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.h](cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.h)
- [cpp/src/arrow/util/date_internal.h](cpp/src/arrow/util/date_internal.h)
- [cpp/src/parquet/CMakeLists.txt](cpp/src/parquet/CMakeLists.txt)
- [cpp/thirdparty/versions.txt](cpp/thirdparty/versions.txt)
- [docs/source/cpp/compute.rst](docs/source/cpp/compute.rst)
- [docs/source/python/api/compute.rst](docs/source/python/api/compute.rst)
- [python/pyarrow/_compute.pyx](python/pyarrow/_compute.pyx)
- [python/pyarrow/compute.py](python/pyarrow/compute.py)
- [python/pyarrow/includes/libarrow.pxd](python/pyarrow/includes/libarrow.pxd)
- [python/pyarrow/tests/test_compute.py](python/pyarrow/tests/test_compute.py)

</details>



---

