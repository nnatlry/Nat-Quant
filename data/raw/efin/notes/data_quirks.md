# Data quirks found while pulling (for checks.py)
- SCB: current security listed 2022-04-27; pre-2022 history is under SCBB (delisted). Need to stitch.
- BEM: listed 2015-12-30 (BECL+BMCL merger); 2015-12-31 mcap=975m THB is a listing-day artifact -> treat as missing.
- TTB: 2019Q3->Q4 mcap 68.8bn -> 161.9bn (TMB-TBANK merger/rights issue) -> return must exclude capital raise.
- SCC: 2022Q2 ROE=66.85 (one-off gain); TTM ROE spike, consider winsorising.
- GULF: current security listed 2025-04-01; old history under GULFI.
- PTT 2018Q1 pbv artifact (split) -> pbv not used.
- KTC: 2017Q4->2018Q1 mcap 48bn->79bn and pbv 57-66 in 2018Q1-Q2 (par split artifact in pbv); check returns around 2018.

## BJC
- 2016Q2→2016Q3 mcap 64.9bn→177.3bn and D/E 10.0→1.7: Big C acquisition financed by debt, then rights offering. Real corporate action, not an artifact; return calc must treat the capital raise (mcap jump ≠ price return).

## TLI
- Listed 2022-07-25 (IPO). No market data before 2022Q3 → not investable in train until 2022H2 review.

## SCGP
- Listed 2020-10-22 (IPO). No market data before 2020Q4. 2022Q2 D/E 0.18 looks like an artifact (neighbours ~0.6) — winsorize/flag.

## AWC
- Listed 2019-10-10 (IPO). No market data before 2019Q4.

## TCAP
- 2019Q4: TCAP deconsolidated TMB/TBANK merger → D/E drops 6.4→1.2 (holding-company balance sheet). ROE 2019Q4–2020Q3 inflated (16–20%) by one-off gain; DY 2020 ~21–26% includes special dividend. Treat D/E across the break with care for banks (bank D/E not comparable to non-banks anyway).

## COM7
- Listed 2015-08-10. Small cap in 2016–2019 (6–32bn) → probably outside top-100 early in train; universe screen decides. 2021Q4 pbv 37 is an artifact (ignored; pbv unused).

## EGCO
- 2018Q1–Q4 ROE 22–32% inflated by one-off gains (net_margin >100% in 2018Q1–Q2). 2023Q4–2024Q3 TTM ROE ≈ -7.5% from impairment (Paju/Linden). Consider winsorizing ROE cross-sectionally.

## WHA
- 2016 dividend_yield 0 though WHA paid dividends (DY field lags/zero in early data) → dividends for returns must come from XD calendar, not DY. 2015Q1 pbv 30.9 artifact.

## OSP
- Listed 2018-10-17 (IPO). Pre-IPO ROE 60–85% (pre-IPO capital structure) — no market data then, so not used.

## TU
- 2023Q4–2024Q3 TTM ROE ≈ -20% from Red Lobster impairment (one-off). Winsorize.

## BCP
- 2026Q2–Q3 ROE 31–42% likely includes one-off gain (inventory/asset sale); 2021Q3→2022 D/E step-up 1.7→2.4 from ESSO acquisition.

## TFG
- Listed 2015-10-08. 2016Q2→Q3 mcap 10.0bn→24.5bn→36.0bn (rally + possible capital increase); small cap pre-2017 → likely out of top-100 early. 2025Q4→2026Q1 mcap 26→50bn: check for share split/capital change before using mcap returns.

## SPRC
- Listed 2015-12-08 (current security). Refiner: ROE swings -39%..+52% with crack spreads; mcap 2026Q2→Q3 33→62bn.

## ITC
- Listed 2022-12-09 (IPO). Test-period only for practical purposes; 2022Q4 ROE 33% is post-IPO TTM artifact.

## BGRIM
- Listed 2017-07-19 (IPO). Pre-IPO ROE 23–42% has no market data.

## TIDLOR
- Current security listed 2025-05-15 (holding-company restructure). Original TIDLOR listed 2021-05 → 2021H2–2022 train data lives under the old security (not reachable by this symbol). 2025Q1/2024Q2 rows are garbage (roe 0, roa 65790) → drop. Low priority: only ~3 train review dates affected.

## SCCC
- 2016Q3–2017Q1: D/E jumps 0.8→1.6–2.8 (regional acquisitions); current ratio 0.3 in 2017Q1. Real, not an artifact.

## LH
- Clean series. ROE trends down from ~21% (2018) to ~5% (2026).

## BTG
- IPO 2022-11-02. Pre-IPO rows (2022Q2–Q3) have no market data; 2022Q3 ROE 82.9% / D/E 5.0 reflect the pre-IPO capital base. Not usable before 2023 anyway (test period only).

## IRPC
- Refiner/petchem with long loss streaks (2019Q3–2020Q4, 2022Q4–2025Q4). Mcap fell from ~151bn (2018) to ~15bn (2025Q2).

## TTW
- Clean, stable utility. High ROE (~20%), low D/E.

## MBK
- Losses 2021–2022 (COVID, mall). DY=0 2021–2022 consistent with no dividend. Mcap ~20–45bn; borderline top-100 member.

## HANA
- Clean. Losses 2024Q4–2025Q3. Mcap swings 14–71bn; borderline top-100.

## GUNKUL
- DY near zero 2015–2019 looks too low (company paid small dividends; check XD calendar). pbv artifacts 2015 (8–18x). D/E 2.1–3.2 in 2018–2022.

## BA
- Airline: deep COVID losses 2020–2022 (ROE −50%). 2021Q3 D/E jump 1.5→2.7 (equity erosion). DY=0 2021–2023 (no dividend).

## GLOBAL
- DY 0.1–0.4% in 2015–2016 looks low; GLOBAL pays mostly stock dividends, so cash DY understates total payout. Check XD calendar for stock dividends (they change share count, not mcap).

## BLA
- Life insurer: D/E 4.5–10 is structural (policy reserves), so raw D/E penalises insurers. Consider sector-neutral D/E or excluding D/E for financials. 2016Q1 loss (ROE −14%) and 2017Q1 ROE 43.8% look like TTM artifacts around reserve-basis changes.

## SAWAD
- DY ~0.01% 2015–2019 and 2024–2025: SAWAD paid mainly stock dividends; cash DY understates payout. Mcap jumps with stock dividends do not imply returns; check share-count changes via XD calendar. 2018Q2 mcap 33.9bn vs 55–66bn around it looks like a data glitch; flag.

## PLANB
- Current security listed 2015-02-17. pbv artifacts 2015–2016 (6–8x). 2020Q1 mcap 11.5bn (COVID trough); top-100 borderline.

## RCL
- Shipping: mcap only 1.5–8bn in 2015–2020, so not top-100 until 2021. Freight boom ROE 45–103% 2021–2022 is real. DY 20–32% in 2022Q4–2023Q4 is TTM cash dividends over a crashed price; real, but extreme for winsorization.

## GPSC
- Current security listed 2015-05-18 (2015Q1 no market data). 2019Q2–Q3 D/E 5.1 is the GLOW acquisition bridge loan before the 2019Q4 rights issue (mcap 105→242bn from new shares, not price). Flag 2019Q3→Q4 mcap jump as capital raise, not return.

## SPI
- Holding company (Saha Pathana Inter-Holding): illiquid, thin float; net margin >50% from equity income. Mcap 12bn→37bn 2017 step. Consider excluding for liquidity.

## TRUE / TRUEE
- Amalgamation with DTAC: old TRUE (now TRUEE in Efin) delisted 2023-03-01, new TRUE listed same day. Stitch via restructure_map.csv. The 2022Q4→2023Q1 mcap jump (161→290bn) is new shares issued to DTAC holders, NOT a return; return across the switch quarter must use price ratio or be set missing.
- 2019Q4→2020Q1 D/E jump 3.2→6.1 is TFRS16 lease capitalisation (applies to many stocks in 2020Q1).

