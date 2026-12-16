---
module: m_vlsit_sfifo_mem
top_specification: ../VLSIT_SYNC_FIFO_HDS.md
revision: "0.2"
---

# M03. m_vlsit_sfifo_mem module specification

## 1. Overview

Parent: m_vlsit_sfifo_top, instance u_vlsit_sfifo_mem. One write port and one registered read port for either storage implementation. Domains: CLK-WR and CLK-RD. TOP requirements: REQ-FUNC-001, REQ-FUNC-002, REQ-FUNC-003, REQ-FUNC-006, REQ-RTL-002.

## 2. Features

| ID | Feature | Applicability | Requirement |
|---|---|---|---|
| MF-01 | Store one word | All supported configurations | REQ-FUNC-001 |
| MF-02 | Capture the addressed word | All supported configurations | REQ-FUNC-002, REQ-FUNC-003 |
| MF-03 | Select storage implementation | All supported configurations | REQ-RTL-002 |

## 3. Functions

| ID | Function | Trigger | Observable result | Latency | Requirement |
|---|---|---|---|---|---|
| MFN-01 | Store one word | Write edge with i_wr_en high | Store at the selected write address | Same edge | REQ-FUNC-001 |
| MFN-02 | Capture the addressed word | Read edge | Register old data on same-address coincident write and read | Registered read output | REQ-FUNC-002, REQ-FUNC-003 |
| MFN-03 | Select storage implementation | Elaboration parameter | Array or library SRAM with matching FIFO-visible behavior | Elaboration only | REQ-RTL-002 |

## 4. Architecture

### 4.1 Function blocks and child instances

| Block | Type | Function | State elements | Inputs | Outputs |
|---|---|---|---|---|---|
| Macro enable conversion | function | Invert the write-enable sense and provide the constant read enable | None | Write enable and macro selection | Macro wrapper enable inputs |
| u_vlsit_sfifo_ram_macro | instance | Store and read the word through the library interface | Library-owned SRAM and read register | Clocks, controls, addresses and payload | Registered macro data |
| Array storage | function | Store written words and register the addressed word | Resetless array and read data register | Clocks, write enable, addresses and payload | Registered array data |
| Read data output | function | Expose the selected implementation's registered read output | None | Registered macro or array data | o_rd_data |

### 4.2 Block diagram

![One write port and one registered read port for either storage implementation](figures/m_vlsit_sfifo_mem_block_diagram.svg)

```json
{"page_name":"BLOCK_DIAGRAM","out_name":"m_vlsit_sfifo_mem_block_diagram.drawio","layout":{"gap_h":110,"gap_v":95,"margin":40,"block_h":60},"top":{"frame_label":["m_vlsit_sfifo_mem","(module boundary)"],"block_label":["m_vlsit_sfifo_mem","(module boundary)"],"block_row":["m_vlsit_sfifo_mem","SyncFIFO module.","TOP section 14.2"]},"frame_row":["m_vlsit_sfifo_mem","Module boundary.","TOP section 14.2"],"frame_interfaces":[],"blocks":[{"key":"A","label":["Macro enable conversion","(function)"],"block_type":"function","width":220,"row":0,"col":0,"row_name":"Macro enable conversion","function":"Converts the enables to the active-low library convention.","source":"Module section 4.1"},{"key":"B","label":["u_vlsit_sfifo_ram_macro","(m_vlsit_sfifo_ram_macro)"],"block_type":"instance","width":260,"row":0,"col":1,"row_name":"u_vlsit_sfifo_ram_macro","function":"Stores words in the SRAM library implementation.","source":"Module section 4.1"},{"key":"C","label":["Array storage","(function)"],"block_type":"function","width":140,"row":1,"col":0,"row_name":"Array storage","function":"Stores words in the default resetless flop array and captures the selected read word.","source":"Module section 4.1"},{"key":"D","label":["Read data output","(function)"],"block_type":"function","width":160,"row":1,"col":1,"row_name":"Read data output","function":"Returns the registered read word from the selected implementation.","source":"Module section 4.1"}],"connectors":[{"id":"EN","src":"A","src_side":"R","dst":"B","dst_side":"L"},{"id":"MRD","src":"B","src_side":"B","dst":"D","dst_side":"T"},{"id":"ARD","src":"C","src_side":"R","dst":"D","dst_side":"L"}],"externals":[],"nets":[],"interfaces":[{"id":"EN","name":"macro enables","category":"internal","active":"A -> B","signals":"w_wr_en_n, w_rd_en_n"},{"id":"MRD","name":"registered macro data","category":"internal","active":"B -> D","signals":"o_rd_data"},{"id":"ARD","name":"registered array data","category":"internal","active":"C -> D","signals":"reg_rd_data"}],"library_sha256":"15DFB183E267D2A94F8CAB316E01EB3D2E9D2F9C006DC816790A394F4123506C"}
```

