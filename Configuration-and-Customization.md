# Configuration & Customization

This page documents build options, CMake configuration, and how to integrate SonicForge DSP into your projects.

---

## CMake Build Options

### Standard Options

| Option | Default | Description |
|--------|---------|-------------|
| `SONICFORGE_BUILD_TESTS` | `ON` | Build unit tests (fetches GoogleTest via CPM.cmake) |
| `SONICFORGE_BUILD_EXAMPLES` | `ON` | Build example programs |
| `SONICFORGE_BUILD_WEB` | `OFF` | Build WebAssembly AudioWorklet module (requires `emcmake cmake`) |
| `SONICFORGE_OPTIMIZE_FOR_HOST` | `OFF` | Add `-march=native` to Release builds |

### Usage

```bash
# Default build (tests + examples enabled)
cmake -B build

# Minimal build (library only)
cmake -B build -DSONICFORGE_BUILD_TESTS=OFF -DSONICFORGE_BUILD_EXAMPLES=OFF

# Full build with host optimization
cmake -B build -DCMAKE_BUILD_TYPE=Release -DSONICFORGE_OPTIMIZE_FOR_HOST=ON

# WebAssembly build
cd web && emcmake cmake -B build-web -DCMAKE_BUILD_TYPE=Release
```

---

## Build Types

| Type | Purpose | Flags |
|------|---------|-------|
| `Debug` (default) | Development, debugging | `-O0 -g -DDEBUG` |
| `Release` | Production, optimized | `-O3 -DNDEBUG` |
| `RelWithDebInfo` | Optimized with debug info | `-O2 -g -DNDEBUG` |
| `MinSizeRel` | Optimized for size | `-Os -DNDEBUG` |

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
```

---

## WebAssembly Build

### Requirements

- Emscripten SDK 3.1.0+
- Node.js (for serving the demo)

### Build Steps

```bash
# 1. Install Emscripten (if not already installed)
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh

# 2. Build WebAssembly module
cd /path/to/sonic-forge-dsp/web
emcmake cmake -B build-web -DCMAKE_BUILD_TYPE=Release
cmake --build build-web

# 3. Output is placed in web/public/sonicforge.wasm
```

### AudioWorklet Integration

The `web/src/sonicforge_worklet.cpp` file provides a C bridge for the AudioWorklet API:

```cpp
// C bridge for AudioWorklet — exposes process() to JavaScript
extern "C" {
    // Process function called by AudioWorkletProcessor
    void sonicforge_process(float* input, float* output, int num_samples) {
        // ... DSP processing ...
    }
}
```

### Serving the Demo

```bash
cd web/public
python -m http.server 8080
# Open http://localhost:8080 in browser
```

---

## Linking to Your Project

### Option 1: Install System-Wide

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
sudo cmake --install build
```

Then in your CMakeLists.txt:

```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(SONICFORGE REQUIRED IMPORTED_TARGET sonicforge)
target_link_libraries(your_target PRIVATE PkgConfig::SONICFORGE)
```

### Option 2: Subdirectory (CMake FetchContent or add_subdirectory)

```cmake
# Option A: add_subdirectory
add_subdirectory(path/to/sonic-forge-dsp)
target_link_libraries(your_target PRIVATE sonicforge)

# Option B: FetchContent
include(FetchContent)
FetchContent_Declare(
    sonicforge
    GIT_REPOSITORY https://github.com/khenderson20/sonic-forge-dsp.git
    GIT_TAG main
)
FetchContent_MakeAvailable(sonicforge)
target_link_libraries(your_target PRIVATE sonicforge)
```

### Option 3: Manual Compilation

```bash
g++ -std=c++17 your_code.cpp \
    -I/path/to/sonic-forge-dsp/include \
    -L/path/to/sonic-forge-dsp/build \
    -lsonicforge \
    -o your_app
```

---

## CPM Caching

CPM.cmake fetches GoogleTest for tests. To avoid re-downloading on clean builds:

