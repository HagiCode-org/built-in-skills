---
name: cpp-cmake-packaging
description: >
  Structure modern target-based CMake builds: CMakePresets.json, target_link_libraries visibility, FetchContent/vcpkg/Conan, compile_commands.json, and install rules. Use when editing CMakeLists.txt, setting up C/C++ dependencies, or fixing linker errors.
---

# C++ CMake and packaging

## Purpose

Write clean, target-oriented CMake that avoids global `include_directories` and works identically across IDEs and CI.

## When to use

- Creating or refactoring `CMakeLists.txt` or `CMakePresets.json`.
- Integrating third-party libraries via `find_package`, `vcpkg`, `Conan`, or `FetchContent`.
- Exporting `compile_commands.json` for clangd/clang-tidy.

## Core principles

1. **Use target-based commands only.** `target_include_directories`, `target_compile_features`, and `target_link_libraries` with `PRIVATE`/`PUBLIC`/`INTERFACE`.
2. **Never mutate global flags or `include_directories`.** Keep usage requirements scoped to targets.
3. **Use `CMakePresets.json` for configure/build/test profiles** (Debug, Release, ASan).
4. **Generate `compile_commands.json`** (`CMAKE_EXPORT_COMPILE_COMMANDS=ON`) for tooling.

## Workflow

1. Declare `cmake_minimum_required(VERSION 3.20+)` and `project(name LANGUAGES CXX)`.
2. Define library and executable targets with explicit `PUBLIC`/`PRIVATE` dependencies.
3. Configure and build via `cmake --preset dev && cmake --build --preset dev`.

## Snippets

```cmake
add_library(core STATIC src/engine.cpp)
target_compile_features(core PUBLIC cxx_std_20)
target_include_directories(core PUBLIC $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>)
target_link_libraries(core PRIVATE fmt::fmt)
```

## Checklist

- [ ] Out-of-source builds only (`build/`).
- [ ] No `file(GLOB ...)` for production sources without `CONFIGURE_DEPENDS` (prefer explicit lists).
- [ ] `PUBLIC` vs `PRIVATE` visibility accurately reflects header inclusion.

## Common pitfalls

- **Mixing static/shared CRT or incompatible C++ standard flags** across targets.
- **Hardcoding `/usr/local` paths** instead of `find_package`.
