"""What other houses ask for the same board, from the calculators on their own order pages: no account, no upload. Used
by price.py --compare. One request per house and quantity.

  PCBWay, PCBGOGO   bare boards, and assembly labor from the number of part types, SMD parts and through-hole parts
  pcb.dog           bare boards delivered, from its public API (one developer's shop; who makes the boards is not said)

None of them prices the components here. The first two are not documented APIs and can change. A house that does not
answer is reported, never guessed."""
import json
import urllib.parse
import urllib.request

FINISH = {'pcbway': {'hasl': 'HASL with lead', 'hasl-lf': 'HASL lead free', 'enig': 'Immersion gold'},
          'pcbgogo': {'hasl': 'HASL with lead', 'hasl-lf': 'HASL lead free', 'enig': 'Immersion gold'},
          'pcb.dog': {'hasl': 'hasl', 'hasl-lf': 'lead_free_hasl', 'enig': 'enig'}}
ADDRESS = {'pcbway': 'https://www.pcbway.com/Quote/GetDeliveryDays/',
           'pcbgogo': 'https://www.pcbgogo.com/Quote/GetDeliveryDays/'}


def fetch(url, form=None):
    data = None if form is None else urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(url, data=data, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def calculator(house, size, layers, quantity, a, types, smd, tht, sides):
    """(bare boards, assembly labor or None, build days) from PCBWay's or PCBGOGO's calculator."""
    form = {'hidLength': f'{size[0]:g}', 'hidWidth': f'{size[1]:g}', 'hidLayers': layers, 'FR4Type': 'FR-4',
            'hidFR4TG': 'TG150', 'txtPinBanNum': 1, 'radBoardThickness': a.thickness.rstrip('0').rstrip('.'),
            'radLineWeight': '6/6mil', 'radVias': 0.3, 'radSolderColor': a.color.capitalize(),
            'radFontColor': 'Black' if a.color == 'white' else 'White', 'radPlatingType': FINISH[house][a.finish],
            'radSolderCover': 'Tenting vias', 'radCopperThickness': f'{a.outer_oz:g} oz Cu',
            'radInsideThickness': f'{max(1, a.inner_oz):g}', 'radGoldfingers': 'No', 'selShipCountry': 231, 'selShip': 1,
            'pagetype': 1}
    if house == 'pcbway':
        form.update(hidNum=quantity, radBoardType='Single PCB', radGoldThickness=1, radRemoveProNo='No')
    else:
        form.update(txtNum=quantity, hidBoardType='Single PCB', hidBoardImmersionGoldThickness=1, siteLang='en', MemberNo=0)
    if types:
        form.update(chkSMT='on', partVias=1, boardType=1, hidAssemblySide=sides, txtBoardNum=quantity, txtICType=types,
                    txtPadsNum=smd, txtHolesNum=tht)
        if house == 'pcbway':
            form['txtBGA'] = 0
    answer = fetch(ADDRESS[house], form)
    boards = min((r for r in answer if r['OrderType'] == 1 and float(r['Price']) > 0), key=lambda r: float(r['Price']))
    work = [r for r in answer if r['OrderType'] == 3 and float(r['Price']) > 0]
    if types and not work:
        raise ValueError('gave no assembly price')
    return float(boards['Price']), float(work[0]['Price']) if work else None, boards['Data']


def dog(size, layers, quantity, a):
    """(delivered price, days) of the bare boards."""
    query = urllib.parse.urlencode(dict(layers=layers, width_mm=size[0], height_mm=size[1], qty=quantity,
                                        thickness_mm=a.thickness, finish=FINISH['pcb.dog'][a.finish], mask=a.color))
    answer = fetch(f'https://pcb.dog/api/quote?{query}')
    if not answer.get('ok'):
        raise ValueError(answer.get('error') or 'refused')
    asked, got = (a.finish.split('-')[0], a.color), (answer['spec']['finish'], answer['spec']['mask'])
    if asked[0] not in got[0] or asked[1] != got[1]:
        raise ValueError(f'priced {got} instead of {asked}')
    tier = min(answer['tiers'], key=lambda t: t['usd'])
    return float(tier['usd']), tier['transit_days']


def compare(size, layers, quantities, a, types, smd, tht, sides, own):
    """Print the table. OWN: per quantity, JLCPCB's bare boards and its assembly labor (None when bare)."""
    rows = {'JLCPCB': [(bare, work) for bare, work in own]}
    notes, times = [], []
    for house, label in (('pcbway', 'PCBWay'), ('pcbgogo', 'PCBGOGO')):
        cells = []
        for quantity in quantities:
            try:
                bare, work, days = calculator(house, size, layers, max(5, quantity), a, types, smd, tht, sides)
                cells.append((bare, work))
                times.append(f'{label} {quantity} boards {days}')
            except Exception as error:
                cells.append(None)
                notes.append(f'{label}, {quantity} boards: no price ({type(error).__name__}: {error})')
        rows[label] = cells
    print(f'\n{"boards + assembly work" if types else "bare boards"}{"":<6}' + ''.join(f'{f"{q} boards":>22}' for q in quantities))
    for label, cells in rows.items():
        print(f'{label:<28}' + ''.join(
            f'{"-":>22}' if c is None else f'{f"{c[0]:.2f}" + (f" + {c[1]:.2f}" if c[1] is not None else ""):>22}' for c in cells))
    cells = []
    for quantity in quantities:
        try:
            cells.append(f'{dog(size, layers, quantity, a)[0]:.2f}')
        except Exception as error:
            cells.append('-')
            notes.append(f'pcb.dog, {quantity} boards: no price ({type(error).__name__}: {error})')
    print(f'{"pcb.dog, bare, delivered":<28}' + ''.join(f'{c:>22}' for c in cells))
    print('Components are in none of these, and shipping only in the last. Assembly work is setup, stencil, loading and '
          'soldering.\nPCBWay and PCBGOGO buy parts from distributors: price the parts list there before choosing.')
    if times:
        print(f'Their build time for that board price: {"; ".join(times)}.')
    for note in notes:
        print(note)
