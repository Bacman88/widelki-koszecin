import json, os
exec(open('skrypty/rozklad2.py').read().split("days={'wd'")[0])
ALT={'2'}
X2={7,16}
X4={6,7,15,16}   # linia 4: w szczytach oba kierunki (praca 7:00 z Piłki, szkoły w Lublińcu z Łaz, powroty)   # linia 2: w szczycie szkolnym oba kierunki (Brusiek – Lubliniec)
def build2(day,P,dem,LH=None):
    out={}
    for k in B:
        d_=dem.get(day,{}).get(k,[]);trips=[]
        PL=[H for H in P if (LH is None or k not in LH.get(day,{}) or H in LH[day][k])]
        for i,H in enumerate(PL):
            d=(d_=='all') or (H in d_)
            tr=trips_for(k,H)
            if k in ALT:
                j=(H%2) if day=='wd' else i%2   # dni robocze: kierunek wg parzystości godziny (pod szkoły)
                if k=='2' and day=='wd' and H in X2:
                    ex=tr[j]; tr=[tr[(j+1)%2]]
                    lab,seq,t,km=ex; kc=B['2']['km']; r=seq.index('Koszęcin Rynek'); kr=kc[B['2']['names'].index('Koszęcin Rynek')]
                    if seq[0]=='Kalety PKP': part=(lab+'S',seq[:r+1],t[:r+1],round(2*(kc[-1]-kr),1))   # + dojazd techniczny
                    else: part=(lab+'S',seq[r:],[t[r+1]-1]+t[r+1:],round(2*(kc[-1]-kr),1))
                    tr.append(part)
                elif k=='4' and day=='wd' and H in X4: pass
                else: tr=[tr[(j+1)%2]] if k=='2' else [tr[j]]
            for x in tr: trips.append(x+(d,))
        if k=='1' and day=='wd' and P and P[-1]==22: trips.append(trips_for('1',23)[1]+(False,))
        out[k]=trips
    return out
VAR={'pelny':({'wd':list(range(6,23)),'sat':[8,10,12,14,16,18,20,22],'sun':[9,12,15,18,20,22]},{'wd':{},'sat':{'3':'all','4':'all','5':'all'},'sun':{'3':'all','4':'all','5':'all'}},{'wd':{'3':list(range(6,22)),'5':[6,7,8,10,12,14,15,16,17,18,19,20]},'sat':{'5':[8,10,12,14,16,18,20,22]}}),
     'oszczedny':({'wd':[6,7,8,10,12,13,14,15,16,17,18,20,22],'sat':[8,10,12,14,16,18,20],'sun':[10,13,16,19]},{'wd':{'3':[18]},'sat':{'3':'all','4':'all'},'sun':{'3':'all','4':'all'}},{'wd':{'3':[6,7,8,12,14,16,18],'4':[6,7,8,10,12,14,15,16,17,18],'5':[6,7,8,12,14,15,16,18],'2':[7,8,13,14,15,16,17,18]}})}
DH={frozenset(('Koszęcin Rynek','Kalety PKP')):22,frozenset(('Piłka','Łazy')):41}   # przejazd techniczny (min)
def vehicles(trips,lay=3):
    tr=sorted([(x[2][0],x[1][0],x[2][-1],x[1][-1]) for x in trips if not x[4]])
    free=[];n=0
    for s_,a,e,b in tr:
        ok=[i for i,(t,p) in enumerate(free) if p==a and t+lay<=s_] or [i for i,(t,p) in enumerate(free) if frozenset((p,a)) in DH and t+DH[frozenset((p,a))]+lay<=s_]
        if ok: free.pop(max(ok,key=lambda i:free[i][0]))
        else: n+=1
        free.append((e,b))
    return n
ND={'wd':250,'sat':52,'sun':63}
res={};tt={}
for v,(P,dem,LH) in VAR.items():
    S={};tot=0;fleet=0
    for k in B:
        row={};kmr=0
        for d in ND:
            tr=build2(d,P[d],dem,LH)[k];fx=[x for x in tr if not x[4]];dm=[x for x in tr if x[4]]
            kd=sum(x[3] for x in fx)+0.5*sum(x[3] for x in dm)   # linia 4: przejazd techniczny drugiego busa Piłka → Łazy
            row[d]={'kursy':len(fx),'zam':len(dm),'km':round(kd,1),'bus':vehicles(tr,lay=3)};kmr+=kd*ND[d]
        row['km_rok']=round(kmr);S[k]=row;tot+=kmr;fleet+=row['wd']['bus']
    res[v]=[S,round(tot),fleet]
    print(v,round(tot),fleet,{k:(x['km_rok'],x['wd']['bus'],x['wd']['kursy']) for k,x in S.items()})
