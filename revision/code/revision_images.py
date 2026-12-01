from revision_data import *
import hashlib
DEV_DIR=PACKET/'data/grove203/encoded_q95'
def image_path(i):
    if '.' in i:return DEV_DIR/(i+'.q95.jpg')
    return INPUT/'tools/cs10k_q95'/(i+'.q95.jpg')
def prepare():
    ids=gd.list_ids('calibration')+gd.list_ids('final')
    gd.prepare_cs(ids)
    stats={}
    for exp,part in [('e40','calibration'),('e50','final'),('e12','development')]:
        ids=gd.g203()['names'] if part=='development' else gd.list_ids(part)
        rec=st.gcl.load_results(exp,'d3:27b','h')
        match=sum(hashlib.sha256(image_path(i).read_bytes()).hexdigest()==rec[i]['image_sha256'] for i in ids)
        stats[part]={'equal_bytes':match,'total':len(ids)}
    save('image_encoding_check',stats)
    print('Image bytes versus saved model calls:',stats,flush=True)
if __name__=='__main__':prepare()

