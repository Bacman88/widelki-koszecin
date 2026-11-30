"""Plansza otwierająca Reela „Do Lublińca na 6:00, 7:00 i 8:00” (1080×1920) → reel_lubliniec_start.png"""
import re
src = open('reel_karty.py').read().split('# --- otwierająca ---')[0]
exec(src)
fig, ax = plansza()
ax.text(90, 1460, 'Do Lublińca', fontsize=88, fontweight='bold', color=CIEMNY, va='center')
ax.text(90, 1330, 'na 6:00, 7:00 i 8:00', fontsize=60, fontweight='bold', color=ZIEL, va='center')
ax.text(90, 1190, 'Z każdej z pięciu linii – przykładowe dojazdy\nw proponowanej siatce busów gminy Koszęcin', fontsize=30, color='#3A3732', va='center', linespacing=1.4)
for i, (c, txt) in enumerate(zip(KOL, ['linia 1 · Strzebiń', 'linia 2 · Brusiek', 'linia 3 · Cieszowa', 'linia 4 · Łazy', 'linia 5 · Piłka'])):
    pigulka(ax, 90, 1020 - i * 92, txt, c, 'white', 30)
ax.text(90, 440, 'Propozycja inicjatywy Widełki Koszęcin i mieszkańców –\nto nie jest obowiązujący rozkład jazdy', fontsize=22, color=CZERW, fontweight='bold', va='center', linespacing=1.4)
fig.savefig('reel_lubliniec_start.png', dpi=100, facecolor=TLO); plt.close(fig)
print('reel_lubliniec_start.png')