```bash
export CPM_SOURCE_CACHE=~/.cache/CPM
```

Add this to your `~/.bashrc` or `~/.zshrc` for persistence.

---

## Code Quality Tools

### clang-format

The project enforces consistent code style:

- **ColumnLimit:** 100
- **Indent:** 4 spaces
- **Configuration file:** `.clang-format`

```bash
# Run clang-format
clang-format-18 -i src/*.cpp include/sonicforge/*.hpp
```

### clang-tidy

Static analysis with `--warnings-as-errors='*'`:

```bash
# Generate compile_commands.json
cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DSONICFORGE_BUILD_TESTS=ON

# Run clang-tidy
clang-tidy --warnings-as-errors='*' -p build \
    src/oscillator.cpp \
    src/state_variable_filter.cpp \
    src/delayline.cpp \
    tests/oscillator_test.cpp \
    tests/new_modules_test.cpp
```

### Pre-commit Hooks

Install hooks to run formatting and linting automatically:

```bash
bash scripts/install-hooks.sh
```

Hooks run on every commit:
- clang-format-18
- clang-tidy-18
- Test compilation check

---

## Creating Custom DSP Modules

SonicForge DSP modules are standalone and do not require registration or plugin interfaces. To create a custom module:

### Step 1: Create Header File

```cpp
// include/sonicforge/my_module.hpp
#ifndef SONICFORGE_MY_MODULE_HPP
#define SONICFORGE_MY_MODULE_HPP

#include <cstddef>

namespace sonicforge {

class MyModule {
public:
    explicit MyModule(float sample_rate = 48000.0F) noexcept;

    [[nodiscard]] float process(float in) noexcept;
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    void set_parameter(float value) noexcept;
    [[nodiscard]] float get_parameter() const noexcept;

private:
    float sample_rate_;
    float parameter_;
    float state_;
};

}  // namespace sonicforge

#endif  // SONICFORGE_MY_MODULE_HPP
```

### Step 2: Create Implementation File

```cpp
// src/my_module.cpp
#include <sonicforge/my_module.hpp>

namespace sonicforge {

MyModule::MyModule(float sample_rate) noexcept
    : sample_rate_(sample_rate), parameter_(0.0F), state_(0.0F) {}

float MyModule::process(float in) noexcept {
    // Your DSP algorithm here
    return in * parameter_;
}

void MyModule::process_block(float* buffer, std::size_t num_samples) noexcept {
    if (!buffer || num_samples == 0) return;
    for (std::size_t i = 0; i < num_samples; ++i) {
        buffer[i] = process(buffer[i]);
    }
}

void MyModule::set_parameter(float value) noexcept { parameter_ = value; }
float MyModule::get_parameter() const noexcept { return parameter_; }

}  // namespace sonicforge
```

### Step 3: Add to CMakeLists.txt

```cmake
# Add your source file to the library
target_sources(sonicforge PRIVATE src/my_module.cpp)
```

### Step 4: Write Tests

```cpp
// tests/my_module_test.cpp
#include <sonicforge/my_module.hpp>
#include <gtest/gtest.h>

TEST(MyModuleTest, Construction) {
    sonicforge::MyModule module{48000.0F};
    EXPECT_FLOAT_EQ(module.get_parameter(), 0.0F);
}

TEST(MyModuleTest, Process) {
    sonicforge::MyModule module{48000.0F};
    module.set_parameter(0.5F);
    EXPECT_FLOAT_EQ(module.process(1.0F), 0.5F);
}
```

---

## Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `CPM_SOURCE_CACHE` | Cache directory for CPM.cmake downloads | None (downloads each time) |
| `CXX` | C++ compiler to use | System default |
| `CC` | C compiler to use | System default |

```bash
# Use specific compiler
export CXX=clang++-18
export CC=clang-18

# Cache CPM downloads
export CPM_SOURCE_CACHE=~/.cache/CPM
```

---

[Placeholder: Add custom environment configuration files or .env templates here if applicable]
