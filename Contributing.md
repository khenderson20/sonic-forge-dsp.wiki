# Contributing

Thank you for your interest in contributing to SonicForge DSP! This page outlines the process and guidelines for contributing.

---

## Reporting Issues

### Bug Reports

Before submitting a bug report:

1. Search existing issues to avoid duplicates
2. Verify the issue occurs on the latest `main` branch
3. Gather the following information:
   - Compiler version (`g++ --version` or `clang++ --version`)
   - CMake version (`cmake --version`)
   - Operating system and version
   - Build type (Debug, Release)
   - Full error output or stack trace

**Submit at:** [https://github.com/khenderson20/sonic-forge-dsp/issues](https://github.com/khenderson20/sonic-forge-dsp/issues)

### Feature Requests

When requesting a feature:

1. Describe the use case clearly
2. Explain why existing functionality is insufficient
3. Suggest an implementation approach if possible
4. Indicate whether you're willing to implement it yourself

---

## Pull Request Process

### Step 1: Fork and Clone

```bash
git clone https://github.com/YOUR_USERNAME/sonic-forge-dsp.git
cd sonic-forge-dsp
git remote add upstream https://github.com/khenderson20/sonic-forge-dsp.git
```

### Step 2: Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### Step 3: Install Pre-commit Hooks

```bash
bash scripts/install-hooks.sh
```

This ensures your code passes formatting and static analysis checks on every commit.

### Step 4: Write Code

Follow these guidelines:

- **Language:** Modern C++17
- **Audio path:** Zero heap allocation in `process()` and `process_block()`
- **Thread safety:** Use `std::atomic` for parameters that may be modified from non-audio threads
- **Naming:** Follow existing conventions (e.g., `snake_case` for methods and variables, `PascalCase` for classes)
- **Headers:** Use include guards (`#ifndef`/`#define`/`#endif`)

### Step 5: Write Tests

All new functionality must include unit tests:

- Tests go in `tests/` directory
- Use GoogleTest framework
- Follow existing test naming conventions (`TEST(SuiteName, TestName)`)
- Cover edge cases and error conditions

```cpp
#include <sonicforge/your_module.hpp>
#include <gtest/gtest.h>

TEST(YourModuleTest, Construction) {
    sonicforge::YourModule module{48000.0F};
    // Test initial state
}

TEST(YourModuleTest, Processing) {
    sonicforge::YourModule module{48000.0F};
    float buffer[256];
    module.process_block(buffer, 256);
    // Test output
}
```

### Step 6: Document APIs

All public APIs must include Doxygen comments:

```cpp
/**
 * @brief Brief description of the function
 *
 * Longer description if needed. Explain design decisions,
 * trade-offs, or usage examples.
 *
 * @param param Description of parameter
 * @return Description of return value
 *
 * @note Important notes or caveats
 * @warning Thread safety concerns
 */
[[nodiscard]] float process(float param) noexcept;
```

### Step 7: Verify Everything Passes

```bash
# Build with tests
cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DSONICFORGE_BUILD_TESTS=ON
cmake --build build --parallel

# Run all tests
ctest --test-dir build --output-on-failure

# Run clang-tidy
clang-tidy --warnings-as-errors='*' -p build \
    src/your_module.cpp \
    tests/your_module_test.cpp
```

### Step 8: Submit Pull Request

1. Push your branch to your fork:

```bash
git push origin feature/your-feature-name
```

2. Create a PR at: [https://github.com/khenderson20/sonic-forge-dsp/pulls](https://github.com/khenderson20/sonic-forge-dsp/pulls)

3. In the PR description, include:
   - Summary of changes
   - Motivation / use case
   - Testing performed
   - Any breaking changes

---

## Coding Style

### clang-format

The project uses `.clang-format` with these key settings:

- **ColumnLimit:** 100
- **Indent:** 4 spaces
- **BasedOnStyle:** [LLVM or specific base]

Format your code:

```bash
clang-format-18 -i src/your_module.cpp include/sonicforge/your_module.hpp
```

### clang-tidy

Static analysis is enforced with `--warnings-as-errors='*'`:

```bash
clang-tidy --warnings-as-errors='*' -p build src/*.cpp tests/*.cpp
```

Enabled checks cover:
- `bugprone-*` — Bug-prone patterns
- `modernize-*` — Modern C++ practices
- `performance-*` — Performance issues
- `readability-*` — Code readability

### Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Classes | `PascalCase` | `StateVariableFilter` |
| Enumerations | `PascalCase` | `Waveform`, `FilterMode` |
| Enum values | `PascalCase` | `Lowpass`, `SINE` |
| Methods | `snake_case` | `process_block`, `set_cutoff_hz` |
| Member variables | `snake_case_` with trailing underscore | `cutoff_hz_`, `sample_rate_` |
| Parameters | `snake_case` | `num_samples`, `frequency` |
| Constants | `UPPER_SNAKE_CASE` | `TWO_PI` |

---

## Testing Requirements

### Unit Tests

Every module must have a test suite covering:

1. **Construction** — Default and custom parameters
2. **Processing** — Sample and block processing
3. **Parameter setters/getters** — Range, edge cases
4. **Reset** — State clearing
5. **Thread safety** — Atomic parameter access (where applicable)

### Integration Tests

The project includes at least one integration test verifying full signal chain processing:

```
oscillator → filter → waveshaper → delay
```

### Running Tests

```bash
# All tests
ctest --test-dir build

# Verbose output
ctest --test-dir build --output-on-failure

# Specific test suite
ctest --test-dir build -R Oscillator
```

---

## Development Environment Setup

### Recommended Tools

- **Editor:** VS Code, CLion, or Vim/Neovim with C++ plugins
- **Build:** CMake with Ninja generator (faster incremental builds)
- **Debugging:** GDB or LLDB
- **Profiling:** perf, Valgrind, or Instruments (macOS)

### VS Code Configuration

```json
{
    "C_Cpp.default.cppStandard": "c++17",
    "C_Cpp.default.compilerPath": "/usr/bin/clang++-18",
    "cmake.buildDirectory": "${workspaceFolder}/build",
    "cmake.generator": "Ninja"
}
```

### Quick Start Script

```bash
#!/bin/bash
# dev_setup.sh — Quick development environment setup

set -e

# Install dependencies (Ubuntu/Debian)
sudo apt update
sudo apt install -y build-essential cmake git clang-format-18 clang-tidy-18 ninja-build doxygen

# Clone and build
git clone https://github.com/khenderson20/sonic-forge-dsp.git
cd sonic-forge-dsp
bash scripts/install-hooks.sh

# Build with all options
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug \
    -DSONICFORGE_BUILD_TESTS=ON \
    -DSONICFORGE_BUILD_EXAMPLES=ON \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON

cmake --build build --parallel

# Run tests
ctest --test-dir build
```

---

## Code of Conduct

- Be respectful and constructive in all interactions
- Focus on the code, not the person
- Explain the "why" behind your suggestions
- Welcome newcomers and help them get started

---

## License

By contributing, you agree that your contributions will be licensed under the project's MIT License.

---

## Links

- **Repository:** [https://github.com/khenderson20/sonic-forge-dsp](https://github.com/khenderson20/sonic-forge-dsp)
- **Issues:** [https://github.com/khenderson20/sonic-forge-dsp/issues](https://github.com/khenderson20/sonic-forge-dsp/issues)
- **Pull Requests:** [https://github.com/khenderson20/sonic-forge-dsp/pulls](https://github.com/khenderson20/sonic-forge-dsp/pulls)
- **Actions (CI):** [https://github.com/khenderson20/sonic-forge-dsp/actions](https://github.com/khenderson20/sonic-forge-dsp/actions)
