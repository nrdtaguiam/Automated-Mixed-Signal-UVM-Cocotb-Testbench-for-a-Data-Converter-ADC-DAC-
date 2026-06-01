`timescale 1ns / 1ps

module adc_model #(
    parameter BITS = 10,
    parameter VREF_UV = 3300000
)(
    input wire clk,
    input wire rst_n,
    input wire signed [31:0] analog_in_uv,
    output reg [BITS-1:0] digital_out,
    output reg data_valid
);

    integer lsb_uv;
    integer code;

    initial begin
        lsb_uv = VREF_UV / (1 << BITS);
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            digital_out <= 0;
            data_valid <= 0;
        end else begin
            if (analog_in_uv <= 0) begin
                code = 0;
            end else begin
                // Calculate code with rounding
                code = (analog_in_uv + (lsb_uv >> 1)) / lsb_uv;
                
                // Strict hardware saturation guards
                if (code >= ((1 << BITS) - 1)) begin
                    code = (1 << BITS) - 1;
                end
            end
            digital_out <= code[BITS-1:0];
            data_valid <= 1;
        end
    end
endmodule
