from PIL import Image, ImageDraw, ImageFont

def art(t,sz,bold,ink,font):
 k=1.35; fontsize=round(sz*k); face=ImageFont.truetype(str(font),fontsize,index=2 if bold else 0)
 png=Image.new('RGBA',(round((len(t)+1)*fontsize*1.1),int(fontsize*2)))
 cursor=6*k
 for j,ch in enumerate(t):
  tile=Image.new('RGBA',(int(fontsize*2),int(fontsize*2))); dr=ImageDraw.Draw(tile); w=round(k*0.55) if not bold else 0
  dr.text((fontsize,fontsize),ch,font=face,anchor='mm',fill=ink,stroke_fill=ink,stroke_width=w)
  tilt=([-2.1,2.5,-1.6,1.2] if bold else [-2.6,1.2,2.1,-1.4])[j%4]
  tile=tile.rotate(tilt,resample=Image.Resampling.BICUBIC)
  bbox=tile.getbbox()
  if bbox is None:
   cursor+=sz*k*.28; continue
  tile=tile.crop((bbox[0],0,bbox[2],tile.height))
  png.alpha_composite(tile,(round(cursor),[0,round(-2*k),round(1*k),0][j%4])); cursor+=tile.width+sz*k*(.045 if bold else .105)
 png=png.crop(png.getbbox()); pad=round(12*k)
 out=Image.new('RGBA',(png.width+pad*2,png.height+pad*2))
 if bold:
  shadow=Image.new('RGBA',out.size);sil=Image.new('RGBA',png.size,'#764850');sil.putalpha(png.getchannel('A')); shadow.alpha_composite(sil,(pad+round(2*k),pad+round(4*k)));out=Image.alpha_composite(out,shadow)
 out.alpha_composite(png,(pad,pad));return out, k
