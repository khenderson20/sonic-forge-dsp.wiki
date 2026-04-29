# A Beginner's Guide to Digital Signal Processing (DSP)

## 1. The Anatomy of a Wave
A signal's fundamental building block is a sine wave.

![Wave Basics](../images/wave_basics.png)
- **Amplitude:** The height of the wave (loudness/volume).
- **Frequency:** The speed of the wiggles (pitch).
- **Phase:** The starting position of the wave (time shift).

### Animated Phase Shift
![Phase Shift Animation](../images/phase_shift.gif)

## 2. Converting the Real World into Numbers
Computers process discrete numbers. To digitize audio, we must **Sample** and **Quantize** it.

### Step 2a: Sampling (Taking Snapshots)
![Sampling and Aliasing](../images/sampling_aliasing.png)
- **Aliasing:** An optical illusion occurring when samples are taken too slowly.
- **Nyquist-Shannon Theorem:** Sampling rate must be at least twice the highest frequency.

### Step 2b: Quantization (Rounding the Numbers)
![Quantization](../images/quantization.png)
- **Quantization:** Rounding analog values to digital "steps" (bits). Fewer bits lead to quantization noise.

## 3. The Fourier Transform: Unmixing the Smoothie
The Fourier Transform separates a complex wave into its individual frequency components (sine waves).

### Building the Smoothie (Fourier Series)
![Fourier Synthesis Animation](../images/fourier_build.gif)

### Unmixing the Smoothie (The Transform)
![Fourier Transform](../images/fourier_transform.png)
- A messy time-domain signal is converted into clear frequency "spikes".

## 4. The Magic of Filters
Filters remove specific frequency components from a signal.

![Filtering Magic](../images/filtering_magic.png)
- **Lowpass Filter:** Allows slow wiggles, blocks fast jitter (noise).

### FIR vs IIR Filters
![FIR vs IIR](../images/fir_vs_iir.png)
- **FIR (Finite Impulse Response):** Rings briefly, then goes completely silent. Stable.
- **IIR (Infinite Impulse Response):** Fades smoothly forever (like an echoing canyon).

## 5. Convolution: Simulating Environments
Convolution mathematically combines a dry signal with an Impulse Response (like a room's echo) to simulate environments.

![Convolution](../images/convolution.png)

## 6. Spectral Leakage & Windowing
![Windowing and Leakage](../images/windowing_leakage.png)
- **Spectral Leakage:** "Fake" frequencies generated when a signal chunk is cut abruptly.
- **Windowing Function:** Fades edges in and out gracefully to clean the math.

## 7. The Z-Transform: Mapping the Math
![Z-Transform](../images/z_transform.png)
- **Z-Plane:** Maps a filter's "Poles" (peaks) and "Zeros" (silence).
- **Stability Rule:** All poles (X) must be strictly inside the Unit Circle (dashed line).

## 8. The Spectrogram: Seeing Sound in 3D
![Spectrogram](../images/spectrogram.png)
- Slices audio into chunks, applying a Fourier Transform to each to show frequency changes over time (e.g., a rising chirp).

## 9. Active Noise Cancellation
![Active Noise Cancellation](../images/noise_cancellation.png)
- Generates the exact inverted (anti-noise) wave. Adding them together cancels the noise (1 + (-1) = 0).

## 10. Modulation: Piggybacking on Waves
![AM and FM Modulation](../images/am_fm.png)
- **AM (Amplitude Modulation):** Modulates the height of a carrier wave.
- **FM (Frequency Modulation):** Modulates the speed/frequency of a carrier wave.

> Note: All plots are generated using the `generate_dsp_plots.py` script.