## CPAXT / CPAXTT (formerly MAKRO)
- Old security CPAXTT (MAKRO until 2022) delisted 2024-10-01; new CPAXT from 2024-10-01. Stitch via restructure_map.csv. CPAXT 2023Q4–2024Q3 rows duplicate CPAXTT fundamentals with no market data: use CPAXTT for those periods.
- 2021Q4: Lotus's merger via share issue (mcap 244→444bn, D/E 2.0→1.0, ROE 32%→9%). Mcap jump is new shares, not return; ROE drop is real regime change. pbv 8–14x pre-2021 (MAKRO small equity) fine.

## CRC
- IPO 2020-02-20; 2020Q1 is first quarter with market data. ROE near zero 2020–2021 (COVID).

## OR
- IPO 2021-02-11. 2021 DY 0.3% (first dividend not yet in TTM).

## THAI
- 2021Q1 missing (no row). Market cap = 0 from 2021Q3 to 2025Q2 (trading suspended during rehabilitation) and was written as blank. ROE = 0 while equity was negative, and D/E is negative: treat as missing/invalid, not as 0.
- 2025Q3 onward is after the debt-to-equity conversion and relisting (share count changed a lot), so mcap cannot be used to compute returns across the suspension period.

## BANPU (new security)
- Efin says the current BANPU security was listed on 2026-07-31. There is market data from 2026Q3 only (4 rows); fundamentals from before that belong to the old security. Use the old symbol for 2016–2026Q2.

## BANPUU (old BANPU security)
- Delisted 2026-07-31. It has the full 2015Q1–2026Q1 history, so use it for the whole train period.
- 2026Q1 ROE differs from the new BANPU's 2026Q1 (-1.01 vs 3.49) because each is computed on its own basis. Use BANPUU up to the switch date.

## TOA
- IPO on 2017-10-10. Before the IPO, ROE is very high (81–315%) and D/E is high (pre-IPO capital structure). There is no market data, so it never enters the universe before 2018, but the 2017Q3 ROE still affects TTM/lag calculations: start using fundamentals from 2017Q4.

## BKI (old security of BKIH)
- Delisted 2024-06-18 (holding-company restructure into BKIH). Data runs 2015Q1–2024Q1. Insurer: D/E of 0.7–1.3 is structural.
- 2022Q1–Q4 ROE is negative (COVID insurance claims).

## BKIH
- Listed 2024-06-18 (replacing BKI). Data from 2024Q2 onward. DY = 0 for 2024Q2–Q4 because the new security had paid no dividend yet in its first 12 months, not because there was no dividend (BKI paid as usual).

## SPALI
- DY = 0 for 2018Q1–Q4 although SPALI paid dividends every year. This is probably an Efin data gap: use the XD calendar instead of DY.

## BCH / STA (COVID windfall)
- BCH: ROE jumped to 54–79% in 2021Q3–2022Q3 from COVID revenue. STA: ROE 30–49% in 2020Q4–2021Q4 (glove boom). A trailing Quality signal will chase these after the peak has passed. This is a known limitation of Quality: worth noting in the report and testing robustness with a "stable ROE" variant (e.g. the 8Q median).
- STA DY = 0 for 2018Q1–Q4, the same Efin gap seen in SPALI.

## BTS (fiscal year ends March)
- Efin labels year/quarter by BTS's fiscal year (FY2026 Q4 = period ending 2026-03-31). **The q column in this CSV was relabeled by the calendar quarter of fin_state** to line up with other stocks; data runs 2014Q2–2026Q1 (48 rows).
- There is no 2026-06-30 or 2026-09-30 data yet in the pull (FY2027 not yet requested). If needed for the test period, pull again with fiscal_year=2027.
- Publication lag: BTS's year-end statements (period ending March) are due within 3 months, the same as other companies' Q4, so lag them by fin_state month (Mar → 3 months, other quarters → 45 days).

## RAM
- pbv 64.4 in 2019Q1 and 11.6–12.0 in 2021Q2–Q3 are glitches (pbv is not used). RAM had a 2019 par split, but mcap was not affected.

## SIRI
- Several rights offerings / capital increases (e.g. 2022–2023) cause mcap jumps that are not returns. Use price-based returns only.

## WHAUP
- IPO on 2017-04-10. Market data starts in 2017Q2. DY = 0 in 2017 is the first year after IPO.
- net_margin > 100% (ROE is driven by share of profit from associates). Not used directly.

## LHFG (bank)
- D/E of 5–10 is structural for banks (deposits are liabilities); use sector-neutral scoring or drop D/E for financials. D/E fell from 9.5 to 5.0 in 2017Q3 when CTBC bought a stake and injected capital (mcap jumped from 24.5bn to 38.3bn because of the new shares, not a return).

## STECON (new holding company of STEC)
- Listed 2024-10-29 (replacing STEC). The 2024Q3 row is the pre-IPO holding-company shell (ROE 0, D/E negative): do not use it. Use the old STEC for the train period.

## STEC (old security of STECON)
- Delisted 2024-10-29. Data runs 2015Q1–2024Q2. 2017Q4–2018Q3 ROE is negative (TTM includes a one-off loss).

## TASCO
- 2015Q1 pbv 22.8 is a glitch. In 2015 mcap rose from 16bn to 62bn, partly from a capital increase (not only price), and ROE was 50–62% in 2015–2016. Before using it, check TASCO's top-100 status against the point-in-time ranking.

