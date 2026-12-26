import cv2 as cv
import os
import math
import time
from thymiodirect import Connection
from thymiodirect import Thymio


def verbindung():
    port = Connection.serial_default_port()
    th = Thymio(serial_port=port,
                on_connect=lambda node_id:print(f"{node_id} is connected"))
    th.connect()
    id = th.first_node()
    return (id,th,port)
verbinden=verbindung()
id=verbinden[0]
th=verbinden[1]
port=verbinden[2]



cap = cv.VideoCapture(1,cv.CAP_DSHOW)
cap.set(cv.CAP_PROP_FRAME_WIDTH, 960)
cap.set(cv.CAP_PROP_FRAME_HEIGHT, 720)



def Farbe(bild,x,y):
    b=0
    g=0
    r=0

    angeschaut=[]
    for y1 in range(y-1,y+2):
        for x1 in range(x-1,x+2):
            if x1<960 and x1>=0 and y1<720 and y1>=0:
                angeschaut.append(bild[y1][x1])


    anz=0
    for e in angeschaut:
        b+=int(e[0])
        g+=int(e[1])
        r+=int(e[2])
        anz+=1

    farbe_out=[round(b/anz),round(g/anz),round(r/anz)]
    

    return farbe_out




def viereck(x,y,bild):
    for x1 in range(x-5,x+6):
        for y1 in range(y-5,y+6):
            if x1<960 and x1>=0 and y1<720 and y1>=0:
                bild[y1][x1]=[255,255,255]


