import numpy as np,zipfile,glob,pathlib
z=zipfile.ZipFile(glob.glob('upload/emo*zip')[0])
for n in z.namelist()[1:]:
 b=z.read(n);p=pathlib.Path('decoded')/pathlib.Path(n).name;p.parent.mkdir(exist_ok=True)
 if p.suffix!='.mot':
  i=np.arange(len(b),dtype=np.uint8)
  b=(np.frombuffer(b,np.uint8)-(213^(i&170))).tobytes()
 p.write_bytes(b)
