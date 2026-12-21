#!/usr/bin/env python3
"""Generate Rev 2.1 EasyEDA, nets.json, design.json and KiCad schematics.

Reads the JOLTIK-41 baseline copies under PCB/.work/rev21-joltik-41-baseline/.
Does not edit PCB copper or placement.
"""
from __future__ import annotations

import json
import os
import uuid
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / ".work" / "rev21-joltik-41-baseline"
BOARDS = ROOT / "boards"

# Datasheet pinouts used for the new ICs:
# AP63205WU DS41326 p.2: 1 FB, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST
# INA237 DGS SBOSA20A Fig 5-1: 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+
# TS5A3167 DBV SCDS187B p.3: 1 NC, 2 COM, 3 GND, 4 IN, 5 VCC


def uid() -> str:
    return str(uuid.uuid4())


def load_baseline(variant: str) -> dict[str, dict[str, str | None]]:
    rows = json.loads((BASE / f"{variant}.nets.json").read_text())
    by: dict[str, dict[str, str | None]] = defaultdict(dict)
    for ref, pin, net in rows:
        by[ref][str(pin)] = net
    return by


def rename_net(net: str | None) -> str | None:
    if net == "VCC":
        return "BAT_IN"
    if net == "VMOT_6V":
        return "BAT_SYS"
    return net


def apply_delta(variant: str, base: dict[str, dict[str, str | None]]) -> dict:
    parts: dict[str, dict] = {}
    for ref, pins in base.items():
        if ref in {"J3", "J4"}:
            continue
        parts[ref] = {
            "pins": {pin: rename_net(net) for pin, net in pins.items()},
            "dnp": False,
        }

    # Power entry and bulk capacitors.
    parts["XT30U"]["pins"] = {"1": "BAT_IN", "2": "GND"}
    parts["C14"]["pins"] = {"1": "BAT_SYS", "2": "GND"}
    parts["C15"]["pins"] = {"1": "BAT_IN", "2": "GND"}
    parts["C11"]["pins"] = {"1": "BAT_SYS", "2": "GND"}
    parts["C13"]["pins"] = {"1": "BAT_SYS", "2": "GND"}
    parts["C9"]["pins"] = {"1": "BAT_SYS", "2": "GND"}
    parts["C10"]["pins"] = {"1": "BAT_SYS", "2": "GND"}
    parts["TP5"]["pins"] = {"1": "BAT_SYS"}
    if variant == "DRV8874":
        parts["C19"]["pins"] = {"1": "VCP_L", "2": "BAT_SYS"}
        parts["C21"]["pins"] = {"1": "VCP_R", "2": "BAT_SYS"}
        parts["U6"]["pins"]["11"] = "BAT_SYS"
        parts["U7"]["pins"]["11"] = "BAT_SYS"
    else:
        parts["U6"]["pins"]["4"] = "BAT_SYS"
        parts["U7"]["pins"]["4"] = "BAT_SYS"

    # MCU pin remap: GP2 SDA, GP3 SCL, GP4 START.
    parts["U15"]["pins"]["2"] = "SDA"
    parts["U15"]["pins"]["3"] = "SCL"
    parts["U15"]["pins"]["4"] = "START"

    # VBAT divider and isolation.
    parts["R1"]["pins"] = {"1": "BAT_IN", "2": "VBAT_RAW"}
    parts["R3"]["pins"] = {"1": "GND", "2": "VBAT_RAW"}
    parts["C31"]["pins"] = {"1": "VBAT", "2": "GND"}

    # SMD buttons: 2-pin, pin 1 signal, pin 2 GND.
    parts["KEY1"]["pins"] = {"1": "KEY0", "2": "GND"}
    parts["KEY3"]["pins"] = {"1": "START", "2": "GND"}

    # New telemetry, buck and isolation parts.
    parts["R4"] = {"pins": {"1": "BAT_IN", "2": "BAT_SYS"}, "dnp": False}
    parts["R5"] = {"pins": {"1": "BAT_IN", "2": "INA_INP"}, "dnp": False}
    parts["R6"] = {"pins": {"1": "BAT_SYS", "2": "INA_INN"}, "dnp": False}
    parts["R9"] = {"pins": {"1": "SDA", "2": "3.3V"}, "dnp": True}
    parts["R10"] = {"pins": {"1": "SCL", "2": "3.3V"}, "dnp": True}
    parts["U19"] = {
        "pins": {
            "1": "GND",
            "2": "GND",
            "3": None,
            "4": "SDA",
            "5": "SCL",
            "6": "3.3V",
            "7": "GND",
            "8": "BAT_IN",
            "9": "INA_INN",
            "10": "INA_INP",
        },
        "dnp": False,
    }
    parts["C37"] = {"pins": {"1": "3.3V", "2": "GND"}, "dnp": False}
    parts["C38"] = {"pins": {"1": "INA_INP", "2": "INA_INN"}, "dnp": False}
    parts["U24"] = {
        "pins": {"1": "VBAT_RAW", "2": "VBAT", "3": "GND", "4": "GND", "5": "3.3V"},
        "dnp": False,
    }
    parts["C39"] = {"pins": {"1": "3.3V", "2": "GND"}, "dnp": False}
    parts["U18"] = {
        "pins": {
            "1": "+5V",
            "2": "BAT_SYS",
            "3": "BAT_SYS",
            "4": "GND",
            "5": "SW_BUCK",
            "6": "BST_BUCK",
        },
        "dnp": False,
    }
    parts["L1"] = {"pins": {"1": "SW_BUCK", "2": "+5V"}, "dnp": False}
    parts["C32"] = {"pins": {"1": "BAT_SYS", "2": "GND"}, "dnp": False}
    parts["C33"] = {"pins": {"1": "BAT_SYS", "2": "GND"}, "dnp": False}
    parts["C34"] = {"pins": {"1": "BST_BUCK", "2": "SW_BUCK"}, "dnp": False}
    parts["C35"] = {"pins": {"1": "+5V", "2": "GND"}, "dnp": False}
    parts["C36"] = {"pins": {"1": "+5V", "2": "GND"}, "dnp": False}
    parts["TP10"] = {"pins": {"1": "BAT_IN"}, "dnp": False}
    if variant == "DRV8874":
        parts["D1"] = {"pins": {"1": "BAT_SYS", "2": "GND"}, "dnp": False}
    parts["C14"]["dnp"] = True  # round 5: owner decision, two 470 uF cans on top are enough (both variants; TA6586 has no room on top for a third)

    meta = part_meta(variant)
    missing = sorted(set(parts) - set(meta))
    extra = sorted(set(meta) - set(parts))
    if missing or extra:
        raise SystemExit(f"{variant} meta mismatch missing={missing} extra={extra}")
    for ref, info in parts.items():
        info.update(meta[ref])
        pin_ids = set(info["pins"])
        named = set(info["pin_names"])
        if pin_ids != named:
            raise SystemExit(f"{variant} {ref} pin name mismatch {sorted(pin_ids)} vs {sorted(named)}")
    return parts


