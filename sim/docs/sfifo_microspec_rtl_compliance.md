# 002_SyncFIFO conformance report

Nguyễn Quân approved the implementation plan and the 500 MHz reference goal on 2026-12-17. The baseline was SyncFIFO revision 00ba69a. The reset state transitions, same-edge busy timing and normal RUN cycle between flushes were preserved. The candidate changed the width of the folded address result, the common SRAM unpacked array direction, the compile manifest and the verification coverage of the pre-existing HOLD behavior.

## Design specification and diagrams

| Rules | Check | Result |
|---|---|---|
| Microspec R-013, R-015, R-025, R-042, R-079–R-082 | TOP check, requirement traceability, timing budgets and hierarchy | 22 sections, zero checker errors. Six hierarchy entries and three required IP-local module specifications. |
| Microspec R-018–R-020, R-027–R-029, R-055, R-057, R-075, R-083–R-085 | Top and three module block-diagram builds | Library and geometry checks pass. Editable BLOCK_INFORMATION holds the interface tables. o_rd_blk is identified on the top read interface. |
| Microspec R-043, R-060–R-066, R-076/R-077 | Integration flow and sequence tables | Flowchart build passes. Initialization, transfer and flush are documented through pins. Unsupported interrupt and native DMA entries and the single runtime mode are stated. |
| Microspec R-068–R-074 and RTL generator R-033, R-090 | FSM builds, waveform label fit and specification versus RTL evidence | Both FSM builds and all 16 WaveJSON checks pass. WF-001–WF-015 compare after masking only unspecified read-data X slots while o_empty is high, per REQ-IF-003. WF-016 compares all 57 displayed write-edge samples without that mask. |
| Microspec R-081–R-084 | Module checker | Write, read and storage files each pass. The shared wrapper and SRAM cell refer to the common library. |

[Top HDS](../../spec/VLSIT_SYNC_FIFO_HDS/VLSIT_SYNC_FIFO_HDS.md) · [Waveform comparison](../../verification/waveforms_sim/waveform_compare.md).

## RTL and verification

| Rules | Check | Result |
|---|---|---|
| RTL generator R-008/R-009, R-055–R-060 | Approved candidate and reset trace | DEC-025 records busy timing, DEC-026 records the second request and HOLD case. The original state machine and sequential reset logic are retained. |
| R-012–R-014, R-017, TYP-07 | Six-source rule check and lint | Zero errors. Verilator with -Wall passed all four array/SRAM and retime combinations with zero warnings. TYP-07 is clean after the SRAM unpacked range correction. |
| HIE-02 and R-068 cell-model advisory, disposition under R-013 | Manual follow-up | m_vlsit_sfifo_top is a structural top. The storage child retains its elaboration split between array logic and one library instance. The SRAM cell uses library pins CLKW, WEB, BWEB, AW, DW, CLKR, REB, AR and QR per the common wrapper. |
| R-101 | Yosys-Slang parameter elaboration | Default, all-off, all-on and each binary option flipped. Five passes, zero findings. |
| R-104 | Depth sweep for DEPTH=8 and DATA_W=32 | Both memory implementations and both retime values meet all approved generic depth budgets. |
| COV-001–COV-006 | Verilator 5.053 campaign against hashed candidate sources | 607 PASS, 0 FAIL and 198/198 bin/configuration pairs. CFG-MACRO passed 50 jobs and 40/40 applicable bin pairs. TEST-012 compares both memory implementations with identical inputs in four macro tuples. |
| Shared SRAM impact | AsyncGrayFIFO top lint in macro build and a wrapper smoke test | The compile view resolves both Common dependencies. The smoke verifies addresses 0 and 7 and read-enable hold. |

[Regression and conditional coverage](microspec_regression.md) · [Retained testcase vectors](../tests/microspec_regression_vectors.zip) · [SRAM smoke test](../tests/shared_sram_macro_smoke.sv).

## Reference PPA

| Measure | CLK-WR | CLK-RD | Approved budget |
|---|---:|---:|---|
| Maximum register-to-register depth into domain | 24 | 22 | 26 / 24 generic levels |
| Maximum input-to-register depth | 25 | 19 | 27 / 21 generic levels |
| Longest path to an output | 4 | 4 | 5 generic levels globally |

The graph uses the flattened netlist produced by Yosys-Slang synthesis and ABC mapping to generic AND, OR, XOR and MUX gates. The longest combinational chain is classified by launch and capture clock or port, including timed crossings and excluding clock and asynchronous reset control pins. The two SRAM runs use the common functional memory model. The 500 MHz frequency is an integration goal. STA against an approved timing library, corner and clock relationships remains open under OI-001.

[Depth endpoints and candidate source hashes](sfifo_candidate_depth.json).

## Evidence limits

The existing 16-case waveform plan was compared and the focused AsyncGrayFIFO test covers its SRAM wrapper. Human waveform sign-off, full AsyncGrayFIFO regression, STA, area and power closure remain outside these recorded results. The verifier cannot measure peak RAM of the child process tree. Conditioned toggle coverage revalidates only EX-FP-01/02 on the four recorded macro tuples. Hash-bound waveform evidence and testcase vectors are retained with the reports.
