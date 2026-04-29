# Troubleshooting & FAQ

This page lists common issues, errors, and frequently asked questions about SonicForge DSP.

---

## Build Issues

### CMake Version Too Old

**Error:**

```
CMake Error at CMakeLists.txt:1 (cmake_minimum_required):
  CMake 3.15 or higher is required.  You are running version 3.14.
```

**Solution:**

Upgrade CMake to version 3.15 or higher:

```bash
# Ubuntu/Debian
sudo apt update && sudo apt install cmake

# macOS (Homebrew)
brew upgrade cmake

# Or download from https://cmake.org/download/
```

---

### GoogleTest Download Failure

**Error:**

```
CPM: GoogleTest download failed.
```

**Solution:**

1. Check your internet connection
2. Set CPM cache to avoid re-downloading:

```bash
export CPM_SOURCE_CACHE=~/.cache/CPM
```

3. Manually pre-fetch GoogleTest:

```bash
cmake -B build -DSONICFORGE_BUILD_TESTS=ON
```

---

### Emscripten Not Found

**Error:**

```
emcmake: command not found
```

**Solution:**

Install and activate the Emscripten SDK:

```bash
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh
```

Add to your shell profile:

```bash
echo 'source /path/to/emsdk/emsdk_env.sh' >> ~/.bashrc
```

---

### clang-format / clang-tidy Not Found

**Error:**

```
clang-format-18: command not found
```

**Solution:**

```bash
# Ubuntu/Debian
sudo apt install clang-format-18 clang-tidy-18

# macOS (Homebrew)
brew install llvm@18

# Or disable pre-commit hooks temporarily
rm .git/hooks/pre-commit
```

---

### Build Fails on Windows with MSVC

**Error:**

```
error C2039: 'memory_order_relaxed': is not a member of 'std'
```

**Solution:**

Ensure you are using Visual Studio 2019 or later with C++17 support:

1. Open Visual Studio Installer
2. Modify your installation
3. Ensure "MSVC v142 - VS 2019 C++ x64/x86 build tools" or later is selected
4. In your project, set the C++ language standard to C++17:

```cmake
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
```

---

## Runtime Issues

### No Audio Output

**Problem:** Library compiles but produces no sound.

**Possible Causes:**

1. **Sample rate mismatch:** Ensure all modules use the same sample rate:

```cpp
constexpr float sample_rate = 48000.0F;
osc.set_sample_rate(sample_rate);
filter.set_sample_rate(sample_rate);
```

2. **Buffer not initialized:** Make sure you're calling `process()` or `process_block()` before reading the buffer.

3. **Output range:** All oscillator outputs are in [-1.0, 1.0]. If your audio system expects a different range, scale accordingly.

---

### Clicks and Pops

**Problem:** Audible clicks when changing parameters.

**Solution:** Use `SmoothedValue` to ramp parameters smoothly:

```cpp
// Bad — instant change causes click
filter.set_cutoff_hz(4000.0F);

// Good — smooth ramp
sonicforge::SmoothedValue<sonicforge::SmoothingMode::Linear> cutoff;
cutoff.reset(1000.0F, 48000.0F);
cutoff.set_ramp_duration(0.02F);  // 20 ms
cutoff.set_target(4000.0F);

for (int i = 0; i < 256; ++i) {
    filter.set_cutoff_hz(cutoff.process());
    buffer[i] = filter.process(buffer[i]);
}
```

---

### Aliasing Artifacts

**Problem:** Harsh, metallic sound at high frequencies.

**Cause:** Sawtooth and square waves without anti-aliasing produce harmonics above Nyquist.

**Solution:** SonicForge's `Oscillator` uses PolyBLEP anti-aliasing by default for saw and square waves. If you're seeing aliasing:

1. Verify you're using the library's oscillator, not a naive implementation
2. Ensure your sample rate is at least 2× the highest frequency you intend to generate
3. Consider using a higher sample rate (e.g., 96 kHz instead of 48 kHz)

---

### Delay Line Feedback Oscillation

**Problem:** Delay output grows infinitely or produces NaN.

**Cause:** Feedback value of 1.0 or greater creates infinite feedback loop.

**Solution:** Keep feedback strictly less than 1.0:

```cpp
// Bad — will oscillate
delay.set_feedback(1.0F);

// Good — decaying echo
delay.set_feedback(0.7F);
```

---

## Test Failures