# timetable export for 'pelny'
P,dem,LH=VAR['pelny']
for k in B:
    tt[k]={}
    for d in ND:
        dirs={}
        for lab,seq,t,km,dm in build2(d,P[d],dem,LH)[k]:
            dirs.setdefault(seq[0]+' → '+seq[-1],{'stops':seq,'trips':[]})['trips'].append([t,dm])
        tt[k][d]=dirs
exec(open('skrypty/build.py').read().split('lines={}')[0].replace('print(','(lambda *a,**k:None)('))
_WP={'@tr':(50.6214,18.8415),'@sj':(50.6214,18.8437)}
_km=route([S['kosp'][:2],_WP['@tr'],_WP['@sj'],S['kossz'][:2],S['kosr'][:2]])[1]
RET3=round(_km/40*60+2*0.75)
print('RET3',RET3,_km)
# Koszęcin: dojazd do PKP pętlą (w dół Sobieskiego przez Szkołę, powrót Św. Trójcy – Leśna – Wojska Polskiego)
for d in ND:
    for name,v in tt['3'][d].items():
        st=v['stops']
        if st[0]=='Koszęcin PKP':
            r=st.index('Koszęcin Rynek');j=st.index('Koszęcin Szkoła')
            jt=st.index('Koszęcin Święta Trójca') if 'Koszęcin Święta Trójca' in st else None
            for tr in v['trips']:
                t=tr[0];t[j]=t[r]-1;t[0]=t[r]-RET3
                if jt is not None: t[jt]=t[0]+2
# 28.11.2026 – linia 3, wariant B: z Koszęcina co godzinę; obieg (odjazd z Koszęcina PKP o :58 + powrót o :54 następnej godziny)
# albo pełny do Lisowa, albo krótki do Cieszowej (przez Rzyce). Pełne: rano, w szczycie szkolnym i co 2 h; pierwszy kurs z Lisowa 5:28.
L3_PELNE = {6, 7, 9, 11, 13, 14, 15, 17, 19}   # H obiegu = godzina z trips_for (odjazd z Koszęcina o H-1:58, powrót z H+1)
for name, v in list(tt['3']['wd'].items()):
    st = v['stops']; c = st.index('Cieszowa')
    out_ = st[0] == 'Koszęcin PKP'
    krotkie, pelne = [], []
    for tr in v['trips']:
        H = round((tr[0][0] + (2 if out_ else 32)) / 60)
        Hob = H if out_ else H - 1            # do którego obiegu należy kurs
        if (not out_ and H == 6) or Hob in L3_PELNE:
            if not out_: tr[0] = [x + 1 for x in tr[0]]     # 1 min zapasu na zawrócenie w Lisowie (Lisów :28, Koszęcin PKP :55)
            pelne.append(tr)
        else: krotkie.append([tr[0][:c + 1], tr[1]] if out_ else [[x + 1 for x in tr[0][c:]], tr[1]])
    v['trips'] = pelne
    if krotkie:
        nst = st[:c + 1] if out_ else st[c:]
        tt['3']['wd'][nst[0] + ' → ' + nst[-1]] = {**{k: x for k, x in v.items() if k not in ('stops', 'trips')}, 'stops': nst, 'trips': krotkie}
# Linia 4 w stronę Łaz czeka na Koszęcin PKP do :13 (zamiast odjazdu :07), żeby łapać pociągi przyjeżdżające o :04–:10
POSTOJ_KOSP_L4 = int(os.environ.get('POSTOJ_KOSP_L4', 4))   # do :11 (po dodaniu przystanków 25.11.2026 – zapas na zawrócenie w Łazach)
for d in ND:
    for name,v in tt['4'][d].items():
        st=v['stops']
        if st[-1]=='Łazy' and 'Koszęcin PKP' in st:
            j=st.index('Koszęcin PKP')
            for tr in v['trips']:
                for i in range(j,len(st)): tr[0][i]+=POSTOJ_KOSP_L4

