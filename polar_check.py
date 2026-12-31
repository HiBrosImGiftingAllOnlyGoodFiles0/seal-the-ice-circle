from panda3d.core import Filename
from pathlib import Path
def check(g):
 g['settings_path']=Path('probe.json')
 g['start_game']()
 cam=g['camera']
 g['change_option']('fov')
 assert cam.fov==95
 assert g['load_settings'](g['settings_path'])['fov']==95
 g['ice']()
 app=g['app']
 g['shade'].enabled=False
 for i,(x,z,yaw) in enumerate([(0,-8,0),(1,11,82),(1,11,82),(0,28,0)]):
  g['player'].position=(x,.02,z)
  g['player'].rotation_y=yaw
  g['player'].camera_pivot.rotation_x=8
  for j in range(4):
   g['polar_ocean'].tick(.6)
   g['lighting'].update(.016)
   app.graphicsEngine.renderFrame()
  app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path.cwd()/('polar%d.png'%i))))
 print('POLAR PASS')
