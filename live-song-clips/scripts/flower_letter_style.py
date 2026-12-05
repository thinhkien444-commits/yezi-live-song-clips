"""Shared layout and reviewed song timing for the fifth live-song style."""
from pathlib import Path
import math, shutil, json, subprocess
TRACKS=('花笺 · 引句','花笺 · 承句','花笺 · 关键词')
DECOR='花笺 · 晕染与线画'
MOTIFS={'flower','bird','steps','cloud','stream','road','none'}
SLOTS={1:[2],2:[0,2],3:[0,1,2]}
PALETTE=('FFF0D6','FFB09F','FFF0CF')

def typeface():
    direct=Path('/System/Library/Fonts/Supplemental/Hanzipen.ttc')
    if direct.is_file(): return direct
    f=next(Path('/System/Library/AssetsV2').glob('com_apple_MobileAsset_Font*/*/AssetData/Hanzipen.ttc'),None)
    if not f: raise ValueError('请在字体册下载翩翩体-简（HanziPen SC）。')
    return f

def nominal(slot,t):
    if slot<2: return (83,92)[slot]
    return 182 if len(t)<=2 else 153 if len(t)==3 else 120

def scene_for(song):
    cap=song.get('captions',[]); body=song['end']-song['start']; opening=song.get('opening')
    spans=[(0,body,0)]
    if opening:
        lo,hi=opening['start'],opening['end']
        spans=[(lo,hi,0),(0,body,hi-lo)]
    length=body+spans[-1][2]; groups=[]
    for cue in cap:
        parts=cue.get('parts'); offsets=cue.get('offsets')
        if not isinstance(parts,list) or len(parts) not in SLOTS or any(not isinstance(x,str) or not x.strip() or '\n' in x for x in parts):
            raise ValueError('花笺歌词用 parts 填一至三个非空短语。')
        if ''.join(''.join(parts).split())!=''.join(cue['text'].split()):
            raise ValueError('花笺分行文字与该句唱词不一致。')
        if not isinstance(offsets,list) or len(offsets)!=len(parts) or any(not isinstance(x,(int,float)) or not math.isfinite(x) for x in offsets) or offsets[0]!=0 or any(b<=a for a,b in zip(offsets,offsets[1:])) or offsets[-1]>=cue['end']-cue['start']:
            raise ValueError('offsets 从 0 起按短语顺序记录相对该句起音的秒数，末项须早于收声。')
        if cue.get('motif','none') not in MOTIFS: raise ValueError('未识别的花笺线画。')
    for lo,hi,shift in spans:
        for cue in cap:
            a=max(lo,cue['start']); b=min(hi,cue['end'])
            if a>=b: continue
            groups.append(dict(a=a-lo+shift,b=b-lo+shift,parts=cue['parts'],words=[max(0,cue['start']+o-a) for o in cue['offsets']],shape=cue.get('motif','none'),english=cue.get('english','')))
    coda=song.get('flower_coda')
    if coda and (not isinstance(coda.get('title'),str) or not coda['title'].strip() or not 0<=coda['start']<length or (groups and coda['start']<groups[-1]['b'])):
        raise ValueError('花笺落款应在最后实唱结束后、成片结束前出现，且须提供标题。')
    return {'duration':length,'groups':groups,'coda':coda}

def native_fonts(assets):
    from fontTools.ttLib import TTFont
    folder=assets/'fonts'; folder.mkdir(exist_ok=True); out=[]
    for ix,name in ((0,'Regular'),(2,'Bold')):
        dest=folder/f'HanziPenSC-{name}.ttf'
        f=TTFont(typeface(),fontNumber=ix)
        try:f.save(dest)
        finally:f.close()
        out.append(dest)
    return out

def native_rows(song,fps):
    scene=scene_for(song)
    for g in scene['groups']:
        end=round(g['b']*fps)/fps
        for slot,t,o in zip(SLOTS[len(g['parts'])],g['parts'],g['words']):
            start=round((g['a']+o)*fps)/fps
            if start<end: yield slot,t,start,end
        if g['english']:yield 3,g['english'],round(g['a']*fps)/fps,end

def add_native_text(timeline,song,fonts,text,text_bounds):
    from export_jianying import EN_FONT,font_path
    tracks=[[] for _ in range(4)]; fps=timeline.data.get('fps',30)
    for slot,line,a,b in native_rows(song,fps):
        duration=b-a
        if slot==3:
            item=text(line,a,b,.47,.69,7,'FFF0D6',font_path(EN_FONT))
        else:
            sz=nominal(slot,line)/6.5
            font=fonts[slot==2]; left=.117
            while (text_bounds(line,left,.5,sz,font,'left')[1][2]>.54 and sz>5): sz-=.3
            if text_bounds(line,left,.5,sz,font,'left')[1][2]>.54: raise ValueError('花笺歌词行太长，请按乐句重新分组。')
            y=(.174,.230,.309)[slot]
            item=text(line,a,b,left,y,sz,PALETTE[slot],font,align='left',fade=(min(.18,duration/4),min(.13,duration/4)),shadow_alpha=.22 if slot==2 else 0)
            item['clip']['rotation']=(-2.3,1.6,-2.6)[slot]
        tracks[slot].append(item)
    for name,items in zip((*TRACKS,'英文字幕'),tracks):timeline.track('text',name,items)

def add_native_decor(timeline,song,assets,target,length):
    from export_jianying import segment,transform,us
    path=Path(song.get('flower_decor','')).expanduser()
    if not path.is_file(): raise ValueError('先用花笺 prepare.py --decor 输出透明 MOV，再把文件路径填入 flower_decor。')
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
    stream=next((s for s in meta['streams'] if s['codec_type']=='video'),{})
    if (stream.get('width'),stream.get('height'))!=(1080,1920) or 'a' not in stream.get('pix_fmt','').replace('gray','') or abs(float(meta['format']['duration'])-length)>.06:
        raise ValueError('花笺装饰轨须是与成片等长的 1080×1920 透明视频。')
    name='花笺装饰.mov';shutil.copy2(path,assets/name)
    m=timeline.add('videos',type='video',width=1080,height=1920,duration=us(length),path=str(target/'materials'/name),material_name=name,check_flag=62978047,crop={})
    timeline.track('video',DECOR,[segment(m,0,length,0,transform(),0.0,timeline.video_refs)])
