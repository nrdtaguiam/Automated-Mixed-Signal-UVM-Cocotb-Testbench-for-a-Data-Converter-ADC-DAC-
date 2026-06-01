import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
import numpy as np
import json

@cocotb.test()
async def test_adc_sine(dut):
    """Test the ADC by injecting a sine wave and capturing output."""
    clock = Clock(dut.clk, 10, unit="ns")  # 100 MHz clock
    cocotb.start_soon(clock.start())

    # Initialize
    dut.rst_n.value = 0
    dut.analog_in_uv.value = 0
    await Timer(20, unit="ns")
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    # Parameters
    fs = 100e6  # 100 MHz sampling rate
    f_in = 1.01e6  # 1.01 MHz input frequency
    vref = 3.3
    amplitude = vref / 2.0
    offset = vref / 2.0
    num_samples = 4096

    t = np.arange(num_samples) / fs
    # Sine wave generation
    analog_signal = offset + amplitude * np.sin(2 * np.pi * f_in * t)
    
    # Scale to uV
    analog_signal_uv = (analog_signal * 1e6).astype(int)
    
    digital_output = []

    # Run simulation
    for i in range(num_samples):
        dut.analog_in_uv.value = int(analog_signal_uv[i])
        await RisingEdge(dut.clk)
        
        # Capture on the next cycle when data_valid is high
        if dut.data_valid.value == 1:
            digital_output.append(dut.digital_out.value.integer)
            
    # Save the captured data for DSP analysis
    data = {
        "fs": fs,
        "f_in": f_in,
        "vref": vref,
        "num_samples": num_samples,
        "analog_in": analog_signal.tolist(),
        "digital_out": digital_output
    }
    
    with open("adc_data.json", "w") as f:
        json.dump(data, f)
        
    dut._log.info("Simulation complete. Data saved to adc_data.json")
