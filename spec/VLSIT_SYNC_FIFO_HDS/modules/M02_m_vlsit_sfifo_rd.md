---
module: m_vlsit_sfifo_rd
top_specification: ../VLSIT_SYNC_FIFO_HDS.md
revision: "0.2"
---

# M02. m_vlsit_sfifo_rd module specification

## 1. Overview

Parent: m_vlsit_sfifo_top, instance u_vlsit_sfifo_rd. Read-side acceptance, show-ahead pointer, flags and acknowledgement. Domains: CLK-RD / RST-RD. TOP requirements: REQ-FUNC-002, REQ-FUNC-005, REQ-FUNC-007, REQ-FUNC-009, REQ-SRST-003, REQ-SRST-004.

## 2. Features

| ID | Feature | Applicability | Requirement |
|---|---|---|---|
| MF-01 | Accept read and address the next word | All supported configurations | REQ-FUNC-002 |
| MF-02 | Update empty status and rejection pulse | All supported configurations | REQ-FUNC-005, REQ-FUNC-007, REQ-FUNC-009 |
| MF-03 | Block and acknowledge software reset | All supported configurations | REQ-SRST-003, REQ-SRST-004 |

## 3. Functions

| ID | Function | Trigger | Observable result | Latency | Requirement |
|---|---|---|---|---|---|
| MFN-01 | Accept read and address the next word | Read request on CLK-RD with empty and reset block clear | Consume visible word and select next read address | Same acceptance edge | REQ-FUNC-002 |
| MFN-02 | Update empty status and rejection pulse | Read edge with visible write pointer and read request | Register empty and the threshold flag, report an unblocked rejected read | One registered edge | REQ-FUNC-005, REQ-FUNC-007, REQ-FUNC-009 |
| MFN-03 | Block and acknowledge software reset | Visible request from the write side | Block read, clear pointer, acknowledge, then release after flush check | Section 10.7 | REQ-SRST-003, REQ-SRST-004 |

## 4. Architecture

### 4.1 Function blocks and child instances

| Block | Type | Function | State elements | Inputs | Outputs |
|---|---|---|---|---|---|
| Reset handshake | function | Block and flush the read side | FSM and acknowledge flops | Visible write request and pointer | Read block, pointer clear and acknowledge |
| Read pointer and flags | function | Accept reads and determine occupancy flags | Read pointer, empty, threshold and underflow flops, optional pointer and request retiming flops | Read request, write pointer and read block | Read status and next pointer |
| Show-ahead address | function | Fold the next read pointer into the configured depth | None | Next read pointer | Storage read address |

### 4.2 Block diagram

![Read-side acceptance, show-ahead pointer, flags and acknowledgement](figures/m_vlsit_sfifo_rd_block_diagram.svg)

```json
{"page_name":"BLOCK_DIAGRAM","out_name":"m_vlsit_sfifo_rd_block_diagram.drawio","layout":{"gap_h":110,"gap_v":95,"margin":40,"block_h":60},"top":{"frame_label":["m_vlsit_sfifo_rd","(module boundary)"],"block_label":["m_vlsit_sfifo_rd","(module boundary)"],"block_row":["m_vlsit_sfifo_rd","SyncFIFO module.","TOP section 14.2"]},"frame_row":["m_vlsit_sfifo_rd","Module boundary.","TOP section 14.2"],"frame_interfaces":[],"blocks":[{"key":"A","label":["Reset handshake","(function)"],"block_type":"function","width":160,"row":0,"col":0,"row_name":"Reset handshake","function":"Blocks reads and controls pointer clearing and acknowledge.","source":"Module section 4.1"},{"key":"B","label":["Read pointer and flags","(function)"],"block_type":"function","width":220,"row":0,"col":1,"row_name":"Read pointer and flags","function":"Advances the read pointer and updates read-side status.","source":"Module section 4.1"},{"key":"C","label":["Show-ahead address","(function)"],"block_type":"function","width":180,"row":1,"col":1,"row_name":"Show-ahead address","function":"Folds the next read pointer into the storage range.","source":"Module section 4.1"}],"connectors":[{"id":"BLK","src":"A","src_side":"R","dst":"B","dst_side":"L"},{"id":"RDI","src":"B","src_side":"B","dst":"C","dst_side":"T"}],"externals":[],"nets":[],"interfaces":[{"id":"BLK","name":"read block and pointer clear","category":"internal","active":"A -> B","signals":"w_rd_blk, w_fsm_srst_current_state"},{"id":"RDI","name":"next read pointer","category":"internal","active":"B -> C","signals":"w_rptr_nxt"}],"library_sha256":"15DFB183E267D2A94F8CAB316E01EB3D2E9D2F9C006DC816790A394F4123506C"}
```

