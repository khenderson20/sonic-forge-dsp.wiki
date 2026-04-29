# Installation

## Prerequisites

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| **C++ Compiler** | GCC 9+ or Clang 10+ | C++17 support required |
| **CMake** | 3.15+ | Build system generator |
| **Git** | Any recent version | For cloning the repository |

Optional: Emscripten SDK (3.1.0+) for WebAssembly, Ninja for faster builds.

## Setup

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

## Platform-Specific Commands

### Linux
```bash
# Debian/Ubuntu
sudo apt install build-essential cmake git
```

### macOS
```bash
brew install cmake llvm
```

### Windows (MSYS2)
```bash
pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-cmake git
```

## Linking to Your Project

### As a Subdirectory (CMake)

```cmake
add_subdirectory(path/to/sonic-forge-dsp)
target_link_libraries(your_target PRIVATE sonicforge)
```
