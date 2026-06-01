import numpy as np
from scipy.fft import fft, fftfreq

def calculate_dsp_metrics(digital_out, fs, num_bits):
    """
    Computes SNDR, ENOB, SFDR based on the FFT of digital_out.
    """
    N = len(digital_out)
    
    # Apply Hanning window
    window = np.hanning(N)
    
    # Remove DC offset and apply window
    x = np.array(digital_out) - np.mean(digital_out)
    x_windowed = x * window
    
    # FFT
    X = fft(x_windowed)
    X_mag = np.abs(X[:N//2]) * 2 / N
    X_mag = np.maximum(X_mag, 1e-12)
    power_spectrum = 20 * np.log10(X_mag)
    
    # Find fundamental
    fund_idx = np.argmax(power_spectrum)
    fund_power = X_mag[fund_idx]**2
    
    # Exclude fundamental and DC from noise (5 bins on each side)
    bins_to_exclude = 5
    noise_power_indices = np.ones(N//2, dtype=bool)
    noise_power_indices[0:bins_to_exclude] = False
    
    start_excl = max(0, fund_idx - bins_to_exclude)
    end_excl = min(N//2, fund_idx + bins_to_exclude + 1)
    noise_power_indices[start_excl:end_excl] = False
    
    noise_power = np.sum(X_mag[noise_power_indices]**2)
    sndr = 10 * np.log10(fund_power / noise_power) if noise_power > 0 else 0
    enob = (sndr - 1.76) / 6.02
    
    # SFDR
    spurs_power_spectrum = power_spectrum.copy()
    spurs_power_spectrum[start_excl:end_excl] = -np.inf 
    spurs_power_spectrum[0:bins_to_exclude] = -np.inf 
    
    max_spur_idx = np.argmax(spurs_power_spectrum)
    max_spur_power = X_mag[max_spur_idx]**2
    sfdr = 10 * np.log10(fund_power / max_spur_power) if max_spur_power > 0 else 0
    
    frequencies = fftfreq(N, 1/fs)[:N//2]
    
    return {
        "sndr": sndr,
        "enob": enob,
        "sfdr": sfdr,
        "frequencies": frequencies,
        "power_spectrum": power_spectrum,
        "fund_freq": frequencies[fund_idx],
        "fund_power_db": power_spectrum[fund_idx]
    }