## 5. Interface

### 5.1 Port table

| Port | Direction | Width | Signal type | Clock domain | Reset value | Function | Connected to |
|---|---|---|---|---|---|---|---|
| i_clk_rd | Input | 1 | Clock (free running, rising edge) | CLK-RD | Not applicable | Read-domain clock | TOP boundary |
| i_rst_n_rd | Input | 1 | Reset (active-low level, asynchronous assertion, release synchronous to i_clk_rd outside the IP) | CLK-RD | Not applicable | Hardware reset of all read-domain state | TOP boundary |
| i_rd_en | Input | 1 | Level (request, active-high; held high gives one read per cycle) | CLK-RD | 0 | Read request: accepted when i_rd_en = 1 and o_empty = 0 | TOP boundary |
| i_empty_thr | Input | LPARA_OCC_W | Static (quasi-static: set before use and not changed while the FIFO is in use) | static, no clock | Not applicable | Threshold of o_empty_thr, an occupancy value | TOP boundary |
| o_rd_data | Output | PARA_SFIFO_DATA_W | Data (valid when o_empty = 0) | CLK-RD | Not defined until the first word is stored (not reset) | Word at the read pointer (show-ahead); the memory output register | TOP boundary |
| o_empty | Output | 1 | Level (flag: flop output ORed with the block term) | CLK-RD | 1 | FIFO has no word visible to the read side; also 1 while reads are blocked by the software reset | TOP boundary |
| o_empty_thr | Output | 1 | Level (flag: flop output, selected by the block term) | CLK-RD | 1 | Occupancy in the read view is at or below i_empty_thr; while reads are blocked it is 1 | TOP boundary |
| o_underflow | Output | 1 | Pulse (1 read-clock cycle, flop output, not sticky) | CLK-RD | 0 | A read was requested while the FIFO was empty and was dropped | TOP boundary |
| o_rd_blk | Output | 1 | Level (combinational: the request term ORed with the state decode of the read reset FSM, no new logic) | CLK-RD | 0 | Read side blocked by the software reset: 1 while the visible reset request is 1 or the read reset FSM is not in RUN; it is the term that forces o_empty and o_empty_thr to 1. Added for a consumer that holds read-ahead entries and must discard them when the FIFO is flushed (AES-GCM accelerator, its DEC-053); every other user leaves it open | TOP boundary |
| i_wr_ptr | Input | LPARA_PTR_W | Data (valid at every edge; a flop output of the other domain) | CLK-WR launch, used in CLK-RD | Not applicable | Write pointer from m_vlsit_sfifo_wr | TOP section 14.2 interconnect |
| o_rd_ptr | Output | LPARA_PTR_W | Data (flop output; changes at the edge that accepts a read) | CLK-RD | 0 | Read pointer register, launched toward m_vlsit_sfifo_wr | TOP section 14.2 interconnect |
| o_mem_rd_addr | Output | LPARA_ADDR_W | Data (valid every cycle; the memory is read in every cycle) | CLK-RD | 0 | Memory read address: the next read pointer modulo the depth (show-ahead) | TOP section 14.2 interconnect |
| i_mem_rd_data | Input | PARA_SFIFO_DATA_W | Data (valid one cycle after the address) | CLK-RD | Not applicable | Memory read data (output register of the memory) | TOP section 14.2 interconnect |
| i_req_wr | Input | 1 | Level (flop output of the other domain) | CLK-WR launch, used in CLK-RD | Not applicable | Software reset request from the write side | TOP section 14.2 interconnect |
| o_ack_rd | Output | 1 | Level (flop output) | CLK-RD | 0 | Software reset acknowledge register, launched toward the write side | TOP section 14.2 interconnect |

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

![RD software reset FSM](../figures/sfifo_rd_reset_fsm.svg)

