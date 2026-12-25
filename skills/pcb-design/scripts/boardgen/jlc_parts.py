"""JLCPCB places each part by its own footprint (EasyEDA's, for the LCSC number), whose zero angle and origin are
often not KiCad's. PARTS holds the correction for common parts, per LCSC number: the angle that turns EasyEDA's
footprint onto KiCad's, counter-clockwise, in degrees; where EasyEDA's origin sits in KiCad's footprint (mm, KiCad's
axes as drawn in the library); and what was checked.

Every row was measured pad by pad by jlc_measure.py, October to December 2026, against the KiCad 10 footprint it
names. A row holds for that footprint only. JLCPCB can change its footprints: look at the placement preview before
paying. Parts not here are measured into the project's own jlc_parts.json (jlc_measure.py --write). A row whose text
starts with UNVERIFIED could not be settled from EasyEDA's data and must be looked at in the preview."""
import json
from pathlib import Path


def corrections(folder):
    """PARTS with the project's own rows (FOLDER/jlc_parts.json) over them."""
    path = Path(folder) / 'jlc_parts.json'
    own = json.loads(path.read_text()) if path.exists() else {}
    return {**PARTS, **{code: (angle, tuple(shift), how) for code, (angle, shift, how) in own.items()}}


def save(folder, rows, used):
    """Add ROWS to the project's jlc_parts.json, and drop those of parts not in USED. Returns its path."""
    path = Path(folder) / 'jlc_parts.json'
    own = json.loads(path.read_text()) if path.exists() else {}
    own = {code: row for code, row in own.items() if code in used}
    own.update(rows)
    path.write_text(json.dumps(dict(sorted(own.items(), key=lambda item: int(item[0][1:]))), indent=1) + '\n')
    return path


