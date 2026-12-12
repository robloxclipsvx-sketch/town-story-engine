"""Checkpointed 80-second CPU render and post-production for In This Town: I'm Fine!"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CLIP = ROOT / 'bounce' / 'clips' / 'duck_town'
BAKE = CLIP / 'combined_bake.json'
FRAMES = CLIP / 'render_frames'
GRADED = CLIP / 'frames'
OUT = ROOT / 'duck_town.mp4'
WRAPPER = ROOT / 'tools' / 'duck_town_cycles.py'
FPS, SECONDS, TOTAL = 24, 80, 1920

sys.path[:0] = [str(ROOT/'bounce'/'core'), str(ROOT/'bounce'/'tools')]
import anim
import foley
import grade
import post


def valid(path):
    try:
        with Image.open(path) as im:
            if im.size != (360,640): return False
            im.verify()
        return True
    except Exception:
        return False


def frame_path(folder, n):
    return folder / f'{n:04d}.png'


def valid_set(folder, lo, hi):
    return {n for n in range(lo,hi+1) if valid(frame_path(folder,n))}


def shifted_prop(pr, base, end):
    p = dict(pr)
    if p.get('path'):
        p['path'] = [[round(k[0]+base,5), *k[1:]] for k in p['path']]
    if 'show' in p:
        p['show'] = round(p['show']+base,5)
    vis = [[round(t+base,5), v] for t,v in p.get('vis',[])]
    if not vis:
        vis = [[base,True]]
    if base > 0 and (not vis or vis[0][0] > 0):
        vis.insert(0,[0.0,False])
    if not vis or vis[-1][0] < end:
        vis.append([end,False])
    p['vis'] = vis
    return p


def make_bakes():
    spec=importlib.util.spec_from_file_location('duck_story',CLIP/'story.py'); story=importlib.util.module_from_spec(spec); spec.loader.exec_module(story)
    combined={'name':'duck_town','fps':FPS,'set':'duck_square','frames':[],'actors':{'moxie':'moxie','flip':'flip'},'captions':[],'effects':[],'props':[],'events':[],'held':{}}
    cut=0
    for i,(name,t0,t1,set_name,fn) in enumerate(story.SEGMENTS):
        d=story.build(i).bake(FPS); anim.save(d,str(CLIP/'segs'/str(i)/'bake.json')); f0,f1=story.frames_of(t0,t1)
        assert f0==len(combined['frames']), (i,f0,len(combined['frames']))
        base,end=f0/FPS,f1/FPS
        combined.setdefault('joint_order',d['joint_order'])
        for fr in d['frames']:
            fr=dict(fr); fr['t']=round(len(combined['frames'])/FPS,5); fr['cut']=cut+fr.get('cut',0); combined['frames'].append(fr)
        cut += max([fr.get('cut',0) for fr in d['frames']] or [0])
        for key in ('effects','events'):
            for e in d.get(key,[]):
                e=dict(e); e['t']=round(e['t']+base,5); combined[key].append(e)
        for actor,items in d.get('held',{}).items():
            for item,t_start,t_end in items:
                combined['held'].setdefault(actor,[]).append([item,round(t_start+base,5),round(t_end+base,5)])
        for pr in d.get('props',[]):
            combined['props'].append(shifted_prop(pr,base,end))
    assert len(combined['frames'])==TOTAL, len(combined['frames'])
    anim.save(combined,str(BAKE))
    print(f'BAKE: {TOTAL} frames, {len(combined["props"])} timed props, {len(combined["effects"])} effects',flush=True)


def render_chunk(lo,hi,samples):
    FRAMES.mkdir(parents=True,exist_ok=True)
    cmd=['blender','-b','--python',str(WRAPPER),'--',str(BAKE),str(FRAMES),'--res','360x640','--samples',str(samples),'--quality','preview','--frames',f'{lo}-{hi}']
    log=CLIP/'render.log'
    print(f'RENDER {lo}-{hi} ({hi-lo+1} frames) samples={samples}',flush=True)
    with log.open('a',encoding='utf8') as f:
        f.write('\n--- '+ ' '.join(cmd)+' ---\n'); f.flush()
        proc=subprocess.Popen(cmd,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1'),stdout=f,stderr=subprocess.STDOUT)
        while proc.poll() is None:
            time.sleep(5)
        rc=proc.wait()
    if rc!=0 or 'RENDERED' not in log.read_text(errors='replace')[-5000:]:
        raise RuntimeError(f'Blender failed ({rc}); see {log}')
    got=valid_set(FRAMES,lo,hi)
    if len(got)!=hi-lo+1:
        raise RuntimeError(f'only {len(got)}/{hi-lo+1} valid frames in {lo}-{hi}')
    print(f'CHECKPOINT {hi}/{TOTAL}',flush=True)


def render(samples,chunk):
    for lo in range(1,TOTAL+1,chunk):
        hi=min(TOTAL,lo+chunk-1); got=valid_set(FRAMES,lo,hi)
        if len(got)==hi-lo+1:
            print(f'REUSE {lo}-{hi}',flush=True); continue
        first=next(n for n in range(lo,hi+1) if n not in got)
        render_chunk(first,hi,samples)


def write_documents():
    tm=json.loads((CLIP/'timings.json').read_text()); words,times=tm['words'],tm['times']
    plan=json.loads((CLIP/'plan.json').read_text())['beats']; k=0; out=[]; script=['IN THIS TOWN: I\'M FINE!','Original 80-second Roblox-style comedy short','','CAST','Moxie — pink ponytail, violet hoodie, pink sneakers; fearless prankster.','Flip — cyan hair, yellow safety jacket, cyan sneakers; junior safety officer.','','SCRIPT','']
    def stamp(t):
        ms=round(t*1000); h=ms//3600000; ms%=3600000; m=ms//60000; ms%=60000; s=ms//1000; ms%=1000
        return f'{h:02}:{m:02}:{s:02},{ms:03}'
    for i,b in enumerate(plan,1):
        n=len(b['text'].split()); t0=times[k][0]; t1=times[k+n-1][1]; k+=n
        out.append(f'{i}\n{stamp(t0)} --> {stamp(t1)}\n{b["text"]}\n')
        script += [f'{i:02}. {stamp(t0)[:-4]} – {stamp(t1)[:-4]}', f'NARRATOR: {b["text"]}', '']
    assert k==len(words)
    (ROOT/'duck_town.srt').write_text('\n'.join(out),encoding='utf8')
    script += ['END: 01:20.00 — final squeak and APPROVED sign.']
    (ROOT/'duck_town_script.txt').write_text('\n'.join(script)+'\n',encoding='utf8')


def postprocess():
    GRADED.mkdir(parents=True,exist_ok=True); pairs=[]
    for n in range(1,TOTAL+1):
        src=frame_path(FRAMES,n); dst=frame_path(GRADED,n)
        if not valid(src): raise RuntimeError(f'missing frame {n}')
        pairs.append((str(src),str(dst)))
    print('POST: grading',len(pairs),'frames',flush=True); grade.grade_files(pairs,'vivid',jobs=1)
    tm=json.loads((CLIP/'timings.json').read_text()); words,times=tm['words'],tm['times']; caps=[[0.0,2.4,"IN THIS TOWN\nI'M FINE!",'title']]
    for k,w in enumerate(words):
        t0=times[k][0]; t1=times[k+1][0] if k+1<len(words) else min(times[k][1]+0.12,SECONDS)
        text=w.strip('".,!?;:¿¡').lower()
        if text: caps.append([t0,t1,text,'word'])
    post.captions(str(GRADED),{'fps':FPS,'captions':caps,'effects':[]})
    data=json.loads(BAKE.read_text()); fx,bed=foley.segment(data,0,'duck_square',None)
    for e in data.get('effects',[]):
        if e['kind']=='sfx': fx.append([round(e['t'],3),e['name'],e.get('gain',1.0),e.get('dur')])
    fx=sorted([e for e in fx if e[0]<SECONDS],key=lambda e:e[0]); (CLIP/'sfx.json').write_text(json.dumps(fx)); (CLIP/'amb.json').write_text('[]')
    print('POST: mixing narration, music and effects',flush=True)
    subprocess.run([sys.executable,str(ROOT/'audio_tools'/'mix.py'),f'{SECONDS:.3f}'],cwd=CLIP,env=dict(os.environ,MUSIC_DB='21'),check=True)
    cmd=['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',str(GRADED/'%04d.png'),'-i',str(CLIP/'audio'/'final_audio.wav'),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-frames:v',str(TOTAL),'-t',str(SECONDS),'-movflags','+faststart',str(OUT)]
    subprocess.run(cmd,cwd=ROOT,check=True)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_type,width,height,r_frame_rate,nb_frames,channels','-of','json',str(OUT)],text=True))
    v=next(s for s in meta['streams'] if s['codec_type']=='video'); a=next(s for s in meta['streams'] if s['codec_type']=='audio')
    assert abs(float(meta['format']['duration'])-SECONDS)<0.01
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(360,640,'24/1',TOTAL)
    assert a['channels']==2
    write_documents(); print(meta,flush=True); print(f'DONE: {OUT} ({OUT.stat().st_size} bytes)',flush=True)


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--samples',type=int,default=2); ap.add_argument('--chunk',type=int,default=120); ap.add_argument('--post-only',action='store_true'); ap.add_argument('--bake-only',action='store_true'); a=ap.parse_args()
    if not a.post_only:
        make_bakes()
    if a.bake_only: return
    if not a.post_only:
        render(a.samples,a.chunk)
    postprocess()

if __name__=='__main__': main()
