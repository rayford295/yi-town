"""Writes ../figures/fig-system.drawio, the system diagram of the paper. Open it in draw.io to edit;
export with: drawio -x -f pdf --crop -o ../figures/fig-system.pdf ../figures/fig-system.drawio
"""
import base64, io, os
from xml.sax.saxutils import quoteattr
from PIL import Image
FIG=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','figures')
def b64(b): return base64.b64encode(b).decode()
def img_uri(im,fmt='PNG',**kw):
    bio=io.BytesIO(); im.save(bio,fmt,**kw); return 'data:image/%s,%s'%('jpeg' if fmt=='JPEG' else 'png',b64(bio.getvalue()))
def svg(body): return 'data:image/svg+xml,'+b64(('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'+body+'</svg>').encode())
SL,BL,YE,CO,TE,GR,OR,DK='#707487','#65B1DE','#FFDC64','#FF6464','#00DCC8','#A5DC78','#FFA050','#464655'
ICON={
 'phone': 'data:image/png,'+b64(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','figures','icon-phone.png'),'rb').read()),
 'server': svg(''.join(f'<rect x="8" y="{y}" width="48" height="15" rx="4" fill="{c}"/><circle cx="17" cy="{y+7.5}" r="2.6" fill="{d}"/><circle cx="25" cy="{y+7.5}" r="2.6" fill="{YE}"/><rect x="36" y="{y+5.5}" width="14" height="4" rx="2" fill="#fff" opacity=".85"/>' for y,c,d in ((6,SL,TE),(24.5,'#5F6377',GR),(43,SL,CO)))),
 'cloud': svg(f'<path d="M18 46a12 12 0 0 1-1-24 16 16 0 0 1 31-3 11.5 11.5 0 0 1-1 27z" fill="{BL}"/><path d="M18 46a12 12 0 0 1-1-24 16 16 0 0 1 8-10 18 18 0 0 0-3 34z" fill="#8CC8EC"/><rect x="22" y="33" width="5" height="9" rx="1.5" fill="#fff"/><rect x="30" y="28" width="5" height="14" rx="1.5" fill="#fff"/><rect x="38" y="23" width="5" height="19" rx="1.5" fill="#fff" opacity=".45"/>'),
 'edge': svg(f'<rect x="8" y="10" width="48" height="36" rx="5" fill="{SL}"/><rect x="12" y="14" width="40" height="28" rx="2" fill="{BL}"/><path d="M21 22l-6 6 6 6M43 22l6 6-6 6" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M35 20l-6 16" stroke="{YE}" stroke-width="3.2" stroke-linecap="round"/><rect x="24" y="46" width="16" height="6" fill="{DK}"/><rect x="16" y="52" width="32" height="5" rx="2.5" fill="{SL}"/>'),
 'mail': svg(f'<rect x="6" y="14" width="52" height="38" rx="5" fill="{YE}"/><path d="M6 19l26 19 26-19v-0a5 5 0 0 0-5-5H11a5 5 0 0 0-5 5z" fill="#FFC850"/><path d="M8 50l18-16M56 50L38 34" stroke="#F0B43C" stroke-width="2.5" stroke-linecap="round"/><circle cx="50" cy="16" r="9" fill="{CO}"/><rect x="48.6" y="10.5" width="2.8" height="7" rx="1.4" fill="#fff"/><circle cx="50" cy="20.6" r="1.6" fill="#fff"/>'),
 'chip': svg(''.join(f'<rect x="{x}" y="4" width="4" height="56" rx="2" fill="{DK}"/><rect x="4" y="{x}" width="56" height="4" rx="2" fill="{DK}"/>' for x in (19,30,41))+f'<rect x="11" y="11" width="42" height="42" rx="6" fill="{SL}"/><rect x="17" y="17" width="30" height="30" rx="4" fill="{TE}"/><circle cx="25" cy="27" r="3.2" fill="#fff"/><circle cx="39" cy="27" r="3.2" fill="#fff"/><circle cx="32" cy="38" r="3.2" fill="#fff"/><path d="M25 27L39 27L32 38Z" stroke="#fff" stroke-width="1.8" fill="none"/>'),
 'sandbox': svg(f'<path d="M32 5l22 8v16c0 14-9 24-22 30C19 53 10 43 10 29V13z" fill="#8E7CC3"/><path d="M32 5v54C19 53 10 43 10 29V13z" fill="#A493D6"/><circle cx="32" cy="24" r="6.5" fill="#fff"/><circle cx="23" cy="38" r="4.5" fill="{YE}"/><circle cx="41" cy="38" r="4.5" fill="{YE}"/><path d="M32 24L23 38M32 24l9 14M23 38h18" stroke="#fff" stroke-width="2.2"/>'),
 'lock': svg(f'<path d="M20 28v-9a12 12 0 0 1 24 0v9" stroke="{SL}" stroke-width="6" fill="none" stroke-linecap="round"/><rect x="12" y="27" width="40" height="31" rx="6" fill="{YE}"/><rect x="12" y="27" width="20" height="31" rx="6" fill="#FFE588"/><circle cx="32" cy="40" r="4.5" fill="{DK}"/><rect x="30" y="41" width="4" height="9" rx="2" fill="{DK}"/>'),
 'tests': svg(f'<rect x="11" y="6" width="42" height="54" rx="5" fill="#E9ECF2"/><rect x="22" y="2" width="20" height="10" rx="4" fill="{SL}"/>'+''.join(f'<circle cx="21" cy="{y}" r="4.5" fill="{c}"/><path d="M18.8 {y}l1.8 1.9 3-3.6" stroke="#fff" stroke-width="1.7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="30" y="{y-2}" width="17" height="4" rx="2" fill="#B8BECC"/>' for y,c in ((23,'#3CC98A'),(36,'#3CC98A'),(49,'#3CC98A')))),
 'commits': svg(f'<path d="M18 12v40M18 30c0-9 28-4 28-16" stroke="{SL}" stroke-width="4.5" fill="none" stroke-linecap="round"/><circle cx="18" cy="12" r="7" fill="{BL}"/><circle cx="18" cy="52" r="7" fill="{CO}"/><circle cx="46" cy="14" r="7" fill="{YE}"/><circle cx="18" cy="32" r="5" fill="{TE}"/>'),
 'hand': svg(f'<rect x="8" y="18" width="48" height="28" rx="6" fill="{OR}"/><circle cx="8" cy="32" r="5" fill="#fff"/><circle cx="56" cy="32" r="5" fill="#fff"/><path d="M40 20v24" stroke="#fff" stroke-width="2" stroke-dasharray="3 3"/><rect x="15" y="26" width="19" height="4" rx="2" fill="#fff"/><rect x="15" y="34" width="12" height="4" rx="2" fill="#fff" opacity=".7"/><circle cx="48" cy="32" r="3.5" fill="{YE}"/>'),
 'other': svg(f'<circle cx="32" cy="32" r="25" fill="#C9CEDA"/><path d="M7 32h50M32 7c-12 8-12 42 0 50M32 7c12 8 12 42 0 50M11 20h42M11 44h42" stroke="#fff" stroke-width="2.6" fill="none"/>'),
}
def town(n):
    t=Image.open(FIG+'/town-%s.jpg'%n).convert('RGB'); return img_uri(t.resize((390,844),Image.LANCZOS),'JPEG',quality=85)
TOWN={'her':town('her'),'his':town('his')}
def sprite(n): return img_uri(Image.open(f'{FIG}/art-{n}.png').convert('RGBA'))
SPR={k:sprite(k) for k in ('fig_JINGYI','fig_YIFAN','cat_coffee','cat_duoduo')}
cells=[]; n=[1]
# The layout below was drawn on a taller canvas; Y squeezes its bands to make the figure compact.
BANDS=[(0,0),(24,14),(152,104),(196,134),(588,470),(620,492),(748,592),(772,604)]
def Y(y):
    for (a0,b0),(a1,b1) in zip(BANDS,BANDS[1:]):
        if y<=a1: return b0+(y-a0)*(b1-b0)/(a1-a0)
    return BANDS[-1][1]
def nid(): n[0]+=1; return 'c%d'%n[0]
def V(x,y,w,h,label,style,id=None):
    id=id or nid(); cells.append('<mxCell id="%s" value=%s style="%s" vertex="1" parent="1"><mxGeometry x="%.1f" y="%.1f" width="%.1f" height="%.1f" as="geometry"/></mxCell>'%(id,quoteattr(label),style,x,Y(y),w,Y(y+h)-Y(y))); return id
def E(src,dst,style,pts=(),sp=None,tp=None):
    id=nid(); g=''
    if sp: g+='<mxPoint x="%.1f" y="%.1f" as="sourcePoint"/>'%(sp[0],Y(sp[1]))
    if tp: g+='<mxPoint x="%.1f" y="%.1f" as="targetPoint"/>'%(tp[0],Y(tp[1]))
    if pts: g+='<Array as="points">'+''.join('<mxPoint x="%.1f" y="%.1f"/>'%(p[0],Y(p[1])) for p in pts)+'</Array>'
    a=''.join(' %s="%s"'%(k,v) for k,v in (('source',src),('target',dst)) if v)
    cells.append('<mxCell id="%s" value="" style="%s" edge="1" parent="1"%s><mxGeometry relative="1" as="geometry">%s</mxGeometry></mxCell>'%(id,style,a,g)); return id
INK='#1F2A37'; SOFT='#5B6472'
F='fontFamily=Helvetica;'
def IMG(x,y,w,h,uri): return V(x,y,w,h,'','shape=image;imageAspect=1;aspect=fixed;image='+uri+';')
def T(x,y,w,h,html,size=12,color=SOFT,align='center',bold=False,valign='middle'):
    return V(x,y,w,h,html,'text;html=1;whiteSpace=wrap;align=%s;verticalAlign=%s;fontSize=%d;fontColor=%s;%s%s'%(align,valign,size,color,F,'fontStyle=1;' if bold else ''))
RQ={'1':'#2A78D6','2':'#D18F00','3':'#1BAF7A'}
EXP={'E1':'1','E2':'1','E3':'1','E4':'1','E5':'1','E6':'1','E3-E6':'1','E7':'2','E8':'2','E9':'2','E10':'2','E11':'3','E12':'3'}
def badge(cx,cy,names):
    names=names.split(); w=sum(15+7.2*len(t) for t in names)+3*(len(names)-1); x=cx-w/2
    for t in names:
        bw=15+7.2*len(t); V(x,cy-9,bw,18,t,'rounded=1;arcSize=50;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontStyle=1;fontSize=11;%s'%(RQ[EXP[t]],F)); x+=bw+3
def panel(x,y,w,h,title,fill,stroke,tcol):
    V(x,y,w,h,'','rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1.4;dashed=1;dashPattern=5 4;'%(fill,stroke))
    V(x+14,y-11,22+7.4*len(title),22,title,'rounded=1;arcSize=50;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize=12;%s'%(tcol,F))
ARR='endArrow=block;endFill=1;endSize=6;html=1;rounded=1;arcSize=10;strokeWidth=2;edgeStyle=none;strokeColor=%s;'
NAVY,GREEN,VIO='#2F5D8A','#1B8F6A','#7A5FC0'
W,H=1400,772   # H is squeezed by Y to 604
V(0,0,W,H,'','rounded=0;fillColor=#FFFFFF;strokeColor=none;')
# ---------- panel 1: delivery
panel(20,24,1360,128,'1  Delivery','#F4F8FD','#9DB7D5',NAVY)
host=V(470,48,400,84,'','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=%s;strokeWidth=1.8;shadow=1;'%NAVY)
IMG(488,60,60,60,ICON['server'])
T(560,56,300,30,'Static host',17,INK,'left',True); T(560,86,300,34,'one bundle, two dictionaries, media',12.5,SOFT,'left',valign='top')
other=V(960,56,300,68,'','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#8A93A3;strokeWidth=1.5;dashed=1;')
IMG(976,68,44,44,ICON['other']); T(1030,60,220,26,'Other hosts',15,INK,'left',True); T(1030,86,220,30,'fonts, map tiles, songs',12.5,SOFT,'left',valign='top')
E(host,other,'endArrow=none;html=1;dashed=1;strokeColor=#8A93A3;strokeWidth=1.5;')
IMG(150,52,76,76,ICON['cloud']); T(232,58,210,62,'over a <b>slow, filtered<br>or absent</b> network',13,INK,'left')
badge(870,48,'E8 E9'); badge(1260,56,'E2'); badge(190,134,'E1 E2')
# ---------- phones
def phone(x,who,where,spr,cat,key,side):
    card=V(x,196,320,392,'','rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=#FBF7EE;strokeColor=#C9A35A;strokeWidth=1.8;shadow=1;',id=key)
    IMG(x+14,206,40,54,SPR[spr]); T(x+60,204,180,30,who,18,INK,'left',True); T(x+60,232,180,22,where,12.5,SOFT,'left')
    IMG(x+268,214,40,40,ICON['phone'])
    px=x+16
    V(px,272,138,300,'','rounded=1;arcSize=14;fillColor=#2B2F3A;strokeColor=#11131A;strokeWidth=1.5;shadow=1;')
    V(px+6,283,126,278,'','shape=image;imageAspect=0;image=%s;'%TOWN[key])
    V(px+49,276,40,5,'','rounded=1;arcSize=50;fillColor=#11131A;strokeColor=none;')
    cx=x+166; ids={}
    for k,(yy,hh,ttl,sb,fill,st) in {'t':(272,104,'Town, levels,<br>later products',None,'#FFFFFF','#C9A35A'),'p':(388,86,'Local progress','a grow-only set','#EAF2FB','#2F5D8A'),'o':(486,86,'Offline cache','service worker','#FFFFFF','#C9A35A')}.items():
        ids[k]=V(cx,yy,140,hh,'<b>%s</b>'%ttl+('<br><font style="font-size:11.5px" color="%s">%s</font>'%(SOFT,sb) if sb else ''),'rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1.4;fontSize=13.5;fontColor=%s;%s'%(fill,st,INK,F),id=key+k)
    IMG(cx+98,348,30,30,SPR[cat])
    return card
her=phone(20,'Her phone','Shenzhen, UTC+8','fig_JINGYI','cat_coffee','her','L')
his=phone(1060,'His phone','Texas, UTC-6','fig_YIFAN','cat_duoduo','his','R')
badge(186+34,272,'E3-E6'); badge(186+10,388,'E7'); badge(186+10,486,'E2')
# delivery arrows
E(host,her,ARR%NAVY+'exitX=0.5;exitY=1;entryX=0.5;entryY=0;',pts=[(670,172),(180,172)])
E(host,his,ARR%NAVY+'exitX=0.5;exitY=1;entryX=0.5;entryY=0;',pts=[(670,172),(1220,172)])
# ---------- panel 2: requests
panel(362,246,676,196,'2  Asynchronous request handling','#F1F9F5','#8CC9B1',GREEN)
cards=[('Request server','94 lines, checks<br>origin and limits','edge','#FDEBD3','#E59A45'),('His inbox','at his mail<br>provider','mail','#FFF6CC','#D9B13B'),
       ('Local model','triage:<br>in scope?','chip','#DDF5F0','#2BB7A3'),('Hosted model','answers in<br>a sandbox','sandbox','#E9E2F8','#8E6CC9')]
bx=[]; cw=142; gap=(676-28-4*cw)/3
for i,(ttl,sb,ic,fill,st) in enumerate(cards):
    x=362+14+i*(cw+gap)
    bx.append(V(x,276,cw,148,'','rounded=1;arcSize=9;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1.6;shadow=1;'%(fill,st)))
    IMG(x+cw/2-24,286,48,48,ICON[ic]); T(x+2,338,cw-4,24,ttl,14.5,INK,'center',True); T(x+4,362,cw-8,54,sb,12,SOFT,'center',valign='top')
xs=[362+14+i*(cw+gap) for i in range(4)]
E(her,bx[0],ARR%GREEN+'exitX=1;exitY=%.3f;entryX=0;entryY=0.5;'%((350-196)/392))
for i in range(3): E(bx[i],bx[i+1],ARR%GREEN+'exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
T(xs[2]+cw+2,326,gap-4,20,'yes',12,GREEN,'center',True)
T(340-2,322,30,18,'',10)
badge(xs[0]+cw-22,276,'E11'); badge(xs[2]+cw-22,276,'E12')
E(bx[2],his,ARR%'#C2554F'+'exitX=0.5;exitY=0;entryX=0;entryY=%.3f;'%((222-196)/392),pts=[(xs[2]+cw/2,222)])
T(xs[2]+cw/2+10,200,240,20,'<b>no:</b> left for him to answer',12.5,'#C2554F','left')
E(bx[3],her,ARR%VIO+'exitX=0.5;exitY=1;entryX=1;entryY=%.3f;'%((468-196)/392),pts=[(xs[3]+cw/2,468)])
T(430,446,420,20,'answer by email, <b>while he sleeps</b>',12.5,VIO,'center')
# ---------- panel 3: hand-carried progress
E('her','his','endArrow=block;startArrow=block;endFill=1;startFill=1;endSize=6;startSize=6;html=1;dashed=1;dashPattern=7 5;strokeColor=%s;strokeWidth=2.2;rounded=0;edgeStyle=none;exitX=1;exitY=%.3f;entryX=0;entryY=%.3f;'%(NAVY,(530-196)/392,(530-196)/392))
V(560,508,280,44,'','rounded=1;arcSize=30;fillColor=#FFFFFF;strokeColor=%s;strokeWidth=1.6;shadow=1;'%NAVY)
IMG(570,512,36,36,ICON['hand']); T(610,510,150,40,'<b>progress code</b><br><font style="font-size:11.5px" color="%s">carried by hand</font>'%SOFT,13,INK,'left')
V(764,516,66,28,'J7L','rounded=1;arcSize=20;fillColor=#1F2A37;strokeColor=none;fontColor=#FFDC64;fontStyle=1;fontSize=15;fontFamily=Courier New;')
badge(560,508,'E7')
T(362,556,676,22,'3  Hand-carried progress: no account, no server, a union of two sets',12,NAVY,'center',True)
# ---------- panel 4: whole artefact
panel(20,620,1360,128,'4  Checked against the whole artefact','#FBF8F1','#D2B77A','#A9781F')
items=[('lock','E8','Secrecy test','on every string shown<br>before the last level'),('tests','E9','295 unit tests','by part of the site'),('commits','E10','Development record','161 commits on two clocks')]
for i,(ic,e,ttl,sb) in enumerate(items):
    x=44+i*300
    V(x,646,280,84,'','rounded=1;arcSize=12;fillColor=#FFFFFF;strokeColor=#D2B77A;strokeWidth=1.4;shadow=1;')
    IMG(x+12,660,56,56,ICON[ic]); T(x+78,652,196,26,ttl,14.5,INK,'left',True); T(x+78,678,196,46,sb,12,SOFT,'left',valign='top'); badge(x+280-8-(15+7.2*len(e))/2,646,e)
lx=960
T(lx,640,400,20,'Experiments, by research question',12.5,INK,'left',True)
for i,(k,name) in enumerate((('1','RQ1  Rendering: what renders, and how fast?'),('2','RQ2  Rules: does the software do what the design states?'),('3','RQ3  Delegation: what is passed or escalated?'))):
    V(lx,666+i*24,30,16,'E','rounded=1;arcSize=50;fillColor=%s;strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize=10;%s'%(RQ[k],F)); T(lx+38,664+i*24,360,20,name,12.5,SOFT,'left')
xml='<mxfile host="app.diagrams.net"><diagram name="MERIDIAN system" id="meridian-system"><mxGraphModel dx="1400" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1400" pageHeight="604" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'+''.join(cells)+'</root></mxGraphModel></diagram></mxfile>'
import xml.dom.minidom as md; md.parseString(xml)
open(FIG+'/fig-system.drawio','w',encoding='utf-8').write(xml); print(len(cells),'cells',len(xml)//1024,'kB')
