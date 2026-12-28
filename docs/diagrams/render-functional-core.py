"""Render the capability dependency map from the project's canonical catalogue and test result.
Run from the repo: python docs/diagrams/render-functional-core.py
Requires Pillow (RAQM enabled) and Noto Sans/Noto Sans Arabic system fonts.
No market or customer data. Main-flow arrows summarize data responsibilities, not deployment edges.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, features
import json, re

ROOT = Path(__file__).resolve().parents[2]
manifest = json.loads((ROOT/'qa/acceptance/capability-cases-v1.json').read_text())
evidence = json.loads((ROOT/'reference-model/results/slice-v1.json').read_text())
names = {m[0]:m[2] for m in re.findall(r'^\|([A-K]\d+)\|([012])\|([^|]+)\|', (ROOT/'docs/features-and-functions.md').read_text(), re.M)}
caps = manifest['capabilities']
assert len(caps) == len(names) == 33 and set(names) == {c['id'] for c in caps}
implemented = {r.split('-')[0] for t in evidence['results'] if t['status']=='PASS' for r in t['links'] if re.fullmatch(r'[A-K]\d+-\d+',r)}
assert len(implemented)==14
edge_count = sum(len(c['dependencies']) for c in caps)
assert edge_count == 125
assert features.check('raqm'), "Pillow RAQM is required for Persian shaping"

W,H=2400,1600
BG="#F2F6FB"; INK="#10263A"; MUTED="#4D6174"; LIGHT="#DCE5ED"
GREEN="#0F766E"; GREEN_BG="#DDF5EE"; GRAY="#627487"; GRAY_BG="#EEF2F6"
BLUE="#1D4F91"; TEAL="#0A736B"; PURPLE="#674D8E"
im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
font_dir=Path('/usr/share/fonts/truetype/noto')
def font(name,size): return ImageFont.truetype(str(font_dir/name),size)
AR=lambda size:font('NotoSansArabic-Regular.ttf',size)
ARB=lambda size:font('NotoSansArabic-Bold.ttf',size)
EN=lambda size:font('NotoSans-Regular.ttf',size)
ENB=lambda size:font('NotoSans-Bold.ttf',size)
def rtl(x,y,s,size=25,fill=INK,bold=False,anchor='rm'):
    d.text((x,y),s,font=ARB(size) if bold else AR(size),fill=fill,direction='rtl',language='fa',anchor=anchor)
def latin(x,y,s,size=22,fill=INK,bold=False,anchor='lm'):
    d.text((x,y),s,font=ENB(size) if bold else EN(size),fill=fill,anchor=anchor)
def rect(x,y,w,h,fill,outline=None,r=16,width=1):
    d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=fill,outline=outline,width=width)
def arrow(x1,y,x2,color):
    d.line((x1,y,x2,y),fill=color,width=5)
    d.polygon([(x2,y),(x2+13,y-8),(x2+13,y+8)],fill=color)
# Brand/heading
d.rectangle((0,0,W,12),fill=TEAL)
rtl(W-60,61,"هسته عملکردی و وابستگی قابلیت‌ها",44,INK,True)
rtl(W-60,115,"مدل منطقی یکپارچه، برش اجرایی اول",25,MUTED)
latin(60,55,"SARANG  /  INVESTMENT_02",28,TEAL,True)
latin(60,94,"FUNCTIONAL DEPENDENCY MAP  |  v0.1",20,MUTED)
# Status legend, at top left beneath heading
d.ellipse((63,129,83,149),fill=GREEN);rtl(355,139,"رفتار اجرایی اولیه",23,GREEN,True)
d.ellipse((400,129,420,149),fill=GRAY);rtl(683,139,"تعریف‌شده، در انتظار اجرا",21,GRAY)
latin(60,177,"33 capabilities     /     125 dependency references     /     14 partially executable",20,MUTED,True)
# Main data path: right-to-left 4 boxes
pipe=[(1830,"محدوده و هویت","B1  •  A1  •  A3",BLUE),(1240,"دفتر رویداد و داده","C3  •  C4  •  E1  •  E7",BLUE),(650,"محاسبات قطعی","D1  •  D2  •  D3",TEAL),(60,"تحقیق، پایش و حافظه","F  •  G  •  H  •  K",PURPLE)]
for x,t,s,col in pipe:
    rect(x,205,510,106,"#FFFFFF",LIGHT,r=18,width=2)
    d.rectangle((x+12,220,x+20,295),fill=col)
    rtl(x+480,237,t,27,col,True)
    latin(x+36,278,s,23,INK,True)
for x in [1830,1240,650]:arrow(x-11,258,x-68,TEAL)
rtl(W-60,331,"مسیر اصلی جریان اطلاعات به شکل خلاصه؛ روابط دقیق هر قابلیت در سطر دوم مشخص است.",21,MUTED)
# Main cards
groups={
"B":("هویت و پروفایل","Identity & profile"),"J":("اشتراک و دسترسی خدمت","Entitlements"),
"C":("دارایی و دفتر رویداد","Ledger & registry"),"E":("داده و هوشمندی بازار","Market data & provenance"),
"A":("فضای کار سرمایه‌گذار","Investor workspace"),"D":("موتور تحلیل پرتفوی و ریسک","Portfolio analytics"),
"I":("توضیح و راهنمایی","Contextual explanation"),"F":("پژوهش و کشف فرصت","Research"),
"G":("پایش و هشدار","Monitoring"),"H":("حافظه تصمیم","Decision memory"),"K":("ایجنت پژوهشی","AI research")
}
lanes=[
 (1600,BLUE,"ورودی‌ها و قراردادهای پایه","INPUT & DOMAIN RECORDS",["B","J","C","E"]),
 (830,TEAL,"هسته عملکردی مشترک","DETERMINISTIC CORE",["A","D","I"]),
 (60,PURPLE,"هوشمندی و تصمیم‌یار","RESEARCH & DECISION SUPPORT",["F","G","H","K"])
]
CW=740; ROW=61; HEADER=48; GAP=19; START=403
for x,col,title,en,mods in lanes:
    rtl(x+CW,365,title,31,col,True)
    latin(x,388,en,18,col,True)
    y=START
    for m in mods:
        rs=[c for c in caps if c['module']==m]
        h=HEADER+ROW*len(rs)
        rect(x,y,CW,h,"#FFFFFF",LIGHT,r=16,width=2)
        # module header background with rounded corners
        d.rounded_rectangle((x,y,x+CW,y+HEADER),radius=15,fill=col)
        d.rectangle((x,y+HEADER-15,x+CW,y+HEADER),fill=col)
        latin(x+20,y+24,m+"  /  "+groups[m][1],21,"#FFFFFF",True)
        rtl(x+CW-18,y+24,groups[m][0],23,"#FFFFFF",True)
        for i,c in enumerate(rs):
            yy=y+HEADER+i*ROW
            if i%2: d.rectangle((x+2,yy,x+CW-2,yy+ROW-1),fill="#F8FAFC")
            if i: d.line((x+17,yy,x+CW-17,yy),fill="#E9EFF4",width=1)
            active=c['id'] in implemented
            badge_fill=GREEN_BG if active else GRAY_BG
            badge_col=GREEN if active else GRAY
            rect(x+CW-78,yy+10,60,37,badge_fill,r=10)
            latin(x+CW-48,yy+28,c['id'],20,badge_col,True,'mm')
            rtl(x+CW-94,yy+16,names[c['id']],24,INK,True)
            # Status signal on left, priority marker distinct from status.
            d.ellipse((x+18,yy+12,x+32,yy+26),fill=badge_col)
            latin(x+43,yy+20,"P"+str(c['priority']),17,MUTED,True)
            dep="DEP  "+("  ·  ".join(c['dependencies']) if c['dependencies'] else "BASE")
            latin(x+18,yy+44,dep,17,MUTED)
        y+=h+GAP
    # Short relevant invariants in remaining vertical space
    if mods[0]=='A':
        y+=8
        rect(x,y,CW,155,"#E5F5F1",outline="#B7DFD5",r=16)
        rtl(x+CW-20,y+28,"قواعد مشترک هسته",26,TEAL,True)
        rtl(x+CW-20,y+66,"محدوده حساب یکسان؛ واحد و زمان مشخص",23,INK)
        rtl(x+CW-20,y+99,"منشأ نسخه‌دار؛ داده نامعلوم برابر صفر نیست",23,INK)
        rtl(x+CW-20,y+131,"سناریو و ایجنت حق ثبت حرکت واقعی ندارند",23,INK)
    if mods[0]=='F':
        y+=8
        rect(x,y,CW,195,"#F0ECF8",outline="#DECEEE",r=16)
        rtl(x+CW-20,y+30,"شواهد برش اجرایی اول",26,PURPLE,True)
        latin(x+20,y+72,"27 / 27",46,PURPLE,True)
        rtl(x+CW-20,y+72,"آزمون محدود موفق",22,PURPLE,True)
        rtl(x+CW-20,y+120,"۳۸ معیار مرتبط و ۳ مسیر یکپارچه جزئی",22,INK)
        rtl(x+CW-20,y+157,"پذیرش نهایی محصول هنوز انجام نشده است",22,INK)
# Footer
d.line((60,1488,W-60,1488),fill="#BECEDC",width=2)
rtl(W-60,1515,"سطر دوم هر قابلیت، شناسه‌های وابستگی و همکاری را نشان می‌دهد",23,INK,True)
rtl(W-60,1556,"اولویت صفر، یک و دو مطابق کاتالوگ؛ رنگ نشان‌دهنده وضعیت اجراست. نمودار معماری استقرار نیست.",21,MUTED)
latin(60,1515,"SOURCE OF TRUTH",17,TEAL,True)
latin(60,1551,"Investment_02  |  7f07aee  |  WHAT / HOW / PROOF",18,MUTED)
target=ROOT/'docs/diagrams/functional-core-dependencies.png'
im.save(target,optimize=True)
print(target, im.size, target.stat().st_size)
