# LCSC picks for rows missing an LCSC code in panel_missing_LCSC.csv

Source: live LCSC product API (wmsc.lcsc.com) and JLCPCB parts search, queried 2026-12-21. The pcbparts MCP was not connected. Details are in `lcsc_picks.csv`.
Not checked: datasheets (package and value come from the LCSC/JLCPCB listing), the 2nd-source check, and lifecycle status.

- Every passive is Basic except the 22nF caps: 100nF 0805 C49678 (50 V X7R 10%), 1uF 0805 C28323 (50 V X7R), 10k 0805 C17414, 10k 0603 C25804, 100k C25803, 100R C22775, 2.2k C4190, 12k C22790, 0R C21189. All resistors are 1%.
- **22nF 0805:** C107147 (YAGEO CC0805KRX7R9BB223, 50 V X7R) is Extended. The JLCPCB search returned no Basic 22nF 0805.
- **SN74LVC1G17DBVR:** the TI part C7836 shows stock 0. In-stock alternatives are TECH PUBLIC C19829662 (32280) and UMW C7394021 (43080). Both are Extended and both are third-party clones, so the owner has to accept that.
- **MMBT3904LT1G:** the exact onsemi part is C81464 (Extended, 1M stock). The Basic C20526 (JSCJ, hFE 100-300) is a different maker.
- **EEE-FK1E471P:** LCSC stocks it as C248607 (15390, Extended). Its title says D10xL10.2 and the attribute says seated height max 10.5 mm. The C11/C13 part C3445246 is D10xL10.5, with the same 10.5 mm max height. Both are 10 mm cans, so the CP_Elec_10x10.5 footprint should fit either. I did not compare the land pattern against either datasheet, so check that before ordering.
- A single choice is simpler: C3445246 for all six 470uF caps (53600 in stock).
