import numpy as np
import matplotlib.pyplot as plt
import scipy.signal as signal
import os

# Ensure output directory exists
os.makedirs('images', exist_ok=True)

def save_plot(filename):
    plt.tight_layout()
    plt.savefig(f'images/{filename}', transparent=True, dpi=300)
    plt.close()

# --- OLD PLOTS (Re-run just in case) ---
# 1. Sampling and Aliasing
t_cont = np.linspace(0, 1, 1000)
f_s = 10; t_samp = np.arange(0, 1, 1/f_s); f1 = 2; f2 = 8
y_cont1 = np.sin(2 * np.pi * f1 * t_cont)
y_cont2 = np.sin(2 * np.pi * f2 * t_cont)
y_samp = np.sin(2 * np.pi * f1 * t_samp)
plt.figure(figsize=(8, 4))
plt.plot(t_cont, y_cont1, label=f'{f1} Hz Signal', alpha=0.7)
plt.plot(t_cont, y_cont2, '--', label=f'{f2} Hz Alias', alpha=0.7)
plt.stem(t_samp, y_samp, linefmt='r-', markerfmt='ro', basefmt='k-', label='Samples')
plt.title('Sampling: Taking Snapshots of a Wave')
plt.xlabel('Time (seconds)')
plt.ylabel('Height (Amplitude)')
plt.legend()
plt.grid(True, alpha=0.3)
save_plot('sampling_aliasing.png')

# 2. Fourier Transform
t = np.linspace(0, 1, 500, endpoint=False)
sig = np.sin(2 * np.pi * 10 * t) + 0.5 * np.sin(2 * np.pi * 20 * t)
freqs = np.fft.rfftfreq(len(sig), d=t[1]-t[0])
fft_mag = np.abs(np.fft.rfft(sig))
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
ax1.plot(t, sig)
ax1.set_title('The Smoothie (Mixed Signal in Time)')
ax1.set_xlabel('Time')
ax1.grid(True, alpha=0.3)
ax2.plot(freqs, fft_mag)
ax2.set_title('The Recipe (Ingredients by Frequency)')
ax2.set_xlabel('Frequency (Hz)')
ax2.set_xlim(0, 50)
ax2.grid(True, alpha=0.3)
save_plot('fourier_transform.png')

# 3. Convolution
x = np.ones(50); h = np.exp(-0.1 * np.arange(50)); y = np.convolve(x, h)
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(8, 8))
ax1.plot(x); ax1.set_title('Original Sound (Input)'); ax1.grid(True, alpha=0.3)
ax2.plot(h); ax2.set_title('Room Echo (Impulse Response)'); ax2.grid(True, alpha=0.3)
ax3.plot(y); ax3.set_title('What You Hear (Convolved Output)'); ax3.grid(True, alpha=0.3)
save_plot('convolution.png')

# 4. FIR vs IIR Filters
b_fir = np.ones(10)/10; a_fir = [1]; b_iir, a_iir = signal.butter(4, 0.2)
impulse = np.zeros(50); impulse[0] = 1
imp_fir = signal.lfilter(b_fir, a_fir, impulse)
imp_iir = signal.lfilter(b_iir, a_iir, impulse)
plt.figure(figsize=(8, 4))
plt.stem(np.arange(50), imp_fir, linefmt='b-', markerfmt='bo', label='FIR (Stops completely)')
plt.stem(np.arange(50), imp_iir, linefmt='r-', markerfmt='rx', label='IIR (Fades away slowly)')
plt.title('How Filters React to a Sudden Snap (Impulse)')
plt.legend(); plt.grid(True, alpha=0.3)
save_plot('fir_vs_iir.png')

# 5. Windowing Functions
N = 64; w_rect = np.ones(N); w_hann = np.hanning(N)
W_rect = np.abs(np.fft.fftshift(np.fft.fft(w_rect, 1024)))
W_hann = np.abs(np.fft.fftshift(np.fft.fft(w_hann, 1024)))
freqs_w = np.linspace(-0.5, 0.5, 1024)
plt.figure(figsize=(8, 4))
plt.plot(freqs_w, 20 * np.log10(W_rect / np.max(W_rect) + 1e-10), label='Hard Cut (Messy Leakage)')
plt.plot(freqs_w, 20 * np.log10(W_hann / np.max(W_hann) + 1e-10), label='Smooth Fade (Clean)')
plt.title('Spectral Leakage: Why We Fade Signals In and Out')
plt.ylim(-80, 5); plt.legend(); plt.grid(True, alpha=0.3)
save_plot('windowing_leakage.png')

