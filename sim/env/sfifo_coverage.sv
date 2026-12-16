module sfifo_coverage #(parameter int DEPTH = 8);
  int unsigned full_seen, full_rejected, full_release;
  int unsigned empty_seen, empty_rejected, empty_release;
  int unsigned coincident_accept, coincident, wr_first, rd_first;
  int unsigned wr_wrap, rd_wrap;
  int unsigned wr_states[5], rd_states[3];
  int unsigned wr_reset_states[5], rd_reset_states[3];
  int unsigned writes, reads, reset_checks, threshold_checks, pulse_checks;
  int unsigned repeat_after[5];
  int unsigned pending_state;
  bit released_in_seq, left_run_after_pulse;

  task automatic observe(
    input bit wr, rd, active, reset_asserted, sw_reset, wr_en, rd_en,
    input bit [7:0] before_flags, after_flags,
    input int unsigned wp_before, wp_after, rp_before, rp_after,
    input int unsigned ws_before, ws_after, rs_before, rs_after
  );
    bit write_accepted, read_accepted;
    if (reset_asserted) begin
      if (ws_before < 5) wr_reset_states[ws_before]++;
      if (rs_before < 3) rd_reset_states[rs_before]++;
      reset_checks++;
      pending_state = 0;
      released_in_seq = 0;
      left_run_after_pulse = 0;
    end
    if (!active) return;
    if (ws_after < 5) wr_states[ws_after]++;
    if (rs_after < 3) rd_states[rs_after]++;
    // REQ-SRST-008: a new low level sampled after a release in the same sequence, served as a
    // new sequence (RUN, then REQ without i_rst_n_sw low). Binned by the state that sampled it.
    if (wr && ws_before != 0 && pending_state == 0) begin
      if (released_in_seq && sw_reset) pending_state = ws_before;
      if (!sw_reset) released_in_seq = 1;
    end
    if (wr && ws_before == 0 && pending_state == 0) released_in_seq = 0;
    if (pending_state != 0 && ws_after == 0) left_run_after_pulse = 1;
    if (left_run_after_pulse && ws_after == 1 && !sw_reset) begin
      if (pending_state < 5) repeat_after[pending_state]++;
      pending_state = 0;
      released_in_seq = 0;
      left_run_after_pulse = 0;
    end
    write_accepted = wr && wr_en && !before_flags[0];
    read_accepted = rd && rd_en && !before_flags[4];
    if (write_accepted) writes++;
    if (read_accepted) reads++;
    if (wr && rd) coincident++;
    if (wr && !rd) wr_first++;
    if (rd && !wr) rd_first++;
    if (write_accepted && read_accepted) coincident_accept++;
    if (wr && after_flags[0] && !after_flags[3] && !sw_reset) full_seen++;
    if (wr && wr_en && before_flags[0] && after_flags[2]) full_rejected++;
    if (wr && before_flags[0] && !after_flags[0] && !before_flags[3] && !sw_reset) full_release++;
    if (rd && after_flags[4] && !after_flags[7]) empty_seen++;
    if (rd && rd_en && before_flags[4] && after_flags[6]) empty_rejected++;
    if (rd && before_flags[4] && !after_flags[4] && !before_flags[7]) empty_release++;
    if (write_accepted && wp_before == 2*DEPTH-1 && wp_after == 0) wr_wrap++;
    if (read_accepted && rp_before == 2*DEPTH-1 && rp_after == 0) rd_wrap++;
    if (wr || rd) begin
      threshold_checks++;
      pulse_checks++;
    end
  endtask

  task automatic report_bins();
    string wr_names[5] = '{"run", "req", "ptr", "hold", "rel"};
    string rd_names[3] = '{"run", "rst", "ack"};
    $display("CHECK accepted_write=%0d accepted_read=%0d reset=%0d threshold=%0d pulse=%0d",
             writes, reads, reset_checks, threshold_checks, pulse_checks);
    $display("BIN cg_cov001_full_reached %0d", full_seen);
    $display("BIN cg_cov001_write_rejected %0d", full_rejected);
    $display("BIN cg_cov001_full_released %0d", full_release);
    $display("BIN cg_cov002_empty_reached %0d", empty_seen);
    $display("BIN cg_cov002_read_rejected %0d", empty_rejected);
    $display("BIN cg_cov002_empty_released %0d", empty_release);
    $display("BIN cg_cov003_coincident %0d", coincident);
    $display("BIN cg_cov003_wr_first %0d", wr_first);
    $display("BIN cg_cov003_rd_first %0d", rd_first);
    if (DEPTH % 2 != 0) begin
      $display("BIN cg_cov004_wr_wrap_odd %0d", wr_wrap);
      $display("BIN cg_cov004_rd_wrap_odd %0d", rd_wrap);
    end
    $display("BIN cg_cov005_coincident_accept %0d", coincident_accept);
    foreach (wr_states[i]) begin
      $display("BIN cg_cov006_wr_%s %0d", wr_names[i], wr_states[i]);
      $display("BIN cg_cov006_hw_reset_wr_%s %0d", wr_names[i], wr_reset_states[i]);
    end
    foreach (rd_states[i]) begin
      $display("BIN cg_cov006_rd_%s %0d", rd_names[i], rd_states[i]);
      $display("BIN cg_cov006_hw_reset_rd_%s %0d", rd_names[i], rd_reset_states[i]);
    end
    $display("BIN cg_cov006_repeat_after_req %0d", repeat_after[1]);
    $display("BIN cg_cov006_repeat_after_ptr %0d", repeat_after[2]);
    $display("BIN cg_cov006_repeat_after_hold %0d", repeat_after[3]);
    $display("BIN cg_cov006_repeat_after_rel %0d", repeat_after[4]);
  endtask
endmodule