## AEONTS
- ปีบัญชีสิ้นสุด ก.พ. → Efin ติดป้าย year/quarter ตามปีบัญชี; ใน CSV คอลัมน์ q ถูกคำนวณใหม่ตามไตรมาสปฏิทินของ fin_state (เหมือน BTS). Lag ให้นับจากเดือน fin_state (fin_state เดือน ก.พ. = ปีบัญชี → lag 3 เดือน)
- fin_state 2014-05 ถึง 2015-11 เป็นวันที่ 20 (ไม่ใช่สิ้นเดือน) และ 2020-06-01 แทน 2020-05-31 — ใช้ได้ตามไตรมาสปฏิทิน
- ROE ช่วง 2016-02 ถึง 2016-11 ≈ 0 (-0.68 ถึง 1.23) ขัดกับ net margin ~14% และ pe_status=profit → น่าจะเป็นข้อมูลผิด (TTM ของ Efin พัง) ให้ถือเป็น missing หรือคำนวณ ROE เอง
- เป็นสินเชื่อบุคคล (FIN) D/E 2–5 เชิงโครงสร้าง → ใช้ D/E แบบ sector-neutral
## ICHI
- mcap ลดลงแรงช่วง 2018Q4–2019Q1 (3.9–4.7 พันล้าน) และ 2020Q1 (5.2 พันล้าน) — เป็นราคาจริง ไม่ใช่ corporate action
## PB
- ไม่มี quirk สำคัญ; mcap กระโดด 2016Q2 (+26%) เป็นราคาจริง
## BAM
- IPO 2019-12-16; งวด 2018Q4, 2019Q3 ไม่มีค่าตลาด (ก่อน listing) → ห้ามใช้สร้าง universe/return ก่อน 2019Q4. ไม่มีงวด 2019Q1–Q2 ในข้อมูล
- ROE 2019 (12–17%) สูงผิดปกติเทียบหลัง IPO (3–7%) — equity ก่อน IPO ต่ำกว่า; และ DY=0 ในงวดแรก (เหมือนหุ้นใหม่อื่น) → ใช้ XD calendar
- บริหารสินทรัพย์ด้อยคุณภาพ (FIN) D/E ~2 เชิงโครงสร้าง → sector-neutral
## SJWD (เดิม SCGL)
- Efin ระบุ listing 2015-09-29; งวด 2015Q2 ไม่มีค่าตลาด
- ROE 2016Q3–2017Q2 ≈ 0 ขณะ pe_status=loss/profit ปนกัน และ ROE 2017Q4–2018Q3 ~22% แล้วตกเหลือ 8% ใน 2018Q4 — TTM น่าจะรวมรายการพิเศษ (กำไรขายเงินลงทุน) → พิจารณา 8Q median
- ควบรวมกับ JWD (แลกหุ้น) ช่วง 2022Q4–2023Q1: mcap 21.2→36.2 พันล้าน (ไม่ใช่ผลตอบแทน), D/E 2.8→0.68, ROE 14.7→4.8 → ห้ามคำนวณ return จาก mcap ข้ามงวดนี้; ใช้ราคา
- pbv 2022Q2 = 3.84 แต่ 2022Q3 = 1.33 (ไม่ได้ใช้ pbv แต่บ่งชี้ว่า equity เปลี่ยนจากการควบรวม)
## BCPG
- IPO 2016-09-28; 2016Q2 ไม่มีค่าตลาด; DY=0 ในปีแรก
- mcap 2020Q4 กระโดด (+58%) จากการเพิ่มทุน (RO) + ราคา; D/E 1.94→1.27 → ระวัง return จาก mcap
- ROE 2025Q2 ติดลบ (ด้อยค่า) — ข้อมูลช่วง test
## PRM
- IPO 2017-09-14; งวด 2016Q4, 2017Q2 ไม่มีค่าตลาดและ ROE ~37–38% (equity ก่อน IPO) → ห้ามใช้; DY=0 ใน 2017
## M
- D/E กระโดด 0.23→0.44 ใน 2020Q1 (TFRS16 สัญญาเช่าร้านอาหาร) — ตรงกับ caveat TFRS16
- mcap 2025Q3 = 31.3 พันล้าน ขณะ Q2 = 13.5 และ Q4 = 16.8 → น่าจะเป็นข้อมูลผิดปกติ (spike) ให้ตรวจกับราคาก่อนใช้
## SPC
- ไม่มี quirk สำคัญ (gross_margin 2020Q1 = 99.6% ผิดปกติแต่ไม่ได้ใช้)
## CHG
- COVID windfall: ROE 2021Q2–2022Q4 พุ่งถึง 90% (รายได้ตรวจ/รักษาโควิด) แล้วกลับ ~13% → ตัวอย่างหลักที่ควรทำ robustness ด้วย 8Q median ROE (เหมือน BCH/STA)
- mcap 2018Q3 = 31.2 พันล้าน ระหว่าง Q2 22.9 / Q4 21.1 — ราคาจริงขึ้นลงแรง ควรตรวจกับราคา
- pe/pbv 2015Q1 ผิดปกติ (pbv 72.6) — ไม่ได้ใช้
## CKP
- ROE ต่ำมาก/ติดลบ 2016–2018 (0–3%) ทั้งที่ mcap ใหญ่ (โรงไฟฟ้าพลังน้ำลาว ช่วงก่อสร้าง) → จะได้ Quality ต่ำตลอด train; เป็นข้อมูลจริง
## STANLY
- ปีบัญชีสิ้นสุด มี.ค. → Efin ใช้ year/quarter ตามปีบัญชี; คอลัมน์ q ใน CSV คำนวณใหม่ตามไตรมาสปฏิทินของ fin_state (เหมือน BTS/AEONTS). fin_state เดือน มี.ค. = งบปี → lag 3 เดือน
## VIBHA
- COVID windfall 2021Q3–2022Q2 (ROE 16–19%) จากรายได้โควิด แล้วตกเหลือ 4–7%; ROE 2025Q4+ กระโดดเป็น 15–18% (กำไรพิเศษ) → ใช้ 8Q median ใน robustness
## VGI
- ปีบัญชีสิ้นสุด มี.ค. → q ใน CSV คำนวณใหม่ตามไตรมาสปฏิทินของ fin_state (เหมือน STANLY/BTS)
- mcap กระโดด 2014Q4→2015Q1 (40.5→18.7 พันล้าน) แล้ว 2015Q2 34.3 — น่าจะเป็นข้อมูลผิดปกติ/การแตกพาร์ (pbv ช่วงนั้น 20–35) → ตรวจกับราคา
- เพิ่มทุนใหญ่ 2024 (RO): mcap 16.7 (2024Q2) → 29.3 → 71.2 พันล้าน (2024Q4) ส่วนใหญ่มาจากหุ้นใหม่ ไม่ใช่ผลตอบแทน; D/E และ ROE เปลี่ยนตาม
- ROE ติดลบ 2022–2024; DY=0 ใน 2024Q2–2025Q1 (ข้อมูล DY มีช่องว่าง → ใช้ XD calendar)
## AURA
- IPO 2022-11-29 → ไม่มีข้อมูลช่วง train เลย (มีแค่ 2022Q4 ที่ตลาด); 2022Q3 ไม่มีค่าตลาด. ใช้ได้เฉพาะ test period
## EA
- อดีตหุ้นใหญ่ (mcap 3–3.6 แสนล้านช่วง 2021–2022) → อยู่ใน top 100 ตลอด train; ช่วง test (2024) ราคาดิ่งจากกรณีผู้บริหาร → ROE ติดลบ 2024Q4+ และ DY=0 (งดปันผล)
- ROE สูง 30%+ ช่วง 2015–2018 (adder โซลาร์) ขณะ D/E 2–2.8 → Quality composite จะดึงกันเอง (ROE ดี, D/E แย่)
## SKR
- mcap ช่วง train 6–30 พันล้าน (เล็ก) → น่าจะติด top 100 เฉพาะช่วง 2021–2022; COVID windfall ROE 29–34% (2021Q4–2022Q3) → robustness 8Q median
- pbv 2017Q4–2018Q1 ~28 ผิดปกติ (ไม่ได้ใช้)
## AYUD (ประกันภัย)
- INSUR: D/E เชิงโครงสร้าง → sector-neutral/ตัด D/E สำหรับการเงิน
- mcap กระโดด 2017Q4→2018Q1 (8.3→11.7 พันล้าน) และ DY ลด 6%→1.6% — สอดคล้องกับการควบรวม/เพิ่มทุน (ควบ Allianz C.P.) → ตรวจราคาก่อนใช้ return
- DY 2023 = 13–16% (ปันผลพิเศษ) → total return ต้องใช้ XD calendar
## ERW
- COVID: ROE -21% ถึง -47% (2020Q3–2022Q2), D/E 5.1 ใน 2021Q1 ก่อนเพิ่มทุน (2021Q2 D/E ลดเหลือ 2.4) → การเพิ่มทุนทำให้ mcap เพิ่มโดยไม่ใช่ผลตอบแทน; DY=0 2021–2023 (งดปันผลจริง)
## BCT
- ปีบัญชีสิ้นสุด มี.ค. → q ใน CSV คำนวณใหม่ตามไตรมาสปฏิทินของ fin_state; fin_state เดือน มี.ค. = งบปี → lag 3 เดือน
- mcap ช่วง train 6–18 พันล้าน → น่าจะไม่ติด top 100 ช่วงต้น train
## PR9
- เข้าจดทะเบียน 2018-10-30: แถวก่อน 2018Q4 ไม่มีค่าตลาด และ ROE/D/E เป็นของช่วงก่อน IPO (D/E 0.5 ก่อนเพิ่มทุน) → ห้ามใช้; mcap ช่วง train 5–9 พันล้าน → ไม่น่าติด top 100 ใน train
## EPG
- ปีบัญชีสิ้นสุด มี.ค. (Efin ติดป้าย year/quarter ตามปีบัญชี) → q ใน CSV คำนวณใหม่ตามไตรมาสปฏิทินของ fin_state; fin_state มี.ค. = งบปี → lag 3 เดือน
- แถว 2014-06/09 ก่อน IPO (D/E 1.8) ไม่มีค่าตลาด → ห้ามใช้
## SAUCE
- mcap ช่วง train 8–11 พันล้าน → ไม่น่าติด top 100 ใน train (เก็บไว้เผื่อ test)
## TIPH
- holding ของ TIP เข้าจดทะเบียน 2021-09-07 (ก่อนหน้านั้นต้องใช้ TIP); INSUR → D/E เชิงโครงสร้าง (4–5); DY=0 ปี 2022 (DY gap → ใช้ปฏิทิน XD)
## TIP
- เพิกถอน 2021-09-07 (แลกหุ้นเป็น TIPH) → ต่อกับ TIPH ผ่าน restructure_map; INSUR → D/E เชิงโครงสร้าง (4–11)
- mcap 2018Q1 = 7,500 ล้าน (ไตรมาสก่อน/หลัง ~13,000–14,000) และ pbv 2017Q4 = 3.73 ดูผิดปกติ → ต้องเทียบกับราคา (อาจเป็น par split / ข้อมูลจำนวนหุ้นผิด) ก่อนใช้ mcap คัด universe
## TPIPL
- ROE ติดลบ/ใกล้ 0 ช่วง 2015–2018 แต่ mcap 34–62 พันล้าน → อยู่ใน top 100 ช่วงต้น train
## FPT
- ปีบัญชีสิ้นสุด ก.ย. → q ใน CSV คำนวณใหม่ตามไตรมาสปฏิทินของ fin_state; fin_state ก.ย. = งบปี → lag 3 เดือน
- mcap 2016Q4→2017Q1 กระโดด 18→29 พันล้าน พร้อม D/E 2.2→0.75 (ปรับโครงสร้าง/เพิ่มทุน) → ไม่ใช่ผลตอบแทน; D/E 2019Q3 กระโดด 1.2→2.3 (ซื้อกิจการ)
## SGP
- ROE ผันผวนมาก (ธุรกิจค้า LPG) และ mcap 2018Q1 = 26.6 พันล้าน, pbv 4.86 (ไตรมาสรอบข้าง ~17–22 พันล้าน, pbv ~1.5–2) → ต้องเทียบราคา
## THG
- เข้าจดทะเบียน 2017-12-07: แถวก่อน 2017Q4 ไม่มีค่าตลาด → ห้ามใช้
- 2025Q2→Q3: mcap 6.7→13.8 พันล้าน และ D/E 1.5→0.43 (เพิ่มทุน/ปรับโครงสร้าง) → ไม่ใช่ผลตอบแทน; ขาดทุนหนัก 2024Q4–2025Q3 (อยู่ในช่วง test)
- mcap 2022Q1 = 70.6 พันล้าน (กระโดดจาก 31.6) → ราคาพุ่งช่วง COVID/ATK ต้องเทียบราคา
## QH
- mcap 2015Q1 = 34.7 พันล้าน แล้วลดเหลือ 27 พันล้าน (pbv 2.05→1.33) → อาจมีหุ้นปันผล/ข้อมูลจำนวนหุ้นเปลี่ยน; อยู่ก่อน train จึงไม่กระทบ
## DMT
- Efin ระบุวันเข้าจดทะเบียนหลักทรัพย์ปัจจุบัน 2021-05-07 (กลับมาซื้อขายหลังปรับโครงสร้าง) → ไม่มีข้อมูลตลาดก่อน 2021Q2 ใน Efin; ช่วง train ใช้ได้แค่ 2021Q2–2022Q4
## PSL
- mcap 2020Q1 = 3,961 ล้าน (pbv 0.32) ขณะไตรมาสรอบข้าง ~8.4–11.9 พันล้าน → ต้องเทียบราคา (ราคาลงแรงช่วง COVID จริง แต่ขนาดผิดปกติ)
- ROE ติดลบหนัก 2016–2017 และ 2020; boom ค่าระวางเรือ 2021–2022 (ROE 30–44%); DY=0 2016–2021 (งดปันผลจริง)
## JMART
- mcap เล็กมากช่วงต้น train (3.5–13 พันล้าน) แล้วพุ่ง 80 พันล้านปี 2021–2022; D/E ลด 2.1→0.69 ใน 2021Q4 (เพิ่มทุน) → mcap jump ไม่ใช่ผลตอบแทน
- DY=0 ปี 2024 และ 2019 → DY gap ใช้ปฏิทิน XD
## JMT
- FIN (บริหารหนี้) → D/E เชิงโครงสร้าง, ให้ใช้แบบ sector-neutral; D/E ลด 1.33→0.47 ใน 2021Q4 พร้อม mcap 50→94 พันล้าน (เพิ่มทุน/ร่วมทุน KB) → ไม่ใช่ผลตอบแทน
- mcap เล็ก (<6 พันล้าน) ช่วง 2015–2016 → ไม่ติด top 100 ช่วงต้น train
## ACE
- IPO 2019-11-13: แถวก่อน 2019Q4 ไม่มีค่าตลาด และ D/E ก่อน IPO 1.3–1.5 → ห้ามใช้; DY=0 หลายปี (งดปันผลจริงบางปี) → ใช้ปฏิทิน XD
## PTL
- ปีบัญชีสิ้นสุด มี.ค. → q ใน CSV คำนวณใหม่ตามไตรมาสปฏิทินของ fin_state; fin_state มี.ค. = งบปี → lag 3 เดือน
- mcap ช่วง train 5–25 พันล้าน → ติด top 100 เพียงบางช่วง
## THANI
- FIN (เช่าซื้อ) → D/E เชิงโครงสร้าง 1.7–6.2, ใช้แบบ sector-neutral; D/E ลด 4.8→3.5 ใน 2020Q4 (เพิ่มทุน) → mcap jump 2020Q3→Q4 ไม่ใช่ผลตอบแทนทั้งหมด
- mcap 2017Q4 = 26.1 พันล้าน (pbv 5.8) กระโดดจาก 15.7 แล้วลดเหลือ 18.1 → ต้องเทียบราคา
## MTI
- INSUR → D/E เชิงโครงสร้าง; mcap ช่วง train 4–9 พันล้าน → ไม่น่าติด top 100 เลย (เก็บไว้เพราะอยู่ในรายชื่อ top200 ปัจจุบัน)
## PTG
- D/E กระโดด 2.4→4.8 ใน 2020Q1 (TFRS16 สัญญาเช่าปั๊ม) → ใช้ D/E แบบเทียบ cross-section/sector-neutral; mcap 2016Q4 = 54.7 พันล้าน (pbv 12) แล้วลดลงต่อเนื่อง
- mcap 2019Q1 = 16.7 → 2019Q2 = 32.6 พันล้าน (ราคาขึ้นจริง ~2 เท่า ต้องเทียบราคา)
## GFPT
- ไม่มี quirk พิเศษ; mcap 11–25 พันล้านช่วง train → ติด top 100 บางช่วง
## SCGD
- เข้าจดทะเบียน 2023-12-20 (spin-off จาก SCC) → ไม่มีข้อมูลช่วง train; 2023Q3 ไม่มีค่าตลาด
## DOHOME
- IPO 2019-08-06: แถวก่อน 2019Q3 ไม่มีค่าตลาด (D/E ก่อน IPO สูงถึง 5.5) → ห้ามใช้
- จ่ายปันผลเป็นหุ้นเกือบทุกปี (DY เงินสด ~0.03–0.3%) → จำนวนหุ้นเพิ่มทุกปี, mcap change ≠ ผลตอบแทน; ต้องใช้ปฏิทิน XD (รวม stock dividend) ปรับราคา
- mcap 2020Q1 = 8.7 พันล้าน (pbv 1.32) vs 18–19 พันล้านไตรมาสรอบข้าง → ต้องเทียบราคา
## ICC
- ROE (TTM) ต่ำมาก 0–6% เพราะถือเงินลงทุนในเครือ (pbv ~0.3–0.7) → Quality score จะต่ำโดยโครงสร้าง; mcap ~8–13 พันล้าน อาจอยู่ขอบล่าง top 100 เท่านั้น
## TPIPP
- IPO 2017-04-05: แถว 2016Q4, 2017Q1 ไม่มีค่าตลาด (D/E 2016Q4 = 1.18 ก่อน IPO) → ห้ามใช้
- DY 2017 = 0 เพราะยังไม่ครบปีหลัง IPO
## ALUCON
- mcap ช่วง train 5–13 พันล้าน → น่าจะไม่ติด top 100 ส่วนใหญ่ (เก็บไว้เผื่อช่วง 2016–2017)
## UVAN
- mcap ช่วง train 3.5–10 พันล้าน → น่าจะไม่ติด top 100; ROE ผันผวนตามราคาปาล์ม
## SCBB
- หลักทรัพย์ธนาคารไทยพาณิชย์เดิม (ticker เดิม SCB) เพิกถอน 2022-04-27 หลัง share swap เป็น SCB (SCBX) → ต่อด้วย restructure_map; ไตรมาสสุดท้าย 2021Q4
- BANK: D/E 6–8 โดยโครงสร้าง → ใช้ D/E แบบ sector-neutral
## INTUCH
- holding ของ ADVANC: ROE สูงมาก (30–80%) เพราะงบเฉพาะส่วนรับเงินปันผล/ส่วนแบ่งกำไร, net_margin ผิดปกติ (>100%) → ROE ไม่สะท้อน operating quality; พิจารณาตัดออกหรือทำ robustness แบบไม่รวม holding
- เพิกถอน 2025-04-01 (ควบรวมกับ GULF) แต่ Efin มีงวดถึง 2023Q4 เท่านั้น → ช่วง test 2024 ไม่มีงบ (ไม่กระทบ train)
## DTAC
- เพิกถอน 2023-03-01 (ควบรวมกับ TRUE เดิม → TRUE ใหม่) → ต้องจัดการเป็นการออกจาก universe + ผลตอบแทนช่วงสุดท้ายผ่านการแลกหุ้น (ดู TRUEE→TRUE ใน restructure_map)
- ROE ติดลบ 2018Q4–2019Q3 จากการตั้งสำรองข้อพิพาทคลื่นความถี่ (one-off); D/E กระโดดจาก ~3 เป็น ~5.9 ช่วง 2018Q4 และ ~6–8 ตั้งแต่ 2020 (TFRS16 + ใบอนุญาต)
- 2015Q4 DY 22.84% ผิดปกติ (ราคาตก + ปันผลพิเศษ) → ไม่ใช้ DY
## GULFI
- GULF เดิม (IPO 2017-12-06) ก่อนควบรวมกับ INTUCH เป็น GULF ใหม่ 2025-04-01 → ต่อด้วย restructure_map (GULFI→GULF)
- แถว 2016Q4, 2017Q3 ไม่มีค่าตลาด (ก่อน IPO) → ห้ามใช้
- pbv 2019Q4–2020Q1 = 46–64 ผิดปกติ (ส่วนของผู้ถือหุ้นใหญ่ถูกบันทึกแปลก/ก่อนเพิ่มทุน) → pbv ไม่ใช้อยู่แล้ว; D/E 2020Q1–Q2 ~3.5–3.9 แล้วลดลงหลังเพิ่มทุน
## GLOW
- เพิกถอน 2019-12-13 (GPSC ทำ tender offer) → ออกจาก universe; ผลตอบแทนช่วงสุดท้ายใช้ราคา tender (ต้องดึงราคาก่อนเพิกถอน)
## BEC
- ตัวอย่าง "value trap/quality decay" ชัดเจน: mcap 82b (2015) → ~4b (2025); ROE 55% → ติดลบ 2018–2020 → ช่วงแรกอยู่ใน top 100 แล้วหลุด
## BIGC
- เพิกถอน 2017-09-28 (BJC ทำ tender offer/delisting) → อยู่ใน universe 2016–2017Q1 แล้วออก; float ต่ำมากหลัง BJC ถือ ~98% (ช่วง 2016–2017 สภาพคล่องต่ำ → อาจตัดด้วยเกณฑ์ turnover ถ้าทำ)
## HEMRAJ
- เพิกถอน 2016-03-02 (WHA ซื้อกิจการ) → ไม่อยู่ใน universe ช่วง train (rebalance แรกหลัง 2016-01) — เก็บไว้เพื่อบันทึกว่าตรวจแล้ว
## CIMBT
- market_cap = 0 ตั้งแต่ 2025Q3 (Efin คืนค่า 0 หลังหยุดซื้อขาย/ก่อนเพิกถอน 2026-09-12) → บันทึกเป็นค่าว่าง
- BANK: D/E 8–12 โดยโครงสร้าง; ROE ต่ำ (0–8%)
## TTA
- ROE ติดลบ ~-43% ถึง -49% ช่วง 2015Q4–2016Q3 (ตั้งด้อยค่าครั้งใหญ่) → winsorize จำเป็น
- mcap 2020Q1 = 3.5b → 30.8b 2021Q2 (รอบค่าระวางเรือ) → อยู่ขอบ top 100 บางช่วงเท่านั้น
## JAS
- ROE ผิดปกติมาก: 113–120% ปี 2015 (กำไรพิเศษขายสินทรัพย์เข้ากองทุน JASIF), ติดลบ -144% 2023Q2, +379% 2024Q2 (กำไรขาย 3BB ให้ AIS) → ต้อง winsorize/clip และพิจารณา flag "one-off gain"
- DY 28–60% ปี 2016 และ 2020 (ปันผลพิเศษ) → ใช้ปฏิทิน XD ไม่ใช้ DY
- D/E พุ่ง 12–46 ช่วง 2020Q2–2023Q3 (ส่วนผู้ถือหุ้นเล็กจากซื้อหุ้นคืน+ขาดทุน) → ค่าผิดรูป, winsorize
## KEX
- IPO 2020-12-24: แถว 2019Q4, 2020Q3 ไม่มีค่าตลาด → ห้ามใช้
- เพิกถอน 2025-10-15 (tender offer โดย SF Express/KLN); ROE ติดลบถึง -1527% ตอนส่วนผู้ถือหุ้นใกล้ศูนย์ → winsorize
## STARK
- backdoor listing ผ่านบริษัทเล็ก (mcap <1b ถึง 2019Q2 แล้วกระโดดเป็น 45.9b ใน 2019Q3) → mcap jump ไม่ใช่ผลตอบแทน; ROE/D/E ก่อน 2019Q3 เป็นของ shell → ห้ามใช้
- กรณีฉ้อฉลบัญชี: งบ 2022 ถูกปรับย้อนหลัง (ROE -633%, ส่วนผู้ถือหุ้นติดลบ), หยุดซื้อขายตั้งแต่ 2023 และเพิกถอน 2024-09-03 → งบช่วง 2020–2022 ที่ "ดูดี" (ROE 40–54%) เป็นตัวเลขที่ตกแต่ง — เป็นความเสี่ยงจริงของ Quality signal (บันทึกไว้เป็น caveat); ผลตอบแทนช่วงหยุดซื้อขายควรตั้งเป็น ~-100%
## ITD
- ROE ผันผวนสุดขั้วเพราะส่วนผู้ถือหุ้นเล็กมาก (D/E 4–38) → winsorize; mcap 2015–2017 25–43b (อยู่ใน top 100 ช่วงต้น train) แล้วหลุด
## EASTW
- mcap ช่วง train 15–21b → อยู่ขอบล่าง top 100; ROE ลดต่อเนื่องจาก 18% → ~0% (quality decay)
## BLAND
- ปีบัญชีสิ้นสุด มี.ค. (Efin year label = ปีบัญชี เช่น year 2026 Q4 = fin_state 2026-03-31) → w.py ใช้ fin_state จึงถูกต้อง; ต้องเพิ่ม BLAND ในรายชื่อ non-December FY (lag 3 เดือนนับจาก fin_state ของ Q4 = มี.ค.)
- ROE ต่ำ 0–10% (ถือที่ดิน/IMPACT) → quality ต่ำโดยโครงสร้าง

