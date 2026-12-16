---
module: m_vlsit_sfifo_wr
top_specification: ../VLSIT_SYNC_FIFO_HDS.md
revision: "0.2"
---

# M01. m_vlsit_sfifo_wr module specification

## 1. Overview

Parent: m_vlsit_sfifo_top, instance u_vlsit_sfifo_wr. Write-side acceptance, threshold status and reset request. Domains: CLK-WR / RST-WR. TOP requirements: REQ-FUNC-001, REQ-FUNC-004, REQ-FUNC-007, REQ-FUNC-008, REQ-SRST-001, REQ-SRST-006, REQ-SRST-008.

## 2. Features

| ID | Feature | Applicability | Requirement |
|---|---|---|---|
| MF-01 | Accept write and advance pointer | All supported configurations | REQ-FUNC-001 |
| MF-02 | Update full status and rejection pulse | All supported configurations | REQ-FUNC-004, REQ-FUNC-007, REQ-FUNC-008 |
| MF-03 | Flush and queue a distinct repeat | All supported configurations | REQ-SRST-001, REQ-SRST-006, REQ-SRST-008 |

## 3. Functions

| ID | Function | Trigger | Observable result | Latency | Requirement |
|---|---|---|---|---|---|
| MFN-01 | Accept write and advance pointer | Write request on CLK-WR with full and reset block clear | Write the input word and increment the pointer | Same acceptance edge | REQ-FUNC-001 |
| MFN-02 | Update full status and rejection pulse | Write edge with visible read pointer and write request | Update full and threshold status and pulse overflow on an unblocked rejection | One registered edge | REQ-FUNC-004, REQ-FUNC-007, REQ-FUNC-008 |
| MFN-03 | Flush and queue a distinct repeat | Sample low reset request, then release and a new low outside RUN | Raise busy with the FSM transition and service pending after return to RUN | Section 10.7 | REQ-SRST-001, REQ-SRST-006, REQ-SRST-008 |

## 4. Architecture

### 4.1 Function blocks and child instances

| Block | Type | Function | State elements | Inputs | Outputs |
|---|---|---|---|---|---|
| Reset handshake | function | Block and flush the write side | FSM, busy, request, release and pending flops | i_rst_n_sw, visible acknowledge and pointer | Write acceptance and read handshake |
| Write pointer and flags | function | Accept writes, advance pointer and update occupancy flags | Write pointer, full, threshold and overflow flops, optional pointer and acknowledge retiming flops | External write request, read pointer and reset block | Status ports and memory interface |
| Memory write interface | function | Fold the write pointer into the configured depth and forward the accepted payload | None | Write pointer, accepted write and write data | Memory write enable, address and data |

### 4.2 Block diagram

![Write-side acceptance, threshold status and reset request](figures/m_vlsit_sfifo_wr_block_diagram.svg)

```json
{"page_name":"BLOCK_DIAGRAM","out_name":"m_vlsit_sfifo_wr_block_diagram.drawio","layout":{"gap_h":110,"gap_v":95,"margin":40,"block_h":60},"top":{"frame_label":["m_vlsit_sfifo_wr","(module boundary)"],"block_label":["m_vlsit_sfifo_wr","(module boundary)"],"block_row":["m_vlsit_sfifo_wr","SyncFIFO module.","TOP section 14.2"]},"frame_row":["m_vlsit_sfifo_wr","Module boundary.","TOP section 14.2"],"frame_interfaces":[],"blocks":[{"key":"A","label":["Reset handshake","(function)"],"block_type":"function","width":160,"row":0,"col":0,"row_name":"Reset handshake","function":"Keeps the write reset state and pending request.","source":"Module section 4.1"},{"key":"B","label":["Write pointer and flags","(function)"],"block_type":"function","width":220,"row":0,"col":1,"row_name":"Write pointer and flags","function":"Advances the write pointer and updates status from the observed read pointer.","source":"Module section 4.1"},{"key":"C","label":["Memory write interface","(function)"],"block_type":"function","width":220,"row":1,"col":1,"row_name":"Memory write interface","function":"Qualifies writes and sends the current address and payload.","source":"Module section 4.1"}],"connectors":[{"id":"BLK","src":"A","src_side":"R","dst":"B","dst_side":"L"},{"id":"WRI","src":"B","src_side":"B","dst":"C","dst_side":"T"}],"externals":[],"nets":[],"interfaces":[{"id":"BLK","name":"write block and pointer clear","category":"internal","active":"A -> B","signals":"w_wr_blk, w_fsm_srst_current_state"},{"id":"WRI","name":"accepted write and pointer","category":"internal","active":"B -> C","signals":"w_wr_acc, reg_wptr"}],"library_sha256":"15DFB183E267D2A94F8CAB316E01EB3D2E9D2F9C006DC816790A394F4123506C"}
```

