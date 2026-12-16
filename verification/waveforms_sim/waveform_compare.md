# Simulated waveforms of the delivered RTL against the specification figures

Produced by `vlsit_gen_sim_waves.py`; the two clock domains are related and their crossings are timed.

| Waveform ID | Specification figure | Simulated waveform | Result | Note |
|---|---|---|---|---|
| WF-001 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf001_write_into_empty.svg | sfifo_wf001_write_into_empty.svg | MATCH | 9 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-002 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf002_read_show_ahead.svg | sfifo_wf002_read_show_ahead.svg | MATCH | 32 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-003 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf003_full_overflow.svg | sfifo_wf003_full_overflow.svg | MATCH | 7 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-004 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf004_empty_underflow.svg | sfifo_wf004_empty_underflow.svg | MATCH | 46 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-005 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf005_thresholds.svg | sfifo_wf005_thresholds.svg | MATCH | 40 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-006 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf006_flag_latency_retime0.svg | sfifo_wf006_flag_latency_retime0.svg | MATCH | 14 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-007 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf007_flag_latency_retime1.svg | sfifo_wf007_flag_latency_retime1.svg | MATCH | 14 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-008 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf008_back_to_back_equal_retime0.svg | sfifo_wf008_back_to_back_equal_retime0.svg | MATCH | 7 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-009 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf009_back_to_back_equal_retime1.svg | sfifo_wf009_back_to_back_equal_retime1.svg | MATCH | 7 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-010 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf010_back_to_back_write_faster.svg | sfifo_wf010_back_to_back_write_faster.svg | MATCH | 11 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-011 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf011_back_to_back_read_faster.svg | sfifo_wf011_back_to_back_read_faster.svg | MATCH | 26 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-012 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf012_pointer_wrap_depth5.svg | sfifo_wf012_pointer_wrap_depth5.svg | MATCH | 7 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-013 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf013_software_reset.svg | sfifo_wf013_software_reset.svg | MATCH | 7 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-014 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf014_software_reset_pulse_full.svg | sfifo_wf014_software_reset_pulse_full.svg | MATCH | 7 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-015 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf015_hardware_reset.svg | sfifo_wf015_hardware_reset.svg | MATCH | 7 X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match |
| WF-016 | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/sfifo_wf016_second_software_reset.svg | sfifo_wf016_second_software_reset.svg | MATCH | 57 sampled write edges across REQ/PTR/HOLD/REL. Both Verilator VCD windows, sample counts and manifests are retained. |
