interface sfifo_if #(parameter int WIDTH = 32, OCC = 4);
  logic wr_clk = 0, rd_clk = 0;
  logic wr_rst_n = 1, rd_rst_n = 1, sw_rst_n = 1;
  logic wr_en = 0, rd_en = 0;
  logic [WIDTH-1:0] wr_data;
  logic [OCC-1:0] full_thr, empty_thr;
  logic [WIDTH-1:0] rd_data;
  logic full, full_at_threshold, overflow, busy, empty, empty_at_threshold, underflow, rd_block;

  function automatic logic [7:0] flags();
    return {rd_block, underflow, empty_at_threshold, empty, busy, overflow, full_at_threshold, full};
  endfunction
endinterface