## TKN
- listed 2015-12-03; แถว 2015Q3 ไม่มีค่าตลาด (ก่อนเข้าตลาด) และ ROE 87% ก่อน IPO ไม่ใช้
- mcap ลดจาก ~38b (2016) เหลือ ~5b (2026) → อยู่ใน Top100 ช่วงต้นเท่านั้น

## STGT
- listed 2020-07-02 (IPO); 2020Q2 ลงไปไม่มีค่าตลาด
- COVID windfall: ROE TTM สูงถึง 104% ปี 2021 แล้วร่วงเหลือ ~0–2% ตั้งแต่ 2023 → ใช้ 8Q median ROE เป็น robustness
- DY 40–46% ในปี 2022 เป็นผลจาก TTM ปันผลเทียบราคาที่ร่วง ไม่ใช้ DY คำนวณผลตอบแทน (ใช้ XD calendar)

## DCC
- D/E กระโดด 0.62→1.48 ช่วง 2019Q4–2020Q1 (TFRS16/การกู้) แล้วกลับลง ~0.5; mcap ลด 2020Q1 (COVID)

## SPCG
- ROE ลดจาก ~30% (2016) เหลือ ~2% (2025–26) หลังสัญญา adder โซลาร์ทยอยหมด; DY 15–24% ช่วงหลังเป็นปันผลพิเศษ/ราคาต่ำ ไม่ใช้ DY

