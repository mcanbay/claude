import torch,time,sys,soundfile as sf,os;torch.set_num_threads(4)
from voxcpm import VoxCPM
import torch.nn as nn;from voxcpm.model import voxcpm2 as vm
def sar(C):   # büyük katmanlar doğrudan 16 bit açılır (bellek tasarrufu)
    o=C.__init__
    def f(self,*a,**k):
        if on[0]:k.setdefault('dtype',torch.bfloat16)
        o(self,*a,**k)
    C.__init__=f
on=[False];sar(nn.Linear);sar(nn.Embedding);K=vm.VoxCPM2Model;oi=K.__init__
def yi(self,*a,**k):
    on[0]=True
    try:oi(self,*a,**k)
    finally:on[0]=False
K.__init__=yi
t=time.time();m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu')
L=m.tts_model
for q in(L.base_lm,L.residual_lm):q.setup_cache(1,1024,L.device,torch.bfloat16)
print('HAZIR',round(time.time()-t),flush=True)
import json,glob
while 1:   # is/*.json: [cikti, metin, tohum, {ek ayar}] listesi
    J=sorted(glob.glob('is/*.json'))
    if not J:time.sleep(1);continue
    for fn,tx,sd,k in json.load(open(J[0])):
        if os.path.exists(fn):continue
        torch.manual_seed(sd);t=time.time()
        try:import numpy as np;w=np.concatenate(list(m.generate_streaming(text=tx,**{**dict(cfg_value=2.0,inference_timesteps=10,retry_badcase=False,max_len=700),**k})));sf.write(fn,w,L.sample_rate);print(fn,round(len(w)/L.sample_rate,1),'sn, uretim',round(time.time()-t,1),flush=True)
        except Exception as e:print('HATA',fn,e,flush=True)
    os.rename(J[0],J[0]+'.bitti')
