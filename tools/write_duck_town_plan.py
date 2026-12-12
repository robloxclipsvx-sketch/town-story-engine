"""Write the original I'm Fine! script, staging plan, and design notes."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIP = ROOT / 'bounce' / 'clips' / 'duck_town'
CLIP.mkdir(parents=True, exist_ok=True)
(CLIP / 'audio').mkdir(exist_ok=True)


def A(who, do, at=0, **kw):
    return dict(who=who, do=do, at=at, **kw)


def S(on, at=0, size='medium', height='chest', az=0, **kw):
    return dict(on=on, at=at, size=size, height=height, az=az, world_az=True, **kw)


def D(x=0, y=-3.2, z=0, scale=1.8, path=None, show=None, hide=None):
    d = dict(prop='rubber_duck', name='duck', pos=[x,y,z], yaw=0, scale=scale)
    if path: d['path'] = path
    if show is not None: d['show'] = show
    if hide is not None: d['hide'] = hide
    return d


def SG(text, at=0, pos=None, over=None, hide=None, color='#FFE26B', size=0.8):
    d = dict(text=text, show=at, color=color, size=size)
    if pos: d['pos']=pos
    if over: d['over']=over
    if hide is not None: d['hide']=hide
    return d


P = {'moxie':[-2.7,0,0], 'flip':[2.7,0,-8]}
G = ['moxie','flip']
BEATS = [
    ("In this town, saying I'm fine drops a giant rubber duck on your head.",
     P, [A('moxie','fall',0.55,face='shock'), A('flip','shock',0.65)],
     [S(G,0,'group','chest',0,move='push',amount=0.18,kick=0.58,width=1.02), S('moxie',1.65,'medium','ground',-8), S('flip',2.85,'medium','chest',8)],
     [D(-0.4,-3.0,0,2.0,[[0,-0.4,-3.0,0,5.8],[0.48,-0.4,-3.0,0,0.7],[0.75,-0.4,-3.0,0,1.45],[1.05,-0.4,-3.0,0,0.7]])], [], [['whoosh',0,0.65],['quack',0.52,0.75]]),
    ("Moxie found that out when she waved at the sky and got flattened.",
     P, [A('moxie','get_up',0.2), A('moxie','wave','w7',face='happy'), A('flip','hold',0,item='clipboard',arm='down'), A('flip','face','w7',face='worried')],
     [S('moxie',0,'medium','ground',-8), S('flip',2.0,'medium','chest',8)], [D()], [], []),
    ("Flip, the town's junior safety officer, checked his clipboard and sighed.",
     P, [A('flip','hold',0,item='clipboard',arm='down'), A('flip','pose','w6',pose='think',face='worried'), A('moxie','pose','w3',pose='arms_crossed',face='smug')],
     [S('flip',0,'medium','chest',8), S('moxie',2.0,'medium','chest',-8)], [D()], [], []),
    ("He said, That's the third duck today, and it isn't even noon.",
     P, [A('flip','point','w4',xy=[0,-3],face='worried'), A('moxie','shock','w8')],
     [S('flip',0,'medium','chest',8), S(G,2.0,'group','chest',0)], [D(),D(-6,-4,0,0.78),D(6,-4,0,0.78)], [], []),
    ("Moxie shook off the dust and said, I'm fine!",
     P, [A('moxie','get_up',0.15), A('moxie','wave','w8',face='happy'), A('flip','shock','w8')],
     [S('moxie',0,'medium','chest',-8), S(G,2.0,'group','chest',0,kick='w8')],
     [D(),D(0.5,-3.0,0,1.5,[[0,0.5,-3.0,0,6.5],['w8',0.5,-3.0,0,6.5],['w8+0.2',0.5,-3.0,0,0.5]],show='w8')], [], [['quack','w8+0.2',0.7]]),
    ("A second duck bounced and squeaked like a tiny car horn.",
     P, [A('moxie','shock','w4'), A('flip','face','w6',face='worried')],
     [S(G,0,'group','chest',0), S('moxie',2.0,'medium','chest',-8)],
     [D(),D(0.5,-3.0,0,1.5,[[0,0.5,-3.0,0,0.5],[0.3,0.5,-3.0,0,1.2],[0.65,0.5,-3.0,0,0.5]])], [], [['quack','w6',0.8],['boing','w4',0.4]]),
    ("She tried whispering it. The duck got bigger. The town had ears everywhere.",
     P, [A('moxie','pose','w2',pose='think',face='smug'), A('flip','shock','w7')],
     [S('moxie',0,'medium','chest',-8), S(G,2.0,'group','chest',0)],
     [D(0,-3.2,0,1.4,[[0,0,-3.2,0,0,0,1.4],['w7',0,-3.2,0,0,0,1.4],['w9',0,-3.2,0,0,0,2.3]])], [], [['whoosh','w7',0.45],['quack','w9',0.65]]),
    ("Flip held up a sign that said, PLEASE STOP SAYING THAT.",
     P, [A('flip','hold',0,item='clipboard',arm='down'), A('flip','point','w4',xy=[0,-3],face='worried'), A('moxie','pose','w6',pose='arms_crossed',face='smug')],
     [S('flip',0,'medium','chest',8), S('moxie',2.0,'medium','chest',-8)], [D()],
     [SG('PLEASE STOP', 'w3', over='flip', color='#FF6D8B')], []),
    ("Moxie said, I'm not scared of bath toys, then tripped over a duck.",
     P, [A('moxie','pose','w4',pose='arms_crossed',face='smug'), A('moxie','fall','w9',face='shock'), A('flip','shock','w10')],
     [S('moxie',0,'medium','chest',-8), S(G,2.0,'group','ground',0,kick='w9')], [D(-2.4,-1.1,0,0.78),D(0,-3.4,0,1.8)], [], [['quack','w9',0.65]]),
    ("Flip tried to help. She yelled, I'm fine! A duck bonked him.",
     P, [A('flip','help_up','w2',target='moxie'), A('moxie','face','w7',face='smug'), A('flip','fall','w10',face='shock')],
     [S(G,0,'group','ground',0), S(G,2.0,'group','ground',0,kick='w10',width=0.75)],
     [D(2.7,-2.8,0,1.2,[[0,2.7,-2.8,0,6.0],['w8',2.7,-2.8,0,6.0],['w10',2.7,-2.8,0,0.6]],show='w8')], [], [['quack','w10',0.75]]),
    ("He got up with a duck on his head and an expression of pure betrayal.",
     P, [A('flip','get_up','w2'), A('flip','pose','w7',pose='facepalm',face='worried'), A('moxie','face','w5',face='joy'), A('moxie','wave','w8')],
     [S('flip',0,'medium','chest',8), S('moxie',2.3,'medium','chest',-8)],
     [D(2.7,0,5.25,0.62,show='w3'),D(0,-3.2,0,1.8)], [], [['quack','w7',0.6]]),
    ("Moxie tried spelling it. The ducks were apparently good at spelling.",
     P, [A('moxie','pose','w3',pose='think',face='smug'), A('flip','face','w6',face='worried')],
     [S('moxie',0,'medium','chest',-8), S(G,2.0,'group','chest',0)], [D(-0.8,-3.2,0,1.8),D(5,-4,0,0.8)],
     [SG('NICE TRY','w7',pos=[0,-2.5,6.6],color='#70F4EE')], []),
    ("Flip had an idea. He told her to say, I am fantastic.",
     P, [A('flip','point','w5',xy=[-2.7,0],face='happy'), A('moxie','face','w8',face='shock')],
     [S('flip',0,'medium','chest',8), S('moxie',2.0,'medium','chest',-8)], [D()],
     [SG('SAY SOMETHING ELSE','w5',pos=[0,-2.5,6.5],color='#70F4EE')], []),
    ("Moxie said it. Nothing happened. The whole square went silent.",
     P, [A('moxie','pose','w2',pose='both_arms_up',face='joy'), A('flip','face','w5',face='happy'), A('flip','nod','w6')],
     [S('moxie',0,'medium','chest',-8), S(G,2.0,'group','chest',0)], [D()], [], [['ding','w4',0.45]]),
    ("Then she grinned and whispered, I'm fine, just to see what happened.",
     P, [A('moxie','pose','w4',pose='think',face='smug'), A('flip','shock','w8')],
     [S('moxie',0,'medium','chest',-8), S(G,2.0,'group','chest',0)],
     [D(0,-3.2,0,2.3,[[0,0,-3.2,0,7.0],['w8',0,-3.2,0,7.0],['w11',0,-3.2,0,1.0]],show='w8')], [], [['whoosh','w8',0.55]]),
    ("The sky opened like a bathtub. An enormous duck dropped straight down.",
     P, [A('moxie','shock','w4'), A('flip','shock','w6')],
     [S(G,0,'group','chest',0,kick=0.65), S('moxie',2.0,'medium','chest',-8)],
     [D(0,-3.2,0,3.0,[[0,0,-3.2,0,7.5],[0.6,0,-3.2,0,0.6],[0.9,0,-3.2,0,1.5],[1.2,0,-3.2,0,0.6]])], [], [['thud',0.62,0.8],['quack',0.72,0.9]]),
    ("They ran for cover. The duck bounced, and the whole town squeaked.",
     P, [A('moxie','turn',0,yaw=35), A('flip','turn',0,yaw=-35), A('moxie','run','w1',to=[-4.5,3.5],stop=True), A('flip','run','w1',to=[4.5,3.5],stop=True)],
     [S(G,0,'group','chest',0,move='hold',width=0.65), S(G,2.0,'group','chest',0,move='hold',width=0.65)],
     [D(0,-3.2,0,3.0,[[0,0,-3.2,0,0.6],[0.6,0,-3.2,0,2.0],[1.2,0,-3.2,0,0.6]]),D(-6,-4,0,0.8),D(6,-4,0,0.8)], [], [['quack','w8',0.8]]),
    ("Flip held up his clipboard like a shield. It did nothing.",
     {'moxie':[-4.5,3.5,0], 'flip':[4.5,3.5,-8]}, [A('flip','hold',0,item='clipboard'), A('flip','face','w6',face='worried'), A('moxie','face','w8',face='joy')],
     [S('flip',0,'medium','chest',8), S('moxie',2.0,'medium','chest',-8)], [D(0,-3.2,0,3.0)], [], [['quack','w6',0.6]]),
    ("Moxie shouted, I am emotionally waterproof! The ducks stayed put.",
     {'moxie':[-4.5,3.5,0], 'flip':[4.5,3.5,-8]}, [A('moxie','pose','w3',pose='both_arms_up',face='joy'), A('flip','face','w6',face='happy')],
     [S('moxie',0,'medium','chest',-8), S(G,2.0,'group','chest',0)], [D(0,-3.2,0,3.0),D(-6,-4,0,0.8),D(6,-4,0,0.8)],
     [SG('WATERPROOF!','w6',pos=[0,-2.5,7.1],color='#70F4EE')], [['ding','w6',0.6]]),
    ("Flip looked at the wreckage. Moxie said, So, same time tomorrow?",
     {'moxie':[-4,3.5,0], 'flip':[4,3.5,-8]}, [A('flip','pose','w2',pose='facepalm',face='worried'), A('moxie','wave','w7',face='happy')],
     [S('flip',0,'medium','chest',8), S('moxie',2.0,'medium','chest',-8)], [D(0,-3.2,0,3.0),D(-6,-4,0,0.8),D(6,-4,0,0.8)], [], []),
    ("From under the giant duck came a tiny voice: I'm fine.",
     {'moxie':[-4,3.5,0], 'flip':[4,3.5,-8]}, [A('moxie','shock','w8'), A('flip','shock','w9')],
     [S(G,0,'group','chest',0), S(['flip','prop:duck'],2.0,'group','chest',0,width=0.9)], [D(0,-3.2,0,3.0)],
     [SG("I'M FINE",'w6',pos=[0,1.8,3.1],color='#FFE26B',size=0.75)], [['quack','w9',0.65]]),
    ("Flip quit right then and there. The duck stamped it: APPROVED.",
     {'moxie':[-4,3.5,0], 'flip':[4,3.5,-8]}, [A('flip','pose','w2',pose='facepalm',face='worried'), A('moxie','wave','w6',face='happy')],
     [S('flip',0,'medium','chest',8), S(G,2.0,'group','chest',0)], [D(0,-3.2,0,3.0)],
     [SG('APPROVED','w6',pos=[0,-2.5,6.8],color='#70F4EE',size=0.9)], [['ding','w8',0.65],['quack','w8',0.7]]),
]

plan = {'cast': {'moxie':'moxie','flip':'flip'}, 'belly': False, 'beats':[]}
for text, place, actions, shots, props, signs, sfx in BEATS:
    beat = dict(text=text, set='duck_square', place=place, do=actions, shots=shots, life=[0,0], props=props, signs=signs, sfx=sfx)
    plan['beats'].append(beat)
(CLIP/'plan.json').write_text(json.dumps(plan, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
text = ' '.join(b[0] for b in BEATS)
(CLIP/'script.txt').write_text(text+'\n', encoding='utf8')

story = '''# In This Town: I'm Fine!

**Format:** original 80-second Roblox-style comedy short; 360 × 640 portrait; English narration and captions.

## Story

In this town, saying “I’m fine” drops a giant rubber duck on your head. Moxie, a fearless prankster, treats that warning like a dare. Flip, the town’s junior safety officer, is the only one who reads the clipboard. Whispering and spelling do not help. Saying “I am fantastic” finally works, until Moxie tries the forbidden phrase one more time. The sky opens, a huge duck lands in the square, and the town squeaks. Moxie discovers a new magic phrase: “I am emotionally waterproof!” Flip quits, and the duck stamps his resignation: APPROVED.

## New characters

- **Moxie** — original lead; medium-brown skin, hot-pink ponytail, violet hoodie, navy jeans and pink sneakers; yellow smile emblem. Fearless, mischievous and annoyingly optimistic.
- **Flip** — original lead; light-tan skin, cyan hair, yellow safety jacket, cobalt jeans and cyan sneakers; white shield/check emblem. The junior safety officer: anxious, rule-loving and secretly heroic. Carries a clipboard.

## Script / narration

'''
for i,(line,*_) in enumerate(BEATS,1):
    story += f'{i:02d}. {line}\n'
story += '''
## Visual direction

Original daylight town square with pastel storefronts, a crosswalk, a town sign and a clear central stage. The rubber ducks are modeled in 3D: yellow bodies, orange beaks, white eyes and little wings. The opening starts with a giant duck already falling; the rule escalates from one duck to a town-wide squeak. The final callback comes from under the giant duck.
'''
(ROOT/'duck_town_story.md').write_text(story, encoding='utf8')
(CLIP/'story.md').write_text(story, encoding='utf8')
print(len(text.split()), 'words,', len(BEATS), 'beats')
