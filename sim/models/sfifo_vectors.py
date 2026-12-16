"""Specification-driven batch oracle for VLSIT-SFIFO-SPEC 0.1.

Vector rows carry input values and a checked pre/post-edge sidecar. The oracle
does not consume observations from the DUT. See specification sections 9, 10.6,
10.7 and G1 decision 2B for the pointer views and reset handshake.
"""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import random


@dataclass(frozen=True)
class Inputs:
    wr_reset: bool
    rd_reset: bool
    software_reset: bool
    write: bool
    read: bool
    word: int
    full_threshold: int
    empty_threshold: int


class Fifo:
    def __init__(self, depth, retime, busy_timing="same-edge"):
        self.depth = depth
        self.retime = retime
        if busy_timing not in {"one-edge-late", "same-edge"}:
            raise ValueError("unknown busy timing contract")
        self.busy_timing = busy_timing
        self.memory = {}
        self.words = deque()
        self.reset_write()
        self.reset_read()

    def reset_write(self):
        self.wp = self.read_view = 0
        self.ws = "RUN"
        self.request = self.busy = self.full = self.full_threshold = False
        self.ack_view = self.overflow = self.repeat = self.released = False

    def reset_read(self):
        self.rp = self.write_view = 0
        self.rs = "RUN"
        self.ack = self.request_view = self.underflow = False
        self.empty = self.empty_threshold = True
        self.read_word = None

    def outputs(self, inputs):
        wr_block = self.busy or inputs.software_reset
        rd_request = self.request_view if self.retime else self.request
        rd_block = rd_request or self.rs != "RUN"
        return (
            wr_block or self.full,
            inputs.full_threshold == 0 if wr_block else self.full_threshold,
            self.overflow, self.busy, rd_block or self.empty,
            rd_block or self.empty_threshold, self.underflow, rd_block,
        )

    def step(self, inputs, write_edge, read_edge):
        if inputs.wr_reset:
            self.reset_write()
        if inputs.rd_reset:
            self.reset_read()
        if inputs.wr_reset or inputs.rd_reset:
            self.words.clear()
        pre = self.outputs(inputs)
        before = self.read_word or 0
        wr = write_edge and not inputs.wr_reset
        rd = read_edge and not inputs.rd_reset
        push = wr and inputs.write and not pre[0]
        pop = rd and inputs.read and not pre[4]
        wp, rp = self.wp, self.rp
        ws, rs = self.ws, self.rs
        req, ack = self.request, self.ack
        rd_wp = self.write_view if self.retime else wp
        wr_rp = self.read_view if self.retime else rp
        rd_req = self.request_view if self.retime else req
        wr_ack = self.ack_view if self.retime else ack
        modulus = 2 * self.depth

        if pop:
            if not self.words or self.words.popleft() != self.read_word:
                raise ValueError("reference disagreement on FIFO ordering")
        if push:
            self.words.append(inputs.word)
        if (rd and rs == "RST") or (wr and ws == "PTR"):
            self.words.clear()
        if len(self.words) > self.depth:
            raise ValueError("reference queue exceeds depth")

        if rd:
            self.rp = 0 if rs == "RST" else (rp + pop) % modulus
            occupancy = (rd_wp - self.rp) % modulus
            self.read_word = self.memory.get(self.rp % self.depth)
            self.empty = occupancy == 0
            self.empty_threshold = occupancy <= inputs.empty_threshold
            self.underflow = inputs.read and pre[4] and not pre[7]
            if rs == "RUN" and rd_req:
                self.rs = "RST"
            elif rs == "RST":
                self.rs = "ACK"
                self.ack = True
            elif rs == "ACK" and not rd_req and rd_wp == 0:
                self.rs = "RUN"
                self.ack = False
            self.write_view, self.request_view = wp, req

        if wr:
            self.wp = 0 if ws == "PTR" else (wp + push) % modulus
            occupancy = (self.wp - wr_rp) % modulus
            self.full = occupancy == self.depth
            self.full_threshold = occupancy >= inputs.full_threshold
            self.overflow = inputs.write and pre[0] and not (self.busy or inputs.software_reset)
            # REQ-SRST-008: once i_rst_n_sw has been 1 at a write edge after the sequence left RUN,
            # a new low level is a second request. It is kept pending and served from RUN.
            released = self.released
            if ws == "RUN":
                self.released = False
            else:
                self.repeat |= released and inputs.software_reset
                self.released = released or not inputs.software_reset
            if ws == "RUN":
                if inputs.software_reset or self.repeat:
                    self.ws = "REQ"
                    self.request = True
                    self.repeat = False
            elif ws == "REQ" and wr_ack:
                self.ws = "PTR"
            elif ws == "PTR":
                self.ws = "HOLD"
            elif ws == "HOLD" and not inputs.software_reset:
                self.ws = "REL"
                self.request = False
            elif ws == "REL":
                if not wr_ack and wr_rp == 0:
                    self.ws = "RUN"
            # Revised SVA-010 uses the new state. The earlier G3 decision used the pre-edge state.
            busy_state = self.ws if self.busy_timing == "same-edge" else ws
            self.busy = busy_state != "RUN"
            self.read_view, self.ack_view = rp, ack
        if push:
            self.memory[wp % self.depth] = inputs.word
        after = self.outputs(inputs)
        if not after[4] and self.read_word is None:
            raise ValueError("reference made unwritten data visible")
        return pre, before, after, self.read_word or 0