# Kurzychowe: tylko kursy szkolne w dni robocze (rano 7:34 do szkół, po południu 13:33 i 16:33 z powrotem).
# Kurs poranny z Łaz przesunięty o 1 min (Kurzychowe 7:33, Łazy 7:35), kurs z Łaz o 13:34 przesunięty na 13:38, żeby bus zdążył zawrócić.
# 25.11.2026: Kurzychowe jako opcja (przystanek Łazy ok. 300 m dalej) – w rozkładzie podstawowym bez kursów; KURZ=1 włącza
if os.environ.get('KURZ') == '1': KURZ_RANO={7*60+34:1}; KURZ_PRZYJ={13*60+31,16*60+31}; PRZESUN={13*60+34:4}
else: KURZ_RANO={}; KURZ_PRZYJ=set(); PRZESUN={}
d4=tt['4']['wd']; nowe={}
for name,v in list(d4.items()):
    st=v['stops']
    if st[0]=='Łazy':
        zost=[]
        for tr in v['trips']:
            t0=tr[0][0]
            if t0 in PRZESUN: tr[0]=[x+PRZESUN[t0] for x in tr[0]]
            if t0 in KURZ_RANO:
                t=[x+KURZ_RANO[t0] for x in tr[0]]
                nowe.setdefault('Łazy Kurzychowe → '+st[-1],{'stops':['Łazy Kurzychowe']+st,'trips':[]})['trips'].append([[t[0]-2]+t,tr[1]])
            else: zost.append(tr)
        v['trips']=zost
    elif st[-1]=='Łazy':
        zost=[]
        for tr in v['trips']:
            if tr[0][-1] in KURZ_PRZYJ:
                nowe.setdefault(st[0]+' → Łazy Kurzychowe',{'stops':st+['Łazy Kurzychowe'],'trips':[]})['trips'].append([tr[0]+[tr[0][-1]+2],tr[1]])
            else: zost.append(tr)
        v['trips']=zost
d4.update(nowe)
# 25.11.2026: podział dawnej linii 4 – linia 4 Łazy – Strzebiń – Koszęcin PKP – Rynek (jeden bus, kółko w godzinę),
# linia 5 Koszęcin – Wierzbie – Rusinowice – Piłka – Sadów – Lubliniec (co 2 h, w szczytach co godzinę).
# Linia 4: w szczytach w pulsie (przesiadka do Lublińca w Strzebiniu, powroty z Rynku :03), poza szczytem 15 min później,
# żeby nie jechać razem z linią 1. Wariant A: poza szczytem co godzinę, B: co ok. 2 h.
WAR = os.environ.get('WARIANT', 'A')
hm = lambda x: int(x.split(':')[0])*60 + int(x.split(':')[1])
L4_WD = {'A': ('5:34 6:34 7:34 8:49 9:49 10:49 11:49 13:34 14:34 15:34 16:34 17:49 18:49 19:49 20:49 21:49',
               '6:03 7:03 8:03 9:18 10:18 11:18 12:18 14:03 15:03 16:03 17:03 18:18 19:18 20:18 21:18 22:18'),
         'B': ('5:34 6:34 7:34 8:49 10:49 13:34 14:34 15:34 16:34 17:49 19:49',
               '6:03 7:03 8:03 10:18 12:18 14:03 15:03 16:03 17:03 18:18 20:18')}[WAR]
def l4_set(dz, eastbound, starts):
    for name, v in tt['4'][dz].items():
        if (v['stops'][0] == 'Łazy') != eastbound: continue
        wzor = v['trips'][0]; base = wzor[0]
        ref = base[0] if eastbound else base[v['stops'].index('Koszęcin Rynek')]
        v['trips'] = [[[x - ref + st for x in base], wzor[1]] for st in starts]
l4_set('wd', True, [hm(x) for x in L4_WD[0].split()])
l4_set('wd', False, [hm(x) for x in L4_WD[1].split()])
for dz in ('sat', 'sun'):          # weekend: linia 4 15 min później
    for name, v in tt['4'][dz].items():
        for tr in v['trips']: tr[0] = [x + 15 for x in tr[0]]
# bez późnych wieczornych kursów linii 4 i 5 (odjazd po 20:30) – 25.11.2026
for dz in ('wd', 'sat', 'sun'):
  for ln in ('4', '5'):
    if ln == '4' and dz == 'wd': continue   # 26.11.2026: linia 4 w dni robocze z Rynku jeszcze o 21:18 i 22:18 (powrót z pracy)
    for name, v in tt[ln][dz].items():
        v['trips'] = [tr for tr in v['trips'] if tr[0][0] < 20*60+30]
