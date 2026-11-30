"""Reel „Do Lublińca na 6:00, 7:00 i 8:00” – po jednym przykładzie z każdej linii (animowany dojazd na 6:00),
w karcie trzy możliwości. Uruchom: python3 reel_lubliniec.py → wyniki/podroz_lubliniec678.json"""
import json
import przyklady_film as pf
from przyklady import szukaj, hm
H = 3600
ODC = [  # nagłówek, skąd, okno odjazdu (dla kursu na 6:00), przesiadka, opis przesiadki
    ('LINIA 1 · ze Strzebinia', 'str', (5.2, 5.3), None, 'bez przesiadki'),
    ('LINIA 2 · z Bruśka', 'bru', (5.0, 5.1), 'kosr', 'przesiadka na Rynku na linię 1'),
    ('LINIA 3 · z Cieszowej', 'cie', (5.1, 5.2), 'kosr', 'przesiadka na Rynku na linię 1'),
    ('LINIA 4 · z Łaz', 'laz', (4.95, 5.05), 'str', 'przesiadka w Strzebiniu na linię 1'),
    ('LINIA 5 · z Piłki', 'pil', (5.45, 5.5), None, 'bez przesiadki'),
]
pf.PODROZE['lubliniec678'] = ('Do Lublińca na 6:00, 7:00 i 8:00', [(n, a, 'lubpkp', o[0] * H, o[1] * H, p) for n, a, o, p, _ in ODC])
pf.main(['lubliniec678'])
sc = json.load(open('wyniki/podroz_lubliniec678.json'))
for o, (n, a, _, _, przes) in zip(sc['odcinki'], ODC):
    wiersze, uzyte = [], {}
    for g in (6, 7, 8):
        war = [x for x in szukaj(a, 'lubpkp', (g - 2) * H, g * H) if x['przyjazd'] <= g * H]
        x = max(war, key=lambda x: (x['przyjazd'], -len(x['kursy'])))
        uzyte.setdefault((x['odjazd'], x['przyjazd']), []).append(g)
    for (od, pr), gg in uzyte.items():
        wiersze.append(f"na {' i '.join(f'{g}:00' for g in gg)}:  {hm(od)} → {hm(pr)}")
    o['opis'] = '\n'.join(wiersze + [przes])
    o['krok'] = 9; o['pauza_przed'] = 2.5; o['pauza_po'] = 3.5
json.dump(sc, open('wyniki/podroz_lubliniec678.json', 'w'), ensure_ascii=False, indent=1)
for o in sc['odcinki']: print(o['naglowek'], '|', o['opis'].replace('\n', ' | '))