## 5. Interface

### 5.1 Port table

| Port | Direction | Width | Signal type | Clock domain | Reset value | Function | Connected to |
|---|---|---|---|---|---|---|---|
| i_clk_wr | Input | 1 | Clock (free running, rising edge) | CLK-WR | Not applicable | Write-domain clock | TOP boundary |
| i_rst_n_wr | Input | 1 | Reset (active-low level, asynchronous assertion, release synchronous to i_clk_wr outside the IP) | CLK-WR | Not applicable | Hardware reset of all write-domain state | TOP boundary |
| i_wr_en | Input | 1 | Level (request, active-high; held high gives one write per cycle) | CLK-WR | 0 | Write request: accepted when i_wr_en = 1 and o_full = 0 | TOP boundary |
| i_wr_data | Input | PARA_SFIFO_DATA_W | Data (valid at the edge where the write is accepted) | CLK-WR | Not applicable | Word to store | TOP boundary |
| i_full_thr | Input | LPARA_OCC_W | Static (quasi-static: set before use and not changed while the FIFO is in use) | static, no clock | Not applicable | Threshold of o_full_thr, an occupancy value | TOP boundary |
| i_rst_n_sw | Input | 1 | Level (control, active-low; a one-cycle low pulse is enough) | CLK-WR | 1 | Software reset request, active-low | TOP boundary |
| o_sw_rst_busy | Output | 1 | Level (flop output, active-high) | CLK-WR | 0 | Software reset busy: writes are possible again when it is 0 | TOP boundary |
| o_full | Output | 1 | Level (flag: flop output ORed with the block term) | CLK-WR | 0 | FIFO has no free place in the write view; also 1 while writes are blocked by the software reset | TOP boundary |
| o_full_thr | Output | 1 | Level (flag: flop output, selected by the block term) | CLK-WR | 0 | Occupancy in the write view is at or above i_full_thr; while writes are blocked it shows the value of an empty FIFO | TOP boundary |
| o_overflow | Output | 1 | Pulse (1 write-clock cycle, flop output, not sticky; several events in consecutive cycles give consecutive pulses) | CLK-WR | 0 | A write was requested while the FIFO was full and was dropped | TOP boundary |
| i_rd_ptr | Input | LPARA_PTR_W | Data (valid at every edge; a flop output of the other domain) | CLK-RD launch, used in CLK-WR | Not applicable | Read pointer from m_vlsit_sfifo_rd | TOP section 14.2 interconnect |
| o_wr_ptr | Output | LPARA_PTR_W | Data (flop output; changes at the edge that accepts a write) | CLK-WR | 0 | Write pointer register, launched toward m_vlsit_sfifo_rd | TOP section 14.2 interconnect |
| o_mem_wr_en | Output | 1 | Level (combinational in the cycle of the accepted request) | CLK-WR | 0 | Memory write enable: 1 when a write is accepted | TOP section 14.2 interconnect |
| o_mem_wr_addr | Output | LPARA_ADDR_W | Data (valid with o_mem_wr_en) | CLK-WR | 0 | Memory write address: the write pointer modulo the depth | TOP section 14.2 interconnect |
| o_mem_wr_data | Output | PARA_SFIFO_DATA_W | Data (valid with o_mem_wr_en) | CLK-WR | Not applicable | Memory write data: a copy of i_wr_data | TOP section 14.2 interconnect |
| o_req_wr | Output | 1 | Level (flop output) | CLK-WR | 0 | Software reset request register, launched toward the read side | TOP section 14.2 interconnect |
| i_ack_rd | Input | 1 | Level (flop output of the other domain) | CLK-RD launch, used in CLK-WR | Not applicable | Software reset acknowledge from the read side | TOP section 14.2 interconnect |

### 5.2 Interface groups and protocol

Follow TOP sections 6.3, 10 and 14.2 for handshake guards, timed pointer crossings, pulse qualification and storage validity. The corresponding read and write controllers use the selected storage implementation through the same memory interface.

