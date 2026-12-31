"""The storm checkpoint belongs to the current run; never snapshot open water."""
from math import floor,sin,cos,degrees,atan2
from ursina import Vec3,camera,color,Entity,scene
from polar_ocean import span

def ease(x):
 x=max(0.,min(1.,x))
 return x*x*(3-2*x)

from leads import footing as edge, Leap

class Storm:
 def __init__(self,g):
  self.g=g
  self.t=None
  self.leap=Leap(g)
  self.last=None
  self.pulse=0
  self.icon=Entity(parent=camera.ui,model='quad',scale=.064,y=-.426,z=-.48,enabled=False,texture='save_pup.png',add_to_scene_entities=False)
  self.icon.model.setTexture(g['texload']('assets/save_pup.png'),10)
  self.checkpoint()
 def checkpoint(self):
  g=self.g;p=g['player'];s=g['seal'];ice=g['ice_encounter']
  x,z=p.x,p.z
  if edge(x,z)[0]<=0 or self.leap.age is not None:return
  self.last=(g['phase'],x,z,p.rotation_y,p.camera_pivot.rotation_x,g['elapsed'],g['freeze'],g['carrying'],Vec3(s.position),Vec3(s.rotation),ice.age)
  self.pulse=1.55
 def start(self,nx,nz):
  g=self.g;p=g['player'];s=g['seal']
  self.t=0.;self.normal=Vec3(nx,0,nz)
  gap=edge(p.x,p.z)[0]
  self.bank=Vec3(p.x,0,p.z)+self.normal*gap
  g['last_layout']=None
  for panel in g['plates']:panel.enabled=False
  self.origin=Vec3(camera.world_position)
  self.oldRot=Vec3(camera.world_rotation)
  self.fov=camera.fov
  g["ice_encounter"].glitch.enabled=False
  camera.parent=scene
  if g['carrying']:g['drop'](self.bank+self.normal*1.45+Vec3(0,-.68,0))
  self.fromSeal=Vec3(s.position)
  p.enabled=False;p.cursor.enabled=False
  self.icon.enabled=False
  for k in ('hint','hud','chapter','subtitle'):g[k].enabled=False
  g['sound']('ice_crack')
 def restore(self):
  g=self.g;p=g['player'];s=g['seal'];ice=g['ice_encounter']
  _,x,z,yaw,pitch,g['elapsed'],g['freeze'],carry,sp,sr,ice.age=self.last
  p.position=(x,.02,z);p.air_time=0;p.rotation_y=yaw;p.camera_pivot.rotation_x=pitch
  camera.parent=p.camera_pivot;camera.position=(0,0,0);camera.rotation=(0,0,0);camera.fov=self.fov
  if carry:g['pick']()
  else:g['drop'](sp)
  s.rotation=sr;s.visual.rotation=(0,0,0)
  ice.crack.enabled=ice.age is not None
  ice.glitch.enabled=False
  p.enabled=True;p.cursor.enabled=True
  for k in ('hint','hud','chapter','subtitle'):g[k].enabled=True
  g['last_layout']=None;g['dark']=1.;self.t=None
  g['announce']('Снова на льду. Следи за кромкой.' if g['settings']['language']=='ru' else 'Back on the ice. Watch the edge.',2.8)
  g['apply_audio_mix']()
 def tick(self,dt):
  g=self.g;p=g['player'];o=g['polar_ocean'];s=g['seal']
  if self.t is None:
   if self.leap.update(dt,o):return False
   gap,nx,nz=edge(p.x,p.z)
   if gap>0 and (self.last[0]!=g['phase'] or (gap>.69 and abs(p.z-self.last[2])>=4.2)):self.checkpoint()
   self.pulse=max(0,self.pulse-dt)
   self.icon.enabled=self.pulse>0
   self.icon.x=-camera.aspect_ratio*.5+.065
   self.icon.rotation_z=360*self.pulse/1.55
   if gap>0:return False
   self.start(nx,nz)
  for k in ('hint','hud','chapter','subtitle'):g[k].enabled=False
  for panel in g["plates"]:panel.enabled=False
  before=self.t
  self.t+=dt;t=self.t
  if t>=6.25:
   self.restore()
   return True
  n=self.normal
  if before<.72<=t:g['sound']('water')
  if before<3.45<=t:g['sound']('water')
  if before<1.48<=t:g['apply_audio_mix']()
  # Fall facing the rim. The pup runs up, waits, then dives after the viewer.
  f=ease(t/.91);d=ease((t-2.45)/3.37)
  target=self.bank+n*(2.42+.91*d)+Vec3(0,-.31-2.34*d+.047*sin(t*6),0)
  camera.position=self.origin*(1-f)+target*f
  yaw=degrees(atan2(-n.x,-n.z))
  camera.rotation=(self.oldRot.x*(1-f)+f*(-12-6*d),self.oldRot.y+((yaw-self.oldRot.y+180)%360-180)*f,6*sin(t*3)*(1-d) if g['settings']['effects'] else 0)
  camera.fov=self.fov+(72-self.fov)*f
  run=ease(t/1.93);swim=ease((t-3.04)/2.82)
  rim=self.bank+n*.44+Vec3(0,-.64,0)
  approach=self.fromSeal*(1-run)+rim*run
  approach.y=min(-.66,approach.y)
  s.position=approach+n*(1.96*swim)+Vec3(0,.08*abs(sin(t*11))*(1-run)+.29*sin(swim*6.28)-2.33*swim+.035*sin(t*6),0)
  s.rotation_y=degrees(atan2(camera.x-s.x,camera.z-s.z))
  s.visual.rotation_y=180 if s.variant=='generated' else -115
  s.rotation_x=18*ease((t-1.6)/.47)+24*sin(swim*3.14)-24*swim
  s.visual.rotation_z=8*sin(t*4)
  for fin,side in getattr(s,'fins',[]):fin.rotation_y=side*(65+29*sin(t*9))
  g['shade'].color=color.rgba32(3,24,42,int(68*d+182*ease((t-5.14)/.9)))
  if t>5.95:g['shade'].color=color.black
  o.tick(dt);g['update_particles'](dt)
  return True
