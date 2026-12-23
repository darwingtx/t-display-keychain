# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["cadquery>=2.5"]
# ///
"""Keychain cases for the LilyGO T-Display. Usage: uv run hardware/case.py [slim|console|tag|clean|clean-touch|clean-switch]

Units are mm. Origin: USB edge of the PCB, centred on its width.
+Y points away from USB, +Z out of the screen, Z=0 is the back face of the PCB.
"""
import sys
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "models"

# Fit: tune these after the first test print.
GAP = 0.3  # around the PCB
SPLIT = -1.65  # plane where the two shells meet
FACE = 5.5  # outer front face
INNER = 3.3  # inner front face (glass is at 2.58)
BACK_CLEAR = -3.8  # deepest back component is the battery socket at -3.4
WALL = 2.2
FLOOR = 1.6

PCB_W, PCB_L, PCB_T = 25.16, 51.5, 1.01
BUTTONS = [(-8.41, 3.3), (8.08, 3.45)]
USB_Z = (PCB_T, 4.5)

# outline: x0, x1, y0, y1; bay: battery pocket (battery + clearance), same order
DESIGNS = {
    "slim": dict(outline=(-15.1, 15.1, -2.5, 59.5), radii=(5, 12), bay=(-12.75, 12.75, 4.2, 45.7),
                 bay_z=-9.4, battery=(25, 40, 5), screws=[(-7.5, 54.7), (7.5, 54.7)],
                 snaps=[(-15.1, 8), (15.1, 8)], tab=(0, 62)),
    "console": dict(outline=(-21, 21, -2.5, 59.5), radii=(5, 5), bay=(-15.5, 15.5, 5, 46.5),
                    bay_z=-10.4, battery=(30, 40, 6), screws=[(-16.9, 1.9), (16.9, 1.9), (-16.9, 55), (16.9, 55)],
                    snaps=[], tab=(0, 62)),
    "tag": dict(outline=(-47.7, 15.1, -2.5, 54), radii=(5, 5), bay=(-45.3, -14.1, 5, 46.5),
                bay_z=BACK_CLEAR, battery=(30, 40, 6), screws=[(-43, 1.9), (-16.9, 1.9), (-43, 49.4), (-16.9, 49.4)],
                snaps=[(15.1, 27)], tab=(-16.3, 56.5)),
}
DESIGNS["clean"] = {**DESIGNS["slim"], "buttonless": True}
# Clean plus an SS12D00 slide switch on a 3x3-hole perfboard, and room for the touch wire (docs/wiring.md).
DESIGNS["clean-switch"] = {**DESIGNS["clean"], "switch": True}
SWITCH_Z = -5.6
# Clean, 3 mm longer, with a TTP223 touch module lying on the back cover beyond the battery.
TOUCH_MODULE = (11, 14)  # HW-763 board: width, length
DESIGNS["clean-touch"] = {**DESIGNS["clean"], "outline": (-15.1, 15.1, -2.5, 62.5), "tab": (0, 65),
                          "screws": [(-8.5, 57.2), (8.5, 57.2)], "touch": True}


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, d, z0, z1):
    return cq.Workplane("XY", origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)


def slab(outline, radii, z0, z1, inset=0.0):
    x0, x1, y0, y1 = outline
    b = box(x0 + inset, x1 - inset, y0 + inset, y1 - inset, z0, z1)
    b = b.edges("|Z and <Y").fillet(radii[0] - inset)
    return b.edges("|Z and >Y").fillet(radii[1] - inset)


def pcb_pocket(z0, z1):
    w = PCB_W / 2 + GAP
    return box(-w, w, -GAP, PCB_L + GAP, z0, z1).edges("|Z and <Y").chamfer(1.4)


def ring(d, z1, outer, inner):
    return slab(d["outline"], d["radii"], SPLIT, z1, outer).cut(slab(d["outline"], d["radii"], SPLIT, z1, inner))


def snap(d, r):
    """Ridges on the lip; the front shell gets the same shape, slightly larger, as grooves."""
    out = cq.Workplane("XY")
    for x, y in d["snaps"]:
        x -= 1.25 if x > 0 else -1.25
        out = out.add(cq.Workplane("XZ", origin=(x, y + 5, SPLIT + 0.75)).circle(r).extrude(10))
    return out.combine() if d["snaps"] else None