## 6. Parameters

| Parameter | Default | Legal values | Effect |
|---|---|---|---|
| PARA_SFIFO_DEPTH | 8 | 2 or more | Capacity and pointer/address widths |
| PARA_SFIFO_DATA_W | 32 | 1 or more | Payload width |
| PARA_SFIFO_PTR_RETIME | 0 | 0 or 1 | Enable one receiving stage for pointer and reset handshake |

## 7. FSMs

The state and transition contract is in [TOP section 10.1](../VLSIT_SYNC_FIFO_HDS.md#101-modes-and-state-transitions). Hardware reset returns the controller to RUN.

![WR software reset FSM](../figures/sfifo_wr_reset_fsm.svg)

```json
{"page_name":"FSM_WR_RESET","out_name":"sfifo_wr_reset_fsm.drawio","function":"wr software reset controller","initial":"ENUM_ST_RUN","reset":{"signal":"i_rst_n_wr","active_level":"low"},"states":[{"name":"ENUM_ST_RUN","conditional_exit":true,"hold_conditions":["no request"]},{"name":"ENUM_ST_REQ","conditional_exit":true,"hold_conditions":["acknowledge pending"]},{"name":"ENUM_ST_PTR","conditional_exit":false,"hold_conditions":[]},{"name":"ENUM_ST_HOLD","conditional_exit":true,"hold_conditions":["request held low"]},{"name":"ENUM_ST_REL","conditional_exit":true,"hold_conditions":["flush pending"]}],"transitions":[{"src":"ENUM_ST_RUN","dst":"ENUM_ST_REQ","label":"request accepted"},{"src":"ENUM_ST_RUN","dst":"ENUM_ST_RUN","label":"no request"},{"src":"ENUM_ST_REQ","dst":"ENUM_ST_PTR","label":"acknowledge seen"},{"src":"ENUM_ST_REQ","dst":"ENUM_ST_REQ","label":"acknowledge pending"},{"src":"ENUM_ST_PTR","dst":"ENUM_ST_HOLD","label":"next clock edge"},{"src":"ENUM_ST_HOLD","dst":"ENUM_ST_REL","label":"request released"},{"src":"ENUM_ST_HOLD","dst":"ENUM_ST_HOLD","label":"request held low"},{"src":"ENUM_ST_REL","dst":"ENUM_ST_RUN","label":"read side flushed"},{"src":"ENUM_ST_REL","dst":"ENUM_ST_REL","label":"flush pending"}],"condition_aliases":[{"label":"request accepted","expression":"!i_rst_n_sw || reg_sw_rst_pend"},{"label":"acknowledge seen","expression":"w_ack_v"},{"label":"request released","expression":"i_rst_n_sw"},{"label":"read side flushed","expression":"!w_ack_v && (w_rptr_v == '0)"},{"label":"no request","expression":"i_rst_n_sw && !reg_sw_rst_pend"},{"label":"acknowledge pending","expression":"!w_ack_v"},{"label":"request held low","expression":"!i_rst_n_sw"},{"label":"flush pending","expression":"w_ack_v || (w_rptr_v != '0')"}],"layout":{"margin":160}}
```


## 8. Waveforms

![WF-001](../figures/waveforms/sfifo_wf001_write_into_empty.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"0101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0....1.0................................"},{"name":"i_wr_data","wave":"=....=.=................................","data":["00","a1","00"]},{"name":"o_full","wave":"0......................................."},{"name":"o_overflow","wave":"0......................................."}],["Read domain",{"name":"i_clk_rd","wave":"0101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0......................................."},{"name":"o_rd_data","wave":"x........=..............................","data":["a1"]},{"name":"o_empty","wave":"1........0.............................."},{"name":"o_underflow","wave":"0......................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=......=................................","data":["0","1"]},{"name":"read pointer (internal)","wave":"=.......................................","data":["0"]}]],"head":{"text":"WF-001 One write into an empty FIFO (PTR_RETIME = 0, equal clocks)"},"foot":{"text":"o_empty falls after the first read-clock edge that is later than the write edge."}}
```

![WF-003](../figures/waveforms/sfifo_wf003_full_overflow.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"0101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1...............0...........1.....0................................"},{"name":"i_wr_data","wave":"=..=.=.=.=.=.=.=.=.=...........=.=.=.=................................","data":["00","c1","c2","c3","c4","c5","c6","c7","c8","00","d1","d2","d3","00"]},{"name":"o_full","wave":"0..........1.................0...1...................................."},{"name":"o_overflow","wave":"0............1.......0.............1...0.............................."}],["Read domain",{"name":"i_clk_rd","wave":"0101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0........................1.0.........................................."},{"name":"o_rd_data","wave":"x......=...................=..........................................","data":["c1","c2"]},{"name":"o_empty","wave":"1......0.............................................................."},{"name":"o_underflow","wave":"0....................................................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=.=.....................=....................................","data":["0","1","2","3","4","5"]},{"name":"read pointer (internal)","wave":"=..........................=..........................................","data":["0","1"]}],["Threshold",{"name":"o_full_thr","wave":"0........1............................................................"}]],"head":{"text":"WF-003 FIFO full: writes rejected and o_overflow pulses (DEPTH = 4, threshold 3)"},"foot":{"text":"Writes 5 to 8 are rejected (one o_overflow pulse each); one read frees a place and a write is accepted again."}}
```

