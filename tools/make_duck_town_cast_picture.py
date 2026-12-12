"""Build a portrait bake for Moxie and Flip and render it with the CPU Cycles adapter."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CLIP = ROOT / 'bounce' / 'clips' / 'duck_town'
OUT = CLIP / 'cast_frames'
OUT.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(ROOT/'bounce'/'core'), str(ROOT/'bounce'/'camera'), str(ROOT/'bounce'/'moves')]
import anim
import shots
import act

s = anim.Scene('duck_town_cast', duration=1/24, set_name='duck_square')
m = s.actor('moxie', avatar='moxie', x=-2.7, y=0, yaw=0)
f = s.actor('flip', avatar='flip', x=2.7, y=0, yaw=-8)
act.pose(m,0,'arms_crossed',face='smug')
act.pose(f,0,'neutral',face='happy')
s.props.append(dict(kind='lib',prop='rubber_duck',name='duck',said=False,pos=(0,-3.4,0),yaw=0,scale=0.8,size=(1.44,1.84,1.6)))
shots.shot(s,0,[m,f],size='group',height='chest',az=0,world_az=True,move='hold',width=0.92)
d=s.bake(24); anim.save(d,str(CLIP/'cast_bake.json'))
subprocess.run(['blender','-b','--python',str(ROOT/'tools'/'duck_town_cycles.py'),'--',str(CLIP/'cast_bake.json'),str(OUT),'--res','540x960','--samples','4','--quality','preview','--frames','1-1'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
source=OUT/'0001.png'; dest=ROOT/'duck_town_cast.png'
im=Image.open(source).convert('RGB'); draw=ImageDraw.Draw(im)
font=ImageFont.truetype(str(ROOT/'assets'/'fonts'/'Montserrat-800.ttf'),36)
small=ImageFont.truetype(str(ROOT/'assets'/'fonts'/'Montserrat-800.ttf'),19)
for text,y,fnt in [('MOXIE + FLIP',85,font),('NEW CHARACTERS  /  IN THIS TOWN',133,small)]:
    b=draw.textbbox((0,0),text,font=fnt); w=b[2]-b[0]; x=(im.width-w)//2
    draw.text((x,y),text,font=fnt,fill='#FFFFFF',stroke_width=3,stroke_fill='#172A43')
im.save(dest); print(dest)
