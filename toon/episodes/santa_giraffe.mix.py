import os, sys; sys.path.insert(0, os.environ.get("TOON", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
from mix import *
# melody in G as (midi, beats), chord root per bar
A = [(71,1),(71,1),(71,2), (71,1),(71,1),(71,2), (71,1),(74,1),(67,1.5),(69,.5), (71,4), (72,1),(72,1),(72,1.5),(72,.5), (72,1),(71,1),(71,1),(71,.5),(71,.5), (71,1),(69,1),(69,1),(71,1), (69,2),(74,2)]
B = A[:-6] + [(74,1),(74,1),(72,1),(69,1), (67,4)]
VS = [(62,1),(71,1),(69,1),(67,1), (62,3),(62,.5),(62,.5), (62,1),(71,1),(69,1),(67,1), (64,4), (64,1),(72,1),(71,1),(69,1), (66,4), (74,1),(74,1),(72,1),(69,1), (71,4)]
RA, RB, RV = [43,43,43,43,48,43,45,50], [43,43,43,43,48,43,50,43], [43,43,43,48,48,50,50,43]
beat = 60 / 172; music = np.zeros(N); t = 0.0; seq = [(A, RA), (B, RB), (VS, RV)]; i = 0
while t < tl["dur"]:
    notes, roots = seq[i % 3]; u = t
    for m, b in notes: add(music, pluck(m + 12 * (i % 2)), u, .5); u += b * beat
    for k, r0 in enumerate(roots):
        for q in range(4):
            tt = t + (k * 4 + q) * beat
            if q % 2 == 0: add(music, bass(r0 + (7 if q else 0)), tt, .75)
            else:
                for c in (12, 16 if r0 not in (45,) else 15, 19): add(music, pluck(r0 + c, .14), tt, .16)
            add(music, bell(), tt, .10); add(music, bell(), tt + beat / 2, .05)
    t += 32 * beat; i += 1
E = dict(drunk=[(0, boing(), .6)], trash=[(0, pop(300), .8), (.1, thud(), .4)], iamsanta=[(.7, ding(84), .5), (.85, ding(88), .5)], sayno=[(0, buzz(.35), .6)], jump=[(0, slide(300, 1300, .5), .5)], stuck=[(0, boing(), .9), (0, thud(), .6)],
  push=[(.1, slide(300, 1400, .6), .4), (.85, boom(), .9)], genius=[(.1, ding(91), .6)], land=[(.05, thud(), 1), (.2, thud(), .7)], cookies=[(k * .16, chomp(), .9) for k in range(12)], girl=[(.1, ding(86), .35)], giraffewish=[(.1, ding(91), .5)],
  giraffe=[(0, boom(), 1.1)], eattree=[(k * .2, chomp(), 1) for k in range(8)], dad=[(0, boom(), .7)], hug=[(0, scratch(), .9)], cry=[(0, slide(700, 330, .9), .4)], daddrunk=[(0, boing(), .7)], ride=[(k * .17, pop(170), .7) for k in range(8)], drive=[(k * .17, pop(170), .6) for k in range(6)],
  order=[(0, ding(88), .4)], nuggets=[(k * .09, pop(500 + 60 * (k % 4)), .4) for k in range(10)], police=[(0, siren(1.4), 1)], cop1=[(0, siren(.5), .5)], quit=[(.45, slide(900, 250, .5), .4)], floor=[(.38, boom(), 1)], morning=[(k * .52, boom(), .5) for k in range(3)], amazing=[(.1, ding(86), .5), (.7, whoosh(), .8)],
  phone=[(.75, pop(500), .6)], bill=[(.05, kaching(), .9), (.7, boom(), .9)], window=[(.05, slide(260, 700, .4), .5)], congrats=[(0, ding(79), .5), (.1, ding(83), .5), (.2, ding(86), .6), (.32, ding(91), .7)], dadend=[(.7, slide(520, 250, .8), .4)])
finish(music, E)
