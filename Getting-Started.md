# Getting Started

This guide covers everything you need to install, build, and run SonicForge DSP for the first time.

---

## Prerequisites

### Required Software

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| **C++ Compiler** | GCC 9+ or Clang 10+ | C++17 support required |
| **CMake** | 3.15+ | Build system generator |
| **Git** | Any recent version | For cloning the repository |

### Optional Software

| Requirement | Version | Notes |
|-------------|---------|-------|
| **Emscripten SDK** | 3.1.0+ | Required only for WebAssembly builds |
| **Ninja** | Any recent version | Faster incremental builds (optional) |
| **Doxygen** | Any recent version | For generating API documentation |
| **clang-format-18** | 18.x | Code formatting (enforced by CI) |
| **clang-tidy-18** | 18.x | Static analysis (enforced by CI) |

### Hardware Requirements

- Any modern CPU (x86_64, ARM64, or WebAssembly-compatible)
- Audio interface (for real-time testing; not required for offline/WAV generation)
- Minimum 100 MB disk space for build artifacts

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/khenderson20/sonic-forge-dsp.git
cd sonic-forge-dsp
```

### Step 2: Configure the Build

**Standard build (Debug, with tests):**

```bash
cmake -B build -DSONICFORGE_BUILD_TESTS=ON
```

**Release build (optimized):**

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DSONICFORGE_BUILD_TESTS=ON
```

**Ninja build (faster incremental builds):**

```bash
cmake -B build -G Ninja -DSONICFORGE_BUILD_TESTS=ON
```

**WebAssembly build (requires Emscripten):**

```bash
cd web
emcmake cmake -B build-web -DCMAKE_BUILD_TYPE=Release
cmake --build build-web
```

### Step 3: Build the Project

```bash
cmake --build build --parallel
```

### Step 4: Run Tests

```bash
ctest --test-dir build
```

Expected output: **61 tests across 11 suites, all should pass.**

For verbose output on failures:

```bash
ctest --test-dir build --output-on-failure
```

---

## Platform-Specific Instructions

### Linux

```bash
# Install dependencies (Debian/Ubuntu)
sudo apt install build-essential cmake git

# Install dependencies (Fedora)
sudo dnf install gcc-c++ cmake git

# Optional: Install clang tools for development
sudo apt install clang-format-18 clang-tidy-18
```

### macOS

```bash
# Install dependencies via Homebrew
brew install cmake llvm

# Xcode Command Line Tools (if not already installed)
xcode-select --install
```

### Windows

**Option 1: Visual Studio 2019/2022**

1. Install Visual Studio with "Desktop development with C++" workload
2. Open Developer Command Prompt
3. Run the standard build commands above

**Option 2: MSYS2**

```bash
# Install MSYS2 from https://www.msys2.org/
# In MSYS2 terminal:
pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-cmake git
```

**Option 3: vcpkg**

```bash
vcpkg install sonic-forge-dsp  # [Placeholder — check if available]
```

---

## Build Options

| CMake Option | Default | Description |
|--------------|---------|-------------|
| `SONICFORGE_BUILD_TESTS` | `ON` | Build unit tests (fetches GoogleTest via CPM.cmake) |
| `SONICFORGE_BUILD_EXAMPLES` | `ON` | Build example programs |
| `SONICFORGE_BUILD_WEB` | `OFF` | Build WebAssembly AudioWorklet module (requires `emcmake cmake`) |
| `SONICFORGE_OPTIMIZE_FOR_HOST` | `OFF` | Add `-march=native` to Release builds |

### CPM Caching

Avoid re-downloading GoogleTest on clean builds:

```bash
export CPM_SOURCE_CACHE=~/.cache/CPM
```

---

## Basic Usage

### Minimal Example

Create a file named `minimal.cpp`:

```cpp
#include <sonicforge/oscillator.hpp>
#include <iostream>

int main() {
    // Create a 440 Hz sine wave oscillator
    sonicforge::Oscillator osc(sonicforge::Waveform::SINE, 440.0F);
    osc.set_sample_rate(48000.0F);

    // Generate 256 samples
    float buffer[256];
    osc.process_block(buffer, 256);

    // Print first 10 samples
    for (int i = 0; i < 10; ++i) {
        std::cout << "Sample " << i << ": " << buffer[i] << "\n";
    }

    return 0;
}
```

**Compile and run:**

```bash
g++ -std=c++17 minimal.cpp -I include -o minimal
./minimal
```

**Expected output (first few samples of a 440 Hz sine at 48 kHz):**

```
Sample 0: 0.0583738
Sample 1: 0.116594
Sample 2: 0.174509
Sample 3: 0.231967
Sample 4: 0.288819
...
```

---

## Linking to Your Project

### Via pkg-config

```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(SONICFORGE REQUIRED IMPORTED_TARGET sonicforge)
target_link_libraries(your_target PRIVATE PkgConfig::SONICFORGE)
```

### Manual Compilation

```bash
g++ -std=c++17 your_code.cpp -I/path/to/sonic-forge-dsp/include -lsonicforge -o your_app
```

### As a Subdirectory (CMake)

```cmake
add_subdirectory(path/to/sonic-forge-dsp)
target_link_libraries(your_target PRIVATE sonicforge)
```

---

## Verification Checklist

After installation, verify your setup:

- [ ] `cmake --version` reports 3.15 or higher
- [ ] `g++ --version` or `clang++ --version` reports C++17-capable compiler
- [ ] `git clone` completes successfully
- [ ] `cmake -B build` configures without errors
- [ ] `cmake --build build --parallel` compiles without warnings
- [ ] `ctest --test-dir build` passes all 61 tests
- [ ] Basic example compiles and produces expected output

---

## Next Steps

- Explore [Usage Examples & Recipes](./Usage-Examples-and-Recipes) for practical DSP patterns
- Read [DSP Concepts & Architecture](./DSP-Concepts-and-Architecture) to understand the underlying design
- Review [API Reference](./API-Reference) for detailed module documentation