# 6. Z-Transform
zeros, poles, _ = signal.tf2zpk(b_iir, a_iir)
plt.figure(figsize=(6, 6)); ax = plt.subplot(111)
ax.add_patch(plt.Circle((0, 0), 1, color='black', fill=False, linestyle='--'))
plt.plot(np.real(zeros), np.imag(zeros), 'o', markersize=10, label='Zeros (Dips)')
plt.plot(np.real(poles), np.imag(poles), 'x', markersize=10, label='Poles (Peaks)')
plt.title('The Z-Plane: A Map of the Filter')
plt.axhline(0, color='black', lw=1); plt.axvline(0, color='black', lw=1)
plt.xlim(-1.5, 1.5); plt.ylim(-1.5, 1.5); plt.grid(True, alpha=0.3); plt.legend()
save_plot('z_transform.png')

# --- NEW BEGINNER-FRIENDLY PLOTS ---

# 7. Wave Basics (Amplitude, Frequency, Phase)
t = np.linspace(0, 2, 500)
base = np.sin(2 * np.pi * 1 * t)
high_amp = 2 * np.sin(2 * np.pi * 1 * t)
high_freq = np.sin(2 * np.pi * 3 * t)
phase_shift = np.sin(2 * np.pi * 1 * t + np.pi/2)

fig, axs = plt.subplots(3, 1, figsize=(8, 8))
axs[0].plot(t, base, label='Normal Wave (1Hz, Amp 1)', color='gray', linestyle='--')
axs[0].plot(t, high_amp, label='Louder Wave (Amp 2)', color='blue')
axs[0].set_title('Amplitude: How "Loud" or "Tall" the Wave Is')
axs[0].legend(loc='upper right')

axs[1].plot(t, base, label='Normal Wave (1Hz)', color='gray', linestyle='--')
axs[1].plot(t, high_freq, label='Faster Wave (3Hz)', color='red')
axs[1].set_title('Frequency: How "Fast" the Wave Wiggles')
axs[1].legend(loc='upper right')

axs[2].plot(t, base, label='Normal Wave', color='gray', linestyle='--')
axs[2].plot(t, phase_shift, label='Shifted Wave (Phase)', color='green')
axs[2].set_title('Phase: Where the Wave Starts')
axs[2].legend(loc='upper right')
plt.tight_layout()
save_plot('wave_basics.png')

# 8. Quantization (Continuous vs Discrete Amplitude)
t = np.linspace(0, 1, 200)
analog = np.sin(2 * np.pi * 2 * t)
bits = 3
levels = 2**bits
quantized = np.round(analog * (levels/2)) / (levels/2)

plt.figure(figsize=(8, 4))
plt.plot(t, analog, label='Smooth Analog Signal (Real World)', color='gray', alpha=0.5, linewidth=4)
plt.step(t, quantized, label='Staircase Digital Signal (Inside the Computer)', color='purple', where='mid')
plt.title('Quantization: Rounding Values to Fit in the Computer')
plt.xlabel('Time')
plt.ylabel('Voltage / Value')
plt.legend()
plt.grid(True, alpha=0.3)
save_plot('quantization.png')

# 9. Building a Square Wave (Fourier Series)
t = np.linspace(0, 2, 500)
f1 = np.sin(2 * np.pi * 1 * t)
f3 = (1/3) * np.sin(2 * np.pi * 3 * t)
f5 = (1/5) * np.sin(2 * np.pi * 5 * t)
sum_wave = f1 + f3 + f5

plt.figure(figsize=(8, 5))
plt.plot(t, f1, label='1st Ingredient (Main Wave)', alpha=0.5)
plt.plot(t, f3, label='2nd Ingredient (Fast & Small)', alpha=0.5)
plt.plot(t, f5, label='3rd Ingredient (Faster & Smaller)', alpha=0.5)
plt.plot(t, sum_wave, label='Mixed Together (Starts to look like a box)', color='black', linewidth=2)
plt.title('Fourier Series: Building Complex Sounds from Simple Waves')
plt.legend(loc='lower right')
plt.grid(True, alpha=0.3)
save_plot('fourier_synthesis.png')

# 10. The Magic of Filtering
t = np.linspace(0, 1, 500)
clean = np.sin(2 * np.pi * 3 * t)
noise = 0.5 * np.random.randn(len(t))
noisy_signal = clean + noise

# Apply a lowpass filter
b, a = signal.butter(3, 0.1)
filtered_signal = signal.filtfilt(b, a, noisy_signal)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
ax1.plot(t, noisy_signal, color='red', alpha=0.7)
ax1.plot(t, clean, color='black', linestyle='--', label='Hidden Clean Signal')
ax1.set_title('Before Filtering: Signal Buried in Noise')
ax1.legend()

ax2.plot(t, filtered_signal, color='blue')
ax2.plot(t, clean, color='black', linestyle='--', label='Original Clean Signal')
ax2.set_title('After Filtering: The Noise is Cleaned Up!')
ax2.legend()
plt.tight_layout()
save_plot('filtering_magic.png')
