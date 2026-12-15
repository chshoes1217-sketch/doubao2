from PIL import Image, ImageFilter
import numpy as np, glob, os
from scipy import ndimage
os.makedirs('workspace/naiwa-ppt/dance_alpha',exist_ok=True)
frames=[]
for path in sorted(glob.glob('workspace/naiwa-ppt/dance_frames/f*.png')):
    im=Image.open(path).convert('RGB'); a=np.asarray(im).astype(int)
    near_white=(a.min(axis=2)>232)&((a.max(axis=2)-a.min(axis=2))<28)
    lab,n=ndimage.label(near_white)
    border=set(np.unique(np.concatenate([lab[0,:],lab[-1,:],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border))
    alpha=Image.fromarray(np.where(bg,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
    out=Image.merge('RGBA',(*im.split(),alpha))
    out.save('workspace/naiwa-ppt/dance_alpha/'+os.path.basename(path))
    frames.append(out)
print('frames',len(frames))
# GIF with shared palette approach per frame quantize
gif_frames=[]
for fr in frames:
    q=fr.convert('RGBA').quantize(colors=255,method=Image.FASTOCTREE)
    gif_frames.append(q)
gif_frames[0].save('workspace/naiwa-ppt/秋_跳舞动态素材.gif',save_all=True,append_images=gif_frames[1:],
                   duration=83,loop=0,optimize=True,transparency=0,disposal=2)
print('gif saved')
