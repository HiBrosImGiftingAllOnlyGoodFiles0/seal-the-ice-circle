uniform sampler2D weatherMap;
uniform float seconds;
vec3 sunDir(){return normalize(vec3(.27,.069,1.));}
vec3 horizon(vec3 d){
 float h=max(d.y,0.),glow=clamp(dot(d,sunDir()),0.,1.);
 vec3 sky=mix(vec3(.65,.355,.32),vec3(.033,.055,.133),1.-exp(-6.8*h));
 sky+=vec3(.65,.246,.04)*pow(glow,8.)*exp(-abs(h-.067)*12.);
 vec2 p=d.xz/(h+.047)*.082+vec2(seconds*.013,seconds*.002);
 float v=texture2D(weatherMap,p).b*.55+texture2D(weatherMap,p*3.31-vec2(seconds*.019,0.)).b*.28+texture2D(weatherMap,p*11.).b*.17;
 float clouds=smoothstep(.0,.063,d.y)*smoothstep(.27,.63,v)*smoothstep(.012,.174+v*.03,h+v*.104);
 vec3 shade=mix(vec3(.415,.356,.403),vec3(.058,.085,.16),smoothstep(.33,.72,v));
 sky=mix(sky,shade+vec3(.44,.16,.054)*pow(glow,15.)*(1.-v),clouds);
 sky+=vec3(1.,.59,.17)*(pow(glow,370.)*.57+smoothstep(.99974,.99991,glow)*1.6)*(1.-.82*clouds);
 float gust=.5+.5*sin(seconds*.57);
 return mix(vec3(.26,.31,.41),sky,smoothstep(-.016,.052,d.y))*(1.-gust*.13);
}
uniform vec3 swimmer;
vec3 sea(vec3 pos,vec3 eye){
 vec2 p=pos.xz;
 float t=seconds*1.89;
 vec2 waves=texture2D(weatherMap,p*vec2(.053,.11)+t*vec2(.024,-.018)).rg+
 texture2D(weatherMap,p.yx*vec2(.19,.072)-t*vec2(.026,.009)).gr-1.;
 waves+=.25*vec2(sin(p.x*1.4+p.y*.74+t),sin(p.y*2.4-p.x*.65-t*1.42));
 vec3 n=normalize(vec3(waves.x*.18,1.,waves.y*.146));
 vec3 r=reflect(-eye,n);r.y=abs(r.y);
 float fr=pow(1.-clamp(dot(eye,n),0.,1.),4.);
 vec3 c=mix(vec3(.028,.095,.146)+waves.y*.035,horizon(r)*vec3(.77,.84,.96),.32+.59*fr);
 c+=vec3(1.,.54,.22)*pow(clamp(dot(r,sunDir()),0.,1.),180.)*.82;
 float radius=length(p-swimmer.xy);
 if(swimmer.z>.5 && abs(p.y-34.2)<4.5 && abs(p.x)<4.5){
   vec2 uv=p-vec2(0.,34.2);
   float angle=atan(uv.x,uv.y)-.22*sin(seconds*.42);
   float i=floor(angle*0.95492966+.5);
   float a=i*1.04719755+.22*sin(seconds*.42);
   float r=2.48+.21*sin(seconds*.91+mod(i,6.));
   radius=min(radius,length(uv-r*vec2(sin(a),cos(a))));
 }
 if(radius<1.24){
   float ring=fract(radius*2.35-seconds*.78+waves.x*.17);
   float foam=(1.-smoothstep(.018,.105,abs(ring-.5)))*(1.-smoothstep(.28,1.24,radius));
   c+=vec3(.34,.62,.67)*foam;
 }
 float cap=smoothstep(-.38,-.2,pos.y)*smoothstep(.44,.76,texture2D(weatherMap,p*.26+t*.035).b);
 return mix(c+cap*vec3(.43,.48,.56),vec3(.26,.31,.41),smoothstep(16.,64.,distance(eyePos,pos)));
}
vec3 abyss(vec3 ray){
 vec2 q=ray.xz/(.48+max(0.,ray.y));
 float shaft=texture2D(weatherMap,q*.148+vec2(seconds*.024,0.)).b;
 float veil=texture2D(weatherMap,q*.27-vec2(0.,seconds*.029)).b;
 return mix(vec3(.006,.033,.071),vec3(.045,.37,.47),smoothstep(-.42,1.,ray.y)*(.38+.74*shaft+.24*veil));
}