def front(name, d):
    s = slab(d["outline"], d["radii"], SPLIT, FACE).faces(">Z").edges().chamfer(1.2)
    tx, ty = d["tab"]
    y1 = d["outline"][3]
    tab = cyl(tx, ty, 13, 0.5, FACE).union(box(tx - 6.5, tx + 6.5, y1 - 2, ty, 0.5, FACE))
    s = s.union(tab.faces(">Z").edges().chamfer(0.8))
    s = s.cut(cyl(tx, ty, 5, 0, FACE + 1))

    pocket = pcb_pocket(SPLIT, INNER)
    for side in (-1, 1):  # rails that press on the (unsoldered) header strips
        a, b = sorted((side * 9.4, side * 14))
        pocket = pocket.cut(box(a, b, 16, 60, PCB_T + 0.05, INNER))
    s = s.cut(pocket)
    if name == "tag":
        s = s.cut(box(*d["bay"], SPLIT, INNER))

    # Bevelled window. The visible area sits between the glass bezels.
    window = cq.Workplane("XY", origin=(0, 28, INNER - 0.1)).rect(16.2, 28).extrude(FACE)
    bevel = cq.Workplane("XY", origin=(0, 28, FACE - 1.3)).rect(16.2, 28).workplane(offset=1.31).rect(18.8, 30.6).loft()
    s = s.cut(window).cut(bevel)

    s = s.cut(box(-4.8, 4.8, -5, 9, SPLIT, USB_Z[1]))
    for x, y in BUTTONS:
        s = s.cut(cyl(x, y, 7, INNER - 0.1, 4.1))  # also keeps a plain face off the switches
        if not d.get("buttonless"):
            s = s.cut(cyl(x, y, 5, INNER, FACE + 1))
    # RESET sticks out ~0.9 mm past the PCB; reach it with a paper clip.
    s = s.cut(box(12, 13.8, 8.6, 15, SPLIT, INNER))
    s = s.cut(cq.Workplane("YZ", origin=(12, 11.8, 2.0)).circle(0.8).extrude(12))

    if d.get("switch"):  # touch wire past the PCB edge, solder bumps on the GND and GPIO27 pads
        s = s.cut(box(12, 13.8, 5, 9, SPLIT, INNER))
        s = s.cut(cyl(11.3, 18.64, 3, 1, 2.2)).cut(cyl(11.3, 21.18, 3, 1, 2.2))

    if d.get("touch"):  # solder bumps on the 3V, GPIO37 and GND pads
        for x, y in [(11.3, 44.04), (11.3, 38.96), (-11.6, 44.04)]:
            s = s.cut(cyl(x, y, 3, 1, 2.2))

    s = s.cut(ring(d, SPLIT + 1.45, 1.15, 2.3))
    if d["snaps"]:
        s = s.cut(snap(d, 0.45))
    for x, y in d["screws"]:
        s = s.cut(cyl(x, y, 1.7, SPLIT, 3.9))

    if name == "console":
        for i in range(5):
            slot = cq.Workplane("XY", origin=(4 + i * 2.6, 51, FACE - 0.6)).slot2D(7, 1.2, 65).extrude(1)
            s = s.cut(slot)
        s = s.cut(box(-15, -5, 49.8, 52.2, FACE - 0.6, FACE + 1)).cut(box(-11.2, -8.8, 46, 56, FACE - 0.6, FACE + 1))
    if name == "tag":
        s = s.cut(box(-42, -18, 6, 45.5, FACE - 0.4, FACE + 1).edges("|Z").fillet(3))
    return s


def back(name, d):
    bottom = d["bay_z"] - FLOOR
    s = slab(d["outline"], d["radii"], bottom, SPLIT).faces("<Z").edges().chamfer(1.2)
    lip = ring(d, SPLIT + 1.3, 1.25, 2.2)
    if d["snaps"]:
        lip = lip.union(snap(d, 0.35))
    s = s.union(lip)
    s = s.cut(pcb_pocket(BACK_CLEAR, 0)).cut(box(*d["bay"], d["bay_z"], 0))
    if name == "tag":  # battery lead crosses under the divider
        s = s.cut(box(-15, -12, 6, 45, BACK_CLEAR, 0))
    if d.get("switch"):  # long enough to drop the switch in, then slide its lever out through the wall
        s = s.cut(box(-4.45, 4.45, 46.4, 57.2, d["bay_z"] - 0.1, SPLIT + 2))
        s = s.cut(box(-2.3, 2.3, 57, 60, SWITCH_Z - 1.2, SWITCH_Z + 1.2))
        s = s.cut(box(12.5, 14, 5, 9, -0.9, 1))  # touch wire over the lip
    if d.get("touch"):  # 1.2 mm of plastic between the sensor and the finger
        w, l = TOUCH_MODULE
        s = s.cut(box(-w / 2 - 0.2, w / 2 + 0.2, 46.4, 46.6 + l + 0.2, bottom + 1.2, SPLIT + 2))
        mark = cyl(0, 46.6 + l / 2, 10, bottom - 1, bottom + 0.4)  # ring you can feel, over the sensor
        s = s.cut(mark.cut(cyl(0, 46.6 + l / 2, 7.2, bottom - 1, bottom + 1)))
    # Posts under the PCB corners, clear of every back component.
    for b in [(-11.5, -6.5, -0.1, 1.2), (9.9, 11.5, -0.1, 1.0), (-12.7, -9.5, 47, 51.6), (9.5, 12.7, 47, 51.6)]:
        s = s.union(box(*b, BACK_CLEAR - 0.1, -0.1))
    # Fills the slot that lets the USB socket drop into the front shell.
    s = s.union(box(-4.6, 4.6, d["outline"][2], -0.35, SPLIT - 0.5, PCB_T - 0.15))
    for x, y in d["screws"]:
        s = s.cut(cyl(x, y, 2.3, bottom - 1, 1)).cut(cyl(x, y, 4.3, bottom - 1, -3.3))
    return s


