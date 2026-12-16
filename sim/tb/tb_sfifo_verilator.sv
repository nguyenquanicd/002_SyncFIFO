// Reusable vector player for VLSIT-SFIFO-SPEC 0.1. Case intent and
// checkpoint metadata are retained in docs/00_plan/regression_testlist.csv,
// docs/00_plan/checkpoints.csv and the run manifest.
`timescale 1ns/1ps

module tb_sfifo_verilator #(
  parameter int DEPTH = 8, WIDTH = 32, RETIME = 0, MACRO = 0
);
  localparam int OCC = $clog2(DEPTH+1);
  sfifo_if #(WIDTH, OCC) bus();
  sfifo_if #(WIDTH, OCC) peer();
  sfifo_dut_pair #(DEPTH, WIDTH, RETIME, MACRO) primary(bus);
  sfifo_coverage #(DEPTH) metrics();

  if (MACRO != 0) begin : gen_peer
    sfifo_dut_pair #(DEPTH, WIDTH, RETIME, 0) array_peer(peer);
    assign peer.wr_clk = bus.wr_clk;
    assign peer.rd_clk = bus.rd_clk;
    assign peer.wr_rst_n = bus.wr_rst_n;
    assign peer.rd_rst_n = bus.rd_rst_n;
    assign peer.sw_rst_n = bus.sw_rst_n;
    assign peer.wr_en = bus.wr_en;
    assign peer.rd_en = bus.rd_en;
    assign peer.wr_data = bus.wr_data;
    assign peer.full_thr = bus.full_thr;
    assign peer.empty_thr = bus.empty_thr;
  end

  int mismatches = 0;
  int checked = 0;

  task automatic check_sample(
    input string side, moment,
    input int row,
    input logic [7:0] actual, expected,
    input logic [WIDTH-1:0] actual_word, expected_word
  );
    if (actual !== expected || (!expected[4] && actual_word !== expected_word)) begin
      if (mismatches < 12)
        $display("MISMATCH row=%0d side=%s phase=%s flags=%02h expected=%02h data=%h expected=%h",
                 row, side, moment, actual, expected, actual_word, expected_word);
      mismatches++;
    end
  endtask

  initial begin : play_batch
    string vector_file, wave_file, marker;
    int file_id, fields, row, gap, fw, fr, rw, rr, sw, we, re, ft, et;
    int wave_from, wave_to, ignored;
    logic [WIDTH-1:0] word_in, rd_pre, rd_post;
    logic [7:0] flags_pre, flags_post, observed_pre;
    int wp, rp, ws, rs;
    bit fault_pre, reset_asserted, finished;
    if (!$value$plusargs("vectors=%s", vector_file)) $fatal(1, "missing vectors");
    file_id = $fopen(vector_file, "r");
    if (file_id == 0) $fatal(1, "cannot open vectors");
    fault_pre = $test$plusargs("mutate_oracle");
    wave_from = 1;
    wave_to = 300;
    ignored = $value$plusargs("wave_from=%d", wave_from);
    ignored = $value$plusargs("wave_to=%d", wave_to);
    while (!$feof(file_id)) begin
      fields = $fscanf(file_id, "%d %d %d %d %d %d %d %d %d %h %d %d %h %h %h %h\n",
                       row, gap, fw, fr, rw, rr, sw, we, re, word_in, ft, et,
                       flags_pre, rd_pre, flags_post, rd_post);
      if (fields != 16) begin
        if (fields == 0 && $fscanf(file_id, "%s", marker) == 1 && marker == "END") begin
          finished = 1;
          break;
        end
        $fatal(1, "malformed vector row, fields=%0d", fields);
      end
      if (row == wave_from && $value$plusargs("wave=%s", wave_file)) begin
        $dumpfile(wave_file);
        $dumpvars(1, tb_sfifo_verilator);
        $dumpon;
      end else if (row == wave_to + 1) begin
        $dumpoff;
      end
      if (gap < 1) $fatal(1, "non-positive delay in vector row %0d", row);
      #(gap*4-3);
      ws = int'(primary.wr_state);
      rs = int'(primary.rd_state);
      reset_asserted = (bus.wr_rst_n || bus.rd_rst_n) && rw != 0 && rr != 0;
      bus.wr_rst_n = rw == 0;
      bus.rd_rst_n = rr == 0;
      bus.sw_rst_n = sw == 0;
      bus.wr_en = we != 0;
      bus.rd_en = re != 0;
      bus.wr_data = word_in;
      bus.full_thr = OCC'(ft);
      bus.empty_thr = OCC'(et);
      #1;
      wp = int'(primary.wr_ptr);
      rp = int'(primary.rd_ptr);
      observed_pre = bus.flags();
      if (fault_pre && row == 2) flags_pre[0] = ~flags_pre[0];
      check_sample("primary", "before", row, observed_pre, flags_pre, bus.rd_data, rd_pre);
      if (MACRO != 0) check_sample("array_peer", "before", row, peer.flags(), flags_pre, peer.rd_data, rd_pre);
      bus.wr_clk = fw != 0;
      bus.rd_clk = fr != 0;
      #1;
      check_sample("primary", "after", row, bus.flags(), flags_post, bus.rd_data, rd_post);
      if (MACRO != 0) check_sample("array_peer", "after", row, peer.flags(), flags_post, peer.rd_data, rd_post);
      if (rw == 0 && fw != 0 && we != 0 && observed_pre[0] && ws != 2 &&
          int'(primary.wr_ptr) != wp) begin
        if (mismatches < 12) $display("MISMATCH row=%0d rejected_write_pointer", row);
        mismatches++;
      end
      if (rr == 0 && fr != 0 && re != 0 && observed_pre[4] && rs != 1 &&
          int'(primary.rd_ptr) != rp) begin
        if (mismatches < 12) $display("MISMATCH row=%0d rejected_read_pointer", row);
        mismatches++;
      end
      metrics.observe(fw != 0, fr != 0, rw == 0 && rr == 0, reset_asserted, sw != 0, we != 0, re != 0,
                      observed_pre, bus.flags(), wp, int'(primary.wr_ptr), rp, int'(primary.rd_ptr),
                      ws, int'(primary.wr_state), rs, int'(primary.rd_state));
      checked++;
      bus.wr_clk = 0;
      bus.rd_clk = 0;
      #1;
    end
    $fclose(file_id);
    metrics.report_bins();
    if (finished && checked > 0 && mismatches == 0)
      $display("RESULT PASS rows=%0d", checked);
    else
      $display("RESULT FAIL rows=%0d mismatches=%0d", checked, mismatches);
    $finish;
  end
endmodule
