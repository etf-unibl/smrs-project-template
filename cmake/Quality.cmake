# Shared quality gates (identical copy in smrs-labs) for SMRS labs and projects:
#   unity        - Unity test framework (pinned release, fetched once)
#   add_unity_test(NAME <n> TEST <file> SOURCES <src...> [INCLUDES <dirs...>])
#   coverage     - gcovr HTML + text report (configure with -DENABLE_COVERAGE=ON)
#   misra        - cppcheck with the MISRA C:2012 addon (rules shared with MISRA C:2025 where applicable)
#   format-check - clang-format dry run
include_guard(GLOBAL)
include(FetchContent)

set(UNITY_VERSION v2.7.0 CACHE STRING "Unity release tag (pinned)")
FetchContent_Declare(unity
  GIT_REPOSITORY https://github.com/ThrowTheSwitch/Unity.git
  GIT_TAG        ${UNITY_VERSION}
  GIT_SHALLOW    TRUE)
FetchContent_MakeAvailable(unity)

find_package(Python3 REQUIRED COMPONENTS Interpreter)

option(ENABLE_COVERAGE "Instrument code for gcov coverage" OFF)
set(SMRS_WARNINGS -Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Wshadow -Wstrict-prototypes -Werror)

function(add_unity_test)
  cmake_parse_arguments(T "" "NAME;TEST" "SOURCES;INCLUDES" ${ARGN})
  set(runner ${CMAKE_CURRENT_BINARY_DIR}/${T_NAME}_runner.c)
  add_custom_command(OUTPUT ${runner}
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/cmake/gen_runner.py ${CMAKE_CURRENT_SOURCE_DIR}/${T_TEST} ${runner}
    DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/${T_TEST} ${CMAKE_SOURCE_DIR}/cmake/gen_runner.py
    COMMENT "Generating Unity runner for ${T_TEST}")
  add_executable(${T_NAME} ${T_TEST} ${runner} ${T_SOURCES})
  target_include_directories(${T_NAME} PRIVATE ${T_INCLUDES})
  target_link_libraries(${T_NAME} PRIVATE unity)
  target_compile_options(${T_NAME} PRIVATE ${SMRS_WARNINGS})
  # unity.h itself is not warning-clean under -Wconversion on all compilers
  set_source_files_properties(${runner} PROPERTIES COMPILE_OPTIONS "-Wno-error")
  if(ENABLE_COVERAGE)
    target_compile_options(${T_NAME} PRIVATE --coverage -O0)
    target_link_options(${T_NAME} PRIVATE --coverage)
  endif()
  add_test(NAME ${T_NAME} COMMAND ${T_NAME})
endfunction()

# ---- coverage report --------------------------------------------------------
set(SMRS_MIN_LINE_COVERAGE 0 CACHE STRING "Minimum line coverage in percent (gate)")
# Which tests run and which sources are measured; tools/check.sh narrows both to one lab (SMRS_LAB).
set(SMRS_COVERAGE_TESTS "." CACHE STRING "ctest -R regex for the coverage run")
set(SMRS_COVERAGE_FILTER "${CMAKE_SOURCE_DIR}/(.*/)?src/.*" CACHE STRING "gcovr --filter regex")
find_program(GCOVR gcovr)
if(GCOVR)
  # reset all counters first: stale .gcda files (e.g. left by tools/mutate.py, which runs the tests on
  # mutated sources) make gcov fail, and the report must reflect exactly this test run
  file(WRITE ${CMAKE_BINARY_DIR}/smrs_reset_coverage.cmake
    "file(GLOB_RECURSE gcda \"${CMAKE_BINARY_DIR}/*.gcda\")\nif(gcda)\n  file(REMOVE \${gcda})\nendif()\n")
  add_custom_target(coverage
    COMMAND ${CMAKE_COMMAND} -P ${CMAKE_BINARY_DIR}/smrs_reset_coverage.cmake
    COMMAND ${CMAKE_CTEST_COMMAND} --output-on-failure --no-tests=ignore -R "${SMRS_COVERAGE_TESTS}"
    COMMAND ${CMAKE_COMMAND} -E make_directory ${CMAKE_BINARY_DIR}/coverage
    COMMAND ${GCOVR} --root ${CMAKE_SOURCE_DIR} --filter "${SMRS_COVERAGE_FILTER}"
            --exclude-throw-branches --txt --txt-metric branch --txt-summary
            --html-details ${CMAKE_BINARY_DIR}/coverage/index.html
            --fail-under-line ${SMRS_MIN_LINE_COVERAGE}
            ${CMAKE_BINARY_DIR}
    WORKING_DIRECTORY ${CMAKE_BINARY_DIR}
    COMMENT "Running tests and collecting coverage (gcovr)"
    VERBATIM)
endif()

set(SMRS_MISRA_FILTER "" CACHE STRING "Check only MISRA paths matching this regex (empty = all); set by tools/check.sh")

# Call once at the end of the top-level CMakeLists.txt, after all sources are known.
function(smrs_quality_targets)
# ---- MISRA / static analysis --------------------------------------------------
find_program(CPPCHECK cppcheck)
set(misra_paths ${SMRS_MISRA_PATHS})
if(SMRS_MISRA_FILTER)
  list(FILTER misra_paths INCLUDE REGEX "${SMRS_MISRA_FILTER}")
endif()
if(CPPCHECK AND NOT misra_paths)
  add_custom_target(misra COMMAND ${CMAKE_COMMAND} -E echo "MISRA: no sources selected by filter ${SMRS_MISRA_FILTER}" VERBATIM)
elseif(CPPCHECK)
  add_custom_target(misra
    COMMAND ${CPPCHECK} --std=c99 --enable=warning,style,performance,portability
            --error-exitcode=1 --inline-suppr --suppress=missingIncludeSystem
            --addon=${CMAKE_SOURCE_DIR}/cmake/misra.json
            --suppressions-list=${CMAKE_SOURCE_DIR}/cmake/misra-deviations.txt
            ${misra_paths}
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    COMMENT "cppcheck + MISRA addon on production sources"
    VERBATIM)
endif()

# ---- formatting -------------------------------------------------------------------
find_program(CLANG_FORMAT clang-format)
if(CLANG_FORMAT)
  if(NOT SMRS_FORMAT_GLOBS)
    set(SMRS_FORMAT_GLOBS ${CMAKE_SOURCE_DIR}/*/src/*.[ch] ${CMAKE_SOURCE_DIR}/*/test/*.[ch])
  endif()
  file(GLOB_RECURSE SMRS_FORMAT_FILES CONFIGURE_DEPENDS ${SMRS_FORMAT_GLOBS})
  add_custom_target(format-check
    COMMAND ${CLANG_FORMAT} --dry-run --Werror ${SMRS_FORMAT_FILES}
    COMMENT "clang-format check"
    VERBATIM)
endif()
endfunction()