PARTS = {
    'C1525': (0, (0.0, 0.0), '100n 16V X7R C_0402_1005Metric: pads within 0.06 mm'),
    'C1532': (0, (0.0, 0.0), '22n 50V X7R C_0402_1005Metric: pads within 0.06 mm'),
    'C1644': (0, (0.0, 0.0), '15p 50V C0G C_0603_1608Metric: pads within 0.08 mm'),
    'C1663': (0, (0.0, 0.0), '33p 50V C0G C_0603_1608Metric: pads within 0.08 mm'),
    'C2040': (0, (0.0, -0.005), 'RP2040 QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm: pads within 0.02 mm'),
    'C2128': (0, (0.0, 0.0), '1N4148WS D_SOD-323: polarity checked by pin name, pads within 0.12 mm'),
    'C2286': (0, (0.0, 0.0), 'KT-0603R LED_0603_1608Metric: EasyEDA numbers its pads the other way: paired by pin name, pads within 0.04 mm'),
    'C2290': (0, (0.0, 0.0), 'KT-0603W LED_0603_1608Metric: EasyEDA numbers its pads the other way: paired by pin name, pads within 0.01 mm'),
    'C4190': (0, (0.0, 0.0), '2.2k R_0603_1608Metric: pads within 0.07 mm'),
    'C7519': (270, (0.0, 0.0), 'USBLC6-2SC6 SOT-23-6: pads within 0.01 mm'),
    'C8598': (0, (0.0, 0.0), 'B5819W D_SOD-123: polarity checked by pin name, pads within 0.05 mm'),
    'C8678': (0, (0.0, 0.0), 'SS34 D_SMA: polarity checked by pin name, pads within 0.20 mm'),
    'C11702': (0, (0.0, 0.0), '1k R_0402_1005Metric: pads within 0.08 mm'),
    'C13585': (0, (0.0, 0.0), '10u 50V X5R C_1206_3216Metric: pads within 0.11 mm'),
    'C13832': (0, (0.0, 0.0), '1u 100V X7R C_1206_3216Metric: pads within 0.11 mm'),
    'C14663': (0, (0.0, 0.0), '100n 50V X7R C_0603_1608Metric: pads within 0.08 mm'),
    'C14858': (0, (0.0, 0.0), '100p 50V C0G C_0603_1608Metric: pads within 0.08 mm'),
    'C15725': (0, (0.0, 0.0), '100n 100V X7R C_0603_1608Metric: pads within 0.08 mm'),
    'C15849': (0, (0.0, 0.0), '1u 50V X5R C_0603_1608Metric: pads within 0.08 mm'),
    'C15850': (0, (0.0, 0.0), '10u 25V X5R C_0805_2012Metric: pads within 0.05 mm'),
    'C17414': (0, (0.0, 0.0), '10k R_0805_2012Metric: pads within 0.09 mm'),
    'C19224': (0, (0.0, 0.0), 'PESD5V0S1BA,115 D_SOD-323: bidirectional, pads within 0.15 mm'),
    'C19666': (0, (0.0, 0.0), '4.7u 16V X5R C_0603_1608Metric: pads within 0.08 mm'),
    'C20917': (180, (0.0, 0.0), 'AO3400A SOT-23: polarity checked by pin name, pads within 0.06 mm'),
    'C21122': (0, (0.0, 0.0), '22n 50V X7R C_0603_1608Metric: pads within 0.08 mm'),
    'C21189': (0, (0.0, 0.0), '0R R_0603_1608Metric: pads within 0.07 mm'),
    'C21190': (0, (0.0, 0.0), '1k R_0603_1608Metric: pads within 0.07 mm'),
    'C21397': (0, (0.0, 0.0), '22u 25V X7R C_1210_3225Metric: pads within 0.04 mm'),
    'C22765': (0, (0.0, 0.0), '1.2k R_0603_1608Metric: pads within 0.07 mm'),
    'C22775': (0, (0.0, 0.0), '100R R_0603_1608Metric: pads within 0.07 mm'),
    'C22787': (0, (0.0, 0.0), '120R R_0603_1608Metric: pads within 0.07 mm'),
    'C22790': (0, (0.0, 0.0), '12k R_0603_1608Metric: pads within 0.07 mm'),
    'C22795': (0, (0.0, 0.0), '130k R_0603_1608Metric: pads within 0.07 mm'),
    'C22797': (0, (0.0, 0.0), '13k R_0603_1608Metric: pads within 0.07 mm'),
    'C22807': (0, (0.0, 0.0), '150k R_0603_1608Metric: pads within 0.07 mm'),
    'C22809': (0, (0.0, 0.0), '15k R_0603_1608Metric: pads within 0.07 mm'),
    'C22843': (0, (0.0, 0.0), '1.5k R_0603_1608Metric: pads within 0.07 mm'),
    'C22935': (0, (0.0, 0.0), '1M R_0603_1608Metric: pads within 0.07 mm'),
    'C22962': (0, (0.0, 0.0), '220R R_0603_1608Metric: pads within 0.07 mm'),
    'C22978': (0, (0.0, 0.0), '3.3k R_0603_1608Metric: pads within 0.07 mm'),
    'C22984': (0, (0.0, 0.0), '30k R_0603_1608Metric: pads within 0.07 mm'),
    'C23018': (0, (0.0, 0.0), '3.9k R_0603_1608Metric: pads within 0.07 mm'),
    'C23137': (0, (0.0, 0.0), '330k R_0603_1608Metric: pads within 0.07 mm'),
    'C23140': (0, (0.0, 0.0), '33R R_0603_1608Metric: pads within 0.07 mm'),
    'C23162': (0, (0.0, 0.0), '4.7k R_0603_1608Metric: pads within 0.07 mm'),
    'C23179': (0, (0.0, 0.0), '470R R_0603_1608Metric: pads within 0.07 mm'),
    'C23182': (0, (0.0, 0.0), '47R R_0603_1608Metric: pads within 0.07 mm'),
    'C23184': (0, (0.0, 0.0), '49.9k R_0603_1608Metric: pads within 0.07 mm'),
    'C23186': (0, (0.0, 0.0), '5.1k R_0603_1608Metric: pads within 0.07 mm'),
    'C23189': (0, (0.0, 0.0), '5.6k R_0603_1608Metric: pads within 0.07 mm'),
    'C23228': (0, (0.0, 0.0), '680R R_0603_1608Metric: pads within 0.07 mm'),
    'C23345': (0, (0.0, 0.0), '22R R_0603_1608Metric: pads within 0.07 mm'),
    'C23352': (0, (0.0, 0.0), '24k R_0603_1608Metric: pads within 0.07 mm'),
    'C23630': (0, (0.0, 0.0), '2.2u 16V X5R C_0603_1608Metric: pads within 0.08 mm'),
    'C25091': (0, (0.0, 0.0), '220R R_0402_1005Metric: pads within 0.08 mm'),
    'C25190': (0, (0.0, 0.0), '27R R_0603_1608Metric: pads within 0.07 mm'),
    'C25744': (0, (0.0, 0.0), '10k R_0402_1005Metric: pads within 0.08 mm'),
    'C25803': (0, (0.0, 0.0), '100k R_0603_1608Metric: pads within 0.07 mm'),
    'C25804': (0, (0.0, 0.0), '10k R_0603_1608Metric: pads within 0.07 mm'),
    'C25808': (0, (0.0, 0.0), '120k R_0603_1608Metric: pads within 0.07 mm'),
    'C25810': (0, (0.0, 0.0), '18k R_0603_1608Metric: pads within 0.07 mm'),
    'C25819': (0, (0.0, 0.0), '47k R_0603_1608Metric: pads within 0.07 mm'),
    'C25967': (0, (0.0, 0.0), '31.6k R_0603_1608Metric: pads within 0.07 mm'),
    'C28323': (0, (0.0, 0.0), '1u 50V X7R C_0805_2012Metric: pads within 0.05 mm'),
    'C31850': (0, (0.0, 0.0), '22k R_0603_1608Metric: pads within 0.07 mm'),
    'C47019': (0, (0.0, 0.0), '10R 1W R_2512_6332Metric: pads within 0.12 mm'),
    'C51118': (270, (0.0, 0.0), 'AP2112K-3.3TRG1 SOT-23-5: pads within 0.16 mm'),
    'C52895': (180, (0.0, 0.0), 'BSS138 SOT-23: polarity checked by pin name, pads within 0.30 mm'),
    'C52923': (0, (0.0, 0.0), '1u 25V X5R C_0402_1005Metric: pads within 0.06 mm'),
    'C57112': (0, (0.0, 0.0), '10n 50V X7R C_0603_1608Metric: pads within 0.08 mm'),
    'C77102': (0, (0.0, 0.0), '10u 50V X7R C_1210_3225Metric: pads within 0.04 mm'),
    'C97521': (270, (0.0, 0.0), 'W25Q128JVSIQ SOIC-8_5.3x5.3mm_P1.27mm: pads within 0.06 mm'),
    'C107062': (0, (0.0, 0.0), '470p 100V X7R C_0603_1608Metric: pads within 0.08 mm'),
    'C109218': (180, (0.0, 0.0), 'BAS316,115 D_SOD-323: EasyEDA numbers its pads the other way: paired by pin name, pads within 0.15 mm'),
    'C125094': (0, (0.0, 0.0), 'LTST-C190KGKT LED_0603_1608Metric: polarity checked by pin name, pads within 0.04 mm'),
    'C165948': (0, (0.0, -1.575), "TYPE-C-31-M-12 USB_C_Receptacle_HRO_TYPE-C-31-M-12: pads within 0.00 mm, seen right in JLCPCB's placement viewer"),
    'C178227': (0, (0.0, 0.0), 'SMBJ28A D_SMB: polarity checked by pin name, pads within 0.21 mm'),
    'C492401': (270, (0.0, 1.27), 'PZ254V-11-02P PinHeader_1x02_P2.54mm_Vertical: pads within 0.00 mm'),
    'C492420': (270, (1.27, 2.54), 'PZ254V-12-6P PinHeader_2x03_P2.54mm_Vertical: pads within 0.00 mm'),
    'C2937625': (270, (0.0, 2.54), 'PZ254V-11-03P PinHeader_1x03_P2.54mm_Vertical: pads within 0.00 mm'),
    'C5127775': (0, (0.0, 0.0), '0.18R 1% 1W R_1206_3216Metric: pads within 0.02 mm'),
    'C5274290': (0, (0.0, 0.0), 'LESD5D5.0CT1G D_SOD-523: bidirectional, pads within 0.05 mm'),
    'C22464903': (0, (0.0, 0.0), '0.27R 1% 1W R_1206_3216Metric: pads within 0.02 mm'),
}