## TQM
- IPO 2018-12-20; 2018Q3 ลงไปไม่มีค่าตลาด (ROE 71–84% ก่อน IPO เพราะทุนน้อย ไม่ใช้)
- เป็นนายหน้าประกัน (ไม่ใช่ผู้รับประกัน) แต่ sector_code = INSUR → ระวังตอนทำ sector-neutral D/E

## SINGER
- 2021Q4 mcap กระโดด 19.9b→42.4b และ D/E 2.38→0.63: เพิ่มทุน (JMART/SINGER PP) ไม่ใช่ผลตอบแทน
- 2023 ขาดทุนหนัก (ROE −31%) ปรับโครงสร้างธุรกิจสินเชื่อ

## PSH
- listed 2016-12-01 (holding company แทน PS ที่ถูกเพิกถอนวันเดียวกัน) → ต่อ PS→PSH ใน restructure_map; แถวแรก 2016Q4
- PS (2016-06-30 mcap ~56.4b) ยังไม่ได้ดึงรายไตรมาส (ใช้แค่ 2016Q2–Q3 ใน train) ระวังช่องว่าง

## AAV
- 2021Q4 mcap 13b→25b: เพิ่มทุนใหญ่ช่วง COVID ไม่ใช่ผลตอบแทน; ROE −180% (2022Q3) ทุนติดลบใกล้ศูนย์ → winsorize
- D/E 5–23 ตั้งแต่ 2021 (TFRS16 เครื่องบินเช่า + ทุนเล็ก)

