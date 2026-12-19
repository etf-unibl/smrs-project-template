cmake_minimum_required(VERSION 3.25)
project(smrs_project LANGUAGES C)

set(CMAKE_C_STANDARD 99)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# ---------------------------------------------------------------- production code
# Platform-independent sources (application + drivers). Add your modules here.
set(APP_SOURCES
    src/app/heartbeat.c
    src/app/limit_monitor.c
)
set(APP_INCLUDES src/app src/hal src/drivers)
# Simulated sensors (implement hal_sensor.h), used on the host and in QEMU. Not part of the product.
set(SIM_SOURCES platform/sim/sim_sensors.c)

if(CMAKE_CROSSCOMPILING)
  # ------------------------------------------------------------ target firmware
  add_executable(firmware.elf ${APP_SOURCES} ${SIM_SOURCES}
      platform/target/startup.c platform/target/main.c platform/target/hal_gpio_target.c
      platform/target/console_target.c)
  target_include_directories(firmware.elf PRIVATE ${APP_INCLUDES} platform/sim)
  target_compile_options(firmware.elf PRIVATE -Wall -Wextra -Werror -Os -g)
  target_link_options(firmware.elf PRIVATE -T${CMAKE_SOURCE_DIR}/platform/target/mps2_an385.ld
                      -Wl,-Map=firmware.map -Wl,--print-memory-usage)
  add_custom_target(run-qemu
    COMMAND qemu-system-arm -M mps2-an385 -nographic -semihosting -kernel firmware.elf
    DEPENDS firmware.elf USES_TERMINAL)
  return()
endif()

# ---------------------------------------------------------------- host build
enable_testing()
include(cmake/Quality.cmake)

include(FetchContent)
FetchContent_Declare(fff
  GIT_REPOSITORY https://github.com/meekrosoft/fff.git
  GIT_TAG        v1.1
  GIT_SHALLOW    TRUE)
FetchContent_GetProperties(fff)
if(NOT fff_POPULATED)
  FetchContent_Populate(fff)
endif()

# Host simulation of the application
add_executable(app-host ${APP_SOURCES} ${SIM_SOURCES} platform/host/main.c platform/host/hal_gpio_host.c)
target_include_directories(app-host PRIVATE ${APP_INCLUDES} platform/sim)
target_compile_options(app-host PRIVATE ${SMRS_WARNINGS})
if(ENABLE_COVERAGE)
  # app-host contains every module, so a module without any unit test counts as 0 % covered
  target_compile_options(app-host PRIVATE --coverage -O0)
  target_link_options(app-host PRIVATE --coverage)
endif()

# Unit tests: one executable per test/unit/test_<module>[__<variant>].c, linked with src/**/<module>.c
# (or platform/sim/<module>.c for the simulated sensors).
# The HAL is NOT linked - tests provide fakes (link seam).
file(GLOB UNIT_TESTS CONFIGURE_DEPENDS ${CMAKE_SOURCE_DIR}/test/unit/test_*.c)
foreach(t IN LISTS UNIT_TESTS)
  get_filename_component(name ${t} NAME_WE)
  string(REGEX REPLACE "^test_" "" module ${name})
  string(REGEX REPLACE "__.*$" "" module ${module})   # test_<module>__<variant>.c
  file(GLOB_RECURSE module_src ${CMAKE_SOURCE_DIR}/src/*/${module}.c ${CMAKE_SOURCE_DIR}/platform/sim/${module}.c)
  add_unity_test(NAME ${name} TEST test/unit/${name}.c
                 SOURCES ${module_src}
                 INCLUDES ${APP_INCLUDES} platform/sim test/support ${fff_SOURCE_DIR})
endforeach()

set(SMRS_MISRA_PATHS ${CMAKE_SOURCE_DIR}/src)
set(SMRS_FORMAT_GLOBS ${CMAKE_SOURCE_DIR}/src/*.[ch] ${CMAKE_SOURCE_DIR}/test/unit/*.[ch] ${CMAKE_SOURCE_DIR}/platform/*.[ch])
smrs_quality_targets()

# Requirement quality (EARS, Session 4) + traceability report and gate (requirements <-> code <-> tests)
add_custom_target(trace
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tools/req_lint.py --file docs/01-requirements.md
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tools/trace.py --check --out docs/traceability.md
  WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
  COMMENT "Traceability check")