def two(a="1", b="2"):
    return {a: a, b: b}


def numbered(n, start=1):
    return {str(i): str(i) for i in range(start, start + n)}


def part_meta(variant: str) -> dict[str, dict]:
    common = {
        "XT30U": dict(value="XT30U-M", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:XT30U-M", package="XT30U-M", pin_names={"1": "+", "2": "-"}, mpn="XT30U-M", manufacturer="AMASS", lcsc=""),
        "C11": dict(value="470uF 25V", footprint="Capacitor_SMD:CP_Elec_10x10.5", package="CP_Elec_10x10.5", pin_names={"1": "+", "2": "-"}, mpn="FZ470UF25V90RV0113", manufacturer="KNSCHA", lcsc="C3445246"),
        "C13": dict(value="470uF 25V", footprint="Capacitor_SMD:CP_Elec_10x10.5", package="CP_Elec_10x10.5", pin_names={"1": "+", "2": "-"}, mpn="FZ470UF25V90RV0113", manufacturer="KNSCHA", lcsc="C3445246"),
        "C14": dict(value="470uF 25V", footprint="Capacitor_SMD:CP_Elec_10x10.5", package="CP_Elec_10x10.2", pin_names={"1": "+", "2": "-"}, mpn="EEE-FK1E471P", manufacturer="Panasonic", lcsc=""),
        "C15": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C16": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C9": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C10": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C17": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C26": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C27": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C28": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C29": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C30": dict(value="1uF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C31": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "C32": dict(value="10uF 50V", footprint="Capacitor_SMD:C_1206_3216Metric", package="C1206", pin_names=two(), mpn="CL31B106KBHNNNE", manufacturer="Samsung", lcsc="C89632"),
        "C33": dict(value="100nF 50V", footprint="Capacitor_SMD:C_0603_1608Metric", package="C0603", pin_names=two(), mpn="CC0603KRX7R9BB104", manufacturer="YAGEO", lcsc="C14663"),
        "C34": dict(value="100nF 50V", footprint="Capacitor_SMD:C_0603_1608Metric", package="C0603", pin_names=two(), mpn="CC0603KRX7R9BB104", manufacturer="YAGEO", lcsc="C14663"),
        "C35": dict(value="22uF 25V", footprint="Capacitor_SMD:C_1206_3216Metric", package="C1206", pin_names=two(), mpn="CL31A226KAHNNNE", manufacturer="Samsung", lcsc="C12891"),
        "C36": dict(value="22uF 25V", footprint="Capacitor_SMD:C_1206_3216Metric", package="C1206", pin_names=two(), mpn="CL31A226KAHNNNE", manufacturer="Samsung", lcsc="C12891"),
        "C37": dict(value="100nF 50V", footprint="Capacitor_SMD:C_0603_1608Metric", package="C0603", pin_names=two(), mpn="CC0603KRX7R9BB104", manufacturer="YAGEO", lcsc="C14663"),
        "C38": dict(value="100nF 50V", footprint="Capacitor_SMD:C_0603_1608Metric", package="C0603", pin_names=two(), mpn="CC0603KRX7R9BB104", manufacturer="YAGEO", lcsc="C14663"),
        "C39": dict(value="100nF 50V", footprint="Capacitor_SMD:C_0603_1608Metric", package="C0603", pin_names=two(), mpn="CC0603KRX7R9BB104", manufacturer="YAGEO", lcsc="C14663"),
        "R1": dict(value="39k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="0603WAF3902T5E", manufacturer="UNI-ROYAL", lcsc="C23153"),
        "R3": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="0603WAF1002T5E", manufacturer="UNI-ROYAL", lcsc="C25804"),
        "R2": dict(value="10k", footprint="Resistor_SMD:R_0805_2012Metric", package="R0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "R8": dict(value="10k", footprint="Resistor_SMD:R_0805_2012Metric", package="R0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "R16": dict(value="0", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "R30": dict(value="100R", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
        "R4": dict(value="2m", footprint="Resistor_SMD:R_2512_6332Metric", package="R2512", pin_names=two(), mpn="PA2512FKE7W0R002E", manufacturer="YAGEO", lcsc="C728306"),
        "R5": dict(value="10R", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="0603WAF100JT5E", manufacturer="UNI-ROYAL", lcsc="C22859"),
        "R6": dict(value="10R", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="0603WAF100JT5E", manufacturer="UNI-ROYAL", lcsc="C22859"),
        "R9": dict(value="4.7k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="0603WAF4701T5E", manufacturer="UNI-ROYAL", lcsc="C23162"),
        "R10": dict(value="4.7k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="0603WAF4701T5E", manufacturer="UNI-ROYAL", lcsc="C23162"),
        "L1": dict(value="4.7uH", footprint="MiniSumo_Motor:L_APV_PNR4020", package="IND-SMD_L4.0-W4.0", pin_names=two(), mpn="PNR4020-4R7M", manufacturer="APV", lcsc="C54620127"),
        "JP1": dict(value="FC_VSEL", footprint="MiniSumo_Motor:SolderJumper-3_0805_Open_HandSolder", package="SOLDERJUMPER-3", pin_names={"1": "3V3", "2": "SEL", "3": "5V"}, mpn="", manufacturer="", lcsc=""),
        "JP2": dict(value="USB_ISO", footprint="MiniSumo_Motor:SolderJumper-2_0805_Open_HandSolder", package="SOLDERJUMPER-2", pin_names={"1": "5V", "2": "MCU"}, mpn="", manufacturer="", lcsc=""),
        "KEY1": dict(value="KEY0", footprint="MiniSumo_Motor:SW_SMD_Hanxia_HX-3x4x2-2P_4.0x3.0mm_H2.0mm", package="KEY-SMD_L4.0-W3.0-LS4.9-1", pin_names={"1": "1", "2": "2"}, mpn="HX 3x4x2-2P-1.6N", manufacturer="hanxia", lcsc="C49234124"),
        "KEY3": dict(value="START", footprint="MiniSumo_Motor:SW_SMD_Hanxia_HX-3x4x2-2P_4.0x3.0mm_H2.0mm", package="KEY-SMD_L4.0-W3.0-LS4.9-1", pin_names={"1": "1", "2": "2"}, mpn="HX 3x4x2-2P-1.6N", manufacturer="hanxia", lcsc="C49234124"),
        "DP0": dict(value="OLED 128X32", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:OLED-TH-C128-R64-D0.91-I2C-SSD1306", package="OLED-TH-C128-R64-D0.91-I2C-SSD1306", pin_names={"1": "GND", "2": "VCC", "3": "SCL", "4": "SDA"}, mpn="", manufacturer="", lcsc=""),
        "START_MODULE": dict(value="START", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:HDR-M-2.54_1X4", package="HDR-M-2.54_1X4", pin_names=numbered(4), mpn="", manufacturer="", lcsc=""),
        "3.3V_SEN": dict(value="LINE", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:HDR-M-2.54_1X6", package="HDR-M-2.54_1X6", pin_names=numbered(6), mpn="", manufacturer="", lcsc=""),
        "5V_SEN": dict(value="OPPONENT", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:HDR-F-2.54_1X15", package="HDR-F-2.54_1X15", pin_names=numbered(15), mpn="", manufacturer="", lcsc=""),
        "M1": dict(value="M1", footprint="MiniSumo_Motor:Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm", package="Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm", pin_names=two(), mpn="", manufacturer="", lcsc=""),  # round 5: hand-soldered wire / XT30 / BT2.0
        "M2": dict(value="M2", footprint="MiniSumo_Motor:Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm", package="Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm", pin_names=two(), mpn="", manufacturer="", lcsc=""),  # round 5: hand-soldered wire / XT30 / BT2.0
        "TSOP": dict(value="TSOP34838", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:SENSOR-TH_TSOP34838", package="SENSOR-TH_TSOP34838", pin_names={"1": "OUT", "2": "GND", "3": "VS"}, mpn="TSOP34838", manufacturer="VISHAY", lcsc="C44620"),
        "U13": dict(value="HC-06", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:HC-06 EASY", package="HC-06 EASY", pin_names={"1": "TX", "2": "RX", "3": "GND", "4": "3V3"}, mpn="HC-06", manufacturer="", lcsc=""),
        "U15": dict(value="RP2040-ZERO", footprint="BackupProjects_danilae007_personal_0_20261219-import-fps:WS RP2040-ZERO MINI M", package="WS RP2040-ZERO MINI M", pin_names={str(i): str(i) for i in range(0, 23)}, mpn="RP2040-Zero", manufacturer="Waveshare", lcsc=""),
        "U16": dict(value="SN74LVC1G17", footprint="Package_TO_SOT_SMD:SOT-23-5", package="SOT-23-5", pin_names={"1": "NC", "2": "A", "3": "GND", "4": "Y", "5": "VCC"}, mpn="SN74LVC1G17DBVR", manufacturer="TI", lcsc=""),
        "U20": dict(value="SN74LVC1G17", footprint="Package_TO_SOT_SMD:SOT-23-5", package="SOT-23-5", pin_names={"1": "NC", "2": "A", "3": "GND", "4": "Y", "5": "VCC"}, mpn="SN74LVC1G17DBVR", manufacturer="TI", lcsc=""),
        "U21": dict(value="SN74LVC1G17", footprint="Package_TO_SOT_SMD:SOT-23-5", package="SOT-23-5", pin_names={"1": "NC", "2": "A", "3": "GND", "4": "Y", "5": "VCC"}, mpn="SN74LVC1G17DBVR", manufacturer="TI", lcsc=""),
        "U22": dict(value="SN74LVC1G17", footprint="Package_TO_SOT_SMD:SOT-23-5", package="SOT-23-5", pin_names={"1": "NC", "2": "A", "3": "GND", "4": "Y", "5": "VCC"}, mpn="SN74LVC1G17DBVR", manufacturer="TI", lcsc=""),
        "U23": dict(value="SN74LVC1G17", footprint="Package_TO_SOT_SMD:SOT-23-5", package="SOT-23-5", pin_names={"1": "NC", "2": "A", "3": "GND", "4": "Y", "5": "VCC"}, mpn="SN74LVC1G17DBVR", manufacturer="TI", lcsc=""),
        "U18": dict(value="AP63205WU-7", footprint="Package_TO_SOT_SMD:TSOT-23-6", package="TSOT-23-6", pin_names={"1": "FB", "2": "EN", "3": "VIN", "4": "GND", "5": "SW", "6": "BST"}, mpn="AP63205WU-7", manufacturer="Diodes", lcsc="C2071056"),
        "U19": dict(value="INA237AIDGSR", footprint="MiniSumo_Motor:VSSOP-10_3x3mm_P0.5mm_TI_DGS0010A", package="VSSOP-10_L3.0-W3.0-P0.50-LS4.9-BL", pin_names={"1": "A1", "2": "A0", "3": "ALERT", "4": "SDA", "5": "SCL", "6": "VS", "7": "GND", "8": "VBUS", "9": "IN-", "10": "IN+"}, mpn="INA237AIDGSR", manufacturer="TI", lcsc="C2864837"),
        "U24": dict(value="TS5A3167DBVR", footprint="Package_TO_SOT_SMD:SOT-23-5", package="SOT-23-5", pin_names={"1": "NC", "2": "COM", "3": "GND", "4": "IN", "5": "VCC"}, mpn="TS5A3167DBVR", manufacturer="TI", lcsc="C128416"),
        "TP4": dict(value="GND", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
        "TP5": dict(value="BAT_SYS", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
        "TP6": dict(value="3.3V", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
        "TP7": dict(value="+5V", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
        "TP8": dict(value="START", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
        "TP9": dict(value="SEN_FC_OUT", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
        "TP10": dict(value="BAT_IN", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
    }
    if variant == "TA6586":
        common.update({
            "C18": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "Q1": dict(value="MMBT3904", footprint="Package_TO_SOT_SMD:SOT-23", package="SOT-23", pin_names={"1": "B", "2": "E", "3": "C"}, mpn="MMBT3904LT1G", manufacturer="onsemi", lcsc=""),
            "R18": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R19": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R20": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R21": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R22": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R23": dict(value="100k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R24": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "U6": dict(value="TA6586", footprint="Package_DIP:DIP-8_W7.62mm", package="DIP-8_L10.0-W6.5-P2.54-LS7.6-BL", pin_names={"1": "BI", "2": "FI", "3": "GND", "4": "VCC", "5": "FO", "6": "FO", "7": "BO", "8": "BO"}, mpn="TA6586", manufacturer="Wuxi Smart Microelectronics", lcsc="C128851"),
            "U7": dict(value="TA6586", footprint="Package_DIP:DIP-8_W7.62mm", package="DIP-8_L10.0-W6.5-P2.54-LS7.6-BL", pin_names={"1": "BI", "2": "FI", "3": "GND", "4": "VCC", "5": "FO", "6": "FO", "7": "BO", "8": "BO"}, mpn="TA6586", manufacturer="Wuxi Smart Microelectronics", lcsc="C128851"),
            "U17": dict(value="SN74LV4T125", footprint="Package_SO:TSSOP-14_4.4x5mm_P0.65mm", package="TSSOP-14_4.4x5mm_P0.65mm", pin_names={"1": "1OE", "2": "1A", "3": "1Y", "4": "2OE", "5": "2A", "6": "2Y", "7": "GND", "8": "3Y", "9": "3A", "10": "3OE", "11": "4Y", "12": "4A", "13": "4OE", "14": "VCC"}, mpn="SN74LV4T125PWR", manufacturer="TI", lcsc="C90755"),
        })
    else:
        common.update({
            "C18": dict(value="22nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "C19": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "C20": dict(value="22nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "C21": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "C22": dict(value="100nF", footprint="Capacitor_SMD:C_0805_2012Metric", package="C0805", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R18": dict(value="2.2k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R19": dict(value="2.2k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R20": dict(value="12k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R21": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R22": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "R23": dict(value="10k", footprint="Resistor_SMD:R_0603_1608Metric", package="R0603", pin_names=two(), mpn="", manufacturer="", lcsc=""),
            "U6": dict(value="DRV8874PWPR", footprint="MiniSumo_Motor:HTSSOP-16-1EP_TI_PWP0016J", package="PWP0016J_HTSSOP-16-EP", pin_names={"1": "IN1", "2": "IN2", "3": "nSLEEP", "4": "nFAULT", "5": "VREF", "6": "IPROPI", "7": "IMODE", "8": "OUT1", "9": "PGND", "10": "OUT2", "11": "VM", "12": "VCP", "13": "CPH", "14": "CPL", "15": "GND", "16": "PMODE", "17": "EP"}, mpn="DRV8874PWPR", manufacturer="TI", lcsc="C1855818"),
            "U7": dict(value="DRV8874PWPR", footprint="MiniSumo_Motor:HTSSOP-16-1EP_TI_PWP0016J", package="PWP0016J_HTSSOP-16-EP", pin_names={"1": "IN1", "2": "IN2", "3": "nSLEEP", "4": "nFAULT", "5": "VREF", "6": "IPROPI", "7": "IMODE", "8": "OUT1", "9": "PGND", "10": "OUT2", "11": "VM", "12": "VCP", "13": "CPH", "14": "CPL", "15": "GND", "16": "PMODE", "17": "EP"}, mpn="DRV8874PWPR", manufacturer="TI", lcsc="C1855818"),
            "TP1": dict(value="I_MOTOR_L", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
            "TP2": dict(value="I_MOTOR_R", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
            "TP3": dict(value="MOTOR_FAULT_N", footprint="TestPoint:TestPoint_Pad_D1.5mm", package="TestPoint_Pad_D1.5mm", pin_names={"1": "1"}, mpn="", manufacturer="", lcsc=""),
            "D1": dict(value="SMBJ15A", footprint="Diode_SMD:D_SMB", package="SMB", pin_names={"1": "K", "2": "A"}, mpn="SMBJ15A", manufacturer="Jingdao", lcsc="C188412"),
        })
    return common


def nets_rows(parts: dict) -> list:
    rows = []
    for ref in sorted(parts, key=lambda r: (r[0], r)):
        pins = parts[ref]["pins"]
        for pin in sorted(pins, key=lambda p: (len(p), p)):
            rows.append([ref, pin, pins[pin]])
    return rows


def design_json(variant: str, parts: dict) -> dict:
    return {
        "variant": variant,
        "revision": "2.1",
        "parts": {
            ref: {
                "value": info["value"],
                "footprint": info["footprint"],
                "mpn": info["mpn"],
                "dnp": info["dnp"],
                "pins": info["pins"],
            }
            for ref, info in sorted(parts.items())
        },
    }


# --- EasyEDA -----------------------------------------------------------------

_gid_n = 200000


def gid() -> str:
    global _gid_n
    _gid_n += 1
    return f"gge{_gid_n}"


def color_text(kind, label, x, y, size="9pt"):
    return f"T~{kind}~{x}~{y}~0~#000080~Arial~{size}~~~~comment~{label}~1~start~{gid()}~0~"


def pin_shape(n, name, at, tip):
    x, y = at
    tx, ty = tip
    dx, dy = tx - x, ty - y
    angle = 180 if dx > 0 else 0 if dx < 0 else 90 if dy > 0 else 270
    segment = f"M {x} {y} " + (f"h {dx}" if dx else f"v {dy}")
    nx = tx + (4 if dx > 0 else -4 if dx < 0 else 0)
    ny = ty + 3
    return (
        f"P~show~0~{n}~{x}~{y}~{angle}~{gid()}~0^^{x}~{y}^^{segment}~#880000"
        f"^^1~{nx}~{ny}~0~{name or n}~{'end' if dx < 0 else 'start'}~~6pt~#0000FF"
        f"^^1~{(x + tx) // 2}~{(y + ty) // 2 - 2}~0~{n}~start~~5.5pt~#0000FF"
        f"^^0~{tx}~{ty}^^0~M {tx} {ty} L {tx + 3} {ty + 3} L {tx + 3} {ty - 3}"
    )


def label(name, x, y, side):
    s = 1 if side == "right" else -1
    direction = 180 if s == 1 else 0
    alignment = "start" if s == 1 else "end"
    shape = (
        f"PL~{x} {y} {x + 5 * s} {y - 4} {x + 14 * s} {y - 4} {x + 14 * s} {y + 4} "
        f"{x + 5 * s} {y + 4} {x} {y}~#0000FF~1~0~none~{gid()}~0"
    )
    return (
        f"F~part_netLabel_netPort~{x}~{y}~{direction}~{gid()}~~0^^{x}~{y}"
        f"^^{name}~#0000FF~{x + 17 * s}~{y + 3}~0~{alignment}~1~Times New Roman~7pt~flag_{gid()}^^{shape}"
    )


def no_connect(x, y):
    return f"O~{x}~{y}~{gid()}~M {x - 3} {y - 3} L {x + 3} {y + 3} M {x + 3} {y - 3} L {x - 3} {y + 3}~#FF0000~1~0~none~0"


def easyeda_part(ref, info, x, y):
    pins = info["pins"]
    names = info["pin_names"]
    pin_ids = sorted(pins, key=lambda p: (len(p), p))
    left = pin_ids[::2]
    right = pin_ids[1::2]
    if not right:
        right = []
    rows_n = max(len(left), len(right), 1)
    width = 90
    height = (rows_n + 1) * 14
    graphics = [f"R~{x}~{y}~~~{width}~{height}~#880000~1~0~none~{gid()}~0~"]
    labels = []
    for group, side in ((left, "left"), (right, "right")):
        for i, pin in enumerate(group, start=1):
            py = y + i * 14
            tip_x = x if side == "left" else x + width
            x0 = tip_x + (-20 if side == "left" else 20)
            graphics.append(pin_shape(pin, names[pin], (x0, py), (tip_x, py)))
            net = pins[pin]
            if net:
                labels.append(label(net, x0, py, side))
            else:
                labels.append(no_connect(x0, py))
    props = {
        "package": info["package"],
        "Manufacturer": info["manufacturer"],
        "Manufacturer Part": info["mpn"],
        "Supplier": "LCSC" if info["lcsc"] else "",
        "Supplier Part": info["lcsc"],
    }
    meta = "`".join(v for pair in props.items() for v in pair)
    bom = "no" if info["dnp"] else "yes"
    header = f"LIB~{x}~{y}~{meta}~~0~gge{uid()[:16]}~{uid()}~{uid()}~0~~yes~{bom}~~~"
    body = "#@$".join((header, color_text("P", ref, x, y - 16), color_text("N", info["value"], x, y - 6), *graphics))
    return [body, *labels]


def write_easyeda(variant: str, parts: dict, dest: Path):
    baseline = json.loads((BASE / f"MiniSumo_{variant}.json").read_text())
    data = deepcopy(baseline)
    shapes = []
    # Keep the title-block frame from the baseline sheet.
    for row in baseline["schematics"][0]["dataStr"]["shape"]:
        if "frame_" in row or row.startswith("R~-5~-870") or row.startswith("R~-15~-880") or row.startswith("R~1011~-90") or row.startswith("Pimage"):
            shapes.append(row)
        elif row.startswith(("T~L~1016", "T~L~1073", "T~L~1380", "T~L~1418", "T~L~1120", "T~L~1167", "T~L~1379", "T~L~1424", "T~L~1259", "T~L~1324", "T~L~1187", "PL~1011", "PL~1115", "PL~1375")):
            shapes.append(row)
    shapes.append(color_text("L", f"Joltik Mini Sumo Rev 2.1 {variant} battery-only schematic", 20, -850, "12pt"))
    shapes.append(color_text("L", "BAT_IN before shunt, BAT_SYS after shunt. J3/J4 removed. GP2 SDA, GP3 SCL, GP4 START.", 20, -832))
    shapes.append(color_text("L", "R9/R10 I2C pull-ups are DNP until OLED onboard pull-ups are measured. KEY1/KEY3 KiCad footprint pending.", 20, -814))
    if variant == "TA6586":
        shapes.append(color_text("L", "TA6586 3S: SMBJ15A does not protect the 15 V abs-max bridge. Active shunt clamp remains a reserved later option.", 20, -796))
    else:
        shapes.append(color_text("L", "D1 SMBJ15A is populated spike protection on BAT_SYS.", 20, -796))

    refs = sorted(parts, key=lambda r: (r[0] not in "U", r[0], r))
    col_w, row_h = 220, 160
    origin_x, origin_y = 20, -760
    for i, ref in enumerate(refs):
        col = i % 6
        row = i // 6
        x = origin_x + col * col_w
        y = origin_y + row * row_h
        shapes.extend(easyeda_part(ref, parts[ref], x, y))
    data["title"] = data["name"] = f"MiniSumo_{variant}_Rev21"
    data["schematics"][0]["dataStr"]["head"]["uuid"] = uid().replace("-", "")
    data["schematics"][0]["dataStr"]["shape"] = shapes
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def easyeda_fields(row):
    return {f[1]: f[12] for f in (s.split("~") for s in row.split("#@$")[1:] if s.startswith(("T~P~", "T~N~")))}


def easyeda_circuit(rows):
    vertices, physical_pins, edges, ports, nc = set(), {}, [], [], set()
    for row in rows:
        a = row.split("~")
        if a[0] == "LIB":
            ref = easyeda_fields(row).get("P")
            pin_rows = [s.split("^^") for s in row.split("#@$")[1:] if s.startswith("P~")]
            if not pin_rows:
                continue
            for start, dot, *_tail in pin_rows:
                key = (ref, start.split("~")[3])
                pt = tuple(map(Decimal, dot.split("~")))
                physical_pins[key] = pt
                vertices.add(pt)
        elif a[0] == "F":
            head, x, val, *_ = row.split("^^")
            pt = tuple(map(Decimal, x.split("~")))
            vertices.add(pt)
            ports.append((pt, val.split("~")[0]))
        elif a[0] == "W":
            values_xy = a[1].split()
            path = [tuple(map(Decimal, p)) for p in zip(values_xy[::2], values_xy[1::2])]
            vertices.update(path)
            edges.extend(zip(path, path[1:]))
        elif a[0] == "O":
            nc.add(tuple(map(Decimal, a[1:3])))
    root_map = {q: q for q in vertices}

    def root(q):
        if root_map[q] != q:
            root_map[q] = root(root_map[q])
        return root_map[q]

    def merge(a, b):
        root_map[root(b)] = root(a)

    for a, b in edges:
        for q in vertices:
            if ((q[0] - a[0]) * (b[1] - a[1]) == (q[1] - a[1]) * (b[0] - a[0]) and
                    all(min(x, y) <= v <= max(x, y) for x, y, v in zip(a, b, q))):
                merge(a, q)
    named = {}
    for q, name in ports:
        merge(q, named.setdefault(name, q))
    labels = defaultdict(set)
    groups = defaultdict(set)
    for q, name in ports:
        labels[root(q)].add(name)
    for p, q in physical_pins.items():
        groups[root(q)].add(p)
    netmap = {p: next(iter(labels[root(q)]), None) for p, q in physical_pins.items()}
    return netmap, nc


def verify_easyeda(path: Path, parts: dict):
    data = json.loads(path.read_text())
    netmap, _nc = easyeda_circuit(data["schematics"][0]["dataStr"]["shape"])
    mismatches = []
    for ref, info in parts.items():
        for pin, net in info["pins"].items():
            got = netmap.get((ref, pin))
            if got != net:
                mismatches.append((ref, pin, net, got))
    extra = [k for k in netmap if k[0] not in parts]
    if mismatches or extra:
        raise SystemExit(f"EasyEDA mismatch {path}: {mismatches[:20]} extra={extra[:10]} count={len(mismatches)}")
    return len(netmap)


# --- KiCad -------------------------------------------------------------------

def kicad_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def lib_symbol(lib_id: str, pin_names: dict[str, str], pin_order: list[str], reference: str) -> tuple[str, dict[str, tuple[float, float]]]:
    left = pin_order[::2]
    right = pin_order[1::2]
    rows = max(len(left), len(right), 1)
    height = (rows + 1) * 2.54
    width = 15.24
    pins_txt = []
    coords = {}
    for i, pin in enumerate(left):
        y = height / 2 - (i + 1) * 2.54
        x = -width / 2 - 2.54
        coords[pin] = (x, y)
        pins_txt.append(
            f'''			(pin passive line
				(at {x:.2f} {y:.2f} 0)
				(length 2.54)
				(name "{kicad_escape(pin_names[pin])}"
					(effects (font (size 1.27 1.27)))
				)
				(number "{kicad_escape(pin)}"
					(effects (font (size 1.27 1.27)))
				)
			)'''
        )
    for i, pin in enumerate(right):
        y = height / 2 - (i + 1) * 2.54
        x = width / 2 + 2.54
        coords[pin] = (x, y)
        pins_txt.append(
            f'''			(pin passive line
				(at {x:.2f} {y:.2f} 180)
				(length 2.54)
				(name "{kicad_escape(pin_names[pin])}"
					(effects (font (size 1.27 1.27)))
				)
				(number "{kicad_escape(pin)}"
					(effects (font (size 1.27 1.27)))
				)
			)'''
        )
    name = lib_id.split(":", 1)[1]
    body = f'''		(symbol "{lib_id}"
			(pin_names (offset 0.254))
			(exclude_from_sim no)
			(in_bom yes)
			(on_board yes)
			(in_pos_files yes)
			(duplicate_pin_numbers_are_jumpers no)
			(property "Reference" "{kicad_escape(reference)}"
				(at 0 {height / 2 + 1.27:.2f} 0)
				(effects (font (size 1.27 1.27)))
			)
			(property "Value" "{kicad_escape(name)}"
				(at 0 {-height / 2 - 1.27:.2f} 0)
				(effects (font (size 1.27 1.27)))
			)
			(property "Footprint" ""
				(at 0 0 0)
				(hide yes)
				(effects (font (size 1.27 1.27)))
			)
			(property "Datasheet" ""
				(at 0 0 0)
				(hide yes)
				(effects (font (size 1.27 1.27)))
			)
			(property "Description" "Rev 2.1 generated symbol"
				(at 0 0 0)
				(hide yes)
				(effects (font (size 1.27 1.27)))
			)
			(symbol "{name}_0_1"
				(rectangle
					(start {-width / 2:.2f} {height / 2:.2f})
					(end {width / 2:.2f} {-height / 2:.2f})
					(stroke (width 0.254) (type default))
					(fill (type background))
				)
			)
			(symbol "{name}_1_1"
{chr(10).join(pins_txt)}
			)
			(embedded_fonts no)
		)'''
    return body, coords


def _matching_sexp(text: str, start: int) -> str:
    depth = 0
    for i, ch in enumerate(text[start:], start):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    raise SystemExit("unbalanced s-expression")


def pwr_flag_symbol() -> str:
    candidates = [
        Path(os.environ["KICAD_SYMBOL_DIR"]) / "power.kicad_sym" if os.environ.get("KICAD_SYMBOL_DIR") else None,
        Path("/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Symbols/x86_64/stable/5efd3530156c3956dc77edb7eae96d17af84a272e6e510235ad3a35ef8f3773e/files/symbols/power.kicad_sym"),
    ]
    lib = next((p for p in candidates if p and p.is_file()), None)
    if lib is None:
        raise SystemExit("KiCad power.kicad_sym not found; source PCB/scripts/pcb-env.sh")
    text = lib.read_text()
    start = text.find('(symbol "PWR_FLAG"')
    if start < 0:
        raise SystemExit(f"PWR_FLAG missing in {lib}")
    body = _matching_sexp(text, start).replace('(symbol "PWR_FLAG"', '(symbol "power:PWR_FLAG"', 1)
    lines = body.splitlines()
    return "\n".join(["\t\t" + lines[0], *["\t" + line for line in lines[1:]]])


def write_symbol_library(sch_path: Path, dest: Path):
    text = sch_path.read_text()
    symbols = []
    needle = '(symbol "MiniSumo:'
    pos = 0
    while True:
        start = text.find(needle, pos)
        if start < 0:
            break
        block = _matching_sexp(text, start).replace('(symbol "MiniSumo:', '(symbol "', 1)
        lines = block.splitlines()
        symbols.append("\n".join(["\t" + lines[0], *[line[1:] if line.startswith("\t") else line for line in lines[1:]]]))
        pos = start + 1
    dest.write_text(
        "(kicad_symbol_lib\n"
        "\t(version 20251024)\n"
        '\t(generator "gen_rev21_schematic")\n'
        '\t(generator_version "2.1")\n'
        + "\n".join(symbols)
        + "\n)\n"
    )
    table = dest.parent / "sym-lib-table"
    table.write_text(
        "(sym_lib_table\n"
        "\t(version 7)\n"
        '\t(lib (name "MiniSumo") (type "KiCad") (uri "${KIPRJMOD}/MiniSumo.kicad_sym") (options "") (descr "Rev 2.1 generated symbols"))\n'
        '\t(lib (name "power") (type "KiCad") (uri "${KICAD10_SYMBOL_DIR}/power.kicad_sym") (options "") (descr ""))\n'
        ")\n"
    )


def write_kicad(variant: str, parts: dict, dest: Path, sheet_uuid: str):
    lib_blocks = [pwr_flag_symbol()]
    lib_coords = {}
    for ref, info in parts.items():
        lib_id = f"MiniSumo:{ref}"
        order = sorted(info["pins"], key=lambda p: (len(p), p))
        block, coords = lib_symbol(lib_id, info["pin_names"], order, ref)
        lib_blocks.append(block)
        lib_coords[ref] = coords

    instances = []
    labels = []
    ncs = []
    refs = sorted(parts, key=lambda r: (r[0] not in "U", r[0], r))
    for i, ref in enumerate(refs):
        info = parts[ref]
        col = i % 6
        row = i // 6
        sx = 40.64 + col * 50.8
        sy = 40.64 + row * 45.72
        pin_uuids = "\n".join(f'\t\t(pin "{kicad_escape(pin)}" (uuid "{uid()}"))' for pin in sorted(info["pins"], key=lambda p: (len(p), p)))
        instances.append(
            f'''	(symbol
		(lib_id "MiniSumo:{ref}")
		(at {sx:.2f} {sy:.2f} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom {"no" if info["dnp"] else "yes"})
		(on_board yes)
		(in_pos_files yes)
		(dnp {"yes" if info["dnp"] else "no"})
		(uuid "{uid()}")
		(property "Reference" "{ref}"
			(at {sx:.2f} {sy - 12.7:.2f} 0)
			(effects (font (size 1.27 1.27)))
		)
		(property "Value" "{kicad_escape(info["value"])}"
			(at {sx:.2f} {sy + 12.7:.2f} 0)
			(effects (font (size 1.27 1.27)))
		)
		(property "Footprint" "{kicad_escape(info["footprint"])}"
			(at {sx:.2f} {sy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "Datasheet" ""
			(at {sx:.2f} {sy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "Description" "{kicad_escape(info["mpn"])}"
			(at {sx:.2f} {sy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "MPN" "{kicad_escape(info["mpn"])}"
			(at {sx:.2f} {sy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "Manufacturer" "{kicad_escape(info["manufacturer"])}"
			(at {sx:.2f} {sy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "LCSC" "{kicad_escape(info["lcsc"])}"
			(at {sx:.2f} {sy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
{pin_uuids}
		(instances
			(project "MiniSumo_{variant}"
				(path "/{sheet_uuid}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)'''
        )
        for pin, net in info["pins"].items():
            px, py = lib_coords[ref][pin]
            # Symbol +Y is up; schematic +Y is down.
            wx = sx + px
            wy = sy - py
            if net:
                rot = 180 if px < 0 else 0
                labels.append(
                    f'''	(global_label "{kicad_escape(net)}"
		(shape bidirectional)
		(at {wx:.2f} {wy:.2f} {rot})
		(effects (font (size 1.27 1.27)) (justify {"right" if rot == 180 else "left"}))
		(uuid "{uid()}")
		(property "Intersheetrefs" "${{INTERSHEET_REFS}}"
			(at {wx:.2f} {wy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
	)'''
                )
            else:
                ncs.append(f'\t(no_connect (at {wx:.2f} {wy:.2f}) (uuid "{uid()}"))')

    flags = []
    for i, net in enumerate(["BAT_IN", "BAT_SYS", "+5V", "3.3V", "GND", "MCU_5V"]):
        fx = 25.4 + i * 20.32
        fy = 20.32
        flags.append(
            f'''	(symbol
		(lib_id "power:PWR_FLAG")
		(at {fx:.2f} {fy:.2f} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom no)
		(on_board no)
		(in_pos_files no)
		(dnp no)
		(uuid "{uid()}")
		(property "Reference" "#FLG{i + 1}"
			(at {fx:.2f} {fy - 2.54:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "Value" "PWR_FLAG"
			(at {fx:.2f} {fy - 5.08:.2f} 0)
			(effects (font (size 1.27 1.27)))
		)
		(property "Footprint" ""
			(at {fx:.2f} {fy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "Datasheet" ""
			(at {fx:.2f} {fy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(property "Description" ""
			(at {fx:.2f} {fy:.2f} 0)
			(hide yes)
			(effects (font (size 1.27 1.27)))
		)
		(pin "1" (uuid "{uid()}"))
		(instances
			(project "MiniSumo_{variant}"
				(path "/{sheet_uuid}"
					(reference "#FLG{i + 1}")
					(unit 1)
				)
			)
		)
	)
	(global_label "{net}"
		(shape bidirectional)
		(at {fx:.2f} {fy:.2f} 0)
		(effects (font (size 1.27 1.27)) (justify left))
		(uuid "{uid()}")
	)'''
        )

    text = f'''(kicad_sch
	(version 20260101)
	(generator "eeschema")
	(generator_version "10.0")
	(uuid {sheet_uuid})
	(paper "A1")
	(title_block
		(title "MiniSumo {variant} Rev 2.1")
		(date "2026-12-20")
		(rev "2.1")
		(comment 1 "Battery-only power, INA237 telemetry, AP63205 5 V buck")
		(comment 2 "GP2 SDA, GP3 SCL, GP4 START")
	)
	(lib_symbols
{chr(10).join(lib_blocks)}
	)
{chr(10).join(instances)}
{chr(10).join(flags)}
{chr(10).join(labels)}
{chr(10).join(ncs)}
	(sheet_instances
		(path "/"
			(page "1")
		)
	)
	(embedded_fonts no)
)
'''
    dest.write_text(text)


def update_project_uuid(variant: str, sheet_uuid: str):
    pro = BOARDS / variant / f"MiniSumo_{variant}.kicad_pro"
    data = json.loads(pro.read_text())
    sheets = data.get("schematic", {}).get("top_level_sheets", [])
    if sheets:
        sheets[0]["uuid"] = sheet_uuid
        sheets[0]["filename"] = f"MiniSumo_{variant}.kicad_sch"
        sheets[0]["name"] = f"MiniSumo_{variant}"
    pro.write_text(json.dumps(data, indent=2) + "\n")


def main():
    out_dir = ROOT / ".work" / "rev21-joltik-41"
    out_dir.mkdir(parents=True, exist_ok=True)
    for variant in ("TA6586", "DRV8874"):
        parts = apply_delta(variant, load_baseline(variant))
        board = BOARDS / variant
        write_easyeda(variant, parts, board / f"MiniSumo_{variant}.json")
        (board / "nets.json").write_text(json.dumps(nets_rows(parts), indent=2) + "\n")
        (out_dir / f"{variant}.design.json").write_text(json.dumps(design_json(variant, parts), indent=2) + "\n")
        sheet_uuid = uid()
        sch = board / f"MiniSumo_{variant}.kicad_sch"
        write_kicad(variant, parts, sch, sheet_uuid)
        write_symbol_library(sch, board / "MiniSumo.kicad_sym")
        update_project_uuid(variant, sheet_uuid)
        n = verify_easyeda(board / f"MiniSumo_{variant}.json", parts)
        print(f"{variant}: parts={len(parts)} pins={n} nets={len({net for p in parts.values() for net in p['pins'].values() if net})}")


if __name__ == "__main__":
    main()