![WF-005](../figures/waveforms/sfifo_wf005_thresholds.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1.............0......................................................"},{"name":"i_wr_data","wave":"=..=.=.=.=.=.=.=.=......................................................","data":["00","31","32","33","34","35","36","37","00"]},{"name":"o_full","wave":"0......................................................................."},{"name":"o_overflow","wave":"0......................................................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0........................1...............0.............................."},{"name":"o_rd_data","wave":"x......=...................=.=.=.=.=.=.x................................","data":["31","32","33","34","35","36","37"]},{"name":"o_empty","wave":"1......0...............................1................................"},{"name":"o_underflow","wave":"0........................................1.0............................"}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=.=.=.=.=......................................................","data":["0","1","2","3","4","5","6","7"]},{"name":"read pointer (internal)","wave":"=..........................=.=.=.=.=.=.=................................","data":["0","1","2","3","4","5","6","7"]}],["Thresholds",{"name":"o_full_thr","wave":"0..............1...............0........................................"},{"name":"o_empty_thr","wave":"1..........0.......................1...................................."}]],"head":{"text":"WF-005 Thresholds: o_full_thr at occupancy >= 6, o_empty_thr at occupancy <= 2 (DEPTH = 8)"},"foot":{"text":"o_full_thr is the write view, o_empty_thr the read view of the occupancy."}}
```

![WF-012](../figures/waveforms/sfifo_wf012_pointer_wrap_depth5.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1...........................0........................................"},{"name":"i_wr_data","wave":"=..=.=.=.=.=.=.=.=.=.=.=.=.=.=.=........................................","data":["00","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","00"]},{"name":"o_full","wave":"0......................................................................."},{"name":"o_overflow","wave":"0......................................................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"01...........................................0.........................."},{"name":"o_rd_data","wave":"x......=.=.=.=.=.=.=.=.=.=.=.=.=.=.=....................................","data":["61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6a"]},{"name":"o_empty","wave":"1......0...........................1...................................."},{"name":"o_underflow","wave":"0..1.....0...........................1.........0........................"}],["Pointers (modulo 2 x DEPTH = 10)",{"name":"write pointer (internal)","wave":"=....=.=.=.=.=.=.=.=.=.=.=.=.=.=........................................","data":["0","1","2","3","4","5","6","7","8","9","0","1","2","3","4"]},{"name":"read pointer (internal)","wave":"=........=.=.=.=.=.=.=.=.=.=.=.=.=.=....................................","data":["0","1","2","3","4","5","6","7","8","9","0","1","2","3","4"]},{"name":"memory write address","wave":"=....=.=.=.=.=.=.=.=.=.=.=.=.=.=........................................","data":["0","1","2","3","4","0","1","2","3","4","0","1","2","3","4"]},{"name":"memory read address","wave":"=......=.=.=.=.=.=.=.=.=.=.=.=.=.=......................................","data":["0","1","2","3","4","0","1","2","3","4","0","1","2","3","4"]}]],"head":{"text":"WF-012 Pointer and address wrap with DEPTH = 5 (pointer 0 to 9, address 0 to 4)"},"foot":{"text":"The pointer counts modulo 10, the address is the pointer modulo 5; no word is lost at the wrap."}}
```