def button():
    return cyl(0, 0, 6.4, 0, 0.8).union(cyl(0, 0, 4.6, 0, 3.1).faces(">Z").edges().chamfer(0.4))


def keepouts(d):
    """Space the real parts need, from LilyGO's STEP model and product photo."""
    x0, x1, y0, _, = d["bay"]
    bw, bl, bt = d["battery"]
    cx = (x0 + x1) / 2
    top = INNER - 0.1 if d["bay_z"] == BACK_CLEAR else d["bay_z"] + bt + 0.1
    extra = {}
    if d.get("switch"):
        z = SWITCH_Z
        extra = {
            "switch body": box(-4.3, 4.3, 53.6, 57.15, z - 1.85, z + 1.85),
            "switch lever": box(-2.1, 2.1, 57.15, 61, z - 1, z + 1),
            "perfboard + solder side": box(-3.81, 3.81, 50.2, 53.6, z - 3.81, z + 3.81),
            "touch wire": box(12.65, 13.4, 5.2, 8.5, -0.8, 3.2),
        }
    if d.get("touch"):
        w, l = TOUCH_MODULE
        z = d["bay_z"] - FLOOR + 1.25
        extra = {"touch module": box(-w / 2, w / 2, 46.6, 46.6 + l, z, z + 4)}
    return {
        **extra,
        "pcb": box(-12.58, 12.58, 0, PCB_L, 0, PCB_T).edges("|Z and <Y").chamfer(1.8),
        "glass": box(-8.75, 8.85, 10.65, 42.65, PCB_T, 2.58),
        "usb": box(-4.47, 4.47, -1.9, 7.4, PCB_T, 4.27),
        "usb plug": box(-4.2, 4.2, -9, -1.9, 1.4, 3.9),
        "switches": box(-9.8, -7.03, 1.3, 5.28, PCB_T, 3.05).union(box(6.7, 9.46, 1.45, 5.44, PCB_T, 3.05)),
        "reset": box(9.77, 13.5, 9.58, 14.17, PCB_T, 3.05),
        "battery socket + plug": box(-3.1, 4.6, 6.35, 16, -3.4, 0),
        "back components": box(-10.9, 11, 2.8, 46, -2.3, 0),
        "battery": box(cx - bw / 2, cx + bw / 2, y0 + 0.5, y0 + 0.5 + bl, top - bt, top),
    }


def volume(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


def check(name, d, parts):
    for part, shape in parts.items():
        assert shape.val().isValid() and shape.solids().size() == 1, f"{name}/{part}: not one valid solid"
    caps = {}
    if "button" in parts:
        caps = {"button %d" % i: button().translate((x, y, 3.08)) for i, (x, y) in enumerate(BUTTONS)}
    fixed = keepouts(d)
    for label, item in {**fixed, **caps}.items():
        for part in ("front", "back"):
            v = volume(parts[part], item)
            assert v < 1e-3, f"{name}: {label} hits {part} ({v:.2f} mm3)"
    items = list(fixed.items())
    for i, (la, a) in enumerate(items):
        for lb, b in items[i + 1:]:
            if "battery" in (la, lb):
                assert volume(a, b) < 1e-3, f"{name}: {la} hits {lb}"
    v = volume(parts["front"], parts["back"])
    assert v < 1e-3, f"{name}: shells overlap ({v:.2f} mm3)"


def main():
    for name in sys.argv[1:] or DESIGNS:
        d = DESIGNS[name]
        parts = {"front": front(name, d), "back": back(name, d)}
        if not d.get("buttonless"):
            parts["button"] = button()
        check(name, d, parts)
        folder = OUT / name
        folder.mkdir(parents=True, exist_ok=True)
        for part, shape in parts.items():
            cq.exporters.export(shape, str(folder / f"{part}.step"))
            flat = shape.rotate((0, 0, 0), (1, 0, 0), 180) if part == "front" else shape
            flat = flat.translate((0, 0, -flat.val().BoundingBox().zmin))  # outer face on the bed
            cq.exporters.export(flat, str(folder / f"{part}.stl"), tolerance=0.03, angularTolerance=0.15)
        bbs = [parts[p].val().BoundingBox() for p in ("front", "back")]
        size = [max(getattr(b, a + "max") for b in bbs) - min(getattr(b, a + "min") for b in bbs) for a in "xyz"]
        grams = sum(parts[p].val().Volume() for p in parts) * 1.27e-3
        print(f"{name}: OK, {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, max {grams:.0f} g PETG")


if __name__ == "__main__":
    main()
