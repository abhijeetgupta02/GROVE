from revision_images import *
import torch, imagehash
from PIL import Image
from collections import Counter
# The submitted grounding module specifies OpenAI weights and QuickGELU.
import open_clip
def main():
    names=gd.g203()['names']+gd.list_ids('calibration')+gd.list_ids('final')
    hashes=[]
    for name in names:
        with Image.open(image_path(name)) as im:hashes.append(str(imagehash.dhash(im,hash_size=16)))
    (ROOT/'private/hashes.json').write_text(json.dumps(dict(zip(names,hashes))))
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    model,_,pre=open_clip.create_model_and_transforms('ViT-B-32',pretrained='openai',device=device,force_quick_gelu=True,cache_dir=str(ROOT/'private/clip_weights'))
    model.eval();vec=[]
    with torch.inference_mode():
        for start in range(0,len(names),16):
            images=[]
            for name in names[start:start+16]:
                with Image.open(image_path(name)) as im:images.append(pre(im.convert('RGB')))
            x=model.encode_image(torch.stack(images).to(device)).float()
            vec.extend(torch.nn.functional.normalize(x,dim=1).cpu().numpy())
    np.savez_compressed(ROOT/'private/clip_features.npz',names=np.array(names),vectors=np.array(vec),device=device)
if __name__=='__main__':main()

