import onnxruntime as ort,numpy as np,glob,sys,os
from PIL import Image
q=int(sys.argv[1]);o=ort.SessionOptions();o.intra_op_num_threads=2
s=ort.InferenceSession("depth_anything_v2_vitb.onnx",o); M=np.array([.485,.456,.406]);S=np.array([.229,.224,.225])
fs=[f for f in sorted(glob.glob("f/*/*.png")) if "f/2_1/" not in f]
for f in fs[q::2]:
    g=f[:-3]+"npy"
    if os.path.exists(g): continue
    a=((np.asarray(Image.open(f).convert("RGB").resize((518,518)),np.float32)/255-M)/S).transpose(2,0,1)[None].astype(np.float32)
    np.save(g,s.run(None,{"l_x_":a})[0][0].astype(np.float16))
