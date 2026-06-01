SIM ?= icarus
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(PWD)/adc_model.v
TOPLEVEL = adc_model
COCOTB_TEST_MODULES = test_adc

include $(shell cocotb-config --makefiles)/Makefile.sim
