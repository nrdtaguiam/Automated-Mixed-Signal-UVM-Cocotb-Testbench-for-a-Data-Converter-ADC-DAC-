import os
import sys
import subprocess
import json
import numpy as np
import matplotlib.pyplot as plt
from dsp_analyzer import calculate_dsp_metrics

def main():
    print("Starting WSL Simulation...")
    # Triggering the WSL simulation
    wsl_cmd = ['wsl', '-e', 'bash', '-c', 'source .venv/bin/activate && make']
    
    # Fallback check
    check_venv_cmd = ['wsl', 'test', '-d', '.venv']
    if subprocess.run(check_venv_cmd).returncode != 0:
        print("Note: .venv not found, attempting to run `make` directly.")
        wsl_cmd = ['wsl', '-e', 'bash', '-c', 'make']

    result = subprocess.run(wsl_cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print("Simulation failed!")
        print(result.stderr)
        sys.exit(1)
        
    print("Simulation finished. Analyzing results...")
    try:
        with open('adc_data.json', 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Error: adc_data.json not found.")
        sys.exit(1)
        
    analog_in = np.array(data['analog_in'])
    digital_out = np.array(data['digital_out'])
    fs = data['fs']
    vref = data['vref']
    
    metrics = calculate_dsp_metrics(digital_out, fs, num_bits=10)
    
    print(f"--- DSP Analysis Results ---")
    print(f"SNDR: {metrics['sndr']:.2f} dB")
    print(f"ENOB: {metrics['enob']:.2f} bits")
    print(f"SFDR: {metrics['sfdr']:.2f} dB")
    print(f"Fundamental Frequency: {metrics['fund_freq']/1e6:.2f} MHz")
    
    # Plotting
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    
    t = np.arange(len(digital_out)) / fs * 1e6 
    ax1.plot(t[:100], analog_in[:100], label='Analog Input (V)', color='blue')
    digital_voltage = digital_out[:100] * (vref / 1024)
    ax1.step(t[:100], digital_voltage, label='Digital Output (Reconstructed V)', color='red', where='post')
    ax1.set_title('Time Domain Response (First 100 Samples)')
    ax1.set_xlabel('Time (μs)')
    ax1.set_ylabel('Voltage (V)')
    ax1.legend()
    ax1.grid(True)
    
    freq_mhz = metrics['frequencies'] / 1e6
    ax2.plot(freq_mhz, metrics['power_spectrum'], color='purple')
    ax2.set_title(f"Frequency Spectrum (FFT)\nSNDR: {metrics['sndr']:.2f}dB, ENOB: {metrics['enob']:.2f}, SFDR: {metrics['sfdr']:.2f}dB")
    ax2.set_xlabel('Frequency (MHz)')
    ax2.set_ylabel('Magnitude (dB)')
    ax2.grid(True)
    
    ax2.plot(metrics['fund_freq']/1e6, metrics['fund_power_db'], 'ro', label='Fundamental')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('adc_dashboard.png')
    print("Dashboard saved as adc_dashboard.png")
    plt.show()

if __name__ == "__main__":
    main()
