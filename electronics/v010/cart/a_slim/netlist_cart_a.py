#!/usr/bin/env python3
"""Netlist of the SLIM cart A board (plain python3) -> netlist_cart_a.json = ../a/netlist_cart_a.json with the changes below, nothing else.

TEST PROJECT, bench only, water only. Reason: narrow housing with parts JLC has in stock (2026-12-26). The interlock chain is unchanged
(motor supply only with MCU enable AND watchdog latch AND supervisor permit AND (adapter locked XOR reverse), ../../INTERLOCK.md).
  * U1   HJ-840 (stock 1)            -> u-blox BMD-340-A-R (nRF52840 module, C5456944), underside; high-voltage mode as before
  * U30  STM32C011F4U6 (stock 0)     -> STM32C011F6P6TR (TSSOP-20, C7021404): the same ports, other pin numbers
  * U7x  DRV8838DSGR (stock 15)      -> DRV8837DSGR (C39159): same package and pins, pin 6 = IN1, pin 5 = IN2. See DRV8837 in README.md
  * J2   right angle header          -> vertical PicoBlade 53398-0471 (C17617036): no plug zone beside it
  * F1   new: resettable fuse 0.75 A hold between the cell connector and everything else (net VCELL_J)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "a", "netlist_cart_a.json")
OUT = os.path.join(HERE, "netlist_cart_a.json")
ASSIGN = os.path.join(HERE, "pin_assign.json")
sys.path.insert(0, os.path.join(HERE, ".."))
from netlist_cart import HJ_SIGNALS  # noqa: E402  (the 23 free nRF signals)

GND_PINS = (1, 2, 3, 4, 5, 16, 18, 29, 30, 45, 46, 47, 55)
U1_FIXED = {**{str(n): "GND" for n in GND_PINS}, "17": "3V3", "65": "VBAT", "66": "VBUS_P", "67": "USB_DM", "68": "USB_DP",
            "39": "NRST", "43": "SWDCLK", "44": "SWDIO", "20": "VMOT_SENSE"}
# STM32C011 UFQFPN-20 pin -> TSSOP-20 pin (same die, same order, shifted by two)
QFN_TO_TSSOP = {str(q): str((q + 1) % 20 + 1) for q in range(1, 21)}


# Narrow board only (a_slim is routed and frozen): the switch contact carried 30 uA, its data sheet asks for at least 50. Same footprints and the
# same ratio (closed = 0.3 V), now 77 uA at 3.3 V.
NARROW = os.path.basename(HERE) == "a_narrow"
SWITCH_R = {"RLK": ("3.9k", "C51721", "0402WGF3901TCE", "series resistor switch -> DOCK_N: with RDK 39 k the closed switch gives 0.3 V (AUP VIL 0.9 V) "
                    "and 77 uA through the contact (minimum 50); open RLK reads not locked"),
            "RDK": ("39k", "C25783", "0402WGF3902TCE", "pull-up on the lock switch: an open switch or joint reads not locked = forward blocked")}


def change(p: dict) -> dict:
    ref = p["ref"]
    if NARROW and ref in SWITCH_R:
        value, lcsc, mpn, note = SWITCH_R[ref]
        return {**p, "value": value, "lcsc": lcsc, "mpn": mpn, "note": note}
    if ref == "U1":
        return {**p, "value": "BMD-340-A-R nRF52840 module", "fp": ["CARTA", "BMD340"], "pins": dict(U1_FIXED), "lcsc": "C5456944",
                "mpn": "BMD-340-A-R", "side": "B",
                "note": "u-blox BMD-340 LGA-68 15.0 x 10.2 x 1.9, integrated antenna at the far board edge; HIGH-VOLTAGE mode: VCCH = VBAT, VCC = the 3V3 "
                        "rail from REG0 (UICR REGOUT0 = 3.3 V once, default 1.8 V; data sheet: keep the external 3V3 load low, <= 5 mA advised)"}
    if ref == "U30":
        return {**p, "value": "STM32C011F6P6TR", "fp": ["Package_SO", "TSSOP-20_4.4x6.5mm_P0.65mm"], "lcsc": "C7021404", "mpn": "STM32C011F6P6TR",
                "pins": {QFN_TO_TSSOP[k]: v for k, v in p["pins"].items()}}
    if ref in ("U7A", "U7B"):
        return {**p, "value": "DRV8837DSGR", "lcsc": "C39159", "mpn": "DRV8837DSGR",
                "note": "IN/IN bridge: pin 6 IN1 = xPHASE (watched by the supervisor), pin 5 IN2 = xENBL; firmware drives IN2 = NOT IN1 while the coil is on, "
                        "IN1 = IN2 = 0 coast; nSLEEP = MOT_ALLOW"}
    if ref == "J2":
        return {**p, "value": "PicoBlade 1.25 4P vertical (motor)", "fp": ["Connector_Molex", "Molex_PicoBlade_53398-0471_1x04-1MP_P1.25mm_Vertical"],
                "lcsc": "C17617036", "mpn": "533980471", "note": p["note"].replace("opening toward -x", "opening down")}
    if ref == "J3":
        return {**p, "pins": {"1": "VCELL_J", "2": "GND"}}
    return dict(p)


F1 = dict(ref="F1", value="PTC 0.75 A hold 6 V", fp=["Fuse", "Fuse_0805_2012Metric"], pins={"1": "VCELL_J", "2": "VCELL"}, lcsc="C883110",
          mpn="BSMD0805-075-6V", side="F", bom=True, dnp=False, group="batt", board="CART_A",
          note="resettable fuse right behind the cell connector: limits a short on the board; it does not protect the cell and its leads themselves")


def build() -> list:
    parts = [change(p) for p in json.load(open(SRC))] + [F1]
    if os.path.exists(ASSIGN):
        assign = json.load(open(ASSIGN))
        assert sorted(assign) == sorted(HJ_SIGNALS) and len(set(assign.values())) == len(assign)
        u1 = next(p for p in parts if p["ref"] == "U1")
        assert not set(assign.values()) & set(U1_FIXED), "signal on a fixed pad"
        u1["pins"] = {**U1_FIXED, **{pad: sig for sig, pad in assign.items()}}
    return parts


def main() -> None:
    parts = build()
    json.dump(parts, open(OUT, "w"), indent=1)
    print(len(parts), "parts,", len({n for p in parts for n in p["pins"].values() if n}), "nets ->", OUT)


if __name__ == "__main__":
    main()