```json
{"page_name":"FSM_RD_RESET","out_name":"sfifo_rd_reset_fsm.drawio","function":"rd software reset controller","initial":"ENUM_ST_RUN","reset":{"signal":"i_rst_n_rd","active_level":"low"},"states":[{"name":"ENUM_ST_RUN","conditional_exit":true,"hold_conditions":["no request"]},{"name":"ENUM_ST_RST","conditional_exit":false,"hold_conditions":[]},{"name":"ENUM_ST_ACK","conditional_exit":true,"hold_conditions":["flush pending"]}],"transitions":[{"src":"ENUM_ST_RUN","dst":"ENUM_ST_RST","label":"request seen"},{"src":"ENUM_ST_RUN","dst":"ENUM_ST_RUN","label":"no request"},{"src":"ENUM_ST_RST","dst":"ENUM_ST_ACK","label":"next clock edge"},{"src":"ENUM_ST_ACK","dst":"ENUM_ST_RUN","label":"write side flushed"},{"src":"ENUM_ST_ACK","dst":"ENUM_ST_ACK","label":"flush pending"}],"condition_aliases":[{"label":"request seen","expression":"w_req_v"},{"label":"write side flushed","expression":"!w_req_v && (w_wptr_v == '0)"},{"label":"no request","expression":"!w_req_v"},{"label":"flush pending","expression":"w_req_v || (w_wptr_v != '0')"}],"layout":{"margin":160}}
```


## 8. Waveforms

![WF-002](../figures/waveforms/sfifo_wf002_read_show_ahead.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1.....0......................................"},{"name":"i_wr_data","wave":"=..=.=.=.=......................................","data":["00","b1","b2","b3","00"]},{"name":"o_full","wave":"0..............................................."},{"name":"o_overflow","wave":"0..............................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0................1.....0........................"},{"name":"o_rd_data","wave":"x......=...........=.=.x........................","data":["b1","b2","b3"]},{"name":"o_empty","wave":"1......0...............1........................"},{"name":"o_underflow","wave":"0..............................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=......................................","data":["0","1","2","3"]},{"name":"read pointer (internal)","wave":"=..................=.=.=........................","data":["0","1","2","3"]}]],"head":{"text":"WF-002 Three reads, show-ahead data (PTR_RETIME = 0, equal clocks)"},"foot":{"text":"o_rd_data already shows the next word after each accepted read; o_empty rises with the last read."}}
```

![WF-004](../figures/waveforms/sfifo_wf004_empty_underflow.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..........1.0.................................."},{"name":"i_wr_data","wave":"=..........=.=..................................","data":["00","e1","00"]},{"name":"o_full","wave":"0..............................................."},{"name":"o_overflow","wave":"0..............................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"01...........................0.................."},{"name":"o_rd_data","wave":"x..............=.x..............................","data":["e1"]},{"name":"o_empty","wave":"1..............0.1.............................."},{"name":"o_underflow","wave":"0..1.............0.1...........0................"}],["Pointers",{"name":"write pointer (internal)","wave":"=............=..................................","data":["0","1"]},{"name":"read pointer (internal)","wave":"=................=..............................","data":["0","1"]}]],"head":{"text":"WF-004 Read of an empty FIFO: o_underflow pulses (DEPTH = 4)"},"foot":{"text":"i_rd_en is held high: every rejected read gives one o_underflow pulse in the next cycle."}}
```

![WF-005](../figures/waveforms/sfifo_wf005_thresholds.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1.............0......................................................"},{"name":"i_wr_data","wave":"=..=.=.=.=.=.=.=.=......................................................","data":["00","31","32","33","34","35","36","37","00"]},{"name":"o_full","wave":"0......................................................................."},{"name":"o_overflow","wave":"0......................................................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0........................1...............0.............................."},{"name":"o_rd_data","wave":"x......=...................=.=.=.=.=.=.x................................","data":["31","32","33","34","35","36","37"]},{"name":"o_empty","wave":"1......0...............................1................................"},{"name":"o_underflow","wave":"0........................................1.0............................"}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=.=.=.=.=......................................................","data":["0","1","2","3","4","5","6","7"]},{"name":"read pointer (internal)","wave":"=..........................=.=.=.=.=.=.=................................","data":["0","1","2","3","4","5","6","7"]}],["Thresholds",{"name":"o_full_thr","wave":"0..............1...............0........................................"},{"name":"o_empty_thr","wave":"1..........0.......................1...................................."}]],"head":{"text":"WF-005 Thresholds: o_full_thr at occupancy >= 6, o_empty_thr at occupancy <= 2 (DEPTH = 8)"},"foot":{"text":"o_full_thr is the write view, o_empty_thr the read view of the occupancy."}}
```

![WF-013](../figures/waveforms/sfifo_wf013_software_reset.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"01010101010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1.....0...............1...........0.........................................."},{"name":"i_wr_data","wave":"=..=.=.=.=...............=.=.=.=.=.=.=..........................................","data":["00","71","72","73","00","81","82","83","84","85","86","00"]},{"name":"o_full","wave":"0..............1...............0................................................"},{"name":"o_overflow","wave":"0..............................................................................."}],["Read domain",{"name":"i_clk_rd","wave":"01010101010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0..............1.0.............................................................."},{"name":"o_rd_data","wave":"x......=.........=...=.............=............................................","data":["71","72","71","84"]},{"name":"o_empty","wave":"1......0.........1.................0............................................"},{"name":"o_underflow","wave":"0..............................................................................."}],["Software reset",{"name":"i_rst_n_sw","wave":"1..............0.....1.........................................................."},{"name":"o_sw_rst_busy","wave":"0................1.............0................................................"},{"name":"write FSM (internal)","wave":"=................=.....=.=.=...=................................................","data":["RUN","REQ","PTR","HOLD","REL","RUN"]},{"name":"req_wr (internal)","wave":"0................1.........0...................................................."},{"name":"read FSM (internal)","wave":"=..................=.=.......=..................................................","data":["RUN","RST","ACK","RUN"]},{"name":"ack_rd (internal)","wave":"0....................1.......0.................................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=...............=.......=.=.=..........................................","data":["0","1","2","3","0","1","2","3"]},{"name":"read pointer (internal)","wave":"=................=...=..........................................................","data":["0","1","0"]}]],"head":{"text":"WF-013 Software reset requested with i_rst_n_sw = 0 (DEPTH = 4, PTR_RETIME = 0)"},"foot":{"text":"The read side resets first and acknowledges, then the write side; writes are blocked until o_sw_rst_busy is 0."}}
```

