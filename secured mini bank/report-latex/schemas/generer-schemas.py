"""Schémas de documentation, distincts des restitutions de preuves."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def font(size,bold=False): return ImageFont.truetype(BOLD if bold else FONT,size)
def box(draw,coords,lines,fill='#eef5fb',size=30):
    draw.rounded_rectangle(coords,radius=16,fill=fill,outline='#235778',width=3)
    x0,y0,x1,y1=coords
    texts=lines.split('\n'); heights=len(texts)*(size+10)
    for i,line in enumerate(texts):
        draw.text(((x0+x1)/2,y0+(y1-y0-heights)/2+i*(size+10)),line,font=font(size,i==0),fill='#142b3d',anchor='mt')
def arrow(draw,start,end,color='#235778',dashed=False):
    import math
    x,y=start; u,v=end
    if dashed:
        for i in range(0,100,8):
            a=i/100;b=min((i+4)/100,1)
            draw.line((x+(u-x)*a,y+(v-y)*a,x+(u-x)*b,y+(v-y)*b),fill=color,width=4)
    else: draw.line((x,y,u,v),fill=color,width=4)
    a=math.atan2(v-y,u-x)
    draw.polygon([(u,v),(u-17*math.cos(a-.5),v-17*math.sin(a-.5)),(u-17*math.cos(a+.5),v-17*math.sin(a+.5))],fill=color)

im=Image.new('RGB',(1700,680),'white');d=ImageDraw.Draw(im)
d.text((30,18),'Réseau interne du laboratoire : configuration et état vérifié',font=font(34,True),fill='#174a70')
box(d,(25,180,385,425),'VM Kali Linux\n192.168.100.10/24\nRéseau interne déclaré',size=24,fill='#fff6df')
d.rounded_rectangle((600,90,1670,590),radius=20,outline='#235778',width=4,fill='#f8fbfd')
d.text((625,110),'VM Ubuntu / MiniBank',font=font(34,True),fill='#174a70')
box(d,(625,175,1100,285),'enp0s3 : 10.0.2.15/24\nRoute NAT : 10.0.2.2',size=26)
box(d,(1130,175,1645,285),'enp0s8 : 192.168.100.20/24\nConnexion configurée',size=26,fill='#fff6df')
arrow(d,(385,320),(600,320),color='#a36a0b',dashed=True)
for i,line in enumerate(['ICMP : échec','Lien non vérifié']): d.text((492,350+i*34),line,font=font(24),fill='#835708',anchor='mt')
box(d,(625,325,1645,415),'Accès locaux publiés : HTTPS 127.0.0.1:8443 | Kibana 127.0.0.1:5601',size=25)
box(d,(625,455,1645,560),'Docker Compose : Nginx → APIs → PostgreSQL\nRéseaux internes + réseau de supervision',size=27)
d.text((30,620),'Routage corrigé vers enp0s8 ; trois requêtes ICMP sans réponse de Kali.',font=font(26),fill='#5b6470')
im.save(ROOT/'architecture-deux-vm.png')

im=Image.new('RGB',(1800,640),'white');d=ImageDraw.Draw(im)
d.text((25,12),'Supervision, YARA et DevSecOps : métadonnées réellement centralisées',font=font(34,True),fill='#174a70')
box(d,(25,95,295,205),'Accounts\nPayments',size=30)
box(d,(345,95,625,205),'Événements JSON\nFile bornée',size=25)
box(d,(700,75,1040,235),'Elasticsearch\nminibank-logs\nminibank-alerts',size=28)
box(d,(1360,95,1775,205),'Kibana\nTableau de bord',size=30)
arrow(d,(295,150),(345,150));arrow(d,(625,150),(700,150));arrow(d,(1040,120),(1360,120))
box(d,(1090,245,1580,355),'alert_watcher\nLecture : toutes les 15 s\n5 échecs / pair / 5 min',size=25)
arrow(d,(1020,220),(1090,280));arrow(d,(1090,320),(1000,235))
d.text((345,235),'Copie également vers stdout',font=font(25),fill='#526574')
d.line((25,380,1775,380),fill='#b5c7d5',width=2)
box(d,(25,425,330,540),'Sources Python\nservices/*.py',size=28)
box(d,(390,425,830,540),'YARA : analyse locale\n+ résumés DevSecOps',size=27,fill='#f1f7ed')
box(d,(890,425,1240,540),'JSONL local\nMétadonnées',size=28,fill='#f1f7ed')
box(d,(1300,425,1775,540),'Publication vérifiée\nminibank-yara / devsecops',size=25,fill='#f1f7ed')
arrow(d,(330,480),(390,480));arrow(d,(830,480),(890,480));arrow(d,(1240,480),(1300,480))
d.line((1650,425,1650,370,950,370),fill='#28734e',width=4)
arrow(d,(950,370),(950,235),color='#28734e')
d.text((35,585),'Exécution à la demande ; seules les métadonnées sont indexées. Aucun contenu source transmis.',font=font(25),fill='#5b6470')
im.save(ROOT/'chaine-siem-yara.png')
print('Schémas actualisés : réseau configuré et publication réelle YARA / DevSecOps.')
