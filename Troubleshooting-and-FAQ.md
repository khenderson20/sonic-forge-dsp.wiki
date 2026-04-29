# Troubleshooting & FAQ

## Build Issues
- **Problem:** `CMake Error: CMake 3.15 or higher is required.`
  - **Solution:** Upgrade CMake via `sudo apt install cmake` or `brew upgrade cmake`.
- **Problem:** `Failed to download GoogleTest.`
  - **Solution:** Ensure you have internet access, or set `export CPM_SOURCE_CACHE=~/.cache/CPM` to cache downloads.
- **Problem:** `emcmake: command not found.`
  - **Solution:** Install the Emscripten SDK and run `source ./emsdk_env.sh` before building.
- **Problem:** Build fails on Windows with MSVC.
  - **Solution:** Ensure you selected "Desktop development with C++" workload in Visual Studio Installer.

## Audio Issues
- **Problem:** No Audio Output or Silence.
  - **Solution:** Ensure you are continuously calling `process_block()` in your audio callback. Verify parameters (e.g. `set_frequency` > 0).
- **Problem:** Clicks, Pops, or Zipper Noise.
  - **Solution:** You are changing parameters abruptly. Use `SmoothedValue` to ramp parameter changes.
- **Problem:** Aliasing Artifacts at High Frequencies.
  - **Solution:** Only Saw and Square waveforms have PolyBLEP anti-aliasing. If using Waveshapers heavily, oversampling (running the chain at 2x or 4x sample rate) is required.
- **Problem:** Delay Line Feedback Oscillation / Blowup.
  - **Solution:** Ensure feedback amount is strictly `< 1.0` (e.g., `set_feedback(0.9f)`).

## FAQ
- **Is this suitable for production?** Yes, the core DSP is rigorously tested and memory-safe.
- **Commercial projects?** Yes, it is MIT Licensed.
- **Why no ADSR envelopes?** Envelopes are highly application-specific. The library provides the tools to build them.
- **Why no node graph?** A graph adds overhead. Manual chaining provides maximum performance and control.
- **Custom wavetables?** Not supported currently. The built-in oscillator uses algorithmic generation and a fixed sine LUT.
- **JUCE compatibility?** Yes, perfectly compatible. Call `process_block` inside your JUCE `processBlock()`.
- **AudioWorklet?** Yes, compile to WebAssembly using Emscripten.
