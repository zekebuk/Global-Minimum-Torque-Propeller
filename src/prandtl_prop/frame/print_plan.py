"""Bambu Lab X1C print plan per part (Bambu Studio settings), generated from geometry + materials."""

from __future__ import annotations

import csv
from pathlib import Path

from .geometry import FrameGeometry


def plan(g: FrameGeometry, cfg: dict, mats: dict, cad: dict | None) -> list[dict]:
    a = cfg["materials_assignment"]
    rows = [
        {
            "part": "arm",
            "qty": 4,
            "material": a["arm"],
            "orientation": "flight-top (motor seat) face DOWN on the plate; arm axis along X",
            "walls": f"{g.arm_n_walls} wall loops (= optimised web {g.arm_t_w:.2f} mm)",
            "shells": f"{g.arm_n_layers} top / {g.arm_n_layers} bottom layers (= flange {g.arm_t_f:.2f} mm)",
            "infill": "100 % rectilinear, sparse+solid infill direction 0 deg (fibres along the arm)",
            "supports": "none (channel: 45 deg pointed roof as printed; dovetail flanks overhang 30 deg)",
            "notes": "Press 2 M3x5.7 inserts into the dovetail foot (245 C). Keep the flanks seam-free: in Bambu Studio set seam to 'back' or paint it on the tenon top. Print 2 spares. Optional anneal 90 C / 2 h before the inserts.",
        },
        {
            "part": "bottom_body",
            "qty": 1,
            "material": a["bottom_body"],
            "orientation": "as modelled: flat floor on the plate, open top up",
            "walls": "4 wall loops",
            "shells": "5 top / 5 bottom",
            "infill": "40 % gyroid",
            "supports": "none",
            "notes": "Dovetail flanks overhang 30 deg (no support). Paint the seam away from the flanks. Install M3x5.7 brass inserts at 245 C. Seat-test a spare arm: it must wedge with 0-3 mm left behind the tenon (test plan 0.5).",
        },
        {
            "part": "top_plate",
            "qty": 1,
            "material": a["top_plate"],
            "orientation": "flat, relief pockets UP (underside in flight faces up on the plate)",
            "walls": "4 wall loops",
            "shells": "all solid (3 mm)",
            "infill": "100 % (thin plate)",
            "supports": "none",
            "notes": "Ties the socket tops to the floor through 8 M3 tie bolts. The 0.3 mm reliefs keep it off the arms.",
        },
        {
            "part": "jetson_tray",
            "qty": 1,
            "material": a["jetson_tray"],
            "orientation": "flat",
            "walls": "3 wall loops",
            "shells": "all solid",
            "infill": "100 %",
            "supports": "none",
            "notes": "Measure the carrier hole pattern and update electronics.jetson.mount_rect first.",
        },
        {
            "part": "canopy",
            "qty": 1,
            "material": a["canopy"],
            "orientation": "open side DOWN (dome up)",
            "walls": "3 wall loops (1.26 mm shell)",
            "shells": "4 top",
            "infill": "n/a (shell)",
            "supports": "none",
            "notes": "PETG near the Jetson exhaust: keep exhaust louvres clear; reprint in PAHT-CF if it softens (HDT ~69 C, assumption).",
        },
        {
            "part": "camera_mount",
            "qty": 1,
            "material": a["camera_mount"],
            "orientation": "back plate DOWN",
            "walls": "4",
            "shells": "5",
            "infill": "60 % gyroid",
            "supports": "none",
            "notes": "Ductile PETG takes nose-in hits; M2 pivot screws.",
        },
        {
            "part": "battery_pad",
            "qty": 1,
            "material": a["battery_pad"],
            "orientation": "battery face (grip grooves) DOWN, strap U-channels up",
            "walls": "3",
            "shells": "4",
            "infill": "30 % gyroid",
            "supports": "none (strap channels are open U-sections, closed by the body floor)",
            "notes": "4x M3x10 into floor inserts. Swap for TPU if available (better grip).",
        },
        {
            "part": "gps_mast",
            "qty": 1,
            "material": a["gps_mast"],
            "orientation": "base DOWN",
            "walls": "3",
            "shells": "4",
            "infill": "25 %",
            "supports": "none",
            "notes": "",
        },
        {
            "part": "landing_leg",
            "qty": 4,
            "material": a["landing_foot"],
            "orientation": "flange DOWN",
            "walls": "3",
            "shells": "4",
            "infill": "30 %",
            "supports": "none",
            "notes": "Optional (default: land on the battery pad). Clamped by the two on-axis motor bolts (M3x20).",
        },
    ]
    for r in rows:
        m = mats[r["material"]]
        pr = m.print
        r.update(
            {
                "nozzle": pr["nozzle"],
                "layer_height_mm": pr["layer_height"],
                "line_width_mm": pr["line_width"],
                "nozzle_temp_C": pr["nozzle_temp_C"],
                "bed_temp_C": pr["bed_temp_C"],
                "plate": pr["plate"],
                "drying": pr["drying"],
                "feed": pr["feed"],
                "brim": pr["brim"],
            }
        )
        if cad:
            p = cad["parts"][r["part"]]
            r["est_mass_each_g"] = round(p["mass_each_g"], 1)
            r["print_bbox_mm"] = "x".join(str(round(v)) for v in p["print_bbox_mm"])
    return rows