![WF-016](../figures/waveforms/sfifo_wf016_second_software_reset.svg)

```wavedrom
{"signal":[["REQ replay",{"name":"i_rst_n_sw","wave":"10101........."},{"name":"reg_sw_rst_pend","wave":"0..1.........0"},{"name":"o_sw_rst_busy","wave":"01..........01"},{"name":"o_rd_blk","wave":"0.1.......0..."},{"name":"write reset state","wave":"==....===...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}],{},["PTR replay",{"name":"i_rst_n_sw","wave":"101....01....."},{"name":"reg_sw_rst_pend","wave":"0......1.....0"},{"name":"o_sw_rst_busy","wave":"01..........01"},{"name":"o_rd_blk","wave":"0.1.......0..."},{"name":"write reset state","wave":"==....===...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}],{},["HOLD replay",{"name":"i_rst_n_sw","wave":"101.....01....."},{"name":"reg_sw_rst_pend","wave":"0.......1.....0"},{"name":"o_sw_rst_busy","wave":"01...........01"},{"name":"o_rd_blk","wave":"0.1........0..."},{"name":"write reset state","wave":"==....==.=...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}],{},["REL replay",{"name":"i_rst_n_sw","wave":"10......101..."},{"name":"reg_sw_rst_pend","wave":"0........1...0"},{"name":"o_sw_rst_busy","wave":"01..........01"},{"name":"o_rd_blk","wave":"0.1.......0..."},{"name":"write reset state","wave":"==....===...==","data":["RUN","REQ","PTR","HOLD","REL","RUN","REQ"]}]],"head":{"text":"WF-016 Distinct software reset request, sampled at write edges"},"config":{"hscale":2}}
```

## 9. Registers used

No software-visible registers. The internal control and data registers are shown in section 4.1.

## 10. PPA

The reference read path measured 22 generic levels through read-side status logic. The reference frequency is 500 MHz per domain. See TOP sections 13.1 and 13.2 for depth budgets. Area and power depend on the chosen library, memory implementation and switching activity and remain open under OI-001.

## 11. Reset, errors and corner cases

TOP sections 7.3, 10.5 and 10.7 define reset behavior. Payload storage has no reset. Flag logic prevents entries invalidated by reset from becoming visible. TOP section 12 defines rejection and pulse behavior.

## 12. Verification notes

TEST-009 and TEST-010 check software resets. TEST-003 or TEST-004 checks invalid transfers. The reset scenarios check status at the same edge as the FSM and the later servicing of pending flush requests.

## 13. Open items

Area, power and STA are tracked by TOP OI-001.