## RBF
- IPO 2019-10-24; 2019Q3 ลงไปไม่มีค่าตลาด; mcap สูงสุด 45b (2021Q4) แล้วลดเหลือ ~6–10b

## FORTH
- 2021–2022 mcap 7b→48.7b (กระแส crypto/บริษัทลูก) เป็นราคาจริง ไม่ใช่การเพิ่มทุน — ROE สูง 40–55% บน D/E ~2.4

## AAI
- IPO 2022-11-01 → ใน train มีแค่ 2022Q4 (ไม่เข้า universe รอบ 2022-12 เพราะ 14.7b < cutoff ~25b) ใช้ได้ใน test เท่านั้น

## SUC
- ราคานิ่งมาก (สภาพคล่องต่ำ, free float น้อย) mcap 8–14b; ROE ~5–8% ต่ำ → น่าจะเป็น Quality ต่ำ

## SC
- อสังหาฯ D/E ~1.3–1.9 ตามธรรมชาติ sector; mcap 7–18b (borderline Top100)

## SIS
- mcap 2020Q1 1.9b → 2021Q4 15.4b (ราคาขึ้นจริงช่วง WFH) — เข้า Top100 เฉพาะช่วง 2021

## KTIS
- รอบบัญชีเปลี่ยนจากธันวาคมเป็นกันยายนช่วงปี 2018 (label ปี/ไตรมาสของ Efin เลื่อน เช่น fin_state 2025-12-31 = Q1 ของปีบัญชี 2026) จึงใช้ fin_state เป็นหลักและใช้ lag แบบ fiscal-year-end เดือนกันยายนหลังปี 2018
- ROE ผันผวนสูงตามฤดูหีบอ้อย (ไตรมาส ต.ค.–ธ.ค. ขาดทุนหนักเป็นปกติ) ต้อง winsorize; mcap ตกต่ำกว่า 12b ตั้งแต่ปี 2024 (ช่วง test)

## SYNEX
- mcap ปี 2016–2017 ราว 3.5–8b ต่ำกว่า cutoff ช่วงต้น จะเข้า universe เฉพาะช่วงที่ mcap สูง (2018, 2020Q4–2022)
- 2020-03-31 DY 12.18% เป็นผลของราคาตก COVID ไม่ใช่ปันผลพิเศษ

## STPI
- mcap สูงกว่า 12b เฉพาะปี 2015–2017Q1 และ 2019Q2 หลังจากนั้นต่ำกว่า cutoff เกือบตลอด
- DY 2020 ~11–12% เป็นผลของปันผลจ่ายครั้งเดียวกับราคาตก ใช้ปฏิทิน XD แทน

## TGH
- เข้าจดทะเบียน 2019-07-31 (holding ของ SMK) ข้อมูลก่อนนั้นไม่มีค่าตลาด; ควรเพิ่ม SMK→TGH ใน restructure_map
- ประกันภัย: D/E 5–9 เท่าเป็นโครงสร้าง ต้องจัดอันดับ D/E แบบ sector-neutral; ROE ติดลบหนัก 2021Q4–2022Q3 จากเคลมประกันโควิด

## DITTO
- เข้าจดทะเบียน 2021-05-06 ข้อมูลก่อนนั้นไม่มีค่าตลาด; ช่วง train มีเพียง 2021Q2–2022Q4 (เข้า universe ได้แค่ 2022-06 และ 2022-12)
- ROE 2020Q4–2021Q1 (34–56%) เป็นช่วงก่อน IPO ที่ทุนยังเล็ก ใช้ไม่ได้ในสัญญาณเพราะยังไม่ซื้อขาย

## SCAP
- ชื่อเดิม/ธุรกิจเดิมเป็นบริษัทลิสซิ่งขนาดเล็ก (mcap 1–8b ช่วง 2015–2018) โตขึ้นเกิน 12b ตั้งแต่ 2019Q4
- D/E 2018–2019Q1 ~5–7 เท่า แล้วลดเหลือ ~1 เท่าหลังเพิ่มทุน; เป็นธุรกิจการเงิน ใช้ D/E แบบ sector-neutral
- 2022Q4 mcap กระโดดจาก 14.9b เป็น 34.8b พร้อม D/E ลด ตรวจสอบว่าเป็นการเพิ่มทุน/ปรับโครงสร้าง ไม่ใช่ผลตอบแทน

## SGC
- เข้าจดทะเบียน 2022-12-13 ช่วง train มีแค่จุด 2022-12-31 จุดเดียว (แทบไม่มีผลต่อ backtest); ไม่ควรดึงหุ้น IPO ปลายปี 2022 แบบนี้อีก

## LPN
- DY 2021 ~27–29% ผิดปกติ (น่าจะนับปันผลซ้ำ/คิดจากราคาตก) ยืนยันว่า DY ของ Efin เชื่อไม่ได้ ใช้ปฏิทิน XD แทน
- mcap ต่ำกว่า 12b ตั้งแต่ 2018Q4 จะหลุด universe ช่วงหลัง

## MAJOR
- ROE 2021Q3–2022Q2 (23–32%) พองจากกำไรพิเศษขายเงินลงทุน (net margin 2021Q4 47% ขณะ gross margin 5%) ไม่ใช่กำไรจากการดำเนินงาน ควรใช้ 8Q-median robustness
- ROE ติดลบช่วงปิดโรงภาพยนตร์ COVID 2020Q2–2021Q2

## WORK
- ฟองสบู่ทีวีดิจิทัลปี 2017 (mcap 37b) แล้วลดลงต่อเนื่อง; หลุด universe ตั้งแต่ราว 2019

## SUPER
- ROE ติดลบ 2015–2016 ช่วงเปลี่ยนธุรกิจเป็นโรงไฟฟ้าพลังงานแสงอาทิตย์; D/E กระโดดจาก ~1 เป็น ~2.2 ใน 2015Q4 จากการกู้ลงทุน
- 2020-03-31 mcap 9.6b แล้ว 2020Q2 25.7b (+169% ในไตรมาสเดียว) ต้องตรวจว่าเป็นราคาจริงไม่ใช่การเพิ่มทุน

