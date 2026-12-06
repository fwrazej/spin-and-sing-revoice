"""Builds the two stripboard layouts, checks their connections, and writes them as planner files.

    python3 tools/make_layouts.py

Board P (Pico board): cut from the large stripboard so the strips run across the Pico's long edge.
Board D (DFPlayer and power board): the small 25 x 64 mm stripboard.
Coordinates are (column, row): columns run along the strips, rows are the strips. Everything is
numbered from 0. Output: docs/layouts/board-p.json and docs/layouts/board-d.json (load these into
the stripboard planner), and a connection check printed to the screen.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PICO_L = ["GP0", "GP1", "GND", "GP2", "GP3", "GP4", "GP5", "GND", "GP6", "GP7", "GP8", "GP9", "GND",
          "GP10", "GP11", "GP12", "GP13", "GND", "GP14", "GP15"]
PICO_R = ["VBUS", "VSYS", "GND", "3V3_EN", "3V3", "ADC_VREF", "GP28", "GND", "GP27", "GP26", "RUN", "GP22",
          "GND", "GP21", "GP20", "GP19", "GP18", "GND", "GP17", "GP16"]
DFP_L = ["VCC", "RX", "TX", "DAC_R", "DAC_L", "SPK_1", "GND", "SPK_2"]
DFP_R = ["BUSY", "USB-", "USB+", "ADKEY_2", "ADKEY_1", "IO_2", "GND", "IO_1"]


class Board:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.parts, self.wires, self.cuts, self.labels = [], [], [], {}
        self.nid = 1

    def part(self, type_, x, y, name, value="", dir_="v", **extra):
        p = {"id": self.nid, "type": type_, "x": x, "y": y, "dir": dir_, "name": name, "value": value}
        p.update(extra)
        self.nid += 1
        self.parts.append(p)
        return p

    def wire(self, x1, y1, x2, y2):
        self.wires.append({"id": self.nid, "x1": x1, "y1": y1, "x2": x2, "y2": y2, "c": len(self.wires)})
        self.nid += 1

    def cut(self, x, y):
        self.cuts.append(f"{x},{y}")

    def label(self, x, y, text):
        self.labels[f"{x},{y}"] = text

    def state(self, notes=""):
        return {"board": {"w": self.w, "h": self.h}, "parts": self.parts, "wires": self.wires,
                "cuts": self.cuts, "labels": self.labels, "notes": notes, "seq": {}, "nid": self.nid, "wc": len(self.wires)}

    # ---- connectivity (same rules as the planner) ----
    def terminals(self):
        t = {}
        for p in self.parts:
            if p["type"] == "pico":
                for i in range(20):
                    t[(p["x"], p["y"] + i)] = ("Pico", PICO_L[i])
                    t[(p["x"] + 7, p["y"] + i)] = ("Pico", PICO_R[i])
            elif p["type"] == "dfp":
                for i in range(8):
                    t[(p["x"], p["y"] + i)] = ("DFP", DFP_L[i])
                    t[(p["x"] + 7, p["y"] + i)] = ("DFP", DFP_R[i])   # the real module's pin rows are 7 holes apart (0.7 inch), seen in the photos 2026-11-13
            elif p["type"] == "mosfet":
                for i, n in enumerate("GDS"):
                    t[(p["x"], p["y"] + i)] = (p["name"], n)
            elif p["type"] in ("res", "cap"):
                t[(p["x"], p["y"])] = (p["name"], "a")
                t[(p["x"], p["y"] + p["span"])] = (p["name"], "b")
        return t

    def nets(self):
        par = {}

        def find(a):
            par.setdefault(a, a)
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        def union(a, b):
            par[find(a)] = find(b)

        cutset = set(self.cuts)
        for y in range(self.h):
            for x in range(self.w - 1):
                if f"{x},{y}" not in cutset and f"{x + 1},{y}" not in cutset:
                    union((x, y), (x + 1, y))
        for w in self.wires:
            union((w["x1"], w["y1"]), (w["x2"], w["y2"]))
        terms = self.terminals()
        for kind in ("Pico", "DFP"):
            grounds = [k for k, v in terms.items() if v == (kind, "GND")]
            for g in grounds[1:]:
                union(grounds[0], g)
        return find, terms

    def occupied_clash(self):
        seen, bad = {}, []
        for p in self.parts:
            pass
        for k in self.terminals():
            seen[k] = seen.get(k, 0) + 1
        return bad

    def save(self, path, notes):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(self.state(notes), indent=1))


# ------------------------------------------------------------------ Board P: the Pico
P = Board("P", 11, 24)
P.part("pico", 1, 2, "Pico")
P.part("res", 2, 21, "R1", "470", span=1)      # D2 resistor, stands between row 21 and row 22
P.part("res", 9, 21, "R2", "470", span=1)      # D1 resistor
for y in range(2, 22):
    P.cut(4, y)                                 # separates the Pico's left pins from its right pins
P.cut(4, 22)                                    # keeps D2's resistor end apart from D1's
left_wires = {2: "to D: GP0", 3: "from D: TX", 4: "VOL-b", 5: "from D: BUSY", 8: "to D: GP5 gate",
              9: "D2 purple (-)", 10: "CON5-2", 11: "CON5-3", 12: "CON5-4", 13: "CON5-5", 14: "CON5-1",
              15: "CON5-6", 16: "CON4-3", 17: "CON4-1", 18: "VOL-a", 19: "CON4-4", 22: "D2 grey (+)"}
for y, text in left_wires.items():
    P.label(0, y, text)
right_wires = {3: "from D: +", 14: "to D: GND", 19: "D1 beige (-)", 22: "D1 grey (+)"}
for y, text in right_wires.items():
    P.label(10, y, text)

# ------------------------------------------------------------------ Board D: DFPlayer and power
# AS BUILT (2026-11-12): the planner is the view from the PALE-GREEN (component) side, x counted from the left.
# The user first prepared the board as if the plan were the copper-side view, so the DFPlayer ended up at the RIGHT end
# (its left pin row at x=16, its right pin row at x=23) and the cut column between the rows is at x=19 (strips 1 to 8).
# This layout is the original one mirrored to suit: the power area is on the left (x 0 to 14), the DFPlayer's left pin row
# (VCC, RX, TX, speaker, GND) sits in a small island at x 16 to 18, its right pin row (BUSY) in an island at x 20 to 24.
D = Board("D", 25, 9)
D.part("dfp", 16, 1, "DFPlayer")
D.part("mosfet", 12, 0, "Q1", "IRLZ44N")        # master switch: gate row 0, drain row 1, source row 2
D.part("mosfet", 4, 3, "Q2", "IRLZ44N")         # DFPlayer switch: gate row 3, drain row 4, source row 5
D.part("res", 10, 0, "R3", "100k", span=2)      # gate row 0 to battery minus row 2
D.part("res", 2, 3, "R4", "10k", span=2)        # gate row 3 to Q2's source row 5
D.part("res", 17, 0, "R5", "1k", span=2)        # GP0 to DFPlayer RX (row 0 to row 2)
D.part("cap", 9, 6, "C1", "470uF", span=-1)     # the PLUS leg is on strip 6 (battery plus), the MINUS leg on strip 5 (switched ground)
for y in range(1, 9):
    D.cut(19, y)                                # DFPlayer left pins apart from right pins (already cut)
    D.cut(15, y)                                # DFPlayer left pins apart from the power area
D.cut(15, 0)
D.wire(18, 1, 13, 6)      # DFPlayer VCC to battery plus
D.wire(17, 7, 6, 4)       # DFPlayer GND to Q2 drain
D.wire(0, 5, 0, 1)        # Q2 source row to Q1 drain row (the switched ground)
for (x, y, text) in [(20, 0, "from P: GP0"), (18, 3, "to P: GP1 (TX)"), (24, 1, "to P: GP2 (BUSY)"),
                     (1, 1, "to P: GND"), (12, 6, "to P: VSYS"), (7, 3, "from P: GP5"),
                     (18, 6, "speaker a"), (18, 8, "speaker b"), (0, 6, "battery +"), (14, 2, "battery -"),
                     (14, 0, "CON4-5"), (1, 6, "CON4-6")]:
    D.label(x, y, text)


# ------------------------------------------------------------------ checks
def check():
    problems = []

    def net_of(board, find, x, y):
        return find((x, y))

    def same(board, find, a, b, what):
        if net_of(board, find, *a) != net_of(board, find, *b):
            problems.append(f"{board.name}: should be joined but is not: {what}")

    def apart(board, find, a, b, what):
        if net_of(board, find, *a) == net_of(board, find, *b):
            problems.append(f"{board.name}: should be separate but is joined: {what}")

    def by_label(board, text):
        for k, v in board.labels.items():
            if v == text:
                x, y = map(int, k.split(","))
                return (x, y)
        raise KeyError(text)

    def pin(board, kind, name, side=None, y=None):
        for (x, yy), v in board.terminals().items():
            if v == (kind, name) and (y is None or yy == y):
                return (x, yy)
        raise KeyError((kind, name, y))

    # Board P
    find, terms = P.nets()
    pico_y = lambda i: 2 + i
    for i, name in enumerate(PICO_L):
        want = {"GP0": "to D: GP0", "GP1": "from D: TX", "GP2": "from D: BUSY", "GP5": "to D: GP5 gate",
                "GP6": "CON5-2", "GP7": "CON5-3", "GP8": "CON5-4", "GP9": "CON5-5", "GP10": "CON5-6",
                "GP11": "CON4-3", "GP12": "CON4-1", "GP13": "VOL-a"}.get(name)
        if want:
            same(P, find, (1, pico_y(i)), by_label(P, want), f"Pico {name} to {want}")
    for text, i in [("CON5-1", 12), ("CON4-4", 17), ("VOL-b", 2), ("D2 purple (-)", 7)]:
        same(P, find, (1, pico_y(i)), by_label(P, text), f"Pico ground to {text}")
    same(P, find, (8, pico_y(1)), by_label(P, "from D: +"), "Pico VSYS to the board D plus wire")
    same(P, find, (8, pico_y(12)), by_label(P, "to D: GND"), "Pico ground to the board D ground wire")
    same(P, find, (8, pico_y(17)), by_label(P, "D1 beige (-)"), "Pico ground to D1 beige")
    # the lights: Pico pin -> resistor -> grey wire, and the grey wire must not touch the pin itself
    same(P, find, (1, 21), (2, 21), "GP15 to R1")
    same(P, find, (2, 22), by_label(P, "D2 grey (+)"), "R1 to D2 grey")
    apart(P, find, (1, 21), by_label(P, "D2 grey (+)"), "GP15 bypassing R1")
    same(P, find, (8, 21), (9, 21), "GP16 to R2")
    same(P, find, (9, 22), by_label(P, "D1 grey (+)"), "R2 to D1 grey")
    apart(P, find, (8, 21), by_label(P, "D1 grey (+)"), "GP16 bypassing R2")
    apart(P, find, by_label(P, "D2 grey (+)"), by_label(P, "D1 grey (+)"), "the two light resistor ends")
    # every labelled hole must be on a different net from every Pico pin that is not its own
    pins = {}
    for (x, y), (kind, name) in terms.items():
        if kind == "Pico" and name != "GND":
            pins[(x, y)] = name
    nets_by_pin = {}
    for (x, y), name in pins.items():
        nets_by_pin.setdefault(find((x, y)), []).append(name)
    for n, names in nets_by_pin.items():
        if len(names) > 1:
            problems.append(f"P: Pico pins {names} are joined together")
    gnd_net = find((1, 4))
    for (x, y), name in pins.items():
        if find((x, y)) == gnd_net:
            problems.append(f"P: Pico pin {name} is joined to ground")

    # Board D
    find, terms = D.nets()
    g = lambda text: by_label(D, text)
    dfp = lambda name, y: pin(D, "DFP", name, y=y)
    same(D, find, dfp("VCC", 1), g("battery +"), "DFPlayer VCC to battery plus")
    same(D, find, dfp("VCC", 1), g("CON4-6"), "VCC to CON4-6")
    same(D, find, dfp("VCC", 1), g("to P: VSYS"), "VCC to the Pico VSYS wire")
    same(D, find, (9, 6), g("battery +"), "capacitor plus leg to battery plus")
    same(D, find, dfp("RX", 2), (17, 2), "DFPlayer RX to the 1k resistor")
    same(D, find, (17, 0), g("from P: GP0"), "the 1k resistor to the GP0 wire")
    apart(D, find, dfp("RX", 2), g("from P: GP0"), "RX bypassing the 1k")
    same(D, find, dfp("TX", 3), g("to P: GP1 (TX)"), "DFPlayer TX to the Pico wire")
    same(D, find, dfp("BUSY", 1), g("to P: GP2 (BUSY)"), "BUSY to the Pico wire")
    same(D, find, dfp("SPK_1", 6), g("speaker a"), "SPK_1 to speaker a")
    same(D, find, dfp("SPK_2", 8), g("speaker b"), "SPK_2 to speaker b")
    same(D, find, dfp("GND", 7), (4, 4), "DFPlayer GND to Q2 drain")
    same(D, find, (4, 5), (12, 1), "Q2 source to Q1 drain (the switched ground)")
    same(D, find, (12, 1), g("to P: GND"), "switched ground to the Pico ground wire")
    same(D, find, (9, 5), (12, 1), "capacitor minus leg to the switched ground")
    same(D, find, (2, 5), (12, 1), "10k to the switched ground")
    same(D, find, (12, 0), g("CON4-5"), "Q1 gate to CON4-5")
    same(D, find, (12, 0), (10, 0), "Q1 gate to the 100k")
    same(D, find, (12, 2), g("battery -"), "Q1 source to battery minus")
    same(D, find, (12, 2), (10, 2), "Q1 source to the 100k")
    same(D, find, (4, 3), g("from P: GP5"), "Q2 gate to the GP5 wire")
    same(D, find, (4, 3), (2, 3), "Q2 gate to the 10k")
    names = {
        "battery +": g("battery +"), "battery -": g("battery -"), "switched ground": (12, 1),
        "Q2 drain / DFPlayer ground": (4, 4), "Q1 gate": (12, 0), "Q2 gate": (4, 3),
        "DFPlayer RX": dfp("RX", 2), "DFPlayer TX": dfp("TX", 3), "BUSY": dfp("BUSY", 1),
        "SPK_1": dfp("SPK_1", 6), "SPK_2": dfp("SPK_2", 8), "GP0 wire": (17, 0),
    }
    seen = {}
    for label, xy in names.items():
        n = find(xy)
        if n in seen:
            problems.append(f"D: these should be separate but are joined: {seen[n]} and {label}")
        seen[n] = label
    # DFPlayer pins we do not use must be left alone (no strip shared with anything else)
    unused = {"DAC_R", "DAC_L", "USB-", "USB+", "ADKEY_2", "ADKEY_1", "IO_2", "IO_1"}
    for (x, y), (kind, name) in terms.items():
        if kind == "DFP" and name in unused:
            n = find((x, y))
            for label, xy in names.items():
                if find(xy) == n:
                    problems.append(f"D: unused DFPlayer pin {name} is joined to {label}")
            for k, text in D.labels.items():
                lx, ly = map(int, k.split(","))
                if find((lx, ly)) == n:
                    problems.append(f"D: unused DFPlayer pin {name} is joined to the '{text}' point")
            for w in D.wires:
                if find((w["x1"], w["y1"])) == n:
                    problems.append(f"D: unused DFPlayer pin {name} is joined to a wire at {w['x1']},{w['y1']}")
    # no two different DFPlayer pins may share a strip (the two GND pins are joined inside the module)
    by_net = {}
    for (x, y), (kind, name) in terms.items():
        if kind == "DFP":
            by_net.setdefault(find((x, y)), []).append(name)
    for n, pins_here in by_net.items():
        if len(pins_here) > 1 and set(pins_here) != {"GND"}:
            problems.append(f"D: DFPlayer pins {pins_here} share a strip")
    # on board P, no labelled point may sit on a strip of a Pico pin that is not meant for it
    find, terms = P.nets()
    for k, text in P.labels.items():
        lx, ly = map(int, k.split(","))
        for (x, y), (kind, name) in terms.items():
            if kind == "Pico" and find((x, y)) == find((lx, ly)) and name not in (
                    "GP0", "GP1", "GP2", "GP5", "GP6", "GP7", "GP8", "GP9", "GP10", "GP11", "GP12", "GP13",
                    "GND", "VSYS", "GP15", "GP16"):
                problems.append(f"P: '{text}' is on the strip of the unused Pico pin {name}")
    return problems


if __name__ == "__main__":
    problems = check()
    P.save(ROOT / "docs" / "layouts" / "board-p.json", "Board P: the Pico, cut from the large stripboard (strips run across the Pico). 11 holes x 24 strips.")
    D.save(ROOT / "docs" / "layouts" / "board-d.json", "Board D (as built, mirrored): the DFPlayer and the power circuit, the small stripboard, 25 holes x 9 strips. Seen from the pale-green side: DFPlayer at the RIGHT end, power parts on the left.")
    print(f"Board P: {P.w} holes along the strips x {P.h} strips ({P.w * 2.54:.0f} x {P.h * 2.54:.0f} mm)")
    print(f"Board D: {D.w} holes along the strips x {D.h} strips ({D.w * 2.54:.0f} x {D.h * 2.54:.0f} mm)")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" -", p)
    else:
        print("\nAll connection checks passed.")