def position_zu_Index(x,y,genau):
    reihe=959//genau
    index=((((y+1)//genau)-1)*reihe)+(((x+1)//genau)-1)
    return index

def index_zu_position(index,genau):
    reihe=959//genau
    x=(((index%reihe)+1)*genau)-1
    y=(((index//reihe)+1)*genau)-1
    return (x,y)

def umkreis(x,y,abstand,genau):
    i_umkreis=[]
    k1=0
    k2=0

    naehe=True
    while naehe==True:
        kleiner=True
        k2=0
        while kleiner==True:
            a=math.sqrt((k1*genau)**2+(k2*genau)**2)
            if a<=abstand:
                if k2<=k1:
                    i_umkreis.append((k1,k2))
                k2+=1
                if k2>k1:
                    kleiner=False
            if a>abstand:
                k2+=1
                kleiner=False
                if k2==1:
                    naehe=False
                
        k1+=1

    index_umkreis=[]

    i_umkreis_komplet=[]
    for e in i_umkreis:
        i_umkreis_komplet.append(e)
        i_umkreis_komplet.append((e[1],e[0]))
    i_umkreis=i_umkreis_komplet


    for e in i_umkreis:
            if (x+e[0]*genau,y+e[1]*genau) not in index_umkreis and x+e[0]*genau<960 and x+e[0]*genau>=0 and y+e[1]*genau<720 and y+e[1]*genau>=0:
                index_umkreis.append((x+e[0]*genau,y+e[1]*genau))
            if (x+e[0]*genau,y+(-1)*e[1]*genau) not in index_umkreis and x+e[0]*genau<960 and x+e[0]*genau>=0 and y+(-1)*e[1]*genau<720 and y+(-1)*e[1]*genau>=0:
                index_umkreis.append((x+e[0]*genau,y+(-1)*e[1]*genau))
            if (x+(-1)*e[0]*genau,y+e[1]*genau) not in index_umkreis and x+(-1)*e[0]*genau<960 and x+(-1)*e[0]*genau>=0 and y+e[1]*genau<720 and y+e[1]*genau>=0:
                index_umkreis.append((x+(-1)*e[0]*genau,y+e[1]*genau))
            if (x+(-1)*e[0]*genau,y+(-1)*e[1]*genau) not in index_umkreis and x+(-1)*e[0]*genau<960 and x+(-1)*e[0]*genau>=0 and y+(-1)*e[1]*genau<720 and y+(-1)*e[1]*genau>=0:
                index_umkreis.append((x+(-1)*e[0]*genau,y+(-1)*e[1]*genau))

    return index_umkreis
            

def scan(bild,genau,abstand,last,hell):
    l_x=959//genau
    l_y=719//genau

    i=0
    punkte_bild=[]
    while i<l_x*l_y:
        punkte_bild.append("0")
        i+=1

    rot=[]


    for y in range(genau-1,719,genau):
        for x in range(genau-1,959,genau):
            b=bild[y][x]
            if int(b[0])+int(b[1])+int(b[2])>hell:
                weiter=True
                for l in last:
                    if abs(x-l[0])<50 and abs(y-l[1])<50:
                        weiter=False
                if weiter==True:
                    punkt=umkreis(x,y,abstand,genau)
                                
                    for e in punkt:
                        weiter=True
                        k=0
                        for l in last:
                            if k!=1:
                                if abs(e[0]-l[0])<50 and abs(e[1]-l[1])<50:
                                    weiter=False
                            k+=1
                        if weiter==True:
                            index=position_zu_Index(e[0],e[1],genau)
                            if index<len(punkte_bild):
                                punkte_bild[index]="R"
                                rot.append(e)
                            

    for e in rot:
        if e[0]<959 and e[1]<719:
            bild[e[1]][e[0]]=[0,0,255]
            bild[e[1]+1][e[0]]=[0,0,255]
            bild[e[1]][e[0]+1]=[0,0,255]
            bild[e[1]+1][e[0]+1]=[0,0,255]

    return punkte_bild

def linie(a,b,genau):
    dx=b[0]-a[0]
    dy=b[1]-a[1]

    schritt=max(abs(dx//(genau//3)),abs(dy//(genau//3)))
    if schritt==0:
        schritt=1

    sx=dx/schritt
    sy=dy/schritt

    l=[]
    z=0
    while z<=schritt:
        x=round((a[0]+z*sx)/genau)*genau-1
        y=round((a[1]+z*sy)/genau)*genau-1
        if (x,y) not in l:
            l.append((x,y))
        z+=1

    return l

def hindernis(rot_1,genau,ziel,punkte_bild):
    rot=[rot_1]
    grün=[]
    rot_angeschaut=[]
    vorher=0
    while len(rot)>len(rot_angeschaut):
        k=0 
        vorher=len(rot_angeschaut)
        for e in rot:
            if k>=vorher:
                rot_angeschaut.append(e)
                if e[0]>=19 and e[0]<940 and e[1]>=19 and e[1]<700:
                    if e[0]+genau>=19 and e[0]+genau<940 and e[1]>=19 and e[1]<700:
                        if punkte_bild[position_zu_Index(e[0]+genau,e[1],genau)]=="R":
                            if (e[0]+genau,e[1]) not in rot:
                                rot.append((e[0]+genau,e[1]))
                        if punkte_bild[position_zu_Index(e[0]+genau,e[1],genau)]=="0":
                            if (e[0]+genau,e[1]) not in grün:
                                grün.append((e[0]+genau,e[1]))
                    if e[0]-genau>=19 and e[0]-genau<940 and e[1]>=19 and e[1]<700:
                        if punkte_bild[position_zu_Index(e[0]-genau,e[1],genau)]=="R":
                            if (e[0]-genau,e[1]) not in rot:
                                rot.append((e[0]-genau,e[1]))
                        if punkte_bild[position_zu_Index(e[0]-genau,e[1],genau)]=="0":
                            if (e[0]-genau,e[1]) not in grün:
                                grün.append((e[0]-genau,e[1]))
                    if e[0]>=19 and e[0]<940 and e[1]+genau>=19 and e[1]+genau<700:
                        if punkte_bild[position_zu_Index(e[0],e[1]+genau,genau)]=="R":
                            if (e[0],e[1]+genau) not in rot:
                                rot.append((e[0],e[1]+genau))
                        if punkte_bild[position_zu_Index(e[0],e[1]+genau,genau)]=="0":
                            if (e[0],e[1]+genau) not in grün:
                                grün.append((e[0],e[1]+genau))
                    if e[0]>=19 and e[0]<940 and e[1]-genau>=19 and e[1]-genau<700:
                        if punkte_bild[position_zu_Index(e[0],e[1]-genau,genau)]=="R":
                            if (e[0],e[1]-genau) not in rot:
                                rot.append((e[0],e[1]-genau))
                        if punkte_bild[position_zu_Index(e[0],e[1]-genau,genau)]=="0":
                            if (e[0],e[1]-genau) not in grün:
                                grün.append((e[0],e[1]-genau))
            k+=1

    for e in grün:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[0,255,0]
            frame[e[1]+1][e[0]]=[0,255,0]
            frame[e[1]][e[0]+1]=[0,255,0]
            frame[e[1]+1][e[0]+1]=[0,255,0]
    
    d_zu_anfang=[]
    for e in grün:
        d_zu_anfang.append(math.sqrt(((e[0]-rot_1[0])**2)+((e[1]-rot_1[1])**2)))
    md_anfang=min(d_zu_anfang)
    i_md_anfang=int(d_zu_anfang.index(md_anfang))

    start=grün[i_md_anfang]
    fahrt=[start]

    rechts=True
    richtung=(0,0)
    gut1=False
    gut2=False
    gut3=False
    gut4=False
    gut5=False
    nicht=False

    urz=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
    while gut5==False:
        start=fahrt[len(fahrt)-1]
        pos=[]
        for e in urz:
            if (start[0]+e[0]*genau,start[1]+e[1]*genau) in grün:
                pos.append((start[0]+e[0]*genau,start[1]+e[1]*genau))
        if len(pos)==0:
            return []
        if richtung==(0,0):
            nicht=True
            fahrt.append(pos[0])
            richtung=((fahrt[1][0]-fahrt[0][0])/genau,(fahrt[1][1]-fahrt[0][1])/genau)
        else:
            nicht=False

        if richtung[0]==0 or richtung[1]==0:
            pru=(richtung[1],richtung[0])
        else:
            pru=(-richtung[0],richtung[1])
    
        if (fahrt[0][0]+pru[0]*genau,fahrt[0][1]+pru[1]*genau) in rot or (fahrt[1][0]+pru[0]*genau,fahrt[1][1]+pru[1]*genau) in rot:
            r2=pru
            if (fahrt[0][0]-pru[0]*genau,fahrt[0][1]-pru[1]*genau) not in rot and (fahrt[1][0]-pru[0]*genau,fahrt[1][1]-pru[1]*genau) not in rot:
                if gut4==True:
                    gut5=True
                if gut3==True:
                    gut4=True
                if gut2==True:
                    gut3=True
                if gut1==True:
                    gut2=True
                gut1=True
            else:
                gut1=False
                gut2=False
                gut3=False
                gut4=False
        elif (fahrt[0][0]-pru[0]*genau,fahrt[0][1]-pru[1]*genau) in rot or (fahrt[1][0]-pru[0]*genau,fahrt[1][1]-pru[1]*genau) in rot:
            if gut4==True:
                gut5=True
            if gut3==True:
                gut4=True
            if gut2==True:
                gut3=True
            if gut1==True:
                gut2=True
            gut1=True
            r2=(-pru[0],-pru[1])
        if gut1==True:
            if int(urz.index(r2))-int(urz.index(richtung)) in [2,-6]:
                rechts=True
            else:
                rechts=False

              
        if gut5==False and nicht==False:
            if gut4==False:
                fahrt=[fahrt[len(fahrt)-1]]
            m=[]
            letzt=fahrt[len(fahrt)-1]
            r1=int(urz.index(richtung))
            for i in range(0,5):
                if r1+2-i<8 and r1+2-i>=0:
                    an=r1+2-i
                if r1+2-i>=8:
                    an=((r1+2-i)%7)-1
                if r1+2-i<0:
                    an=7+(r1+2-i)+1
                kand=(letzt[0]+urz[an][0]*genau,letzt[1]+urz[an][1]*genau)
                if kand in grün:
                    m.append(urz[an])
            if len(m)==0:
                m=[]
                r1=int(urz.index(richtung))
                for i in range(0,8):
                    if r1+2-i<8 and r1+2-i>=0:
                        an=r1+2-i
                    if r1+2-i>=8:
                        an=((r1+2-i)%7)-1
                    if r1+2-i<0:
                        an=7+(r1+2-i)+1
                    kand=(letzt[0]+urz[an][0]*genau,letzt[1]+urz[an][1]*genau)
                    if kand in grün:
                        m.append(urz[an])
            if rechts==True:
                for e in m:
                    letzt=fahrt[len(fahrt)-1]
                    kand=(letzt[0]+e[0]*genau,letzt[1]+e[1]*genau)
                    if kand in grün:
                        fahrt.append(kand)
                        richtung=e
                        break
            if rechts==False:
                for e in reversed(m):
                    letzt=fahrt[len(fahrt)-1]
                    kand=(letzt[0]+e[0]*genau,letzt[1]+e[1]*genau)
                    if kand in grün:
                        fahrt.append(kand)
                        richtung=e
                        break
    start=fahrt[0]
    
    dreh=False
    geschlossen=False
    kontrolle=False
    sta=False
    while (True):
        angehängt=False
        m=[]
        r1=int(urz.index(richtung))
        for i in range(0,5):
            if r1+2-i<8 and r1+2-i>=0:
                an=r1+2-i
            if r1+2-i>=8:
                an=((r1+2-i)%7)-1
            if r1+2-i<0:
                an=7+(r1+2-i)+1
            m.append(urz[an])
        if dreh==True:
            kontrolle=True
            dreh=False
            m=[]
            r1=int(urz.index(richtung))
            for i in range(0,8):
                if r1+2-i<8 and r1+2-i>=0:
                    an=r1+2-i
                if r1+2-i>=8:
                    an=((r1+2-i)%7)-1
                if r1+2-i<0:
                    an=7+(r1+2-i)+1
                m.append(urz[an])
            lenletzt=len(fahrt)
        
        if rechts==True:
            for e in m:
                letzt=fahrt[len(fahrt)-1]
                kand=(letzt[0]+e[0]*genau,letzt[1]+e[1]*genau)
                if kontrolle==False:
                    if kand==start:
                        sta=True
                        geschlossen=True
                        break
                if kand in grün:
                    anz=fahrt.count(kand)
                    if anz<2 or kontrolle==True:
                        richtung=e
                        angehängt=True
                        if kontrolle==True:
                            if kand not in fahrt:
                                kontrolle=False
                        fahrt.append(kand)
                    break
        else:
            for e in reversed(m):
                letzt=fahrt[len(fahrt)-1]
                kand=(letzt[0]+e[0]*genau,letzt[1]+e[1]*genau)
                if kontrolle==False:
                    if kand==start:
                        sta=True
                        geschlossen=True
                        break
                if kand in grün:
                    anz=fahrt.count(kand)
                    if anz<2 or kontrolle==True:
                        richtung=e
                        angehängt=True
                        if kontrolle==True:
                            if kand not in fahrt:
                                kontrolle=False
                        fahrt.append(kand)
                    break
            
        if angehängt==False:
            if kontrolle==False and sta==False:
                dreh=True
            else:
                break
        if kontrolle==True:
            if fahrt[len(fahrt)-1]==start:
                while len(fahrt)>lenletzt:
                    fahrt.pop(lenletzt)
                break

    if geschlossen==False:
        erst=False
        sta=False
        if rechts==True:
            rechts=False
        else:
            rechts=True
        fahrt.reverse()
        for e in urz:
            if (start[0]+e[0]*genau,start[1]+e[1]*genau) in grün and erst==False:
                if (start[0]+e[0]*genau,start[1]+e[1]*genau) not in fahrt:
                    fahrt.append((start[0]+e[0]*genau,start[1]+e[1]*genau))
                    richtung=e
                    erst=True
        dreh=False
        kontrolle=False
        while (True):
            angehängt=False
            m=[]
            r1=int(urz.index(richtung))
            for i in range(0,5):
                if r1+2-i<8 and r1+2-i>=0:
                    an=r1+2-i
                if r1+2-i>=8:
                    an=((r1+2-i)%7)-1
                if r1+2-i<0:
                    an=7+(r1+2-i)+1
                m.append(urz[an])
            if dreh==True:
                kontrolle=True
                dreh=False
                m=[]
                r1=int(urz.index(richtung))
                for i in range(0,8):
                    if r1+2-i<8 and r1+2-i>=0:
                        an=r1+2-i
                    if r1+2-i>=8:
                        an=((r1+2-i)%7)-1
                    if r1+2-i<0:
                        an=7+(r1+2-i)+1
                    m.append(urz[an])
                lenletzt=len(fahrt)
            
            if rechts==True:
                for e in m:
                    letzt=fahrt[len(fahrt)-1]
                    kand=(letzt[0]+e[0]*genau,letzt[1]+e[1]*genau)
                    if kontrolle==False:
                        if kand==start:
                            sta=True
                            break
                    if kand in grün:
                        anz=fahrt.count(kand)
                        if anz<2 or kontrolle==True:
                            richtung=e
                            angehängt=True
                            if kontrolle==True:
                                if kand not in fahrt:
                                    kontrolle=False
                            fahrt.append(kand)
                        break
            else:
                for e in reversed(m):
                    letzt=fahrt[len(fahrt)-1]
                    kand=(letzt[0]+e[0]*genau,letzt[1]+e[1]*genau)
                    if kontrolle==False:
                        if kand==start:
                            sta=True
                            break
                    if kand in grün:
                        anz=fahrt.count(kand)
                        if anz<2 or kontrolle==True:
                            richtung=e
                            angehängt=True
                            if kontrolle==True:
                                if kand not in fahrt:
                                    kontrolle=False
                            fahrt.append(kand)
                        break
                
            if angehängt==False:
                if kontrolle==False and sta==False:
                    dreh=True
                else:
                    break
            if kontrolle==True:
                if fahrt[len(fahrt)-1]==start:
                    while len(fahrt)>lenletzt:
                        fahrt.pop(lenletzt)
                    break


    rund=fahrt



    d_zum_ziel=[]
    for e in rund:
        d_zum_ziel.append(math.sqrt(((e[0]-ziel[0])**2)+((e[1]-ziel[1])**2)))
    md=min(d_zum_ziel)
    i_md=int(d_zum_ziel.index(md))

    d_zu_anf=[]
    for e in rund:
        d_zu_anf.append(math.sqrt(((e[0]-rot_1[0])**2)+((e[1]-rot_1[1])**2)))
    md_anf=min(d_zu_anf)
    i_md_anf=int(d_zu_anf.index(md_anf))


    out=[]

    if geschlossen==True:
        if abs(i_md-i_md_anf)<len(rund)/2:
            k=0
            if i_md_anf<i_md:
                korr=1
            else:
                korr=-1
            while k<=abs(i_md_anf-i_md):
                if i_md_anf+(k*korr)>=0 and i_md_anf+(k*korr)<len(rund):
                    out.append(rund[i_md_anf+(k*korr)])
                k+=1

        else:
            if i_md>i_md_anf:
                k=i_md_anf
                while k>=0:
                    out.append(rund[k])
                    k-=1
                k=len(rund)-1
                while k>=i_md:
                    out.append(rund[k])
                    k-=1
            else:
                k=i_md_anf
                while k<len(rund):
                    out.append(rund[k])
                    k+=1
                k=0
                while k<=i_md:
                    out.append(rund[k])
                    k+=1
    else:
        k=0
        if i_md_anf<i_md:
            korr=1
        else:
            korr=-1
        while k<=abs(i_md_anf-i_md):
            if i_md_anf+(k*korr)>=0 and i_md_anf+(k*korr)<len(rund):
                out.append(rund[i_md_anf+(k*korr)])
            k+=1

    return out
                    


def weg(punkte_bild,s,z,genau,bild):
    s_aktuell=s
    weg_1=[]
    schritt_1=False
    wieder=0
    nicht_gefunden=False
    while schritt_1==False:
        rot=False
        line=linie(s_aktuell,z,genau)
        
        for e in line:
            if rot==False:
                schritt_1=True
                if punkte_bild[position_zu_Index(e[0],e[1],genau)]=="0":
                    weg_1.append(e)
                if punkte_bild[position_zu_Index(e[0],e[1],genau)]=="R":
                    rot=True
                    schritt_1=False
                    rot_1=index_zu_position(position_zu_Index(e[0],e[1],genau),genau)
                    gross=hindernis(rot_1,genau,z,punkte_bild)

                    for o in gross:
                        weg_1.append(o)
                    s_aktuell=weg_1[len(weg_1)-1]
                    wieder+=1
                if wieder>=10:# Auf wie viele Hindernisse maximal treffen darf (damit abgebrochen wird abbricht, wenn Ziel nicht erreichbar ist)
                    nicht_gefunden=True
                    break


    start=weg_1[0]
    weg_2=[]
    weg_2.append(start)
    while weg_1[len(weg_1)-1] not in weg_2:
        kurz=False
        k=len(weg_1)-1
        while kurz==False:
            kurz=True
            r=0
            for e in linie(start,weg_1[k],genau):
                if punkte_bild[position_zu_Index(e[0],e[1],genau)]=="R":
                    r+=1
                if r>1:
                    kurz=False
            k-=1
        u=0
        for e in linie(weg_2[len(weg_2)-1],weg_1[k+1],genau):
            if e not in weg_2 and u<5:# bestimmt in wie grossen Schritten geschaut wird, der korrigierte Weg aufgebaut wird
                weg_2.append(e)
                u+=1
        start=weg_2[len(weg_2)-1]


    for e in weg_2:
        if e[0]<959 and e[1]<719:
            bild[e[1]][e[0]]=[0,255,255]
            bild[e[1]+1][e[0]]=[0,255,255]
            bild[e[1]][e[0]+1]=[0,255,255]
            bild[e[1]+1][e[0]+1]=[0,255,255]
   
    return (weg_2,nicht_gefunden)



def thymio(last,rot,genau_t,frame,hell,durchlauf,schritt_track):
    last=track(frame,rot,last,genau_t,hell,schritt_track,durchlauf)
    l1=last[0]

    l2=last[1]

    dx=l2[0]-l1[0]
    dy=l2[1]-l1[1]

    winkel=200 
   
    if dx==0 and dy>0:
        winkel=0
    if dx>0 and dy>0:
        winkel=math.atan(dx/dy)
    if dx>0 and dy==0:
        winkel=math.pi/2
    if dx>0 and dy<0:
        winkel=math.pi - math.atan(dx/abs(dy))
    if dx==0 and dy<0:
        winkel=math.pi
    if dx<0 and dy<0:
        winkel=math.pi + math.atan(abs(dx)/abs(dy))
    if dx<0 and dy==0:
        winkel=(3/2)*math.pi
    if dx<0 and dy>0:
        winkel=2*math.pi - math.atan(abs(dx)/dy)


    return (last,winkel)

def winkel(dx,dy):
    if dx==0 and dy>0:
        w_z=0
    if dx>0 and dy>0:
        w_z=math.atan(dx/dy)
    if dx>0 and dy==0:
        w_z=math.pi/2
    if dx>0 and dy<0:
        w_z=math.pi - math.atan(dx/abs(dy))
    if dx==0 and dy<0:
        w_z=math.pi
    if dx<0 and dy<0:
        w_z=math.pi + math.atan(abs(dx)/abs(dy))
    if dx<0 and dy==0:
        w_z=(3/2)*math.pi
    if dx<0 and dy>0:
        w_z=2*math.pi - math.atan(abs(dx)/dy)

    return w_z

def verfolgen(pos_t,w_t,pos_z,r_thymio): 

    dx=pos_z[0]-pos_t[0]
    dy=pos_z[1]-pos_t[1]

    w_z=winkel(dx,dy)

    w_korrektur = w_z - w_t
 

    if abs(w_korrektur)>=math.pi:
            if w_korrektur>0:
                w_korrektur=-w_korrektur
                korre=-1
            else:
                korre=1
            if w_korrektur<0:
                k=float(w_korrektur)
                w_korrektur=(6.28+k)*korre


    
    if w_korrektur!=0:
        radius=math.sqrt(dx**2+dy**2)/(2*math.cos((math.pi/2)-abs(w_korrektur)))
        s_lang=(radius+r_thymio)
        s_kurz=(radius-r_thymio)
        if s_kurz==0:
            s_kurz=0.001
        verhältnis=s_lang/s_kurz
    else:
        verhältnis=1
       
    korr=0
    if abs(w_korrektur)>math.pi/2:
        korr=1
    if int(500/verhältnis)-korr*int(((abs((w_korrektur))-(math.pi/2))/(math.pi/2))*1000)>=-500:
            kurz=int(500/verhältnis)-korr*int(((abs((w_korrektur))-(math.pi/2))/(math.pi/2))*1000)
    else:
        kurz=-500

    if w_korrektur>=0:
        th[id]["motor.left.target"]=kurz
        th[id]["motor.right.target"]=500


    if w_korrektur<0:
        th[id]["motor.left.target"]=500
        th[id]["motor.right.target"]=kurz



        
def weg_folgen(last0,w_thymio,punkte,rot,genau_t,r_thymio,hell,durchlauf,schritt_track):
    last=last0[0]
    l=last0[1]
    w_t=w_thymio
    k=0
    while k<=len(punkte)-1:
        nähe=100
        if k<14:
            nähe=90
        if k==len(punkte)-1:
            nähe=70
        while math.sqrt((last[0]-punkte[k][0])**2+(last[1]-punkte[k][1])**2)>nähe:
            if math.sqrt((last0[0][0]-last0[1][0])**2+(last0[0][1]-last0[1][1])**2)>80:
                th[id]["motor.left.target"]=0
                th[id]["motor.right.target"]=0
            else:
                verfolgen(last,w_t,punkte[k],r_thymio)
            ret, frame1 = cap.read()

            out=thymio(last0,rot,genau_t,frame1,hell,durchlauf,schritt_track)
            last0=out[0]
            w_t=out[1]
            last=last0[0]

            viereck(last0[0][0],last0[0][1],frame1)
            viereck(last0[1][0],last0[1][1],frame1)

            for e in punkte:
                if e[0]<959 and e[1]<719:
                    frame1[e[1]][e[0]]=[0,255,255]
                    frame1[e[1]+1][e[0]]=[0,255,255]
                    frame1[e[1]][e[0]+1]=[0,255,255]
                    frame1[e[1]+1][e[0]+1]=[0,255,255]
            e=punkte[k]
            if e[0]<959 and e[1]<719:
                frame1[e[1]][e[0]]=[0,0,255]
                frame1[e[1]+1][e[0]]=[0,0,255]
                frame1[e[1]][e[0]+1]=[0,0,255]
                frame1[e[1]+1][e[0]+1]=[0,0,255]

            cv.imshow('Hit ESC to go on',frame1)
            if cv.waitKey(1)& 0xFF == 27:
                cv.destroyAllWindows()
                break
                
        k+=1
    th[id]["motor.left.target"]=0
    th[id]["motor.right.target"]=0


def Mittelpunkte(frame,color,last,genau_t):
    out=[]
    index_l=0
    for l in last:
        stufe=0
        kand=[]
        angehängt=False
        while stufe*genau_t<960 and angehängt==False:
            for x in range(l[0]-stufe*genau_t,l[0]+stufe*genau_t+1,genau_t):
                kand.append([x,l[1]+stufe*genau_t])
                kand.append([x,l[1]-stufe*genau_t])
            for y in range(l[1]-stufe*genau_t,l[1]+stufe*genau_t+1, genau_t):
                kand.append([l[0]+stufe*genau_t,y])
                kand.append([l[0]-stufe*genau_t,y])


            for e in kand:
                if e[0]<960 and e[0]>=0 and e[1]<720 and e[1]>=0:
                    ef=Farbe(frame,e[0],e[1])
                    if int(ef[2])>int(ef[0])+color and int(ef[2])>int(ef[1])+color and angehängt==False:
                        if len(out)>0:
                            kontrolle=True
                            for o in out:
                                if math.sqrt((o[0]-e[0])**2+(o[1]-e[1])**2)<20:
                                    kontrolle=False
                            if kontrolle==True:
                                out.append(e)
                                angehängt=True
                        else:
                            out.append(e)
                            angehängt=True
        

            kand=[]
            stufe+=1
        
        if len(out)<index_l+1:
            out.append(last[index_l])
        index_l+=1

    if len(out)>0:
        return out
    else:
        return last


def Form(frame,hell,schritt,punkt,durchlauf):
    weis=[]
    for x in range(punkt[0]-60,punkt[0]+60,schritt):
        x=round(x/schritt)*schritt
        for y in range(punkt[1]-60,punkt[1]+60,schritt):
            y=round(y/schritt)*schritt
            if x<960 and x>=0 and y<720 and y>=0:
                farb=Farbe(frame,x,y)
                if int(farb[0])+int(farb[1])+int(farb[2])>hell:
                    weis.append((x,y))

    

    rundherum=[]
    for e in weis:
        for x1 in range(e[0]-schritt,e[0]+schritt+1,schritt):
            for y1 in range(e[1]-schritt,e[1]+schritt+1,schritt):
                if (x1,y1) not in weis:
                    if (x1,y1) not in rundherum:
                        if x1<960 and x1>=0 and y1<720 and y1>=0:
                            rundherum.append((x1,y1))



    form=[]
    form_d=[]
    for a in range(0,628,53):
        a/=100
        weiss=False
        angehängt=False
        for d in range(0,50,schritt):
            if angehängt==False:
                x2=round((punkt[0]+math.cos(a)*d)/schritt)*schritt
                y2=round((punkt[1]+math.sin(a)*d)/schritt)*schritt
                if (x2,y2) in weis:
                    weiss=True
                if (x2,y2) in rundherum and weiss==True:
                    form.append((x2,y2))
                    form_d.append(d)
                    angehängt=True

    i=0
    eins=[]
    while i<len(form_d):
        wert=form_d[i]
        if wert>=22:# Abstand, ab als wann als Ausschlag gilt
            wert=1
            eins.append(i)
        else:
            wert=0
        i+=1
    out=0
    if len(eins)==0:
        return "x"
    if len(eins)<12:
        out+=1
        unterst=min(eins)
        i=0
        while i<len(eins):
            if unterst+i not in eins:
                if unterst!=0:
                    if out<2-durchlauf:
                        out+=1
                else:
                    if 12+maximum-i not in eins:
                        if out<2-durchlauf:
                            out+=1
            else:
                maximum=unterst+i
            i+=1
    return out



def track(frame,color,last,genau_t,hell,schritt,durchlauf):
    out=[]
    mitten=Mittelpunkte(frame,color,last,genau_t)
    if durchlauf>0:
        ind=0
        while math.sqrt((mitten[0][0]-mitten[1][0])**2+(mitten[0][1]-mitten[1][1])**2)>80 and ind<=1:
            th[id]["motor.left.target"]=0
            th[id]["motor.right.target"]=0
            last=[mitten[ind],mitten[ind]]
            mitten=Mittelpunkte(frame,color,last,genau_t)
            ind+=1

    last=mitten
    for e in last:
        out.append(e)
    


    for e in mitten:
        index=Form(frame,hell,schritt,e,durchlauf)
        viereck(e[0],e[1],frame)
        if index=="x":
            return last
        out[index]=e
    return out


def dijkstra(punkte_bild,start,ziel,frame,genau):
    z=False
    angeschaut=[]
    neu=[[(10*(start[0]//10)-1,10*(start[1]//10)-1),start]]
    alle=[start]
    while True:
        neu1=[]
        for e in neu:
            angeschaut.append(e)
            for x in range(e[0][0]-genau,e[0][0]+genau+1,genau):
                for y in range(e[0][1]-genau,e[0][1]+genau+1,genau):
                    if (x,y) not in alle:
                        if x<959 and x>0 and y<719 and y>0:
                            if punkte_bild[position_zu_Index(x,y,genau)]!="R":
                                alle.append((x,y))
                                neu1.append([(x,y),e[0]])
                                if abs(x-ziel[0])<10 and abs(y-ziel[1])<10:
                                    angeschaut.append([(x,y),e[0]])
                                    ziel=(x,y)
                                    z=True
            if z==True:
                break
        if z==True:
            break
        if len(neu1)==0:
            break
        neu=[]
        for e in neu1:
            neu.append(e)
    if z==False:
        for e in alle:
            if e[0]<959 and e[1]<719:
                frame[e[1]][e[0]]=[255,255,0]
                frame[e[1]+1][e[0]]=[255,255,0]
                frame[e[1]][e[0]+1]=[255,255,0]
                frame[e[1]+1][e[0]+1]=[255,255,0]
        return ([],True)
    else:
        weg=[ziel]
        while start not in weg:
            angehängt=False
            for e in angeschaut:
                if angehängt==False:
                    if e[0]==weg[len(weg)-1]:
                        weg.append(e[1])
                        angehängt=True
    for e in alle:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[255,255,0]
            frame[e[1]+1][e[0]]=[255,255,0]
            frame[e[1]][e[0]+1]=[255,255,0]
            frame[e[1]+1][e[0]+1]=[255,255,0]


    weg_1=weg
    start=weg_1[1]
    weg_2=[]
    weg_2.append(start)
    while weg_1[len(weg_1)-2] not in weg_2:
        kurz=False
        k=len(weg_1)-2
        while kurz==False:
            kurz=True
            r=0
            if k>=0:
                for e in linie(start,weg_1[k],genau):
                    if punkte_bild[position_zu_Index(e[0],e[1],genau)]=="R":
                        r+=1
                    if r>1:
                        kurz=False
            k-=1
        u=0
        for e in linie(weg_2[len(weg_2)-1],weg_1[k+1],genau):
            if e not in weg_2 and u<5:# bestimmt in wie grossen Schritten geschaut wird, der korrigierte Weg aufgebaut wird
                weg_2.append(e)
                u+=1
        start=weg_2[len(weg_2)-1]

    for e in weg_2:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[0,255,255]
            frame[e[1]+1][e[0]]=[0,255,255]
            frame[e[1]][e[0]+1]=[0,255,255]
            frame[e[1]+1][e[0]+1]=[0,255,255]

            

    weg_2.reverse()
    return(weg_2,False)


def Astar(punkte_bild,start,ziel,frame,genau):
    z=False
    angeschaut=[]
    neu=[[(abs(start[0]-ziel[0])+abs(start[1]-ziel[1])),(10*(start[0]//10)-1,10*(start[1]//10)-1),start]]
    alle=[]
    while len(neu)>0:
        neu.sort(key=lambda x: x[0])
        e = neu[0]
        angeschaut.append(e)
        for x in range(e[1][0]-genau,e[1][0]+genau+1,genau):
            for y in range(e[1][1]-genau,e[1][1]+genau+1,genau):
                if (x,y) not in alle:
                    if x<959 and x>0 and y<719 and y>0:
                        if punkte_bild[position_zu_Index(x,y,genau)]!="R":
                            alle.append((x,y))
                            neu.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((e[1][0]-x)**2+(e[1][1]-y)**2)+abs(ziel[0]-x)+abs(ziel[1]-y),(x,y),e[1]])
                            if abs(x-ziel[0])<10 and abs(y-ziel[1])<10:
                                angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((e[1][0]-x)**2+(e[1][1]-y)**2)+abs(ziel[0]-x)+abs(ziel[1]-y),(x,y),e[1]])
                                ziel=(x,y)
                                z=True

        
        if z==True:
            break
        neu.pop(0)

    if z==False:
        for e in alle:
            if e[0]<959 and e[1]<719:
                frame[e[1]][e[0]]=[255,255,0]
                frame[e[1]+1][e[0]]=[255,255,0]
                frame[e[1]][e[0]+1]=[255,255,0]
                frame[e[1]+1][e[0]+1]=[255,255,0]
        return ([],True)
    else:
        weg=[ziel]
        while start not in weg:
            angehängt=False
            for e in angeschaut:
                if angehängt==False:
                    if e[1]==weg[len(weg)-1]:
                        weg.append(e[2])
                        angehängt=True

    for e in alle:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[255,255,0]
            frame[e[1]+1][e[0]]=[255,255,0]
            frame[e[1]][e[0]+1]=[255,255,0]
            frame[e[1]+1][e[0]+1]=[255,255,0]

    weg_1=weg
    start=weg_1[1]
    weg_2=[]
    weg_2.append(start)
    while weg_1[len(weg_1)-2] not in weg_2:
        kurz=False
        k=len(weg_1)-2
        while kurz==False:
            kurz=True
            r=0
            if k>=0:
                for e in linie(start,weg_1[k],genau):
                    if punkte_bild[position_zu_Index(e[0],e[1],genau)]=="R":
                        r+=1
                    if r>1:
                        kurz=False
            k-=1
        u=0
        for e in linie(weg_2[len(weg_2)-1],weg_1[k+1],genau):
            if e not in weg_2 and u<5:# bestimmt in wie grossen Schritten geschaut wird, der korrigierte Weg aufgebaut wird
                weg_2.append(e)
                u+=1
        start=weg_2[len(weg_2)-1]

    for e in weg_2:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[0,255,255]
            frame[e[1]+1][e[0]]=[0,255,255]
            frame[e[1]][e[0]+1]=[0,255,255]
            frame[e[1]+1][e[0]+1]=[0,255,255]

    

            

    weg_2.reverse()
    return(weg_2,False)

def jps(punkte_bild,start,ziel,frame,genau):

    rote=[]
    q=0
    for e in punkte_bild:
        if e =="R":
            rote.append(index_zu_position(q,genau))
        q+=1

    sprungpunkte=[]
    sprungpunkte.append((10*(ziel[0]//10)-1,10*(ziel[1]//10)-1))
    for e in rote:
        oben=False
        rechts=False
        unten=False
        links=False
        if (e[0],e[1]-genau) in rote:
            oben=True
        if (e[0],e[1]+genau) in rote:
            unten=True
        if (e[0]+genau,e[1]) in rote:
            rechts=True
        if (e[0]-genau,e[1]) in rote:
            links=True

        if links==False and oben==False:
            sprungpunkte.append((e[0]-genau,e[1]-genau))
        if links==False and unten==False:
            sprungpunkte.append((e[0]-genau,e[1]+genau))
        if rechts==False and oben==False:
            sprungpunkte.append((e[0]+genau,e[1]-genau))
        if rechts==False and unten==False:
            sprungpunkte.append((e[0]+genau,e[1]+genau))

    z=False
    angeschaut=[]
    neu=[[(abs(start[0]-ziel[0])+abs(start[1]-ziel[1])),(10*(start[0]//10)-1,10*(start[1]//10)-1),start]]
    alle=[]
    while len(neu)>0:
        neu1=[]
        neu.sort(key=lambda x: x[0])
        e = neu[0]
        angeschaut.append(e)

        #nach oben, unten, links, rechts
        y=0
        while e[1][1]+y>10:
            x1=e[1][0]
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y-=genau
        if z==True:
            break

        y=0
        while e[1][1]+y<709:
            x1=e[1][0]
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y+=genau
        if z==True:
            break

        x=0
        while e[1][0]+x>10:
            x1=e[1][0]+x
            y1=e[1][1]
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            x-=genau
        if z==True:
            break

        x=0
        while e[1][0]+x<949:
            x1=e[1][0]+x
            y1=e[1][1]
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            x+=genau
        if z==True:
            break

        #in diagonale Richtungen

        x=0
        y=0
        while e[1][0]+x>10 and e[1][1]+y>10:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y>o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x>o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y-=genau
            x-=genau
        if z==True:
            break

        x=0
        y=0
        while e[1][0]+x<949 and e[1][1]+y>10:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y>o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x<o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y-=genau
            x+=genau
        if z==True:
            break

        x=0
        y=0
        while e[1][0]+x<949 and e[1][1]+y<709:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y<o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x<o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y+=genau
            x+=genau
        if z==True:
            break

        x=0
        y=0
        while e[1][0]+x>10 and e[1][1]+y<709:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y<o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x>o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y+=genau
            x-=genau
        if z==True:
            break

        neu.pop(0)
        for t in neu1:
            neu.append(t)
    if z==False:
        for e in alle:
            if e[0]<959 and e[1]<719:
                frame[e[1]][e[0]]=[255,255,0]
                frame[e[1]+1][e[0]]=[255,255,0]
                frame[e[1]][e[0]+1]=[255,255,0]
                frame[e[1]+1][e[0]+1]=[255,255,0]
        return ([],True)
    else:
        weg=[ziel]
        while start not in weg:
            angehängt=False
            for e in angeschaut:
                if angehängt==False:
                    if e[1]==weg[len(weg)-1]:
                        weg.append(e[2])
                        angehängt=True
        
    for e in alle:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[255,255,0]
            frame[e[1]+1][e[0]]=[255,255,0]
            frame[e[1]][e[0]+1]=[255,255,0]
            frame[e[1]+1][e[0]+1]=[255,255,0]

    for e in linie(start,weg[0],genau):
        if e not in weg:
            weg.insert(0,e)

    weg_1=weg
    start=weg_1[1]
    weg_2=[]
    weg_2.append(start)
    korr=0
    zeit1=time.perf_counter()
    while weg_1[len(weg_1)-2] not in weg_2:
        kurz=False
        k=len(weg_1)-2
        while kurz==False:
            kurz=True
            r=0
            if k>=0:
                for e in linie(start,weg_1[k],genau):
                    if punkte_bild[position_zu_Index(e[0],e[1],genau)]=="R":
                        r+=1
                        zeit2=time.perf_counter()
                        if zeit2-zeit1>0.2:
                            korr+=1
                            zeit1=time.perf_counter()
                    if r>1+korr:
                        kurz=False
            k-=1
        u=0
        for e in linie(weg_2[len(weg_2)-1],weg_1[k+1],genau):
            if e not in weg_2 and u<5:# bestimmt in wie grossen Schritten geschaut wird, der korrigierte Weg aufgebaut wird
                weg_2.append(e)
                u+=1
        start=weg_2[len(weg_2)-1]
    for e in weg_2:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[0,255,255]
            frame[e[1]+1][e[0]]=[0,255,255]
            frame[e[1]][e[0]+1]=[0,255,255]
            frame[e[1]+1][e[0]+1]=[0,255,255]

    

            

    weg_2.reverse()
    return(weg_2,False)

def jps_korrekt(punkte_bild,start,ziel,frame,genau):

    rote=[]
    q=0
    for e in punkte_bild:
        if e =="R":
            rote.append(index_zu_position(q,genau))
        q+=1

    sprungpunkte=[]
    sprungpunkte.append((10*(ziel[0]//10)-1,10*(ziel[1]//10)-1))
    for e in rote:
        oben=False
        rechts=False
        unten=False
        links=False
        if (e[0],e[1]-genau) in rote:
            oben=True
        if (e[0],e[1]+genau) in rote:
            unten=True
        if (e[0]+genau,e[1]) in rote:
            rechts=True
        if (e[0]-genau,e[1]) in rote:
            links=True

        if links==False and oben==False:
            sprungpunkte.append((e[0]-genau,e[1]-genau))
        if links==False and unten==False:
            sprungpunkte.append((e[0]-genau,e[1]+genau))
        if rechts==False and oben==False:
            sprungpunkte.append((e[0]+genau,e[1]-genau))
        if rechts==False and unten==False:
            sprungpunkte.append((e[0]+genau,e[1]+genau))

    z=False
    angeschaut=[]
    neu=[[(abs(start[0]-ziel[0])+abs(start[1]-ziel[1])),(10*(start[0]//10)-1,10*(start[1]//10)-1),start]]
    alle=[]
    while len(neu)>0:
        neu1=[]
        neu.sort(key=lambda x: x[0])
        e = neu[0]
        angeschaut.append(e)

        #nach oben, unten, links, rechts
        y=0
        while e[1][1]+y>10:
            x1=e[1][0]
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y-=genau
        if z==True:
            break

        y=0
        while e[1][1]+y<709:
            x1=e[1][0]
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y+=genau
        if z==True:
            break

        x=0
        while e[1][0]+x>10:
            x1=e[1][0]+x
            y1=e[1][1]
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            x-=genau
        if z==True:
            break

        x=0
        while e[1][0]+x<949:
            x1=e[1][0]+x
            y1=e[1][1]
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            x+=genau
        if z==True:
            break

        #in diagonale Richtungen

        x=0
        y=0
        while e[1][0]+x>10 and e[1][1]+y>10:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y>o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x>o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y-=genau
            x-=genau
        if z==True:
            break

        x=0
        y=0
        while e[1][0]+x<949 and e[1][1]+y>10:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y>o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x<o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y-=genau
            x+=genau
        if z==True:
            break

        x=0
        y=0
        while e[1][0]+x<949 and e[1][1]+y<709:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y<o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x<o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y+=genau
            x+=genau
        if z==True:
            break

        x=0
        y=0
        while e[1][0]+x>10 and e[1][1]+y<709:
            sp=False
            for o in sprungpunkte:
                if e[1][0]+x==o[0]:
                    if e[1][1]+y<o[1]:
                        sp=True
                if e[1][1]+y==o[1]:
                    if e[1][0]+x>o[0]:
                        sp=True
            x1=e[1][0]+x
            y1=e[1][1]+y
            if position_zu_Index(x1,y1,genau)<len(punkte_bild) and position_zu_Index(x1,y1,genau)>=0:
                if punkte_bild[position_zu_Index(x1,y1,genau)]=="R":
                    break
                if (x1,y1) in sprungpunkte or sp==True:
                    if (x1,y1) not in alle:
                        alle.append((x1,y1))
                        neu1.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                        if abs(x1-ziel[0])<10 and abs(y1-ziel[1])<10:
                            angeschaut.append([e[0]-abs(ziel[0]-e[1][0])-abs(ziel[1]-e[1][1])+math.sqrt((x1-e[1][0])**2+(y1-e[1][1])**2)+abs(ziel[0]-x1)+abs(ziel[1]-y1),(x1,y1),e[1]])
                            z=True
                            ziel=(x1,y1)
                        break
            y+=genau
            x-=genau
        if z==True:
            break

        neu.pop(0)
        for t in neu1:
            neu.append(t)
    if z==False:
        for e in alle:
            if e[0]<959 and e[1]<719:
                frame[e[1]][e[0]]=[255,255,0]
                frame[e[1]+1][e[0]]=[255,255,0]
                frame[e[1]][e[0]+1]=[255,255,0]
                frame[e[1]+1][e[0]+1]=[255,255,0]
        return ([],True)
    else:
        weg=[ziel]
        while start not in weg:
            angehängt=False
            for e in angeschaut:
                if angehängt==False:
                    if e[1]==weg[len(weg)-1]:
                        weg.append(e[2])
                        angehängt=True
        
    for e in alle:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[255,255,0]
            frame[e[1]+1][e[0]]=[255,255,0]
            frame[e[1]][e[0]+1]=[255,255,0]
            frame[e[1]+1][e[0]+1]=[255,255,0]

    for e in linie(start,weg[0],genau):
        if e not in weg:
            weg.insert(0,e)

    weg_1=weg
    start=weg_1[1]
    weg_2=[]
    weg_2.append(start)
    korr=0
    zeit1=time.perf_counter()
    while weg_1[len(weg_1)-2] not in weg_2:
        kurz=False
        k=len(weg_1)-2
        while kurz==False:
            kurz=True
            r=0
            if k>=0:
                for e in linie(start,weg_1[k],genau):
                    if punkte_bild[position_zu_Index(e[0],e[1],genau)]=="R":
                        r+=1
                        zeit2=time.perf_counter()
                        if zeit2-zeit1>0.2:
                            korr+=1
                            zeit1=time.perf_counter()
                    if r>1+korr:
                        kurz=False
            k-=1
        u=0
        for e in linie(weg_2[len(weg_2)-1],weg_1[k+1],genau):
            if e not in weg_2 and u<5:# bestimmt in wie grossen Schritten geschaut wird, der korrigierte Weg aufgebaut wird
                weg_2.append(e)
                u+=1
        start=weg_2[len(weg_2)-1]
    for e in weg_2:
        if e[0]<959 and e[1]<719:
            frame[e[1]][e[0]]=[0,255,255]
            frame[e[1]+1][e[0]]=[0,255,255]
            frame[e[1]][e[0]+1]=[0,255,255]
            frame[e[1]+1][e[0]+1]=[0,255,255]

    

            

    weg_2.reverse()
    return(weg_2,False)
    


                 

rot=80# Um wie viel muss der r-Wert grösser sein, als der g- und der b-Wert um als Rot zu gelten
genau=10# Rastergenauigkeit
genau_t=5# Genauigkeit, auf welche Erkennungspunkte gesucht werden
r_thymio=50 #höher = schärfere Korrektion (beim Fahren des Thymios)
durchlauf=0 # Alle Erkennunspunkte müssen zu beginn gesucht werden
hell=650#Wie hell muss ein Pixel sein, um als Weiss zu gelten (r-,g-,b-Werte zusammen)
schritt_track=3# Wie genau müssen die Radien für die Erkennungspunkte bestimmt werden
start_abstand=60#Startwert für Mindestabstand zu den Hindernissen
        

last=[(480,360),(480,360),(480,360)]

while(True):
    ret, frame = cap.read()

    last=track(frame,rot,last,genau_t,hell,schritt_track,durchlauf)
    sc=scan(frame,genau,start_abstand,last,hell)
    
    punkte_bild=sc

    ze1=time.perf_counter()
    out_weg=weg(punkte_bild,last[0],last[2],genau,frame)
    #out_weg=dijkstra(punkte_bild,last[0],last[2],frame,genau)
    #out_weg=Astar(punkte_bild,last[0],last[2],frame,genau)
    #out_weg=jps(punkte_bild,last[0],last[2],frame,genau)
    #out_weg=jps_korrekt(punkte_bild,last[0],last[2],frame,genau)
    ze2=time.perf_counter()
    print(ze2-ze1)


    
    punkte_weg=out_weg[0]

    if out_weg[1]==True:
        if start_abstand>10:
            start_abstand-=10
            print("noch wurde kein Weg gefunden, abstand wird verringert")
        else:
            print("hier gibt es keinen Durchgang")
            break

    

    cv.imshow('Hit ESC to go on',frame)
    if cv.waitKey(1) & 0xFF == 27:
        break


last2=last[2]
last.pop(2)
durchlauf=1
out=thymio(last,rot,genau_t,frame,hell,durchlauf,schritt_track)
last=out[0]



weg_folgen(last,out[1],punkte_weg,rot,genau_t,r_thymio,hell,durchlauf,schritt_track)

while(True):
    ret, frame = cap.read()


    cv.imshow('Hit ESC to close',frame)
    if cv.waitKey(1) & 0xFF == 27:
        break


th[id]["motor.left.target"]=0
th[id]["motor.right.target"]=0


cap.release()
cv.destroyAllWindows()


os._exit(0)