## ORI
- เข้าจดทะเบียน 2015-10-07; ROE ก่อน IPO (2015Q1–Q3 >100%) ใช้ไม่ได้
- ROE 2017–2019 สูงมาก (50–75%) จากทุนเล็กเทียบกำไรโอนคอนโด; ต้อง winsorize
- 2017Q1 mcap 13.9b จาก 5.3b ในไตรมาสก่อน (+163%) ต้องตรวจว่ามีการแตก/เพิ่มหุ้นหรือไม่

## UNIQ
- ROE ใกล้ 0 ต่อเนื่อง 2021–2024 (ขาดทุนโครงการรถไฟฟ้า); mcap ต่ำกว่า 12b ตั้งแต่ 2018Q4
- D/E 3–4.6 เท่าสูงเชิงโครงสร้างสำหรับผู้รับเหมา

## RS
- ROE 2023Q3–2024Q2 (40–51%) พองจากกำไรพิเศษ (ขายเงินลงทุน) ไม่ใช่การดำเนินงาน; ROE 2024Q2 40% แต่ net margin ติดลบ แสดงว่า TTM ROE มีกำไรครั้งเดียวค้างอยู่ ต้องใช้ 8Q-median robustness
- 2025Q1 mcap ร่วงจาก 11.9b เหลือ 1.3b (-89%) วิกฤตสภาพคล่อง/ผิดนัดชำระหุ้นกู้ (ช่วง test) — เป็นตัวอย่าง quality trap

## ONEE
- เข้าจดทะเบียน 2021-11-05; Efin ไม่มีแถว 2021-03-31 (ข้ามไป) ข้อมูลก่อน IPO ใช้ไม่ได้
- ช่วง train มีแค่ 2021Q4–2022Q4

## BEAUTY
- ROE สูงมาก 2016–2018 (50–100%) ตามด้วยการล่มสลาย mcap 64b → 5b ในปี 2018–2019 (นักท่องเที่ยวจีนลด) — ตัวอย่าง high-ROE ที่กลายเป็นขาดทุน เหมาะใช้อธิบายความเสี่ยงของ Quality signal
- DY 2019Q4 17.86% มาจากราคาตกแรง

## GL
- เพิกถอน 2025-04-24 แต่ข้อมูลใน Efin สิ้นสุด 2020-12-31 (ถูกพักการซื้อขายยาวหลังคดีตกแต่งบัญชีปี 2017–2018) — กรณี fraud คล้าย STARK
- mcap 2016-12-31 87b แล้วร่วงเหลือ 10b ใน 2017Q4 หลัง ก.ล.ต. กล่าวโทษ; ROE ก่อนหน้านั้นดูดี (13–15%) ซึ่งเป็นตัวเลขที่ภายหลังถูกตั้งคำถาม
- ควรถือว่าผลตอบแทนหลัง 2020-12-31 = ขาดทุนเกือบทั้งหมด (delisting return) ใน backtest

## SAMART
- ROE ติดลบต่อเนื่อง 2017Q2–2023 (ยกเว้น 2019Q4) ; mcap ต่ำกว่า 12b ตั้งแต่ 2017Q4

## ANAN
- mcap เกิน 12b เฉพาะ 2016–2018 และ 2019Q2; ขาดทุนต่อเนื่องตั้งแต่ 2020 (คอนโดใกล้รถไฟฟ้า + COVID)
- D/E กระโดดจาก 1.5 เป็น 3.0 ใน 2021Q1 (TFRS9/การรวมกิจการร่วมค้า?) ต้องระวังเมื่อเทียบ D/E ข้ามปี

## ASK
- ลิสซิ่ง/เช่าซื้อ (FIN): D/E 5–7 เท่าเชิงโครงสร้าง ใช้ sector-neutral
- mcap กระโดด 7.5b → 18.5b ใน 2021Q2 (+145%) ต้องตรวจว่ามีการเพิ่มทุน/แตกพาร์หรือไม่ ก่อนคำนวณผลตอบแทนจาก mcap

## CHAYO
- เข้าจดทะเบียน 2018-03-22; mcap เกิน 12b เพียง 2021Q2–2022Q1 จึงแทบไม่เข้า universe
- บริหารหนี้ (FIN) D/E แบบ sector-neutral

## KSL
- **รอบบัญชีสิ้นสุดเดือนตุลาคม** (fin_state เป็น ม.ค./เม.ย./ก.ค./ต.ค.) ต้องเพิ่มใน non-December list: งบปี (ต.ค.) ใช้ lag 3 เดือน งบไตรมาสใช้ 45 วัน
- คอลัมน์ q ใน CSV เป็นไตรมาสปฏิทินของ fin_state (ม.ค.=Q1) ไม่ใช่ไตรมาสบัญชี
- ROE ผันผวนตามฤดูหีบอ้อย

## TTCL
- mcap ผ่านเกณฑ์เฉพาะ 2015–2016 (สูงสุด ~12.3b ใน 2016Q2) หลังจากนั้นหลุด universe
- 2025Q3 เป็นต้นไป ส่วนของผู้ถือหุ้นติดลบ (D/E ติดลบ, ROE −1498%) และ mcap เป็น 0 ใน 2026Q2–Q3 (น่าจะถูกพักการซื้อขาย) — อยู่นอกช่วง train

## IFEC
- ถูกพักการซื้อขายตั้งแต่ราวต้นปี 2018 (mcap ค้างที่ 6,150m ตลอดปี 2017 แล้วเป็น 0) เพิกถอน 2024-07-26
- mcap ≥12b เฉพาะ 2015–2016Q2 จึงเข้า universe ได้แค่ช่วงแรกของ train
- ไม่มีแถว 2020Q1/Q3, 2021Q1/Q3 (Efin ไม่มีงบช่วงพักการซื้อขาย)
- ROE −2070% (2018) และ D/E ติดลบ: ต้อง winsorize และตัดออกเมื่อ mcap = 0
- ใช้ mcap = 0 เป็นสัญญาณว่าซื้อขายไม่ได้: ห้ามนับเป็นผลตอบแทน −100% ในช่วงที่ยังถือได้

## BAFS
- mcap 16–31b ช่วง 2015–2023 อยู่ใน universe ตลอด train
- 2020Q2 เป็นต้นไป ROE ติดลบ (COVID กระทบธุรกิจเติมน้ำมันอากาศยาน) และ D/E กระโดดจาก ~1.2 เป็น ~3 (ลงทุนท่อส่งน้ำมัน) เป็นตัวอย่างที่ Quality ควรคัดออก
- DY 0 ช่วง 2021–2023 เพราะงดปันผล

## BPP
- เข้าจดทะเบียน 2016-10-28 (2016Q2–Q3 ไม่มีข้อมูลตลาด) ถูกเพิกถอน 2026-07-31 ซึ่งอยู่นอกช่วง train
- ROE 2026Q1 = 15.6% และ net margin 110% มาจากกำไรพิเศษครั้งเดียว (อยู่ในช่วง test)
- บริษัท holding ที่รับรู้ส่วนแบ่งกำไรจากบริษัทร่วม net margin จึงสูงผิดปกติ (40–80%) ซึ่งเป็นเรื่องปกติของโครงสร้างนี้

## PLAT
- เข้าจดทะเบียน 2015-03-24 mcap 14–25b ช่วง 2015–2019 จากนั้นต่ำกว่า 12b ตั้งแต่ 2019Q4 (โรงแรมโดน COVID)
- ROE ติดลบตลอด 2020Q4–2023Q2

## OISHI
- **ปีบัญชีสิ้นสุดเดือนกันยายน (เปลี่ยนจากธันวาคมในปี 2016)** คอลัมน์ quarter ของ Efin จึงเป็นไตรมาสปีบัญชี เช่น fin_state 2016-09-30 = "2016Q4" ส่วน q ในไฟล์เราคำนวณจาก fin_state ตามปฏิทิน
- งวด 2016-09-30 เป็นงวดสิ้นปีบัญชีงวดแรก ไม่มีแถว 2016-12-31 ต้องใช้ lag 3 เดือนกับงวดที่ fin_state = 09-30 (สิ้นปีบัญชี) ไม่ใช่ 12-31
- ถูกเพิกถอน 2023-09-06 (Thai Bev ทำ tender offer) ซึ่งอยู่ในช่วง test
- เพิ่มเข้ารายชื่อหุ้นปีบัญชีไม่ใช่ธันวาคมใน loader

