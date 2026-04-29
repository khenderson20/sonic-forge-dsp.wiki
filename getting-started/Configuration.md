# Configuration

## CMake Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `SONICFORGE_BUILD_TESTS` | `ON` | Build unit tests (fetches GoogleTest via CPM.cmake) |
| `SONICFORGE_BUILD_EXAMPLES` | `ON` | Build example programs |
| `SONICFORGE_BUILD_WEB` | `OFF` | Build WebAssembly AudioWorklet module (requires `emcmake cmake`) |
| `SONICFORGE_OPTIMIZE_FOR_HOST` | `OFF` | Add `-march=native` to Release builds |

## Build Types

| Type | Purpose | Flags |
|------|---------|-------|
| `Debug` (default) | Development, debugging | `-O0 -g -DDEBUG` |
| `Release` | Production, optimized | `-O3 -DNDEBUG` |
| `RelWithDebInfo` | Optimized with debug info | `-O2 -g -DNDEBUG` |
| `MinSizeRel` | Optimized for size | `-Os -DNDEBUG` |

## Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `CPM_SOURCE_CACHE` | Cache directory for CPM.cmake downloads | None |
| `CXX` | C++ compiler to use | System default |
| `CC` | C compiler to use | System default |

## Example Configurations

```bash
# Minimal library-only build
cmake -B build -DSONICFORGE_BUILD_TESTS=OFF -DSONICFORGE_BUILD_EXAMPLES=OFF

# Optimized host build
cmake -B build -DCMAKE_BUILD_TYPE=Release -DSONICFORGE_OPTIMIZE_FOR_HOST=ON
```
