# Automated Mixed-Signal Cocotb Testbench for ADC

This project provides an automated mixed-signal verification environment for a 10-bit Analog-to-Digital Converter (ADC). It seamlessly bridges a Windows host (for orchestration, DSP analysis, and visualization) with a WSL backend (for Icarus Verilog simulation).

## Architecture Overview

- **`adc_model.v`**: A parameterized 10-bit behavioral ADC written in Verilog. To reliably verify analog voltages in a digital HDL simulator, the model uses scaled integers (microvolts) to represent analog inputs.
- **`test_adc.py`**: A Cocotb-based Python testbench. It uses `numpy` to generate a mathematically pure, coherently sampled sine wave stimulus, injects it into the DUT dynamically, and captures the digital conversion outputs.
- **`dsp_analyzer.py`**: A DSP analysis module utilizing `scipy.fft` to process the telemetry and compute dynamic performance metrics:
  - **SNDR**: Signal-to-Noise and Distortion Ratio
  - **ENOB**: Effective Number of Bits
  - **SFDR**: Spurious-Free Dynamic Range
- **`run_ms_sim.py`**: The cross-environment orchestration script. It triggers the WSL hardware simulation, reads the exported JSON telemetry, computes DSP metrics, and renders a dual-pane `matplotlib` dashboard displaying the time-domain waveform and the frequency-domain FFT.
- **`Makefile`**: A standard Cocotb makefile configured for `icarus` simulation.

## Prerequisites

### Windows Host
You will need Python installed on your host system to run the orchestrator and perform the DSP visualization.
```powershell
pip install numpy scipy matplotlib
```

### WSL Subsystem
You will need a Linux environment via WSL to compile and run the Verilog simulation. 
Inside your WSL distribution, ensure the following are installed:
```bash
# Install dependencies
sudo apt-get update
sudo apt-get install make iverilog python3-venv

# Set up Python environment for Cocotb
python3 -m venv .venv
source .venv/bin/activate
pip install cocotb numpy
```

## Usage

Navigate to the project directory in your Windows terminal and execute the orchestrator:

```powershell
python run_ms_sim.py
```

### Execution Flow
1. **Simulation Trigger**: The orchestrator automatically invokes WSL and executes the Cocotb testbench using the `.venv` environment.
2. **Data Generation**: The testbench synthesizes the sine wave, drives the `adc_model.v` DUT, and records the real-time digital conversions to `adc_data.json`.
3. **DSP Analysis**: The orchestrator ingests the JSON output, applies a Hanning window, and runs an FFT to determine the fundamental frequency, noise floor, and harmonics.
4. **Dashboard Rendering**: A dual-pane `adc_dashboard.png` visualization is generated displaying the overlaid continuous-time stimulus vs. discrete-time response alongside the full frequency spectrum.