## NEX
- micro-cap (<1.5b) จนถึง 2020Q2 จากนั้น mcap พุ่งเป็น 7b (2020Q3) และ 32.7b (2021Q4) จากธีมรถบัส EV ร่วมกับการเพิ่มทุน/PP
- มีส่วนที่มาจากการออกหุ้นใหม่ ห้ามใช้ mcap change แทน return
- เข้า universe ช่วง 2021H2–2023 ROE ติดลบ/ต่ำเกือบตลอด Quality ควรให้คะแนนต่ำ (เป็น sanity check ที่ดี)
- 2024Q2 เป็นต้นไป mcap ร่วง 80% (อยู่ใน test)

## GOLD (Golden Land)
- **ปีบัญชีเปลี่ยนเป็นสิ้นสุดเดือนกันยายนตั้งแต่ปี 2017** Efin ระบุ 2017-09-30 = "2017Q4", 2017-12-31 = "2018Q1" และไม่มีแถว 2017Q3 ตามปีบัญชี (FY2017 เป็นงวดเปลี่ยนผ่าน 9 เดือน)
- loader ต้องใช้ lag 3 เดือนกับงวด 09-30 ตั้งแต่ปี 2017 ไม่ใช่ 12-31
- ถูกเพิกถอน 2020-08-11 (Frasers Property tender offer) ต้องปิดสถานะ ณ ราคา tender ไม่ใช่ −100%
- 2016Q1 mcap กระโดด 10b→16b จากการเพิ่มทุน

## BBIK
- เข้าจดทะเบียน 2021-09-16 (แถวก่อนหน้าไม่มีข้อมูลตลาด) ROE ก่อน IPO สูง (40%+) เพราะทุนน้อย ห้ามนำมาใช้
- mcap ≥12b แค่ 2022Q4–2023Q3 จึงเข้า universe ได้เฉพาะ 2022H2 ใน train

## GLAND
- mcap 11–20b ช่วง 2015–2023 อยู่ใกล้ cutoff
- DY 8.7–9.9% ในปี 2016 มาจากปันผลพิเศษครั้งเดียว ใช้ XD calendar แทน
- ROE 2020Q1–Q3 ประมาณ 11–12% มีกำไรพิเศษปนอยู่ (2019Q4 net margin 65%) ROE ปกติอยู่ที่ 3–5%
- mcap = 0 ตั้งแต่ 2025Q3 (พักการซื้อขายก่อนเพิกถอน 2026-09-12) อยู่ใน test

## SAK
- เข้าจดทะเบียน 2020-12-08 เป็นสินเชื่อรายย่อย (sector FIN) ต้องวัด D/E แบบ sector-neutral
- mcap ≥12b ช่วง 2021–2022 แล้วลดลงต่ำกว่า 12b ตั้งแต่ 2023Q2

## TCCC (Thai Central Chemical)
- mcap 11–41b, ROE สูง (15–32%) ช่วง 2015–2018 และ D/E ต่ำมาก เป็นตัวอย่างหุ้น high-quality
- 2017Q2 mcap พุ่งถึง 40.9b (ราคาพุ่งระยะสั้น) ไม่มีการเพิ่มทุน
- ถูกเพิกถอน 2023-08-25 (tender offer) อยู่ในช่วง test
- DY 9% ปี 2015 สูงจริงจากการจ่ายปันผลสูง แต่ยังควรตรวจกับ XD calendar

## PS (Pruksa Real Estate)
- ถูกเพิกถอน 2016-12-01 เพื่อแลกหุ้นเป็น PSH (holding restructure) มี mapping ใน restructure_map แล้ว
- อยู่ใน universe 2016H1 เท่านั้น ต้องต่อ return PS→PSH ที่วันสลับ ห้ามนับเป็น delist

## TF (President Foods / มาม่า)
- ถูกเพิกถอน 2017-10-16 คาดว่าเป็นการรวมกิจการ TF+PR → TFMAMA แต่ยังไม่ได้ยืนยันจาก Efin (ต้องตรวจก่อนใส่ restructure_map)
- ถ้า TFMAMA ไม่อยู่ใน candidates ให้ปิดสถานะ TF ที่ราคาสุดท้าย
- mcap 28–40b, ROE ~15% คงที่, D/E ต่ำ

## TPC (Thai Plastic and Chemicals)
- ถูกเพิกถอน 2017-01-30 (SCG ทำ tender offer) อยู่ใน universe 2016H1–H2
- งวดสุดท้าย 2016Q3 ถ้าใช้ใน rebalance 2016-12 ต้องปิดสถานะที่ราคา tender

## EARTH (Energy Earth)
- งบล่าสุดใน Efin คือ 2017Q2 จากนั้นถูกพักการซื้อขาย (ปัญหาบัญชี/ผิดนัดชำระหนี้) และถูกเพิกถอน 2019-09-20
- mcap ร่วงจาก 15.8b (2017Q1) เป็น 5.2b (2017Q2) ก่อนถูกพักการซื้อขาย เป็น fraud/default case อีกตัว (เหมือน STARK)
- ต้องตัดสถานะเป็น 0 (−100%) หรือที่ราคาสุดท้ายก่อนถูกพัก ห้ามถือต่อ ให้ระบุเป็น caveat
- อยู่ใน universe 2016H1–H2 ROE ปี 2015 สูงเกินจริง (18–22%) ก่อนร่วง เป็นตัวอย่าง quality trap

## ROBINS
- ถูกเพิกถอน 2020-02-20 เพื่อแลกหุ้นเป็น CRC (Central Retail IPO) บันทึกใน restructure_map; ราคาแลกต้องตรวจเพิ่ม
- งวดสุดท้าย 2019Q3 mcap 62–81b

## COL (Central Office Supply / OfficeMate)
- ถูกเพิกถอน 2021-02-22 เพื่อแลกหุ้นเป็น CRC
- 2017Q2 mcap กระโดด 9.4b→16b จากการเพิ่มทุนเพื่อซื้อ B2S ไม่ใช่ผลตอบแทน
- mcap อยู่ใกล้ cutoff 12b

## VNT (Vinythai)
- ถูกเพิกถอน 2022-03-12 (AGC tender offer) งวดสุดท้าย 2021Q4
- 2018Q1 mcap พุ่ง 39b แล้วกลับลง 29b เป็นการวิ่งของราคาระยะสั้น ไม่ใช่การออกหุ้น
- ROE กระโดดเป็น 23–26% ในปี 2021 (PVC super cycle) cyclical ไม่ใช่ quality ถาวร

## SVH (Samitivej)
- ถูกเพิกถอน 2022-12-08 (BDMS tender offer) เข้า universe ตลอด train
- ROE 15–24% และ D/E ~0.3 คงที่ เป็นตัวอย่าง high-quality ที่ดี
- ต้องปิดสถานะ 2022-12 ที่ราคา tender

## BSRC (Bangchak Sriracha, formerly ESSO)
- เปลี่ยนชื่อจาก ESSO → BSRC ในปี 2023 (Efin ใช้ชื่อปัจจุบันตลอดช่วง) ถูกเพิกถอน 2025-12-12 (รวมกับ BCP)
- โรงกลั่น ROE ผันผวนมาก (−62% ถึง +58%) จาก stock gain/loss ของน้ำมัน cyclical ไม่ใช่ quality ต้อง winsorize และใช้ 8Q median เป็น robustness
- DY 8–10% ปี 2018, 2023 จากปันผลพิเศษ ใช้ XD calendar แทน

## SSC (Sermsuk)
- **ปีบัญชีสิ้นสุดเดือนกันยายนตั้งแต่ปี 2016** (Efin: 2016-09-30 = "2016Q4", 2016-12-31 = "2017Q1") ต้องใช้ lag 3 เดือนกับงวด 09-30
- ROE ติดลบ/เกือบ 0 ตลอด train mcap 13–21b ช่วง 2015–2018 จากนั้นต่ำกว่า cutoff
- ถูกเพิกถอน 2024-12-20 (ThaiBev tender) อยู่ใน test
