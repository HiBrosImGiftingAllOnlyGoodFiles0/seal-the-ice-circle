from panda3d.core import Filename
from pathlib import Path
def check(g):
 g['start_game']();g['ice']()
 p=g['player'];app=g['app'];storm=g['storm']
 g['time'].dt=.05
 def snap(name):
  for _ in range(3):app.graphicsEngine.renderFrame()
  app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path.cwd()/('storm-'+name+'.png'))))
 for _ in range(14):g['update']()
 g['dark']=0;g['shade'].color=g['color'].rgba32(0,0,0,0)
 snap('entry')
 for j in range(2):
  if j:
   g['drop']((4.52,-.72,-5));g['setphase']('follow');p.position=(0,0,2);g['update']()
  z=p.z;phase=g['phase']
  p.x=4.9 if not j else -4.8
  for k in range(130):
   g['update']()
   if k in (19,47,78,98):snap(str(j)+'-'+str(k))
  assert storm.t is None and p.enabled and abs(p.x)<1 and abs(p.z-z)<.2
  assert g['phase']==phase and g['carrying']==(not j)
  assert g['camera'].parent==p.camera_pivot
  print('STORM PASS',phase,p.position)
 for x,z in [(0,.1),(0,8),(0,18.43),(1.84,20),(0,25),(0,30.1)]:
  p.position=(x,0,z)
  g['update']()
  assert storm.t is not None,(x,z)
  for _ in range(128):g['update']()
  assert storm.t is None and abs(p.z-2)<.1 and p.enabled
 print('OPEN WATER PASS: both detours, missed jumps, raft edge and final shore')