# linia 5: przesunięcie kursów (L5_SA – z Lublińca do Koszęcina, L5_SB – z Koszęcina do Lublińca), np. dłuższy postój na Koszęcinie PKP
_sA=int(os.environ.get('L5_SA',0))
_sB=int(os.environ.get('L5_SB',3))   # 30.11.2026: bez objazdu do Rzyc Centrum (Rzyce: Irki przy DW 906 i linia 3) – odjazd z Koszęcina PKP dalej :01, w Lublińcu wcześniej
for dz in ND:
    for name, v in tt['5'][dz].items():
        s_=_sA if v['stops'][0]=='Lubliniec PKP' else _sB
        for tr in v['trips']: tr[0]=[x+s_ for x in tr[0]]
# 29.11.2026: linia 1 w szczytach dni roboczych co pół godziny – dodatkowe kursy w połowie taktu
# (z Piasku :03 → Rynek :23 → Lubliniec :52, z Lublińca :03 → Rynek :30 → Piasek :50); drugi i trzeci bus tylko w szczytach.
L1_SZ_P = [5, 6, 7, 13, 14, 15]      # godziny odjazdu z Piasku (:03); 29.11.2026: + 5:03 (Lubliniec 5:52, praca od 6:00)
L1_RANO_P = [4*60+33]                # 29.11.2026: wczesny kurs z Piasku 4:33 (Lubliniec 5:22, praca od 5:30)
L1_SZ_L = [6, 7, 8, 14, 15, 16]      # godziny odjazdu z Lublińca PKP (:03)
if os.environ.get('L1_SZCZYT', '1') == '1':
    for name, v in tt['1']['wd'].items():
        if '(przez Psary)' in name: continue
        st = v['stops']; base = sorted(v['trips'], key=lambda x: x[0][0])[0][0]
        godz = L1_SZ_P if st[0] == 'Piasek' else L1_SZ_L
        dod = [[[x - base[0] + H * 60 + 3 for x in base], False] for H in godz]
        if st[0] == 'Piasek': dod += [[[x - base[0] + t0 for x in base], False] for t0 in L1_RANO_P]
        v['trips'] = sorted(v['trips'] + dod, key=lambda x: x[0][0])
# 29.11.2026: pierwszy kurs linii 3 z Lisowa 32 min wcześniej (4:56, Cieszowa 5:11, Rynek 5:18) – przesiadka na linię 1
# o 5:23 do Lublińca (5:52, praca od 6:00). Bus wraca z Koszęcina PKP o 5:58 jak dotąd.
for name, v in tt['3']['wd'].items():
    if v['stops'][0] == 'Lisów PKP':
        for tr in v['trips']:
            if tr[0][0] == 5*60+28: tr[0] = [x - 32 for x in tr[0]]
# 29.11.2026: pierwszy kurs linii 2 z Kalet 32 min wcześniej (4:50, Brusiek 5:03, Rynek 5:17) – przesiadka na linię 1
# o 5:23 do Lublińca (5:52, praca od 6:00). Bus czeka potem w Boronowie na kurs powrotny 6:37 jak dotąd.
for name, v in tt['2']['wd'].items():
    if v['stops'][0] == 'Kalety PKP' and v['stops'][-1] == 'Boronów':
        for tr in v['trips']:
            if tr[0][0] == 5*60+22: tr[0] = [x - 32 for x in tr[0]]
# 30.11.2026: na 6:00 do Lublińca także z Łaz i z Piłki – po jednym wczesnym krótkim kursie busem, który i tak zaczyna tam pracę:
# linia 4: Łazy 5:00 → Strzebiń Centrum 5:07 (linia 1 o 5:14, Lubliniec 5:52) i z powrotem 5:10 → Łazy 5:17, potem 5:34 jak dotąd;
# linia 5: Rusinowice PKP 5:24 → Piłka 5:29 → Sadów → Lubliniec 5:52, potem szczytowy bus linii 5 rusza o 6:00 jak dotąd.
_v = tt['4']['wd']['Łazy → Koszęcin Rynek']; _st = _v['stops']; _b = _v['trips'][0][0]; _c = _st.index('Strzebiń Centrum')
tt['4']['wd']['Łazy → Strzebiń Centrum'] = {**{k: x for k, x in _v.items() if k not in ('stops', 'trips')}, 'stops': _st[:_c + 1],
    'trips': [[[x - _b[0] + 5*60 for x in _b[:_c + 1]], False]]}