def pack(flags):
    return sum(int(flag) << index for index, flag in enumerate(flags))


class Batch:
    def __init__(self, depth, width, retime, ratio, phase, seed, busy_timing="same-edge"):
        self.fifo = Fifo(depth, retime, busy_timing)
        self.width = width
        self.rng = random.Random(seed)
        self.period_wr, self.period_rd = 8 * ratio[1], 8 * ratio[0]
        self.wr_tick = 8
        self.rd_tick = 8 + phase
        self.previous_tick = 0
        self.index = 0

    def slots(self, rows, count, inputs_at, require_stream=False):
        for index in range(count):
            tick = min(self.wr_tick, self.rd_tick)
            wr, rd = tick == self.wr_tick, tick == self.rd_tick
            if wr:
                self.wr_tick += self.period_wr
            if rd:
                self.rd_tick += self.period_rd
            inputs = inputs_at(index, wr, rd)
            self.index += 1
            before, word_pre, after, word_post = self.fifo.step(inputs, wr, rd)
            if require_stream:
                # REQ-PERF-002 is independent of the cycle-by-cycle pointer oracle.
                # After startup, a continuously requesting slower endpoint must not stall.
                flags = list(before)
                if rd and self.period_rd >= self.period_wr:
                    flags[4] = False
                if wr and self.period_wr >= self.period_rd:
                    flags[0] = False
                before = tuple(flags)
            rows.write(
                f"{self.index} {tick - self.previous_tick} {int(wr)} {int(rd)} "
                f"{int(inputs.wr_reset)} {int(inputs.rd_reset)} {int(inputs.software_reset)} "
                f"{int(inputs.write)} {int(inputs.read)} {inputs.word:x} "
                f"{inputs.full_threshold} {inputs.empty_threshold} "
                f"{pack(before):02x} {word_pre:x} {pack(after):02x} {word_post:x}\n"
            )
            self.previous_tick = tick

    def generate(self, path, test):
        depth = self.fifo.depth
        horizon = max(self.period_wr, self.period_rd) // min(self.period_wr, self.period_rd) + 2
        mask = (1 << self.width) - 1

        with Path(path).open("x", encoding="ascii", newline="\n") as rows:
            def burst(count, write=False, read=False, reset=False, sw=False, thresholds=None, stream=False):
                full_thr, empty_thr = thresholds if thresholds is not None else (depth - 1, min(1, depth))
                def make(index, wr, rd):
                    patterns = (0, mask, 1 << (index % self.width), mask ^ (1 << (index % self.width)))
                    value = patterns[index % 4] if index % 5 else self.rng.getrandbits(self.width)
                    return Inputs(reset, reset, sw, write, read, value, full_thr, empty_thr)
                self.slots(rows, count, make, require_stream=stream)

            def release_separately():
                wr_released = rd_released = False
                def release(index, wr, rd):
                    nonlocal wr_released, rd_released
                    wr_released |= wr
                    rd_released |= rd
                    return Inputs(not wr_released, not rd_released, False, False, False, 0, depth-1, 1)
                self.slots(rows, 2 * horizon, release)

            burst(2 * horizon, reset=True)
            if test in {"TEST-001", "TEST-011"}:
                release_separately()
            else:
                burst(2 * horizon)
            if test == "TEST-006":
                wr_seen = False
                def single_write(index, wr, rd):
                    nonlocal wr_seen
                    issue = not wr_seen and wr
                    wr_seen |= wr
                    return Inputs(False, False, False, issue, False, 0xA5 & mask, depth-1, 1)
                self.slots(rows, 4 * horizon, single_write)
            burst(2 * horizon, read=True)
            for _ in range(3):
                burst((depth + 3) * horizon, write=True)
                burst((depth + 3) * horizon, read=True)
            burst((depth + self.width + 8) * horizon, write=True, read=True)
            if test == "TEST-001":
                burst((depth + 2) * horizon, write=True)
                burst(2 * horizon, reset=True)
                release_separately()
                burst((depth + 2) * horizon, write=True)
                burst((depth + 3) * horizon, read=True)
            if test == "TEST-007":
                burst((depth + 5) * horizon, read=True)
                burst((depth + 5) * horizon, write=True, read=True)
                qualify = depth >= 4 + 2 * self.fifo.retime
                burst(96 * horizon, write=True, read=True, stream=qualify)

            if test in {"TEST-005", "TEST-012"}:
                for threshold in range(depth + 1):
                    pair = (threshold, threshold)
                    burst(2 * horizon, reset=True, thresholds=pair)
                    burst((depth + 3) * horizon, write=True, thresholds=pair)
                    burst((depth + 3) * horizon, read=True, thresholds=pair)
                burst(2 * horizon, reset=True)
                burst(2 * horizon)

            if test in {"TEST-001", "TEST-009", "TEST-010", "TEST-012"}:
                for pulse_len in (1, 3, 10):
                    burst((depth + 2) * horizon, write=True)
                    writes_seen = 0
                    def pulse(index, wr, rd):
                        nonlocal writes_seen
                        active = writes_seen < pulse_len
                        writes_seen += wr
                        return Inputs(False, False, active, False, False, 0, depth - 1, 1)
                    self.slots(rows, (pulse_len + 24) * horizon, pulse)
                    burst((depth + 3) * horizon, write=True)
                    burst((depth + 3) * horizon, read=True)

            if test == "TEST-010":
                def seek(predicate, sw=False):
                    for _ in range(24 * horizon):
                        if predicate():
                            return
                        burst(1, sw=sw)
                    raise ValueError("reference reset phase failed to reach scheduled checkpoint")

                states = [("ws", name) for name in ("RUN", "REQ", "PTR", "HOLD", "REL")]
                states += [("rs", name) for name in ("RUN", "RST", "ACK")]
                for side, target in states:
                    burst(2 * horizon)
                    at_target = lambda: getattr(self.fifo, side) == target
                    if target == "REL":
                        seek(lambda: self.fifo.ws == "HOLD", sw=True)
                        seek(at_target)
                    else:
                        seek(at_target, sw=True)
                    burst(2 * horizon, reset=True)

                burst(2 * horizon)
                seek(lambda: self.fifo.ws == "HOLD", sw=True)
                seek(lambda: self.fifo.ws == "REL")
                pending_write_edges = 0
                while pending_write_edges == 0:
                    pending_write_edges += self.wr_tick <= self.rd_tick
                    burst(1, sw=True)
                seek(lambda: self.fifo.ws == "REQ")
                burst(32 * horizon)

                def write_edges(count, sw):
                    seen = 0
                    while seen < count:
                        seen += self.wr_tick <= self.rd_tick
                        burst(1, sw=sw)

                # REQ-SRST-008 second pulse: one-cycle request, release, then a new low level that
                # the write domain samples while the FSM is still in REQ, PTR, and HOLD.
                for target in ("REQ", "PTR", "HOLD"):
                    burst(2 * horizon)
                    seek(lambda: self.fifo.ws == "RUN")
                    write_edges(1, True)
                    if target == "REQ":
                        write_edges(1, False)
                    else:
                        seek(lambda: self.fifo.ws == "PTR")
                        if target == "HOLD":
                            write_edges(1, False)
                    if self.fifo.ws != target:
                        raise ValueError(f"reference second pulse missed state {target}")
                    write_edges(1, True)
                    if not self.fifo.repeat:
                        raise ValueError(f"reference did not keep second pulse in {target}")
                    seek(lambda: self.fifo.ws == "RUN")
                    seek(lambda: self.fifo.ws == "REQ")
                    burst(32 * horizon)

            if test in {"TEST-002", "TEST-011", "TEST-012", "TEST-017"}:
                for write_bias, read_bias in ((1, 3), (3, 1), (2, 2), (3, 3)):
                    self.slots(rows, 128, lambda i, w, r: Inputs(
                        False, False, False, self.rng.randrange(4) < write_bias,
                        self.rng.randrange(4) < read_bias, self.rng.getrandbits(self.width), depth - 1, 1
                    ))
            burst((depth + 6) * horizon, read=True)
            if self.fifo.words:
                raise ValueError("model did not drain before end of test")
            rows.write("END\n")
        return self.index
