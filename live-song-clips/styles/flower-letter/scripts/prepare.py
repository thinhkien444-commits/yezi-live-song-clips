"""Build a reusable Remotion project from a reviewed live-song edit, then optionally render it."""
import argparse,json,math,os,shutil,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'scripts'))
from flower_letter_style import scene_for,SLOTS,PALETTE,nominal,typeface
from lyric_timing import check_lyric_timing
from letter_art import art
def run(*args,cwd=None):
    subprocess.run([str(a) for a in args],cwd=cwd,check=True)
def dump(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2))
def title_card(coda,pub,font):
    im=Image.new('RGBA',(596,224)); d=ImageDraw.Draw(im)
    for text,size,index,color,xy in [(coda['title'],143,2,'#fff0cf',(6,1)),(coda.get('venue',''),48,0,'#ffb09f',(10,164))]:
        if not text: continue
        while size>12:
            f=ImageFont.truetype(str(font),size,index=index)
            if f.getlength(text)<=580: break
            size-=1
        d.text(xy,text,font=f,fill=color,anchor='lt')
    im.save(pub/'coda.png')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path);ap.add_argument('project',type=Path)
    ap.add_argument('--song',type=int,default=1);ap.add_argument('--clip',type=Path,help='已经剪好、与剪辑表时长相同的干净9:16画面')
    ap.add_argument('--audio',type=Path,help='可选，已对齐成片的独立现场原声');ap.add_argument('--runtime',type=Path,help='装有本机Remotion的项目目录')
    ap.add_argument('--render',action='store_true');ap.add_argument('--decor',action='store_true');p=ap.parse_args()
    songs=json.loads(p.plan.read_text(encoding='utf-8-sig'))['songs']
    if not 1<=p.song<=len(songs):ap.error('歌曲序号超出范围')
    song=songs[p.song-1]
    if song.get('style')!='flower-letter':ap.error('该歌曲的 style 应为 flower-letter')
    check_lyric_timing(song,song['title'])
    scene=scene_for(song);font=typeface()
    if p.render and not p.clip:ap.error('输出预览需要 --clip')
    if p.project.exists():ap.error('该工程路径已存在，请为新版本选择新目录')
    runtime=p.runtime or (Path(os.environ['REMOTION_PROJECT']) if 'REMOTION_PROJECT' in os.environ else (Path.cwd()/'remotion-studio' if (Path.cwd()/'remotion-studio/node_modules').is_dir() else Path.cwd()))
    modules=runtime.resolve()/'node_modules'
    if not (modules/'@remotion/cli/remotion-cli.js').is_file():ap.error('用 --runtime 指向装有 Remotion 的本地项目')
    if p.clip:
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p.clip)]))['streams']
        video=next(s for s in meta if s['codec_type']=='video')
        if abs(int(video['width'])/int(video['height'])-9/16)>.015:ap.error('请先从原片确定9:16构图')
        if 'duration' in video and abs(float(video['duration'])-scene['duration'])>.09:ap.error('输入画面与剪辑表时长不同')
        if not p.audio and not any(t['codec_type']=='audio' for t in meta):ap.error('画面不含声音，请用 --audio 提供同期声')
        if p.audio:
            dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(p.audio)]))
            if dur<scene['duration']-.05:ap.error('同期原声短于选段')
    out=p.project.resolve();pub=out/'public';src=out/'src';pub.mkdir(parents=True);src.mkdir()
    shutil.copy2(HERE.parent/'assets/Composition.jsx',src/'index.jsx')
    for f in ('tsconfig.json','remotion.config.ts'):shutil.copy2(HERE.parent/'assets'/f,out/f)
    (out/'node_modules').symlink_to(modules,target_is_directory=True)
    dump(out/'package.json',{'name':'flower-letter-live','version':'1.0.0','private':True});dump(src/'scene.json',scene)
    records=[]
    for i,g in enumerate(scene['groups']):
        rows=[]
        for slot,t in zip(SLOTS[len(g['parts'])],g['parts']):
            sz=nominal(slot,t);img,k=art(t,sz,slot==2,'#'+PALETTE[slot],font)
            # Leave the adjacent drawing lane clear, including the per-letter tilt.
            w,h=img.width/k,img.height/k;scale=min(1,462/w)
            if sz*scale<45:raise ValueError('花笺歌词行过长，请重新分行。')
            name=f'text-{i}-{slot}.png';img.save(pub/name)
            rows.append(dict(src=name,w=w*scale,h=h*scale,value=t,slot=slot))
        records.append(rows)
    dump(src/'text.json',records)
    if scene['coda']:title_card(scene['coda'],pub,font)
    if p.clip:
        # Preserve the cut and its audio. Normalize only the container when possible.
        args=['ffmpeg','-v','error','-i',p.clip.resolve()]
        if p.audio:args+=['-i',p.audio.resolve()]
        run(*args,'-map','0:v:0','-map',('1:a:0' if p.audio else '0:a:0'),'-t',scene['duration'],'-c:v','copy' if video.get('codec_name')=='h264' else 'libx264','-c:a','aac','-b:a','256k','-movflags','+faststart',pub/'performance.mp4')
    cli=['node',modules/'@remotion/cli/remotion-cli.js','render','src/index.jsx']
    if p.decor:
        run(*cli,'FlowerLetterDecor','花笺装饰.mov','--codec=prores','--prores-profile=4444','--pixel-format=yuva444p10le','--image-format=png','--muted','--concurrency=3','--log=error',cwd=out)
    if p.render:
        run(*cli,'FlowerLetter','无声画面.mp4','--crf=17','--muted','--concurrency=3','--log=error',cwd=out)
        run('ffmpeg','-v','error','-i',out/'无声画面.mp4','-i',pub/'performance.mp4','-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',out/'花笺手写.mp4')
    print(out)
if __name__=='__main__': main()
