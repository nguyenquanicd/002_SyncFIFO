`timescale 1ns/1ps
module afifo_sram_smoke;
  logic clock = 0;
  always #5 clock = ~clock;
  logic write_n = 1;
  logic read_n = 1;
  logic [2:0] aw = 0;
  logic [2:0] ar = 0;
  logic [7:0] dw = 0;
  wire [7:0] q;
  m_vlsit_afifo_ram_macro #(.PARA_AFIFO_DEPTH(8), .PARA_AFIFO_DATA_W(8)) dut(
    .i_clk_wr(clock), .i_wr_en_n(write_n), .i_wr_addr(aw), .i_wr_data(dw),
    .i_clk_rd(clock), .i_rd_en_n(read_n), .i_rd_addr(ar), .o_rd_data(q)
  );
  initial begin
    @(negedge clock);
    write_n = 0;
    aw = 0;
    dw = 8'hA5;
    @(negedge clock);
    aw = 7;
    dw = 8'h5A;
    @(negedge clock);
    write_n = 1;
    read_n = 0;
    ar = 0;
    @(negedge clock);
    if (q !== 8'hA5) $fatal(1, "address 0");
    ar = 7;
    @(negedge clock);
    if (q !== 8'h5A) $fatal(1, "address 7");
    read_n = 1;
    ar = 0;
    @(negedge clock);
    if (q !== 8'h5A) $fatal(1, "disabled read hold");
    $display("PASS AsyncGrayFIFO SRAM wrapper");
    $finish;
  end
endmodule
