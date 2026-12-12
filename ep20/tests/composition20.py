"""EP20 · composition check WITHOUT rendering: projects storyboard positions through the storyboard cameras
(same SCam as the episode) and prints screen position + figure height in px (720x1280; phone 390 px wide = x0.54).
python3 ep20/tests/composition20.py"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../ep19/tests")); import stage6_scenes as S6
F=S6.F
def show(name, cam, items):
    c=F.SCam(*cam[:5]) if len(cam)==5 else None
    x,z,h,hor,down,f=cam
    c=F.SCam(x,z,h,hor,down=down,f=f)
    out=[]
    for lab,X,Z,Y in items:
        if c.depth(Z)<.3: out.append(f"{lab}:behind"); continue
        sx,sy=c.p(X,Z,Y); k=c.k(Z)
        hp=.22*k if lab.startswith('ball') else 1.6*k
        on = -20<sx<740 and 0<sy<1300
        out.append(f"{lab}:({sx:.0f},{sy:.0f}) {hp:.0f}px{'' if on else ' OFF'}")
    print(name, ' | '.join(out))
P=lambda l,x,z,y=0:(l,x,z,y)
show('2a@4.0',(0.5,-7,7.5,300,False,760),[P('YOU',2.5,3.5),P('#3',1.5,11),P('#17',2.0,11.6),P('#8',.6,17.6),P('Leo',5.5,24),P('Dante',4.5,22),P('ball',.6,18.3)])
show('2a@7.0',(0.5,-3,7.5,300,False,760),[P('YOU',.5,2),P('#3',1.5,13),P('#8',1.0,26.5),P('Leo',5.0,28),P('Dante',3.5,27.5),P('ball',1.0,27.3)])
show('7a@28',(0.4,-1.5,1.8,470,False,900),[P('YOU',0,.8),P('Leo',-5,21),P('#3',1,10),P('#17',1,11),P('#8',0,19),P('ball',0,1.2,.9)])
show('8a',(4.5,9.5,1.0,540,False,900),[P('#3',1,10),P('#17',1,10.8),P('ball',1.2,9.7)])
show('8d@36.5',(-9,14,4.0,360,False,760),[P('#3',-1.8,13.8),P('Dante',-2,26),P('Leo',-1,27)])
show('8d@40',(-9,22,4.0,360,False,760),[P('#3',-3.4,24),P('Dante',-3,25),P('Leo',.5,31),P('Kai',-.4,38.8)])
show('8z',(0.6,26,1.6,470,False,900),[P('Leo',.6,31.3),P('Kai',-.4,38.8),P('ball',.6,31.0)])
show('8i',(0.0,42,.9,560,True,900),[P('Kai',-.4,38.8),P('ball',2.2,40,.5),P('Leo',.6,31.3)])
show('9a',(2.0,41.5,.9,560,True,900),[P('Kai',2.4,39.4),P('Dante',3.0,41.0),P('#3',2.0,37.0)])
show('9v',(5.0,37,1.4,500,True,950),[P('#3',3.6,34.6),P('Kai',2.4,39.4)])
show('9g',(0.3,-1.5,2.2,430,False,820),[P('YOU',0,.8),P('#3',3.6,34.6),P('Leo',0,25),P('#8',0,22)])
print('--- fixes')
show('8a fix',(2.6,6.0,1.0,540,False,900),[P('#3',1,10),P('#17',1.4,10.8),P('ball',1.2,9.7)])
show('8d fix@36.5',(-1.0,7.5,5.0,330,False,800),[P('#3',-1.8,13.8),P('Dante',-2,26),P('Leo',-1,27),P('#17',.2,11.5)])
show('8d fix@40',(-1.5,17.0,5.0,330,False,800),[P('#3',-3.4,24),P('Dante',-3,25),P('Leo',.5,31),P('Kai',-.4,38.8)])
show('8i fix',(1.0,43.0,1.0,560,True,700),[P('Kai',-.4,38.8),P('ball',2.2,40,.5),P('ball2',2.75,40,.5),P('Leo',.6,31.3)])
show('9a fix',(2.2,44.5,1.3,540,True,800),[P('Kai',2.4,39.4),P('Dante',3.0,41.0),P('#3',2.0,37.0)])
show('9v fix',(3.9,38.6,1.4,500,True,950),[P('#3',3.6,34.6),P('Kai',2.4,39.4)])
for f in (820,1200,1500):
    show(f'9g f{f}',(0.3,-1.5,2.2,430,False,f),[P('YOU',0,.8),P('YOUhead',0,.8,1.6),P('#3',3.6,34.6),P('Leo',0,25)])
show('9g alt',(0.9,-0.2,3.2,300,False,1400),[P('YOU',0,.8),P('YOUhead',0,.8,1.7),P('#3',3.6,34.6),P('Leo',0,25),P('#8',0,22)])
show('2a fix@4',(0.8,4.0,5.5,330,False,820),[P('YOU',2.5,3.5),P('#3',1.5,11),P('#8',.6,17.6),P('Leo',5.5,24),P('Dante',4.5,22)])
show('2a fix@7',(1.0,12.0,5.5,330,False,820),[P('YOU',.5,2),P('#3',1.5,13),P('#8',1.0,26.5),P('Leo',5.0,28),P('Dante',3.5,27.5)])
print('--- C4')
show('4a old',(0.0,-5.0,5.0,320,False,820),[P('YOU',0.3,6.2),P('ball apex',1.0,20,9),P('ball@land',.3,6.4,2.0),P('#3',1.5,12.5)])
show('4b POV',(0.3,5.6,.9,1000,False,700),[P('ball h9 z20',1.0,20,9),P('ball h5 z10',.5,10,5),P('ball h2.5 z7',.35,7,2.5),P('#3',1.5,12.5),P('#17',1.6,13.3)])
show('4c OTS',(0.6,4.4,1.8,470,False,900),[P('YOUhead',.3,5.5,1.6),P('YOU',.3,5.5),P('#3',1.5,12.5),P('#17',1.6,13.3),P('ball',.8,8.5)])
show('4d feet',(3.4,10.6,.35,620,False,1000),[P('#3',1.5,12.5),P('#17',1.6,13.3),P('ball',1.4,12.2)])
show('4e tackle',(2.6,9.0,1.4,500,False,900),[P('#3',1.5,12.5),P('#17',1.6,13.3),P('ball',1.0,11.4)])
show('4f wide',(0.8,-3.0,4.0,330,False,820),[P('YOU',.3,5.5),P('#3',1.5,12.5),P('#17',.9,12.8),P('goal',0,0)])
show('5c test',(0.9,7.6,1.1,640,True,900),[P('YOU',.35,.8),P('ballcatch',.35,.56,2.35)])
show('6a test',(1.6,5.6,1.3,520,False,900),[P('#3',1.2,9.5),P('#17@.55',1.85,9.6)])
print('--- C4b')
show('4c OTS',(0.9,3.2,1.9,470,False,900),[P('YOUhead',.3,5.5,1.6),P('YOU',.3,5.5),P('#3',1.5,12.5),P('#17',1.6,13.3),P('ball',.8,8.5)])
show('4d feet',(2.1,10.2,.35,620,False,1000),[P('#3',1.5,12.5),P('#17',1.6,13.3),P('ball',1.4,12.2)])
show('4e tackle',(1.7,8.4,1.4,500,False,900),[P('#3',1.5,12.5),P('#17',1.6,13.3),P('ball',1.0,11.4)])
