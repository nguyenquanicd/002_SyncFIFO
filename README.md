# 002_SyncFIFO

[1. Overview and features](#1-overview-and-features) · [2. Block diagram](#2-block-diagram) · [3. Verification status](#3-verification-status) · [4. RTL and simulation](#4-rtl-and-simulation) · [5. Tổng quan](#5-tổng-quan)

## 1. Overview and features

SyncFIFO transfers data in order between write and read clocks derived from a common source. The clocks can run at different frequencies with a fixed phase relationship. For unrelated clocks, use [001_AsyncGrayFIFO](https://github.com/nguyenquanicd/001_AsyncGrayFIFO).

**[Synchronous-Clock FIFO Design Specification](spec/VLSIT_SYNC_FIFO_HDS/VLSIT_SYNC_FIFO_HDS.md)**

- Configurable data width and depth, including non-power-of-two depths. The defaults are 32 bits and 8 entries.
- Show-ahead reads, full and empty flags, programmable occupancy thresholds, and overflow and underflow pulses.
- Optional destination-domain pointer retiming and a choice of RTL array or SRAM macro storage.
- Hardware reset in each clock domain and a coordinated software reset to flush the FIFO. A second software reset request received during an active reset sequence is queued for service when the write controller returns to `RUN`.

## 2. Block diagram

![SyncFIFO block diagram showing the write controller, read controller, FIFO storage, and the pointer and software-reset handshake paths](spec/VLSIT_SYNC_FIFO_HDS/figures/sfifo_block_diagram.svg)

[Editable draw.io diagram](spec/VLSIT_SYNC_FIFO_HDS/figures/sfifo_block_diagram.drawio) · [Architecture in the design specification](spec/VLSIT_SYNC_FIFO_HDS/VLSIT_SYNC_FIFO_HDS.md#52-block-diagram)

## 3. Verification status

- **Verilator regression.** 607/607 simulations passed. All 198 required functional bin/configuration pairs were hit across COV-001–COV-006, including 40/40 for CFG-MACRO. TEST-012 compared the two storage implementations using the same input vectors. [Regression and coverage](sim/docs/microspec_regression.md)
- **Reset.** A distinct second request sampled in REQ, PTR, HOLD or REL starts a new flush after the write FSM returns to RUN. The busy output changes on the same edge as the write FSM. [Bug report](sim/docs/bug_report.md)
- **Timing goal.** 500 MHz per clock for the reference configuration. The generic gate-depth sweep met the approved depth budgets. Physical timing sign-off requires STA. [Conformance report](sim/docs/sfifo_microspec_rtl_compliance.md)

## 4. RTL and simulation

The top module is `m_vlsit_sfifo_top`. Use [`rtl/filelist.f`](rtl/filelist.f) for the design sources. The SRAM macro configuration also uses the wrapper and memory model from the parent repository’s `000_Common` directory.

With the Verilator executable and a compatible C++ compiler on `PATH`, run the oracle check and a targeted reset test from `sim/`. Choose a fresh run ID when repeating the command.

```text
python tests/qualify_oracle.py
python scripts/run_verilator.py --current-rtl --config CFG-BASE --test TEST-010 --seed 1 --run-id syncfifo-reset-check
```

| Path | Contents |
|---|---|
| [`spec/`](spec/README.md) | Design specification, diagrams, and waveforms |
| [`rtl/`](rtl/filelist.f) | Synthesizable RTL and design filelist |
| [`verification/`](verification/docs/verificationREADME.md) | Icarus Verilog testbench and supporting artifacts |
| [`sim/`](sim/README.md) | Verilator testbench, Python reference model, testcase vectors, and verification reports |

## 5. Tổng quan

SyncFIFO truyền dữ liệu đúng thứ tự giữa hai clock ghi và đọc cùng nguồn. Hai clock có thể chạy khác tần số và giữ quan hệ pha cố định. IP hỗ trợ độ rộng và độ sâu cấu hình được, đọc show-ahead, ngưỡng mức đầy, retime con trỏ tùy chọn và bộ nhớ dạng mảng RTL hoặc macro SRAM. Khi có yêu cầu software reset thứ hai trong lúc đang reset, bộ điều khiển ghi lưu yêu cầu để thực hiện khi trở về `RUN`.

[Đặc tả thiết kế](spec/VLSIT_SYNC_FIFO_HDS/VLSIT_SYNC_FIFO_HDS.md) · [Báo cáo kiểm chứng bản sửa reset](sim/docs/bug_report.md) · [Báo cáo regression và coverage](sim/docs/microspec_regression.md)
