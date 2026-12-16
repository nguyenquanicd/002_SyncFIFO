module sfifo_dut_pair #(
  parameter int DEPTH = 8, WIDTH = 32, RETIME = 0, MACRO = 0
) (sfifo_if bus);
  m_vlsit_sfifo_top #(
    .PARA_SFIFO_DEPTH(DEPTH), .PARA_SFIFO_DATA_W(WIDTH),
    .PARA_SFIFO_PTR_RETIME(RETIME), .PARA_SFIFO_MEM_USE_MACRO(MACRO)
  ) dut (
    .i_clk_wr(bus.wr_clk), .i_rst_n_wr(bus.wr_rst_n), .i_wr_en(bus.wr_en),
    .i_wr_data(bus.wr_data), .i_full_thr(bus.full_thr), .o_full(bus.full),
    .o_full_thr(bus.full_at_threshold), .o_overflow(bus.overflow),
    .i_rst_n_sw(bus.sw_rst_n), .o_sw_rst_busy(bus.busy),
    .i_clk_rd(bus.rd_clk), .i_rst_n_rd(bus.rd_rst_n), .i_rd_en(bus.rd_en),
    .i_empty_thr(bus.empty_thr), .o_rd_data(bus.rd_data), .o_empty(bus.empty),
    .o_empty_thr(bus.empty_at_threshold), .o_underflow(bus.underflow), .o_rd_blk(bus.rd_block)
  );

  wire [2:0] wr_state = dut.u_vlsit_sfifo_wr.reg_fsm_srst_current_state;
  wire [1:0] rd_state = dut.u_vlsit_sfifo_rd.reg_fsm_srst_current_state;
  wire [$clog2(2*DEPTH)-1:0] wr_ptr = dut.w_wr_ptr;
  wire [$clog2(2*DEPTH)-1:0] rd_ptr = dut.w_rd_ptr;
endmodule