_v = tt['4']['wd']['Koszęcin Rynek → Łazy']; _st = _v['stops']; _b = _v['trips'][0][0]; _c = _st.index('Strzebiń Centrum')
tt['4']['wd']['Strzebiń Centrum → Łazy'] = {**{k: x for k, x in _v.items() if k not in ('stops', 'trips')}, 'stops': _st[_c:],
    'trips': [[[x - _b[_c] + 5*60 + 10 for x in _b[_c:]], False]]}
_v = tt['5']['wd']['Koszęcin PKP → Lubliniec PKP']; _st = _v['stops']; _b = _v['trips'][0][0]; _c = _st.index('Rusinowice PKP')
tt['5']['wd']['Rusinowice PKP → Lubliniec PKP'] = {**{k: x for k, x in _v.items() if k not in ('stops', 'trips')}, 'stops': _st[_c:],
    'trips': [[[x - _b[-1] + 5*60 + 52 for x in _b[_c:]], False]]}
# 30.11.2026: na 7:00 do Lublińca (6:22) z Cieszowej i Bruśka – krótkie kółka busów, które wtedy stoją:
# linia 3: Koszęcin PKP 5:26 → Cieszowa 5:38, Cieszowa 5:41 → Rynek 5:48 (linia 1 o 5:53) → Koszęcin PKP 5:53, potem 5:58 jak dotąd;
# linia 2 (szczytowy bus): Kalety 5:21 → Brusiek 5:34 → Rynek 5:48 (linia 1 o 5:53), Rynek 5:51 → Kalety 6:18, potem 6:22 jak dotąd.
def _dodaj(ln, wzor, t_start, ref_stop=None, ref_time=None):
    v = tt[ln]['wd'][wzor]; b = v['trips'][0][0]
    if ref_stop is not None: sh = ref_time - b[v['stops'].index(ref_stop)]
    else: sh = t_start - b[0]
    v['trips'].append([[x + sh for x in b], False]); v['trips'].sort(key=lambda x: x[0][0])
_dodaj('3', 'Koszęcin PKP → Cieszowa', 5*60+26)
_dodaj('3', 'Cieszowa → Koszęcin PKP', 5*60+41)
_dodaj('2', 'Kalety PKP → Koszęcin Rynek', 5*60+21)
_dodaj('2', 'Koszęcin Rynek → Kalety PKP', 5*60+51)
# 26.11.2026: linia 1 w dni nauki przez Psary (przystanek Psary Główna przy ul. Głównej, ok. 650 m do szkoły):
# Płaszczymąka – DW905 Poznańska – Psary Główna – Powstańców – Strażacka – Piasek (+2,5 km, +5 min).
# Rano kursy do Piasku (Psary ok. 7:23 i 8:23), po południu z Piasku 5 min wcześniej (Psary ok. 14:32 i 15:32).
PSARY_DO = {6*60+33, 7*60+33, 15*60+3, 16*60+3}          # odjazd z Lublińca (29.11.2026: + kursy szczytowe 15:03 i 16:03 – powroty do Psar)
PSARY_Z = {14*60+33, 15*60+33, 6*60+3, 7*60+3}         # planowy odjazd z Piasku (29.11.2026: + kursy szczytowe 6:03 i 7:03 – z Psar 5 min wcześniej)
for name, v in list(tt['1']['wd'].items()):
    st = v['stops']
    if st[0] == 'Lubliniec PKP':
        i = st.index('Płaszczymąka'); wyb = [t for t in v['trips'] if t[0][0] in PSARY_DO]
        if not wyb: continue
        v['trips'] = [t for t in v['trips'] if t[0][0] not in PSARY_DO]
        nst = st[:i+1] + ['Psary Główna'] + st[i+1:]
        ntr = [[t[0][:i+1] + [t[0][i] + 3] + [t[0][i] + 7], t[1]] for t in wyb]
        tt['1']['wd'][name + ' (przez Psary)'] = {**{k: x for k, x in v.items() if k not in ('stops', 'trips')}, 'stops': nst, 'trips': ntr}
    elif st[0] == 'Piasek':
        i = st.index('Płaszczymąka'); wyb = [t for t in v['trips'] if t[0][0] in PSARY_Z]
        if not wyb: continue
        v['trips'] = [t for t in v['trips'] if t[0][0] not in PSARY_Z]
        nst = ['Piasek', 'Psary Główna'] + st[i:]
        ntr = [[[t[0][i] - 7, t[0][i] - 4] + t[0][i:], t[1]] for t in wyb]
        tt['1']['wd'][name + ' (przez Psary)'] = {**{k: x for k, x in v.items() if k not in ('stops', 'trips')}, 'stops': nst, 'trips': ntr}
