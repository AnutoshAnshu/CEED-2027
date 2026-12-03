import sys
from PIL import Image
def sheet(files, out, w=1800, hmax=420):
    ims=[Image.open(f).convert('RGB') for f in files]
    ims=[i.resize((int(i.width*hmax/i.height), hmax)) for i in ims]
    W=sum(i.width for i in ims)+24*len(ims); S=Image.new('RGB',(W,hmax),'white'); x=0
    for i in ims: S.paste(i,(x,0)); x+=i.width+24
    if W>w: S=S.resize((w,int(hmax*w/W)))
    S.save(out)
if __name__=='__main__':
    sheet(sys.argv[2:], sys.argv[1])
