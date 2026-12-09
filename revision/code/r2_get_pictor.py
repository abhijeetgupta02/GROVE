import gdown,os,time
from concurrent.futures import ThreadPoolExecutor
root='private/round2/pictor'
lines=open('logs/r2_setup.log').read().split('\n')
items=[l.rsplit(' ',1) for l in lines if l.startswith(('Images/','Labels/')) and ' ' in l]
def get(it):
    path,fid=it; out=os.path.join(root,path)
    if os.path.exists(out) and os.path.getsize(out)>0: return 1
    os.makedirs(os.path.dirname(out),exist_ok=True)
    for t in range(5):
        try:
            gdown.download(id=fid,output=out+'.part',quiet=True); os.replace(out+'.part',out); return 1
        except Exception as e:
            print('retry',path,str(e)[:120],flush=True); time.sleep(15*(t+1))
    return 0
with ThreadPoolExecutor(6) as ex: ok=sum(ex.map(get,items))
print('done',ok,len(items),flush=True)
