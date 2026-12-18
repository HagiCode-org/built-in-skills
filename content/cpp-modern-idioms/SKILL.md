---
name: cpp-modern-idioms
description: >
  Write modern idiomatic C++ (C++17/20/23): RAII, value semantics, smart pointers, std::span, std::string_view, concepts, and structured bindings. Use when writing or reviewing C++ code for clarity, ownership, and modern standard library usage.
---

# Modern C++ idioms

## Purpose

Write C++ that manages resources automatically via RAII, expresses ownership in types, and avoids manual `new`/`delete`.

## When to use

- Designing classes, APIs, or data pipelines in C++17/20/23.
- Replacing raw owning pointers, C-style arrays, or `NULL` with modern equivalents.
- Reviewing C++ code for CppCoreGuidelines compliance.

## Core principles

1. **RAII everywhere.** Every resource (memory, file, lock, socket) is owned by an object whose destructor releases it.
2. **Default to value semantics.** Pass cheap types by value, read-only views by `std::string_view` or `std::span<const T>`, and large objects by `const T&`.
3. **Express ownership with smart pointers.** `std::unique_ptr` for sole ownership, `std::shared_ptr` only for genuinely shared ownership, raw pointers/references for non-owning observation.
4. **Follow the Rule of Zero.** Compose RAII members so you need no custom destructor, copy, or move operations.
5. **Use `constexpr`, `enum class`, and `[[nodiscard]]`** on functions whose return values (errors, handles) must not be ignored.

## Workflow

1. Check `CMakeLists.txt` for `CMAKE_CXX_STANDARD` (17, 20, or 23).
2. Design structs with Rule of Zero and `std::unique_ptr` / `std::vector` / `std::string`.
3. Compile with `-Wall -Wextra -Wpedantic -Werror` (or `/W4 /WX` on MSVC).

## Snippets

```cpp
class FileHandle {
public:
    explicit FileHandle(FILE* f) noexcept : file_(f) {}
    ~FileHandle() { if (file_) std::fclose(file_); }
    FileHandle(const FileHandle&) = delete;
    FileHandle& operator=(const FileHandle&) = delete;
    FileHandle(FileHandle&& other) noexcept : file_(std::exchange(other.file_, nullptr)) {}
private:
    FILE* file_ = nullptr;
};
```

## Checklist

- [ ] Zero raw `new` / `delete` in application code (`std::make_unique` / `std::make_shared` used instead).
- [ ] Non-owning string/array parameters use `std::string_view` or `std::span`.
- [ ] Single-argument constructors are `explicit`.

## Common pitfalls

- **Returning `std::string_view` to a local `std::string`**: dangling reference.
- **`std::move` on a `const` object**: silently falls back to a copy.
