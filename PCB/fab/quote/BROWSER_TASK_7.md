# Browser task 7: replace the two Gerber files in the cart (silkscreen cleanup), never pay or order

The cart from task 6 (`JLCPCB_cart_Rev22_final_2026-12-24.md`, items Y5 and Y6) holds Gerbers from before the silkscreen cleanup. Only the **top and bottom silkscreen** changed on both boards: the Joltik logo moved out from under the power switch and several labels moved next to their own parts. Copper, mask, paste, drill, BOM and CPL are identical.

1. Follow `BROWSER_TASK_6.md` again with its hard rules, files and settings. The paths are the same; the zips are new.
2. In the Gerber viewer check the top silkscreen: DRV8874 shows the character above KEY3 with "JOLTIK" right next to it, and the KEY1 and KEY3 labels to the left of their buttons; TA6586 shows "JOLTIK" to the right of U24 and no character on top. Nothing but the SW1 outline and text is left inside the switch outline. If the old picture is still there, the wrong zip was uploaded: stop and report. Bottom silkscreen: the whole character is visible on both boards (on TA6586 near R9/R10).
3. Placement preview: BOM and CPL did not change, so one overview screenshot per board plus a check of U16-U24, KEY1 and KEY3 is enough.
4. Remove the old items Y5 and Y6 from the cart only after both new items are saved.
5. Cheapest shipping, New User SMT $10 coupon, record the total (expected 108.21). **Stop. Do not open Secure Checkout, do not pay.**

Output: `PCB/fab/quote/JLCPCB_cart_Rev22_task7.md`, screenshots in `PCB/fab/quote/rev22_task7/`.