### Tests Fail on CI but Pass Locally

**Possible Causes:**

1. **Floating-point precision differences** across compilers/platforms. Tests use `EXPECT_NEAR` where appropriate, but some may be strict.

2. **Different standard library implementations.** libc++ (clang) vs libstdc++ (gcc) may produce slightly different results.

**Solution:** Run tests locally with the same compiler and flags as CI:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug -DSONICFORGE_BUILD_TESTS=ON
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

---

## Performance Issues

### High CPU Usage

**Problem:** DSP processing uses more CPU than expected.

**Possible Solutions:**

1. **Enable Release build optimizations:**

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
```

2. **Enable host-specific optimizations:**

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DSONICFORGE_OPTIMIZE_FOR_HOST=ON
```

3. **Use `process_block()` instead of `process()`:** Block processing resolves waveform dispatch once before the loop, avoiding per-sample overhead.

4. **Choose the right delay interpolation:** `None` is fastest, `Lagrange3rd` is most expensive. Use the simplest interpolation that meets your quality requirements.

---

### Memory Usage

**Problem:** High memory consumption from delay lines.

**Solution:** Size your delay buffers appropriately:

```cpp
// 1 second at 48 kHz = 48,000 samples × 4 bytes = 192 KB
sonicforge::DelayLine<sonicforge::DelayInterpolation::Linear> delay{48000};

// For shorter delays, use smaller buffers
sonicforge::DelayLine<sonicforge::DelayInterpolation::Linear> chorus{4800};  // 100 ms max
```

---

## FAQ

### Q: Is this library suitable for production use?

**A:** Yes. SonicForge DSP is designed for real-time audio with zero allocation in the audio path, thread-safe parameter access, and deterministic execution. It includes 61 unit tests covering all modules.

---

### Q: Can I use this in commercial projects?

**A:** Yes. SonicForge DSP is licensed under the MIT License, which allows commercial use, modification, and distribution with minimal restrictions. See [License & Attribution](./License-and-Attribution) for details.

---

### Q: Why doesn't this library include ADSR envelopes?

**A:** Envelope generators are highly application-specific (linear, exponential, logarithmic curves, stage behaviors). SonicForge provides the building blocks (`SmoothedValue`, `Oscillator`, `Waveshaper`) and lets users implement their own envelope generators suited to their needs.

---

### Q: Why no node graph or `connect()` system?

**A:** Users have varying routing requirements (serial, parallel, feedback, sidechain). A built-in graph adds overhead and complexity. Manual chaining gives full control over buffer management and scheduling.

---

### Q: Can I load custom wavetables?

**A:** No. SonicForge generates waveforms algorithmically (LUT for sine, PolyBLEP for saw/square). There is no wavetable loading capability. If you need wavetable synthesis, consider a different library or implement wavetable loading on top of SonicForge's infrastructure.

---

### Q: What sample rates are supported?

**A:** Any positive sample rate is supported. Common rates include 44100, 48000, 88200, and 96000 Hz. The filter and oscillator adapt to the sample rate automatically.

---

### Q: Is this library compatible with JUCE?

**A:** Yes. You can include SonicForge headers in a JUCE project and use the modules within your `AudioProcessor` or `SynthesiserVoice` classes. No conflicts with JUCE's audio infrastructure.

---

### Q: How do I generate API documentation?

**A:** Run Doxygen:

```bash
doxygen Doxyfile
```

Output will be available in `docs/html/index.html`.

---

### Q: Can I use this in a Web Audio AudioWorklet?

**A:** Yes. Build the WebAssembly module:

```bash
cd web
emcmake cmake -B build-web -DCMAKE_BUILD_TYPE=Release
cmake --build build-web
```

The output `sonicforge.wasm` in `web/public/` is ready for use with the AudioWorklet API.

---

### Q: Why does the library use `std::atomic` with `memory_order_relaxed`?

**A:** `memory_order_relaxed` provides atomicity without ordering guarantees, which is sufficient for parameter modulation in real-time audio. The audio thread reads parameters, and the control thread writes them — no ordering dependencies with other memory operations are needed. This minimizes overhead while ensuring thread safety.

---

### Q: How do I report a bug or request a feature?

**A:** Use the GitHub Issues page: [https://github.com/khenderson20/sonic-forge-dsp/issues](https://github.com/khenderson20/sonic-forge-dsp/issues)

See [Contributing](./Contributing) for detailed guidelines.
