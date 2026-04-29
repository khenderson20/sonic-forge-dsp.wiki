import json
import re

with open('Mathematics.md', 'r') as f:
    md = f.read()

with open('plots_b64.json', 'r') as f:
    plots = json.load(f)

# Insert Sampling Plot
sampling_str = f"""

![Sampling and Aliasing]({plots['sampling']})

*Figure 1: Continuous signals vs discrete samples. A 2 Hz signal sampled at 10 Hz is accurately represented, whereas an 8 Hz signal aliases to 2 Hz [10].*

```python
# Code to generate Figure 1
import numpy as np
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(8, 4))
t_cont = np.linspace(0, 1, 1000)
f_s = 10
t_samp = np.arange(0, 1, 1/f_s)
f1 = 2
f2 = 8 # Aliased
plt.plot(t_cont, np.sin(2 * np.pi * f1 * t_cont), label=f'{{f1}} Hz Signal', alpha=0.7)
plt.plot(t_cont, np.sin(2 * np.pi * f2 * t_cont), '--', label=f'{{f2}} Hz Alias', alpha=0.7)
plt.stem(t_samp, np.sin(2 * np.pi * f1 * t_samp), linefmt='r-', markerfmt='ro', basefmt='k-', label='Samples')
plt.title('Sampling and Aliasing')
plt.xlabel('Time (s)')
plt.ylabel('Amplitude')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()
```
"""
if "Figure 1:" not in md:
    md = md.replace('representable without aliasing [10].', 'representable without aliasing [10].' + sampling_str)

# Insert DFT Plot
dft_str = f"""

![Discrete Fourier Transform]({plots['dft']})

*Figure 2: A composite time-domain signal and its magnitude spectrum revealing the 10 Hz and 20 Hz frequency components [7].*

```python
# Code to generate Figure 2
import numpy as np
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
t = np.linspace(0, 1, 500, endpoint=False)
sig = np.sin(2 * np.pi * 10 * t) + 0.5 * np.sin(2 * np.pi * 20 * t)
freqs = np.fft.rfftfreq(len(sig), d=t[1]-t[0])
fft_mag = np.abs(np.fft.rfft(sig)) * 2 / len(sig)
ax1.plot(t, sig)
ax1.set_title('Time Domain Signal')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Amplitude')
ax1.grid(True, alpha=0.3)
ax2.plot(freqs, fft_mag)
ax2.set_title('Magnitude Spectrum (DFT)')
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('Magnitude')
ax2.set_xlim(0, 50)
ax2.grid(True, alpha=0.3)
plt.show()
```
"""
if "Figure 2:" not in md:
    # Look for "suppression in SonicForge's waveforms."
    md = md.replace("aliasing suppression in SonicForge's waveforms.", "aliasing suppression in SonicForge's waveforms." + dft_str)

# Insert SVF Plot
svf_str = f"""

![SVF Frequency Responses]({plots['svf']})

*Figure 3: Frequency responses of the SVF filter modes (Lowpass, Highpass, Bandpass, Notch) generated via trapezoidal discretisation and frequency prewarping [1, 2].*

```python
# Code to generate Figure 3
import numpy as np
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(8, 5))
f_c = 1000.0
f_s = 48000.0
res = 0.5
R = 2.0 * (1.0 - res)
g = np.tan(np.pi * f_c / f_s)
H = 1.0 / (1.0 + R*g + g*g)
freqs = np.logspace(1, 4.3, 500)
w = 2 * np.pi * freqs / f_s
z = np.exp(1j * w)
# Equivalent z-domain transfer functions for trapezoidal SVF
s_z = (2*f_s) * (z - 1)/(z + 1)
omega_c = 2*np.pi*f_c
den = s_z**2 + (omega_c * R) * s_z + omega_c**2
LP = omega_c**2 / den
HP = s_z**2 / den
BP = (omega_c * s_z) / den
Notch = (s_z**2 + omega_c**2) / den

plt.semilogx(freqs, 20*np.log10(np.abs(LP) + 1e-10), label='Lowpass')
plt.semilogx(freqs, 20*np.log10(np.abs(HP) + 1e-10), label='Highpass')
plt.semilogx(freqs, 20*np.log10(np.abs(BP) + 1e-10), label='Bandpass')
plt.semilogx(freqs, 20*np.log10(np.abs(Notch) + 1e-10), label='Notch')
plt.axvline(f_c, color='k', linestyle='--', alpha=0.5, label='Cutoff ($f_c$)')
plt.title(f'SVF Frequency Responses ($f_c$ = {{f_c}} Hz, res = {{res}})')
plt.xlabel('Frequency (Hz)')
plt.ylabel('Magnitude (dB)')
plt.ylim(-40, 10)
plt.xlim(20, 20000)
plt.grid(True, alpha=0.3)
plt.legend()
plt.show()
```
"""
if "Figure 3:" not in md:
    md = md.replace("stable → digital filter is stable ∀ $f_c < f_N$.", "stable → digital filter is stable ∀ $f_c < f_N$." + svf_str)

# Insert Waveshapers Plot
waveshapers_str = f"""

![Waveshaping Transfer Functions]({plots['waveshapers']})

*Figure 4: Transfer functions for the nonlinear waveshaping algorithms implemented in SonicForge [8].*

```python
# Code to generate Figure 4
import numpy as np
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(8, 6))
x = np.linspace(-3, 3, 1000)
y_tanh = np.tanh(x)
y_hard = np.clip(x, -1, 1)

def poly_soft(val):
    v = np.abs(val)
    if v < 1/3: return val
    elif v < 2/3: return np.sign(val) * v * (1.5 - 0.5 * v * v)
    else: return np.sign(val)
y_poly = np.array([poly_soft(v) for v in x])

def buchla_fold(val, tau=1.0):
    u = val / tau
    if u > 1.0: 
        u = 2.0 - u
        if u < -1.0: u = -2.0 - u
    elif u < -1.0:
        u = -2.0 - u
        if u > 1.0: u = 2.0 - u
    return u * tau
y_buchla = np.array([buchla_fold(v) for v in x])

plt.plot(x, y_hard, label='Hard Clip', linestyle=':', color='black')
plt.plot(x, y_tanh, label='tanh Soft Clip')
plt.plot(x, y_poly, label='Polynomial Soft Clip')
plt.plot(x, y_buchla, label='Buchla Wavefolder ($\\tau=1$)')
plt.title('Waveshaping Transfer Functions')
plt.xlabel('Input $x$')
plt.ylabel('Output $f(x)$')
plt.grid(True, alpha=0.3)
plt.legend()
plt.show()
```
"""
if "Figure 4:" not in md:
    md = md.replace("### 4.4 Waveshaping Transfer Functions", "### 4.4 Waveshaping Transfer Functions" + waveshapers_str)

with open('Mathematics.md', 'w') as f:
    f.write(md)
