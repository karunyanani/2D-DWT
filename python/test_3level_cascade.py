# test_3level_cascade.py
import sys, os
sys.path.append(os.path.dirname(__file__))
from debug_verilog_x import *

class DwtLevel1:
    def __init__(self, in_w, out_w, img_w, img_h):
        self.in_w = in_w; self.out_w = out_w
        self.img_w = img_w; self.img_h = img_h
        self.u_col = FilterComp(is_col=True)
        self.u_row_L = FilterComp(is_col=False)
        self.u_row_H = FilterComp(is_col=False)
        self.cf_ram = [0] * img_w
        self.lb0 = [0]*img_w; self.lb1 = [0]*img_w; self.lb2 = [0]*img_w
        self.in_col = 0; self.in_row = 0; self.lb_sel = 0
        self.cf_valid = 0; self.cf_bfirst = 0; self.cf_blast = 0
        self.cf_x2n = 0; self.cf_x2n1 = 0; self.cf_x2n2 = 0
        self.cf_ram_addr = 0
        self.hold_L = 0; self.hold_H = 0; self.rf_phase = 0; self.rf_col = 0; self.rf_valid = 0
        self.rf_x2m_L = 0; self.rf_x2m1_L = 0; self.rf_x2m2_L = 0
        self.rf_x2m_H = 0; self.rf_x2m1_H = 0; self.rf_x2m2_H = 0
        self.rf_bfirst = 0; self.rf_blast = 0
        self.LL1 = 0; self.LH1 = 0; self.HL1 = 0; self.HH1 = 0
        self.subband_valid = 0
        self.busy = 0; self.done = 0

    def tick(self, pix_in, pix_valid):
        # Row filters
        r_val_L, LL_raw, LH_raw, _, _ = self.u_row_L.tick(
            self.rf_valid, self.rf_bfirst, self.rf_blast,
            self.rf_x2m_L, self.rf_x2m1_L, self.rf_x2m2_L, 0)
        r_val_H, HL_raw, HH_raw, _, _ = self.u_row_H.tick(
            self.rf_valid, self.rf_bfirst, self.rf_blast,
            self.rf_x2m_H, self.rf_x2m1_H, self.rf_x2m2_H, 0)

        # Output reg
        v_out_prev = self.subband_valid
        LL_prev = self.LL1; LH_prev = self.LH1; HL_prev = self.HL1; HH_prev = self.HH1

        self.LL1 = LL_raw; self.LH1 = LH_raw; self.HL1 = HL_raw; self.HH1 = HH_raw
        self.subband_valid = 1 if (r_val_L and r_val_H) else 0

        # Col filter
        rdata = self.cf_ram[self.cf_ram_addr]
        c_val, cf_L, cf_H, ram_wdata, ram_we = self.u_col.tick(
            self.cf_valid, self.cf_bfirst, self.cf_blast,
            self.cf_x2n, self.cf_x2n1, self.cf_x2n2, rdata)

        if ram_we:
            self.cf_ram[self.cf_ram_addr] = ram_wdata

        # Row driver
        self.rf_valid = 0
        if c_val:
            if self.rf_phase == 0:
                self.hold_L = cf_L; self.hold_H = cf_H
                self.rf_phase = 1
            else:
                self.rf_x2m_L = self.hold_L; self.rf_x2m1_L = cf_L; self.rf_x2m2_L = self.hold_L
                self.rf_x2m_H = self.hold_H; self.rf_x2m1_H = cf_H; self.rf_x2m2_H = self.hold_H
                self.rf_bfirst = (self.rf_col == 0)
                self.rf_blast = (self.rf_col == self.img_w//2 - 1)
                self.rf_valid = 1
                self.rf_col = 0 if self.rf_col == self.img_w//2 - 1 else self.rf_col + 1
                self.rf_phase = 0

        # RAM addr
        if self.cf_valid:
            self.cf_ram_addr = self.in_col

        # Pixel processing
        if pix_valid:
            self.busy = 1; self.done = 0
            # Safe sign extend
            pix_ext = pix_in  # python handles signs

            if self.lb_sel == 0: self.lb0[self.in_col] = pix_ext
            elif self.lb_sel == 1: self.lb1[self.in_col] = pix_ext
            else: self.lb2[self.in_col] = pix_ext

            if self.in_row >= 2 and (self.in_row % 2 == 0):
                self.cf_valid = 1; self.cf_bfirst = (self.in_row == 2); self.cf_blast = 0
                if self.lb_sel == 0:
                    self.cf_x2n = self.lb1[self.in_col]; self.cf_x2n1 = self.lb2[self.in_col]; self.cf_x2n2 = pix_ext
                elif self.lb_sel == 1:
                    self.cf_x2n = self.lb2[self.in_col]; self.cf_x2n1 = self.lb0[self.in_col]; self.cf_x2n2 = pix_ext
                else:
                    self.cf_x2n = self.lb0[self.in_col]; self.cf_x2n1 = self.lb1[self.in_col]; self.cf_x2n2 = pix_ext
            elif self.in_row == self.img_h - 1:
                self.cf_valid = 1; self.cf_bfirst = 0; self.cf_blast = 1
                if self.lb_sel == 0:
                    self.cf_x2n = self.lb2[self.in_col]; self.cf_x2n1 = pix_ext; self.cf_x2n2 = pix_ext
                elif self.lb_sel == 1:
                    self.cf_x2n = self.lb0[self.in_col]; self.cf_x2n1 = pix_ext; self.cf_x2n2 = pix_ext
                else:
                    self.cf_x2n = self.lb1[self.in_col]; self.cf_x2n1 = pix_ext; self.cf_x2n2 = pix_ext
            else:
                self.cf_valid = 0; self.cf_bfirst = 0; self.cf_blast = 0

            if self.in_col == self.img_w - 1:
                self.in_col = 0
                self.lb_sel = 0 if self.lb_sel == 2 else self.lb_sel + 1
                if self.in_row == self.img_h - 1:
                    self.in_row = 0; self.done = 1; self.busy = 0
                else:
                    self.in_row += 1
            else:
                self.in_col += 1
        else:
            self.cf_valid = 0; self.cf_bfirst = 0; self.cf_blast = 0

        return v_out_prev, LL_prev, LH_prev, HL_prev, HH_prev

print("Instantiating 3-level DWT...")
lvl1 = DwtLevel1(16, 18, 32, 32)
lvl2 = DwtLevel1(18, 18, 16, 16)
lvl3 = DwtLevel1(18, 18, 8, 8)

cnt1 = 0; cnt2 = 0; cnt3 = 0

for cycle in range(2000):
    if cycle >= 8 and cycle < 8 + 32*32:
        pv = 1
        pix = ((cycle - 8)//32 * 7 + ((cycle - 8)%32) * 5) % 256
    else:
        pv = 0
        pix = 0

    v1, LL1, LH1, HL1, HH1 = lvl1.tick(pix, pv)
    v2, LL2, LH2, HL2, HH2 = lvl2.tick(LL1, v1)
    v3, LL3, LH3, HL3, HH3 = lvl3.tick(LL2, v2)

    if v1:
        cnt1 += 1
        if is_x(LH1) or is_x(HL1) or is_x(HH1):
            print(f"X in Level 1 at cycle {cycle}!")
            sys.exit(1)
    if v2:
        cnt2 += 1
        if is_x(LH2) or is_x(HL2) or is_x(HH2):
            print(f"X in Level 2 at cycle {cycle}!")
            sys.exit(1)
    if v3:
        cnt3 += 1
        if cnt3 <= 5 or cnt3 == 16:
            print(f"L3 #{cnt3} at cycle {cycle}: LL3={LL3}, LH3={LH3}, HL3={HL3}, HH3={HH3}")
        if is_x(LL3) or is_x(LH3) or is_x(HL3) or is_x(HH3):
            print(f"X in Level 3 at cycle {cycle}!")
            sys.exit(1)

print(f"\nFinal Counts:")
print(f"  Level 1 valid outputs: {cnt1} (expected 256) {'PASS' if cnt1==256 else 'FAIL'}")
print(f"  Level 2 valid outputs: {cnt2} (expected 64)  {'PASS' if cnt2==64 else 'FAIL'}")
print(f"  Level 3 valid outputs: {cnt3} (expected 16)  {'PASS' if cnt3==16 else 'FAIL'}")