## 5. Interface

### 5.1 Port table

| Port | Direction | Width | Signal type | Clock domain | Reset value | Function | Connected to |
|---|---|---|---|---|---|---|---|
| i_clk_wr | Input | 1 | Clock (rising edge) | CLK-WR | Not applicable | Write-port clock | TOP section 14.2 interconnect |
| i_wr_en | Input | 1 | Level (qualifies i_wr_addr and i_wr_data) | CLK-WR | 0 | Write enable | TOP section 14.2 interconnect |
| i_wr_addr | Input | LPARA_ADDR_W | Data (valid with i_wr_en) | CLK-WR | Not applicable | Write address | TOP section 14.2 interconnect |
| i_wr_data | Input | PARA_SFIFO_DATA_W | Data (valid with i_wr_en) | CLK-WR | Not applicable | Write data | TOP section 14.2 interconnect |
| i_clk_rd | Input | 1 | Clock (rising edge) | CLK-RD | Not applicable | Read-port clock | TOP section 14.2 interconnect |
| i_rd_addr | Input | LPARA_ADDR_W | Data (valid every cycle) | CLK-RD | Not applicable | Read address, sampled in every read-clock cycle | TOP section 14.2 interconnect |
| o_rd_data | Output | PARA_SFIFO_DATA_W | Data (registered; valid one cycle after the address) | CLK-RD | Not defined (not reset) | Read data: the word of the read address one read-clock cycle later | TOP section 14.2 interconnect |

### 5.2 Interface groups and protocol

Follow TOP sections 6.3, 10 and 14.2 for handshake guards, timed pointer crossings, pulse qualification and storage validity. The corresponding read and write controllers use the selected storage implementation through the same memory interface.

## 6. Parameters

| Parameter | Default | Legal values | Effect |
|---|---|---|---|
| PARA_SFIFO_DEPTH | 8 | 2 or more | Capacity and pointer/address widths |
| PARA_SFIFO_DATA_W | 32 | 1 or more | Payload width |
| PARA_SFIFO_MEM_USE_MACRO | 0 | 0 or 1 | Select array or macro storage |

## 7. FSMs

None: storage ports have no finite-state controller.

## 8. Waveforms

![WF-001](../figures/waveforms/sfifo_wf001_write_into_empty.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"0101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0....1.0................................"},{"name":"i_wr_data","wave":"=....=.=................................","data":["00","a1","00"]},{"name":"o_full","wave":"0......................................."},{"name":"o_overflow","wave":"0......................................."}],["Read domain",{"name":"i_clk_rd","wave":"0101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0......................................."},{"name":"o_rd_data","wave":"x........=..............................","data":["a1"]},{"name":"o_empty","wave":"1........0.............................."},{"name":"o_underflow","wave":"0......................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=......=................................","data":["0","1"]},{"name":"read pointer (internal)","wave":"=.......................................","data":["0"]}]],"head":{"text":"WF-001 One write into an empty FIFO (PTR_RETIME = 0, equal clocks)"},"foot":{"text":"o_empty falls after the first read-clock edge that is later than the write edge."}}
```

![WF-002](../figures/waveforms/sfifo_wf002_read_show_ahead.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1.....0......................................"},{"name":"i_wr_data","wave":"=..=.=.=.=......................................","data":["00","b1","b2","b3","00"]},{"name":"o_full","wave":"0..............................................."},{"name":"o_overflow","wave":"0..............................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0................1.....0........................"},{"name":"o_rd_data","wave":"x......=...........=.=.x........................","data":["b1","b2","b3"]},{"name":"o_empty","wave":"1......0...............1........................"},{"name":"o_underflow","wave":"0..............................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=......................................","data":["0","1","2","3"]},{"name":"read pointer (internal)","wave":"=..................=.=.=........................","data":["0","1","2","3"]}]],"head":{"text":"WF-002 Three reads, show-ahead data (PTR_RETIME = 0, equal clocks)"},"foot":{"text":"o_rd_data already shows the next word after each accepted read; o_empty rises with the last read."}}
```