def write(rows: list[dict], out_dir: Path) -> None:
    out_dir = Path(out_dir)
    keys = list(rows[0].keys())
    with open(out_dir / "print_plan.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    lines = [
        "# PF10 print plan - Bambu Lab X1 Carbon",
        "",
        "Generated by `prandtl_prop/frame/print_plan.py`. Masses are CAD volume x density x fill factor;",
        "confirm with the Bambu Studio estimate and a scale.",
        "",
        "## Machine setup",
        "",
        "- **Nozzles:** 0.6 mm hardened steel for PPA-CF and PAHT-CF (the stock 0.4 mm hardened nozzle works for PAHT-CF small parts); 0.4 mm for PETG-HF.",
        "- **PPA-CF on an X1C:** enclosed printer required. The X1C hotend tops out at 300 C, the bottom of the PPA-CF window, and the chamber is passive. Preheat the bed at max for 15 min with the door and lid closed. The model already de-rates PPA-CF strength for this (k_process = 0.65).",
        "- **Drying is mandatory** for both CF polyamides (see table). Feed PPA-CF from a heated dry box through the external spool; PAHT-CF can use the AMS (not the AMS lite) from a dried spool.",
        "- **Plate:** Textured PEI or Engineering plate + Bambu glue stick for the PA parts (glue required for PPA-CF).",
        "- Hardware: M3x5.7 brass heat-set inserts (8 in the arm feet, body bosses), 8 M3 tie bolts (~M3x40 SHCS) + 16 M3 washers + 8 M3 nyloc nuts, 8 M3x8 retention screws, motor M3x8, M2.5 standoffs for the carrier, 4 M3 silicone grommets for the Jetson tray.",
        "",
        "## Parts",
        "",
    ]
    for r in rows:
        lines += [f"### {r['part']} x{r['qty']} - {r['material']}", ""]
        for k in (
            "orientation",
            "nozzle",
            "layer_height_mm",
            "line_width_mm",
            "walls",
            "shells",
            "infill",
            "supports",
            "nozzle_temp_C",
            "bed_temp_C",
            "plate",
            "brim",
            "drying",
            "feed",
            "est_mass_each_g",
            "print_bbox_mm",
            "notes",
        ):
            if k in r and r[k] != "":
                lines.append(f"- **{k}**: {r[k]}")
        lines.append("")
    (out_dir / "print_plan.md").write_text("\n".join(lines))
