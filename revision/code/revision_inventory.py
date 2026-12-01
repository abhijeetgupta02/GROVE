import importlib.metadata as md
import re,platform,subprocess,shutil,datetime
from revision_models import *
def main():
    tags=get('/api/tags')['models'];target=set(MODELS);current={}
    frozen=(INPUT/'freeze/models.txt').read_text()
    for x in tags:
        if x['name'] not in target:continue
        m=re.search('^'+re.escape(x['name'])+r'\s+([0-9a-f]+)\s+(\d+ GB)',frozen,re.M)
        current[x['name']]=dict(digest=x['digest'],downloaded_bytes=x['size'],archived_digest_prefix=m[1],archived_display_size=m[2],same_digest_prefix=x['digest'].startswith(m[1]),details=x.get('details'))
    v=dict(at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),model=get('/api/version')['version'],official_build_sha256='015261f434d31d7f0781f8ba6b59cc8e1f70ecb562a4e6db44dfdd5e02f7e562',windows_ollama='0.40.14',mac_arch=platform.machine(),macos=platform.mac_ver()[0],chip=subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip(),memory_bytes=int(subprocess.check_output(['sysctl','-n','hw.memsize'],text=True)),free_disk_bytes=shutil.disk_usage(ROOT).free,python=platform.python_version(),modules={n:md.version(n) for n in ['numpy','scipy','pandas','pyarrow','pillow','requests','torch','torchvision','transformers','open_clip_torch','imagehash','scikit-learn','matplotlib','onnxruntime']},models=current)
    (ROOT/'logs/runtime_inventory.json').write_text(json.dumps(v,indent=2)+'\n')
    print([(s,a['same_digest_prefix']) for s,a in current.items()])
if __name__=='__main__':main()

