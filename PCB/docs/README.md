# Mini Sumo RP2040 documentation

## Datasheets and CAD

| Item or node | Local file | Source |
| --- | --- | --- |
| Q1 of the TA6586 variant · MMBT3904LT1G | [onsemi-MMBT3904LT1G-datasheet.pdf](datasheets/onsemi-MMBT3904LT1G-datasheet.pdf) | [Source](https://www.onsemi.com/download/data-sheet/pdf/mmbt3904lt1-d.pdf) |
| J3 and motor connectors of the DRV8874 variant · JST VH | [JST-VH-connector-datasheet.pdf](datasheets/JST-VH-connector-datasheet.pdf) | [Source](https://www.jst.fr/core/file.get?path=doc%2Fjst%2Ffamily%2Fpdf%2Fevh0125.pdf) |
| C14 on both schematics · Panasonic FK | [Panasonic-FK-SMD-datasheet.pdf](datasheets/Panasonic-FK-SMD-datasheet.pdf) | [Source](https://my.avnet.com/wcm/connect/51ad834f-6d8d-4866-95b6-b7f2314fab00/Panasonic-Lytic-SMD-FK-Series-EN-Datasheet.pdf?CACHE=NONE&CVID=oMwX-BL&ContentCache=NONE&MOD=AJPERES) |
| Reference on brushed-motor start current and reverse | [Pololu SMC G2 guide](datasheets/Pololu-Simple-Motor-Controller-G2-guide.pdf) | [Source](https://www.pololu.com/docs/0J77/4.1) |
| Motor-node option · DRV8411A | [TI-DRV8411A-datasheet.pdf](datasheets/TI-DRV8411A-datasheet.pdf) | [Source](https://www.ti.com/lit/ds/symlink/drv8411a.pdf) |
| Motor-node option · DRV8874 | [TI-DRV8874-datasheet.pdf](datasheets/TI-DRV8874-datasheet.pdf) | [Source](https://www.ti.com/lit/ds/symlink/drv8874.pdf) |
| Motor-node option · SN74LV4T125 | [TI-SN74LV4T125-datasheet.pdf](datasheets/TI-SN74LV4T125-datasheet.pdf) | [Source](https://www.ti.com/lit/ds/symlink/sn74lv4t125.pdf) |
| Motor-node option · DRV887 | [Pololu-DRV887x-carrier-schematic.pdf](datasheets/Pololu-DRV887x-carrier-schematic.pdf) | [Source](https://www.pololu.com/file/0J1862/drv887x-single-brushed-dc-motor-driver-carrier-schematic.pdf) |
| M1/M2 · Pololu 50:1 Micro Metal Gearmotor HPCB 6 V | [Pololu datasheet](datasheets/Pololu-Micro-Metal-Gearmotors-rev-6-2.pdf#page=46) | [Pololu #3063](https://www.pololu.com/product/3063/specs) |
| Battery · LiPo HV 2S–3S, reference manual | [Gens Ace/Tattu manual](datasheets/GensAce-Tattu-LiHV-manual.pdf) | [Manufacturer](https://genstattu.com/content/instock/LiHv-Manual.pdf) |
| U15 · Raspberry Pi RP2040 microcontroller | [RP2040-datasheet.pdf](datasheets/RP2040-datasheet.pdf) | [Source](https://pip-assets.raspberrypi.com/categories/814-rp2040/documents/RP-008371-DS-2-rp2040-datasheet.pdf) |
| U15 · Waveshare RP2040-Zero pinout and schematic | [Waveshare-RP2040-Zero-schematic.pdf](datasheets/Waveshare-RP2040-Zero-schematic.pdf) | [Source](https://files.waveshare.com/upload/4/4c/RP2040_Zero.pdf) |
| U4 · Matek MBEC2A converter | [Matek-MBEC2A-manual.pdf](datasheets/Matek-MBEC2A-manual.pdf) | [Source](https://www.mateksys.com/downloads/MBEC2A_Manual_EN.pdf) |
| U6, U7 · TA6586 motor drivers, DIP-8 | [TA6586-C128851-datasheet.pdf](datasheets/TA6586-C128851-datasheet.pdf) | [Source](https://components101.com/sites/default/files/component_datasheet/ta6586-datasheet.pdf) |
| TSOP · Vishay TSOP34838 IR receiver | [Vishay-TSOP34838-datasheet.pdf](datasheets/Vishay-TSOP34838-datasheet.pdf) | [Source](https://www.vishay.com/docs/82489/tsop322.pdf) |
| SEN_L/R/FL/FR/FC · Cytron MAKER-OBJECT sensor | [Cytron-MAKER-OBJECT-datasheet.pdf](datasheets/Cytron-MAKER-OBJECT-datasheet.pdf) | [Source](https://akizukidenshi.com/goodsaffix/MAKER-OBJECT%20Datasheet.pdf) |
| SEN_L/R/FL/FR/FC · sensor 3D model archive | [Cytron-MAKER-OBJECT-CAD.zip](datasheets/Cytron-MAKER-OBJECT-CAD.zip) | [Source](https://cdn.shopify.com/s/files/1/0176/3274/files/MAKER-OBJECT_CAD.zip?v=1610043737) |
| U16 · SN74LVC1G17DBVR buffer, SOT-23-5 | [TI-SN74LVC1G17-datasheet.pdf](datasheets/TI-SN74LVC1G17-datasheet.pdf) | [Source](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf) |
| DP0 · SSD1306 controller, reference for the OLED module | [SSD1306-controller-datasheet.pdf](datasheets/SSD1306-controller-datasheet.pdf) | [Source](https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf) |
| U13 · HC-06 Linvor module reference datasheet | [HC-06-Linvor-datasheet.pdf](datasheets/HC-06-Linvor-datasheet.pdf) | [Source](https://www.electrokit.com/upload/product/41015/41015435/hc06.pdf) |
| XT30U · XT30U-M connector specification | [AMASS-XT30U-spec.pdf](datasheets/AMASS-XT30U-spec.pdf) | [Source](https://www.rotorama.com/assets/docs/b44c1efac18d74bc06d6cbcc02bbcd47/45426-1/manual-xt30u-en.pdf) |
| C11, C13 · Honor 470 uF 10 V electrolytic from the original schematic | [Honor-RVT1A471M0607-C87858.pdf](datasheets/Honor-RVT1A471M0607-C87858.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/4ec4cfc2b89f173d2532ed891957b1a7.pdf?productCode=C87858) |
| C9, C10, C15, C16 · CT41G ceramic capacitor series | [Torch-CT41G-C126469.pdf](datasheets/Torch-CT41G-C126469.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/b765a4a8246444f7b34dadb260a4ac5a.pdf?productCode=C126469) |
| KEY1, KEY3 · Hroparts tactile switch | [Hroparts-K2-1102DP-E4SW-04-C136684.pdf](datasheets/Hroparts-K2-1102DP-E4SW-04-C136684.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/cba7e973dea59ba592ee1d81fd516f49.pdf?productCode=C136684) |
| 5V_SEN · 1×15 header, 2.54 mm from the original library | [Ckmtw-B-2200S15P-A120-C124408.pdf](datasheets/Ckmtw-B-2200S15P-A120-C124408.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/8bcdcb25508e41b7894ad91ce65aaa4c.pdf?productCode=C124408) |
| JP1 · 1×3 header, 2.54 mm from the original library | [LCSC-C180248-header.pdf](datasheets/LCSC-C180248-header.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/6f506ffb91195d5a3b6ec94e2e665df7.pdf?productCode=C180248) |
| 3.3V_SEN · 1×6 header, 2.54 mm from the original library | [LCSC-C190819-header.pdf](datasheets/LCSC-C190819-header.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/a3df6cd9cb235db80c0f455487041305.pdf?productCode=C190819) |
| START_MODULE · 1×4 header, 2.54 mm from the original library | [LCSC-C124378-header.pdf](datasheets/LCSC-C124378-header.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/219f7e7eb5f34457895b2c164313179f.pdf?productCode=C124378) |
| M1, M2 · 1×2 header, 2.54 mm from the original library | [LCSC-C49661-header.pdf](datasheets/LCSC-C49661-header.pdf) | [Source](https://datasheet.lcsc.com/datasheet/pdf/e18227e1810c9c20e2bc27f0fb71afaf.pdf?productCode=C49661) |
| KiCad 10 manual, including EasyEDA Standard import | [KiCad-10-schematic-editor.pdf](datasheets/KiCad-10-schematic-editor.pdf) | [Source](https://docs.kicad.org/10.0/en/eeschema/eeschema.pdf) |

## Project materials

- [Installed PCB tools and redeploy](tools-deploy.md)

- [IC assembly and PCB support parts](review/motor-pcb-assembly.md)
- [Assembly BOM and footprints](review/motor-assembly-bom.csv)
- [TA6586 and DRV8874 variants, schematic, and cost](review/motor-driver-variants-and-cost.md)
- [Schematic A · TA6586](../boards/revisions/2.1/Schematic_Mini_sumo_rp2040_TA6586.json)
- [Schematic B · DRV8874](../boards/revisions/2.1/Schematic_Mini_sumo_rp2040_DRV8874.json)
- [Motor driver selection and delay measurement](review/motor-driver-selection.md)
- [Schematic and board review, plus improvement list from 20 December 2026](review/hardware-review-2026-12-20.md)
- [Rev 2.1 schematic delta and BOM](review/rev21-schematic-delta-bom.md)
- [Rev 2.1 schematic check](../reports/review/rev21-schematic-check.md)
- [Fresh DRC report from 20 December 2026](review/DRC-recheck-2026-12-20.json)
- [Rev 2 updated EasyEDA schematic](../boards/revisions/2/Schematic_Mini_sumo_rp2040_fix_updated.json)
- [Rev 2 DRC after copper refill](review/DRC-baseline.json)
- [DRC of the diagnostic copy with a closed outline](review/DRC-closed-outline-diagnostic.json)
- [Rev 1 EasyEDA archive, fabricated board](../boards/revisions/1/EasyEDA-rev1-fabricated-2026-12-19.zip). Contains the schematic and PCB JSON from the owner-supplied backup `BackupProjects_danilae007_personal_1_20261219.zip`.
- [Rev 2 EasyEDA archive, unbuilt design](../boards/revisions/2/EasyEDA-rev2-2026-12-19.zip).

## Parts notes

- Reference documents for HC-06 and OLED are kept. Power and pin order of the actual modules are checked against markings and seller documentation.
- Motors are HPCB 6 V and the battery is 2S–3S LiPo HV. Exact battery, line-sensor, and start-module models are not yet specified. Resistors and C17 have values and packages without specific part numbers.
- C14 has a preliminary value. Allowed voltage of C11, C13, and C14 depends on the chosen battery.
- JP1, U16, and C17 are present on the updated schematic. DRC reports refer to the previous layout, where this node is still missing.
- [Waveshare RP2040-Zero pinout](https://www.waveshare.com/wiki/RP2040-Zero)
- [EasyEDA Standard source format](https://docs.easyeda.com/en/DocumentFormat/2-EasyEDA-Schematic-File-Format/index.html)
- [Cytron MAKER-OBJECT product page](https://sg.cytron.io/c-robot-kit/p-maker-object-simplifying-object-sensor-for-beginner)
