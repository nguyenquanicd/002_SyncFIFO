module sfifo_checker #(parameter int DEPTH = 8) (
  input logic i_clk_wr, i_clk_rd, i_rst_n_wr, i_rst_n_rd,
  input logic o_full, o_empty, o_rd_blk, wr_accepted, rd_accepted,
  input logic [$clog2(2*DEPTH)-1:0] wr_pointer, rd_pointer
);
  int unsigned wr_checks, rd_checks, full_checks, empty_checks, block_checks;

  a_sva_001: assert property (@(posedge i_clk_wr) disable iff (!i_rst_n_wr || !i_rst_n_rd)
                             o_full |-> !wr_accepted);
  a_sva_002: assert property (@(posedge i_clk_rd) disable iff (!i_rst_n_wr || !i_rst_n_rd)
                             o_empty |-> !rd_accepted);
  a_sva_009_rd_block: assert property (@(posedge i_clk_rd) disable iff (!i_rst_n_wr || !i_rst_n_rd)
                                     o_rd_blk |-> !rd_accepted);
  a_wr_pointer_range: assert property (@(posedge i_clk_wr) disable iff (!i_rst_n_wr || !i_rst_n_rd)
                                      int'(wr_pointer) < 2*DEPTH);
  a_rd_pointer_range: assert property (@(posedge i_clk_rd) disable iff (!i_rst_n_wr || !i_rst_n_rd)
                                      int'(rd_pointer) < 2*DEPTH);

  always @(posedge i_clk_wr) if (i_rst_n_wr && i_rst_n_rd) begin
    wr_checks++;
    if (o_full) full_checks++;
  end
  always @(posedge i_clk_rd) if (i_rst_n_wr && i_rst_n_rd) begin
    rd_checks++;
    if (o_empty) empty_checks++;
    if (o_rd_blk) block_checks++;
  end
  final $display("BIND_ACTIVITY instance=%m depth=%0d write=%0d read=%0d full=%0d empty=%0d rd_block=%0d",
                 DEPTH, wr_checks, rd_checks, full_checks, empty_checks, block_checks);
endmodule

bind m_vlsit_sfifo_top sfifo_checker #(.DEPTH(PARA_SFIFO_DEPTH)) fifo_bound_checker (
  .i_clk_wr(i_clk_wr), .i_clk_rd(i_clk_rd), .i_rst_n_wr(i_rst_n_wr), .i_rst_n_rd(i_rst_n_rd),
  .o_full(o_full), .o_empty(o_empty), .o_rd_blk(o_rd_blk),
  .wr_accepted(u_vlsit_sfifo_wr.w_wr_acc), .rd_accepted(u_vlsit_sfifo_rd.w_rd_acc),
  .wr_pointer(w_wr_ptr), .rd_pointer(w_rd_ptr)
);
