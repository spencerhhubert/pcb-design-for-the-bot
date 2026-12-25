"""Common resistors and capacitors: (kind, value, size) -> (LCSC number, part number, maker). One
value has one part, which keeps the number of reels on an order down. Every row was read from JLCPCB's assembly library (class and stock)
on the date in its block; check stock again on the day of an order."""

FOOTPRINTS = {
    ('R', '0402'): 'Resistor_SMD:R_0402_1005Metric',
    ('R', '0603'): 'Resistor_SMD:R_0603_1608Metric',
    ('R', '0805'): 'Resistor_SMD:R_0805_2012Metric',
    ('R', '1206'): 'Resistor_SMD:R_1206_3216Metric',
    ('R', '2512'): 'Resistor_SMD:R_2512_6332Metric',
    ('C', '0402'): 'Capacitor_SMD:C_0402_1005Metric',
    ('C', '0603'): 'Capacitor_SMD:C_0603_1608Metric',
    ('C', '0805'): 'Capacitor_SMD:C_0805_2012Metric',
    ('C', '1206'): 'Capacitor_SMD:C_1206_3216Metric',
    ('C', '1210'): 'Capacitor_SMD:C_1210_3225Metric',
}

PASSIVES = {}


def stock(kind, size, rows):
    for value, lcsc, mpn, maker in rows:
        key = (kind, value, size)
        if key in PASSIVES:
            raise ValueError(f'{key} is listed twice')
        PASSIVES[key] = (lcsc, mpn, maker)


# Read from JLCPCB's library on 2026-11-10: all basic parts unless marked.
stock('R', '0603', [
    ('0R', 'C21189', '0603WAF0000T5E', 'UNI-ROYAL'),
    ('22R', 'C23345', '0603WAF220JT5E', 'UNI-ROYAL'),
    ('33R', 'C23140', '0603WAF330JT5E', 'UNI-ROYAL'),
    ('47R', 'C23182', '0603WAF470JT5E', 'UNI-ROYAL'),
    ('100R', 'C22775', '0603WAF1000T5E', 'UNI-ROYAL'),
    ('120R', 'C22787', '0603WAF1200T5E', 'UNI-ROYAL'),
    ('220R', 'C22962', '0603WAF2200T5E', 'UNI-ROYAL'),
    ('330R', 'C23138', '0603WAF3300T5E', 'UNI-ROYAL'),
    ('470R', 'C23179', '0603WAF4700T5E', 'UNI-ROYAL'),
    ('680R', 'C23228', '0603WAF6800T5E', 'UNI-ROYAL'),
    ('1k', 'C21190', '0603WAF1001T5E', 'UNI-ROYAL'),
    ('1.5k', 'C22843', '0603WAF1501T5E', 'UNI-ROYAL'),
    ('2.2k', 'C4190', '0603WAF2201T5E', 'UNI-ROYAL'),
    ('4.7k', 'C23162', '0603WAF4701T5E', 'UNI-ROYAL'),
    ('5.1k', 'C23186', '0603WAF5101T5E', 'UNI-ROYAL'),
    ('5.6k', 'C23189', '0603WAF5601T5E', 'UNI-ROYAL'),
    ('10k', 'C25804', '0603WAF1002T5E', 'UNI-ROYAL'),
    ('13k', 'C22797', '0603WAF1302T5E', 'UNI-ROYAL'),
    ('15k', 'C22809', '0603WAF1502T5E', 'UNI-ROYAL'),
    ('22k', 'C31850', '0603WAF2202T5E', 'UNI-ROYAL'),
    ('39k', 'C23153', '0603WAF3902T5E', 'UNI-ROYAL'),
    ('47k', 'C25819', '0603WAF4702T5E', 'UNI-ROYAL'),
    ('49.9k', 'C23184', '0603WAF4992T5E', 'UNI-ROYAL'),
    ('100k', 'C25803', '0603WAF1003T5E', 'UNI-ROYAL'),
    ('120k', 'C25808', '0603WAF1203T5E', 'UNI-ROYAL'),
    ('150k', 'C22807', '0603WAF1503T5E', 'UNI-ROYAL'),
    ('1M', 'C22935', '0603WAF1004T5E', 'UNI-ROYAL'),
])
stock('C', '0603', [
    ('22p 50V C0G', 'C1653', 'CL10C220JB8NNNC', 'Samsung'),
    ('100p 50V C0G', 'C14858', 'CL10C101JB8NNNC', 'Samsung'),
    ('10n 50V X7R', 'C57112', '0603B103K500NT', 'FH'),
    ('100n 50V X7R', 'C14663', 'CC0603KRX7R9BB104', 'YAGEO'),
    ('1u 50V X5R', 'C15849', 'CL10A105KB8NNNC', 'Samsung'),
    ('2.2u 16V X5R', 'C23630', 'CL10A225KO8NNNC', 'Samsung'),
    ('4.7u 16V X5R', 'C19666', 'CL10A475KO8NNNC', 'Samsung'),
    ('10u 10V X5R', 'C19702', 'CL10A106KP8NNNC', 'Samsung'),
    ('10u 25V X5R', 'C96446', 'CL10A106MA8NRNC', 'Samsung'),
])
stock('C', '0805', [
    ('10u 25V X5R', 'C15850', 'CL21A106KAYNNNE', 'Samsung'),
    ('1u 50V X7R', 'C28323', 'CL21B105KBFNNNE', 'Samsung'),
])