![WF-003](../figures/waveforms/sfifo_wf003_full_overflow.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"0101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1...............0...........1.....0................................"},{"name":"i_wr_data","wave":"=..=.=.=.=.=.=.=.=.=...........=.=.=.=................................","data":["00","c1","c2","c3","c4","c5","c6","c7","c8","00","d1","d2","d3","00"]},{"name":"o_full","wave":"0..........1.................0...1...................................."},{"name":"o_overflow","wave":"0............1.......0.............1...0.............................."}],["Read domain",{"name":"i_clk_rd","wave":"0101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"0........................1.0.........................................."},{"name":"o_rd_data","wave":"x......=...................=..........................................","data":["c1","c2"]},{"name":"o_empty","wave":"1......0.............................................................."},{"name":"o_underflow","wave":"0....................................................................."}],["Pointers",{"name":"write pointer (internal)","wave":"=....=.=.=.=.....................=....................................","data":["0","1","2","3","4","5"]},{"name":"read pointer (internal)","wave":"=..........................=..........................................","data":["0","1"]}],["Threshold",{"name":"o_full_thr","wave":"0........1............................................................"}]],"head":{"text":"WF-003 FIFO full: writes rejected and o_overflow pulses (DEPTH = 4, threshold 3)"},"foot":{"text":"Writes 5 to 8 are rejected (one o_overflow pulse each); one read frees a place and a write is accepted again."}}
```

![WF-004](../figures/waveforms/sfifo_wf004_empty_underflow.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..........1.0.................................."},{"name":"i_wr_data","wave":"=..........=.=..................................","data":["00","e1","00"]},{"name":"o_full","wave":"0..............................................."},{"name":"o_overflow","wave":"0..............................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"01...........................0.................."},{"name":"o_rd_data","wave":"x..............=.x..............................","data":["e1"]},{"name":"o_empty","wave":"1..............0.1.............................."},{"name":"o_underflow","wave":"0..1.............0.1...........0................"}],["Pointers",{"name":"write pointer (internal)","wave":"=............=..................................","data":["0","1"]},{"name":"read pointer (internal)","wave":"=................=..............................","data":["0","1"]}]],"head":{"text":"WF-004 Read of an empty FIFO: o_underflow pulses (DEPTH = 4)"},"foot":{"text":"i_rd_en is held high: every rejected read gives one o_underflow pulse in the next cycle."}}
```

![WF-012](../figures/waveforms/sfifo_wf012_pointer_wrap_depth5.svg)

```wavedrom
{"signal":[["Write domain",{"name":"i_clk_wr","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_wr_en","wave":"0..1...........................0........................................"},{"name":"i_wr_data","wave":"=..=.=.=.=.=.=.=.=.=.=.=.=.=.=.=........................................","data":["00","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","00"]},{"name":"o_full","wave":"0......................................................................."},{"name":"o_overflow","wave":"0......................................................................."}],["Read domain",{"name":"i_clk_rd","wave":"010101010101010101010101010101010101010101010101010101010101010101010101"},{"name":"i_rd_en","wave":"01...........................................0.........................."},{"name":"o_rd_data","wave":"x......=.=.=.=.=.=.=.=.=.=.=.=.=.=.=....................................","data":["61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6a"]},{"name":"o_empty","wave":"1......0...........................1...................................."},{"name":"o_underflow","wave":"0..1.....0...........................1.........0........................"}],["Pointers (modulo 2 x DEPTH = 10)",{"name":"write pointer (internal)","wave":"=....=.=.=.=.=.=.=.=.=.=.=.=.=.=........................................","data":["0","1","2","3","4","5","6","7","8","9","0","1","2","3","4"]},{"name":"read pointer (internal)","wave":"=........=.=.=.=.=.=.=.=.=.=.=.=.=.=....................................","data":["0","1","2","3","4","5","6","7","8","9","0","1","2","3","4"]},{"name":"memory write address","wave":"=....=.=.=.=.=.=.=.=.=.=.=.=.=.=........................................","data":["0","1","2","3","4","0","1","2","3","4","0","1","2","3","4"]},{"name":"memory read address","wave":"=......=.=.=.=.=.=.=.=.=.=.=.=.=.=......................................","data":["0","1","2","3","4","0","1","2","3","4","0","1","2","3","4"]}]],"head":{"text":"WF-012 Pointer and address wrap with DEPTH = 5 (pointer 0 to 9, address 0 to 4)"},"foot":{"text":"The pointer counts modulo 10, the address is the pointer modulo 5; no word is lost at the wrap."}}
```

## 9. Registers used

No software-visible registers. The internal control and data registers are shown in section 4.1.

## 10. PPA

The two implementations differ in storage cost. The generic macro model is a functional proxy for the library macro. The reference frequency is 500 MHz per domain. See TOP sections 13.1 and 13.2 for depth budgets. Area and power depend on the chosen library, memory implementation and switching activity and remain open under OI-001.

## 11. Reset, errors and corner cases

TOP sections 7.3, 10.5 and 10.7 define reset behavior. Payload storage has no reset. Flag logic prevents entries invalidated by reset from becoming visible. TOP section 12 defines rejection and pulse behavior.

## 12. Verification notes

TEST-012 compares macro and array at identical depth, data width and retime settings using common vectors. TEST-008 covers non-power-of-two wrapping.

## 13. Open items

Area, power and STA are tracked by TOP OI-001.