![WF-014](../figures/waveforms/sfifo_wf014_software_reset_pulse_full.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"01010101010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1.................................0.........................................."},{"name":"i_wr_data","wave":"=..=.=.=.=.=.=.=.=.=.=.=.=.=.=.=.=.=.=..........................................","data":["00","91","92","93","94","95","96","97","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","00"]},{"name":"o_full","wave":"0..........1...................0................................................"},{"name":"o_overflow","wave":"0............1...0.............................................................."}],["Read domain",{"name":"i_clk_rd","wave":"01010101010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0..............................................................................."},{"name":"o_rd_data","wave":"x......=...........................=............................................","data":["91","a8"]},{"name":"o_empty","wave":"1......0.........1.................0............................................"},{"name":"o_underflow","wave":"0..............................................................................."}],["Software reset",{"name":"i_rst_n_sw","wave":"1..............0.1.............................................................."},{"name":"o_sw_rst_busy","wave":"0................1.............0................................................"},{"name":"write FSM (internal)","wave":"=................=.....=.=.=...=................................................","data":["RUN","REQ","PTR","HOLD","REL","RUN"]},{"name":"req_wr (internal)","wave":"0................1.........0...................................................."},{"name":"read FSM (internal)","wave":"=..................=.=.......=..................................................","data":["RUN","RST","ACK","RUN"]},{"name":"ack_rd (internal)","wave":"0....................1.......0.................................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=.=.............=.......=.=.=..........................................","data":["0","1","2","3","4","0","1","2","3"]},{"name":"read pointer (internal)","wave":"=...............................................................................","data":["0"]}]],"head":{"text":"WF-014 One-cycle software reset pulse while the FIFO is full (DEPTH = 4)"},"foot":{"text":"A one-cycle low pulse starts the whole sequence; the FIFO is empty again when o_sw_rst_busy falls."}}
```

![WF-016](../figures/waveforms/sfifo_wf016_second_software_reset.svg)

```wavedrom
{"signal":[["REQ replay",{"name":"i_rst_n_sw","wave":"10101........."},{"name":"reg_sw_rst_pend","wave":"0..1.........0"},{"name":"o_sw_rst_busy","wave":"01..........01"},{"name":"o_rd_blk","wave":"0.1.......0..."},{"name":"write reset state","wave":"==....===...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}],{},["PTR replay",{"name":"i_rst_n_sw","wave":"101....01....."},{"name":"reg_sw_rst_pend","wave":"0......1.....0"},{"name":"o_sw_rst_busy","wave":"01..........01"},{"name":"o_rd_blk","wave":"0.1.......0..."},{"name":"write reset state","wave":"==....===...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}],{},["HOLD replay",{"name":"i_rst_n_sw","wave":"101.....01....."},{"name":"reg_sw_rst_pend","wave":"0.......1.....0"},{"name":"o_sw_rst_busy","wave":"01...........01"},{"name":"o_rd_blk","wave":"0.1........0..."},{"name":"write reset state","wave":"==....==.=...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}],{},["REL replay",{"name":"i_rst_n_sw","wave":"10......101..."},{"name":"reg_sw_rst_pend","wave":"0........1...0"},{"name":"o_sw_rst_busy","wave":"01..........01"},{"name":"o_rd_blk","wave":"0.1.......0..."},{"name":"write reset state","wave":"==....===...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}]],"head":{"text":"WF-016 Distinct software reset request, sampled at write edges"},"config":{"hscale":2}}
```

## 9. Registers used

No software-visible registers. The internal control and data registers are shown in section 4.1.

## 10. PPA

The reference write path measured 24 generic levels through the write-side status logic. The reference frequency is 500 MHz per domain. See TOP sections 13.1 and 13.2 for depth budgets. Area and power depend on the chosen library, memory implementation and switching activity and remain open under OI-001.

## 11. Reset, errors and corner cases

TOP sections 7.3, 10.5 and 10.7 define reset behavior. Payload storage has no reset. Flag logic prevents entries invalidated by reset from becoming visible. TOP section 12 defines rejection and pulse behavior.

## 12. Verification notes

TEST-009 and TEST-010 check software resets. TEST-003 or TEST-004 checks invalid transfers. The reset scenarios check status at the same edge as the FSM and the later servicing of pending flush requests.

## 13. Open items

Area, power and STA are tracked by TOP OI-001.