# 29.11.2026: weekend – linia 1 jednym busem (wahadło: z Piasku o :33, godzinę później z Lublińca o :33).
# Sobota: z Piasku 7:33–21:33 co 2 h, z Lublińca 8:33–22:33 co 2 h. Niedziela: 5 kursów w każdą stronę, bez rana;
# linia 2 w niedzielę tylko na zamówienie.
L1_WE = {'sat': ([7, 9, 11, 13, 15, 17, 19, 21], [8, 10, 12, 14, 16, 18, 20, 22]),
         'sun': ([10, 13, 16, 18, 20], [11, 14, 17, 19, 21])}
for dz, (zP, zL) in L1_WE.items():
    for name, v in tt['1'][dz].items():
        if not v['trips']: continue
        base = v['trips'][0][0]; godz = zP if v['stops'][0] == 'Piasek' else zL
        v['trips'] = [[[x - base[0] + H * 60 + 33 for x in base], False] for H in godz]
for name, v in tt['2']['sun'].items():
    v['trips'] = [[t, True] for t, z in v['trips']]
# 29.11.2026: linia 4 – dwa dodatkowe kursy pod pociągi w Strzebiniu (S82 do Tarnowskich Gór 7:25, powroty 14:37 i 14:49)
# i powrót do Koszęcina; robi je szczytowy bus linii 2, który stoi na Rynku 6:49–16:03 (dojazd do Łazów ok. 15 min, ok. 10 km).
# 29.11.2026 (wieczorem): wycofane – w 10 busach nie ma wolnego busa (linia 2 wraca pusta do Kalet), a pojedynczy kurs
# osobnym busem jest dla przewoźnika nieopłacalny. Temat do rozmowy z gminą (dowozy szkolne). L4_EXTRA=1 włącza.
L4_EXTRA_Z = [7*60+5, 15*60+5] if os.environ.get('L4_EXTRA') == '1' else []      # odjazd z Łazów
L4_EXTRA_DO = [14*60+34] if os.environ.get('L4_EXTRA') == '1' else []            # odjazd z Koszęcina Rynku
L4_EXTRA = set()
for name, v in tt['4']['wd'].items():
    base = v['trips'][0][0]
    starts = L4_EXTRA_Z if v['stops'][0] == 'Łazy' else L4_EXTRA_DO
    for t0 in starts:
        v['trips'].append([[x - base[0] + t0 for x in base], False]); L4_EXTRA.add((v['stops'][0], t0))
    v['trips'].sort(key=lambda x: x[0][0])
# zestawienie wariantu pełnego po poprawkach (kursy, km, busy) – z gotowego rozkładu
_BASE=json.load(open('out/rozklad_base.json'));_S={};_tot=0;_fl=0
for k in tt:
    row={};kmr=0;km=_BASE[k]['km'][-1]
    for d in ND:
        def _km(stops, _n=_BASE[k]['names'], _c=_BASE[k]['km'], _full=km):
            a, b = stops[0].split(' (')[0], stops[-1].split(' (')[0]
            return abs(_c[_n.index(b)] - _c[_n.index(a)]) if a in _n and b in _n and a != b else _full
        tr=[(None,v['stops'],t[0],_km(v['stops']),t[1]) for v in tt[k][d].values() for t in v['trips']]
        fx=[x for x in tr if not x[4]];dm=[x for x in tr if x[4]]
        kd=sum(x[3] for x in fx)+0.5*sum(x[3] for x in dm)
        if k == '4' and d == 'wd' and L4_EXTRA: kd += 10   # dojazd busa do Łazów na kurs 7:05
        trb=[x for x in tr if not (k == '4' and d == 'wd' and (x[1][0], x[2][0]) in L4_EXTRA)]   # te kursy robi bus linii 2
        row[d]={'kursy':len(fx),'zam':len(dm),'km':round(kd,1),'bus':vehicles(trb,lay=3)};kmr+=kd*ND[d]
    row['km_rok']=round(kmr);_S[k]=row;_tot+=kmr;_fl+=row['wd']['bus']
res['pelny']=[_S,round(_tot),_fl]
print('pelny (po poprawkach)',round(_tot),_fl,{k:(x['km_rok'],x['wd']['bus'],x['wd']['kursy']) for k,x in _S.items()})
json.dump({'tt':tt,'var':res},open('out/rozklad_data.json','w'),ensure_ascii=False,separators=(',',':'))
