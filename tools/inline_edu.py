import os as _os
HERE=_os.path.dirname(_os.path.abspath(__file__)); ROOT=_os.path.abspath(_os.path.join(HERE,'..'))

h=open(_os.path.join(ROOT,'public','index.html'),encoding='utf-8').read(); s=open(_os.path.join(HERE,'edu.js'),encoding='utf-8').read()
a=h.index('/*EDU-BEGIN*/'); b=h.index('/*EDU-END*/')
h=h[:a]+'/*EDU-BEGIN*/\n'+s+'\n'+h[b:]
open(_os.path.join(ROOT,'public','index.html'),'w',encoding='utf-8').write(h); print('inlined')
