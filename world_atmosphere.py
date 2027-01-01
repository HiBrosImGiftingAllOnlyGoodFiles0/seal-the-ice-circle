from ursina import Shader, Vec2
world_shader=Shader(name='liminal_world_035',language=Shader.GLSL,vertex='''
#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelViewMatrix;
uniform mat4 p3d_ModelMatrix;
uniform mat4 p3d_ViewProjectionMatrix;
uniform float fold;
out vec3 wp;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
in vec4 p3d_Color;
out vec2 uvs;
out vec4 vertex_color;
out vec3 view_pos;
uniform vec2 texture_scale;
uniform vec2 texture_offset;
void main(){
    gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
    wp=(p3d_ModelMatrix*p3d_Vertex).xyz;
    if(fold>0.){
        vec3 q=wp-vec3(2.,0.,2.4);
        float a=fold*1.46*sign(q.z);
        float z=q.z;
        q.z=z*cos(a)-wp.y*sin(a);
        q.y=wp.y*cos(a)+z*sin(a);
        q.x*=1.-.75*fold;
        q.y+=fold*(abs(q.x)*.5-1.);
        wp=q+vec3(2.,0.,2.4);
        gl_Position=p3d_ViewProjectionMatrix*vec4(wp,1.);
    }
    uvs=p3d_MultiTexCoord0*texture_scale+texture_offset;
    vertex_color=p3d_Color;
    view_pos=(p3d_ModelViewMatrix*p3d_Vertex).xyz;
}
''',fragment='''
#version 130
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
uniform vec4 mist_color;
uniform vec2 mist_range;
in vec2 uvs;
in vec4 vertex_color;
in vec3 view_pos;
in vec3 wp;
uniform vec4 environment;
uniform vec4 moving_shadow;
uniform int finish;
uniform sampler2D occlusion;
uniform sampler2D burnt;
uniform float burn_age;
uniform vec4 cut_plane;
uniform mat4 p3d_ViewMatrixInverse;
uniform sampler2D rough_map;
uniform sampler2D normal_map;
uniform float relief;
uniform float print_light;
uniform float ruins;
uniform float scorch;
uniform sampler2D penumbra;
const float PI=3.14159265;
vec3 brdf(vec3 albedo,vec3 n,vec3 v,vec3 l,float rough,float metal){
    vec3 h=normalize(v+l);
    float nv=max(.025,dot(n,v)),nl=max(.0,dot(n,l)),nh=max(.0,dot(n,h));
    float a=rough*rough, a2=a*a,den=nh*nh*(a2-1.)+1.;
    float D=a2/(PI*den*den+.00001);
    float k=(rough+1.)*(rough+1.)*.125;
    float G=nv/(nv*(1.-k)+k)*nl/(nl*(1.-k)+k);
    vec3 f0=mix(vec3(.04),albedo,metal);
    vec3 F=f0+(1.-f0)*pow(1.-clamp(dot(v,h),0.,1.),5.);
    vec3 spec=D*G*F/max(.001,4.*nv*nl);
    return nl*((1.-F)*(1.-metal)*albedo/PI+spec);
}
// Integrate the section of the camera ray inside the window beams.
// Stop at the shaded fragment so foreground objects occlude the shafts.
vec3 air(vec3 eye,vec3 p){
    vec3 ray=p-eye;
    float len=length(ray);
    if(len<.08||max(p.z,eye.z)<1.85)return vec3(0.);
    int steps=environment.w>2.5?12:6;
    float amount=0.;
    for(int i=0;i<12;i++){
        if(i>=steps)break;
        vec3 q=eye+ray*((float(i)+.5)/float(steps));
        float x=q.x < -1.7?-4.2:(q.x<2.1?0.:4.2);
        float dz=(x<0.?4.07:4.69)-q.z;
        vec2 pane=vec2(q.x-x+.19*dz,q.y-1.97+.61*dz);
        float inside=(1.-smoothstep(.4,.57,abs(pane.x)))*(1.-smoothstep(.38,.58,abs(pane.y)));
        float mullion=smoothstep(.01,.055,abs(pane.x))*smoothstep(.01,.045,abs(pane.y-.2));
        float density=1.;
        if(ruins>.5){
            density=1.9+.59*sin(q.x*4.+q.y*6.+environment.x*.32);
            density*=.25+.75*smoothstep(-.58,.07,sin(24.*pane.x+pane.y*2.4));
        }
        amount+=density*inside*(.26+.74*mullion)*smoothstep(0.,.16,dz)*(1.-smoothstep(.2,2.55,dz));
    }
    return vec3(.061,.108,.142)*amount*min(len,4.)/float(steps);
}
float hash(vec2 p){return fract(sin(dot(p,vec2(79.1,97.45)))*37388.8);}
float noise(vec2 p){
 vec2 f=fract(p);f=f*f*(3.-2.*f);p=floor(p);
 return mix(mix(hash(p),hash(p+vec2(1,0)),f.x),mix(hash(p+vec2(0,1)),hash(p+1.),f.x),f.y);
}
float pool(vec3 p,vec3 n,vec3 src,float reach){
 vec3 d=src-p;
 return (.28+.72*abs(dot(n,normalize(d))))*pow(max(0.,1.-length(d)/reach),2.);
}
float shadow(vec2 p, vec2 c,vec2 r){
 vec2 d=(p-c)/r;return exp(-dot(d,d)*1.95);
}
out vec4 fragColor;
void main(){
    if(dot(cut_plane,vec4(wp,1.))<-.001) discard;
    vec4 base=texture(p3d_Texture0,uvs)*p3d_ColorScale*vertex_color;
    float t=environment.x;
    vec3 p=wp;
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    vec3 eye=p3d_ViewMatrixInverse[3].xyz;
    vec3 v=normalize(eye-p);
    if(dot(n,v)<0.)n=-n;
    vec3 rgb=base.rgb;
    // Project all three maps in the same space, with an orthonormal
    // tangent frame even under the apartment's non-uniform scale.
    float level=environment.w;
    float rough=.62;
    float metal=finish==3?.79:.0;
    if(finish>0){
        // Pick exactly one projection, including at diagonal bevels.
        vec3 axis=abs(n);
        bool floorFace=axis.y>=max(axis.x,axis.z);
        vec3 T=(!floorFace && axis.x>axis.z)?vec3(0.,0.,1.):vec3(1.,0.,0.);
        vec3 B=floorFace?vec3(0.,0.,1.):vec3(0.,1.,0.);
        float frequency=finish==1?.54:finish==2?.61:finish==4?1.7:finish==5?.24:
                        finish==7?(environment.y<-.5?.33:.76):.95;
        vec2 uv=vec2(dot(p,T),dot(p,B))*frequency;
        rgb=texture(p3d_Texture0,uv).rgb*p3d_ColorScale.rgb*vertex_color.rgb;
        rough=clamp(texture(rough_map,uv).r,.14,.96);
        if(relief>0.){
            vec3 tn=texture(normal_map,uv).xyz*2.-1.;
            T=normalize(T-n*dot(T,n));
            B=normalize(B-n*dot(B,n)-T*dot(B,T));
            vec3 slope=T*tn.x+B*tn.y;
            float gain=finish==4?.78:finish==5?.95:finish==3?1.34:finish==2?1.24:1.04;
            n=normalize(n*max(tn.z,.35)+slope*gain*relief);
        }
    }
    if(environment.y< -3.5){
        // Twin safelights, then a rectangle of cool light projected from the print.
        vec3 pos=vec3(2.28,2.51,2.4);
        vec3 left=vec3(-2.28,2.51,2.4);
        vec3 lamp=pos-p;
        vec3 back=vec3(.0,2.05,2.42)-p;
        float dawn=clamp(print_light-1.,0.,1.);
        float cyan=min(1.,print_light);
        vec3 red=vec3(1.,.126,.041)*(1.-.82*dawn);
        vec3 blue=mix(vec3(.17,.46,.73),vec3(.94,.77,.51),dawn);
        float shade=1.-.69*shadow(p.xz,vec2(.0,2.29),vec2(3.3,.89))*(1.-smoothstep(.03,.32,p.y));
        vec3 lit=rgb*(vec3(.16,.19,.243)+.51*dawn);
        lit+=rgb*red*(.14+3.1*(pool(p,n,pos,4.05)+pool(p,n,left,4.05)));
        lit+=rgb*blue*(.24+cyan*1.72)*pool(p,n,vec3(.0,2.,2.41),5.4);
        lit+=red*brdf(rgb*rgb,n,v,normalize(lamp),rough,metal)*3.7/(1.+dot(lamp,lamp));
        lit+=red*brdf(rgb*rgb,n,v,normalize(left-p),rough,metal)*3.7/(1.+dot(left-p,left-p));
        if(p.y>.84 && p.y<.87){
            float ao=shadow(p.xz,vec2(.0,1.98),vec2(.52,.3))+shadow(p.xz,vec2(-1.97,2.13),vec2(.75,.66))
                     +shadow(p.xz,vec2(1.96,2.14),vec2(1.43,.62));
            lit*=1.-.76*min(1.,ao);
        }
        lit+=blue*brdf(rgb*rgb,n,v,normalize(back),rough,metal)*(1.3+cyan*3.1)/(1.+dot(back,back));
        if(p.y<.03){
            vec3 r=reflect(-v,n);
            vec2 q=p.xy+r.xy*(2.64-p.z)/max(.08,r.z);
            float panel=(1.-smoothstep(.82,1.57,abs(q.x)))*(1.-smoothstep(.49,1.05,abs(q.y-1.96)));
            lit+=panel*blue*(.11+.44*cyan)*(1.-rough)*smoothstep(.0,.27,r.z);
        }
        rgb=lit*shade/(1.+lit*.33);
    }else if(environment.y<-.5){
        // Four fixed luminaires, brushed metal and worn two-tone plaster.
        vec3 source=p.z>2.1?(p.x< -1.5?vec3(-3.2,5.72,6.6):vec3(0.,2.51,3.16)):vec3(0.,3.,-.17);
        if(environment.y< -2.5)source=vec3(0.,2.88,1.08);
        float flicker=1.-.19*pow(max(0.,sin(t*2.7)),54.)*abs(sin(t*38.));
        vec3 l=source-p;
        vec3 bulb=vec3(.96,.94,.79)*flicker;
        float lambert=.34+.66*abs(dot(n,normalize(l)));
        float occl=.56+.44*smoothstep(.0,.38,p.y);
        if(finish==7){
            rough=mix(rough,.72,smoothstep(.35,.6,noise(p.xz*1.65))*.66);
            occl=.45+.55*smoothstep(.0,.62,min(4.42-abs(p.x),abs(p.z-1.94)));
        }
        if(finish==2){
            float stain=noise(vec2(p.x+p.z,p.y*.27)*7.);
            rgb*=.81+.22*stain;
            rgb*=1.-.22*(1.-smoothstep(.0,.47,p.y))*stain;
        }
        vec3 spill=vec3(.17,.21,.26)+vec3(.32,.43,.52)*pool(p,n,vec3(-3.18,2.68,1.88),4.);
        vec3 H=normalize(v+normalize(l));
        float spec=pow(max(0.,dot(n,H)),mix(140.,8.,rough));
        rgb=rgb*(spill+bulb*lambert*5.4/(2.6+dot(l,l)))*occl;
        rgb+=bulb*spec*(.07+.32*metal)*(1.-rough);
        rgb+=vec3(.95,.39,.09)*pool(p,n,vec3(.0,2.76,1.76),1.04)*.63;
        rgb+=vec3(.95,.65,.38)*pool(p,n,vec3(0.,2.49,-3.89),3.)*.57;
        if(environment.y< -2.5){
            float desk=pool(p,n,vec3(.89,1.295,1.73),1.55);
            float phosphor=pool(p,n,vec3(0.,1.41,2.82),3.28);
            float amber=pool(vec3(abs(p.x),p.y,p.z),n,vec3(1.08,2.35,3.42),1.95);
            rgb=rgb*vec3(.69,.86,.96)+vec3(.04,.33,.32)*phosphor*(.86+.14*sin(t*9.));
            rgb+=vec3(.11,.16,.17)*pool(p,n,vec3(.0,2.53,2.88),2.84);
            rgb+=vec3(1.,.51,.18)*(.93*desk+.56*amber);
            if(p.y<.04)rgb*=1.-.77*shadow(p.xz,vec2(0.,1.65),vec2(2.22,.91));
        }else if(p.y<.04 && environment.y< -1.5){
            vec2 trail=vec2(p.x+.13*sin(4.9*p.z),p.z);
            float smear=1.-smoothstep(.03,.15,abs(abs(trail.x)-.19));
            float track=smear*(.3+.7*smoothstep(.3,.59,noise(p.xz*10.)))*smoothstep(.4,1.,-p.z);
            rgb=mix(rgb,rgb*.42+vec3(.06,.09,.12)*spec,track);
            rgb*=1.-.87*shadow(p.xz,vec2(0.,.45),vec2(.93,.61));
        }
        rgb+=vec3(.026,.034,.041)*min(length(view_pos)*.14,1.);
    }else if(environment.y>0.5){
        float warm=pool(p,n,vec3(-4.47,1.1,3.46),2.92)*2.55
            +pool(p,n,vec3(1.8,2.07,2.74),3.34)*2.16
            +pool(p,n,vec3(3.,2.25,-3.75),2.35)*1.53;
        float moon=pool(p,n,vec3(4.2,1.93,4.47),3.25)*2.85+
                   pool(p,n,vec3(-.44,1.82,4.19),2.48)*(2.1+.15*sin(t*12.))+
                   pool(p,n,vec3(5.35,2.32,-2.3),2.42)*2.23;
        moon+=pool(p,n,vec3(.42,2.28,-2.52),1.74)*1.93;
        vec3 light=vec3(.49,.535,.59)+vec3(1.23,.93,.635)*warm+vec3(.46,.68,.94)*moon;
        float floorMask=1.-smoothstep(.03,.17,p.y);
        float occ=shadow(p.xz,vec2(-5.77,2.4),vec2(.97,.76))+
            shadow(p.xz,vec2(2.04,2.76),vec2(.7,.5))+shadow(p.xz,vec2(3.78,2.7),vec2(.6,.42))+
            shadow(p.xz,vec2(.84,4.14),vec2(.98,.57));
        float visibility=1.;
        if(environment.y<1.5){
            // Recesses beneath the window, the CRT and the sofa receive less skylight.
            light*=.82;
            float sill=shadow(p.xy,vec2(-.52,1.24),vec2(.86,1.05))*smoothstep(4.39,4.66,p.z);
            float sofa=shadow(p.xy,vec2(.87,.52),vec2(1.17,.95))*smoothstep(4.23,4.61,p.z);
            light*=1.-.68*max(sill,sofa);
            float glass=pool(p,n,vec3(-.56,1.14,.79),1.42);
            light+=glass*vec3(.19,.43,.51)*(.85+.09*sin(t*7.));
        }
        if(finish==1||(finish==7 && p.y<.04)){
           float contact=texture(occlusion,vec2((p.x/.60+11.)/22.,(p.z/.60+8.)/16.)).r;
           rgb*=.28+.72*contact;
           visibility=.43+.57*texture(penumbra,vec2((p.x/.60+11.)/22.,(p.z/.60+8.)/16.)).r;
        }
        if(environment.y>1.5){
           float pulse=.96+.11*sin(11.*t)+.09*sin(6.*t+sin(t*21.));
           float glow=pool(p,n,vec3(-4.57,.9,3.5),3.4)+pool(p,n,vec3(4.8,.79,.88),4.1)
             +pool(p,n,vec3(-.54,.87,.68),3.3)+pool(p,n,vec3(3.85,1.59,-.95),2.57)+pool(p,n,vec3(2.23,1.04,-2.95),3.3);
           float spread=smoothstep(0.,9.,burn_age);
           if(finish==2||finish==1||finish==6){
               float soot=smoothstep(.14,.7,glow+spread*.18);
               rgb=mix(rgb,texture(burnt,vec2(p.x+p.z,p.y+.2*p.z)).rgb,soot*.84);
           }
           light=light*.32+vec3(2.4,.69,.113)*pulse*(.083+glow*(.85+.41*spread));
           rgb+=vec3(.035,.009,0.)*pulse;
        }
        if(finish==1){
            rgb*=vec3(1.1,.94,.79);
            rgb+=vec3(.025,.05,.086)*moon;
        }else if(finish==2){
            rgb*=mix(.71,1.,smoothstep(.0,.26,p.y));
        }else if(finish==3){
            rgb+=vec3(.09,.13,.16)*pow(1.-abs(n.y),4.)*(.25+.75*moon);
        }
        vec3 lamp=p.x< -1.4?vec3(-4.47,1.1,3.46):p.z<0.?(p.x>4.2?vec3(4.95,2.27,-1.36):vec3(3.,2.25,-3.75)):vec3(1.85,2.2,2.76);
        vec3 toLight=lamp-p;
        vec3 lane=p.x< -1.4?vec3(-4.17,2.,4.1):(p.x<2.5?vec3(0.,1.97,4.66):vec3(4.2,1.97,4.68));
        vec3 ray=lane-p;
        vec3 linear=pow(max(rgb,vec3(0.)),vec3(2.2));
        vec3 hue=environment.y>1.5?vec3(1.,.29,.055):p.z<0.?vec3(.66,.89,1.):vec3(1.,.69,.39);
        vec3 direct=brdf(linear,n,v,normalize(toLight),rough,metal)*hue*4.8/(1.+dot(toLight,toLight));
        if(p.z>0. && level>1.5)direct+=brdf(linear,n,v,normalize(ray),rough,metal)*vec3(.79,1.28,1.75)/(1.+dot(ray,ray));
        vec3 indirect=linear*pow(light,vec3(1.67))*(1.-.51*metal);
        // Grazing window light draws out the embossed paper and wood pores.
        vec3 side=normalize(p.z<0.?vec3(-.81,.44,.29):vec3(-.87,.35,.38));
        vec3 rim=vec3(.26,.37,.47)*max(0.,dot(n,side));
        vec3 lit=indirect*.72+direct;
        if(finish>0 && environment.y<1.5)lit+=linear*rim;
        if(metal>0.){
            vec3 r=reflect(-v,n);
            lit+=linear*vec3(.26,.39,.5)*(.12+max(r.y,0.))*(1.-rough);
        }
        if(environment.y<1.5){
            // Soft contacts on top of the two desks and under the photographs.
            if(finish==6 && n.y>.45){
                float desk=1.-smoothstep(.012,.05,abs(p.y-.75));
                float contact=shadow(p.xz,vec2(1.874,2.775),vec2(.22,.155))
                         +shadow(p.xz,vec2(2.22,2.7),vec2(.093,.09));
                float shelf=shadow(p.xz,vec2(3.066,4.47),vec2(.18,.129))
                          +shadow(p.xz,vec2(2.688,4.44),vec2(.21,.142));
                lit*=1.-clamp(.64*contact*desk+.48*shelf,0.,.72);
            }
            if(finish==2 && p.x< -1.12 && p.x> -1.23 && p.z>3.1){
                float index=clamp(floor((p.z-3.195)/.339),0.,3.);
                vec2 offset=p.zy-vec2(3.315+.339*index,1.835-.19*sin((1.+3.*index)*.261799));
                vec2 k=abs(offset)-vec2(.099,.128);
                lit*=.5+.5*smoothstep(-.016,.036,max(k.x,k.y));
            }
            if(finish==1 && level>1.5){
                // Broad shape of the window reflected in the floor finish.
                vec3 r=reflect(-v,n);
                float z=p.x< -1.4?4.10:4.7;
                vec2 q=p.xy+r.xy*(z-p.z)/max(.045,r.z);
                float x=p.x< -1.4?-4.2:(q.x<2.1?0.:4.2);
                float pane=(1.-smoothstep(.24,.97,abs(q.x-x)))*(1.-smoothstep(.26,.95,abs(q.y-1.94)));
                lit+=vec3(.036,.088,.153)*pane*(1.-rough)*smoothstep(.0,.3,r.z)*smoothstep(1.,2.,p.z);
            }
            lit*=.87;
        }
        if(finish==7){
            vec3 reflected=reflect(-v,n);
            float strip=exp(-abs(reflected.y-.6)*26.)*smoothstep(-.3,.4,reflected.x);
            lit+=vec3(.14,.25,.32)*strip*(1.-rough);
        }
        lit*=visibility*(1.-.7*floorMask*clamp(occ,0.,1.));
        rgb=pow(max(lit/(1.+lit*.29),vec3(.0001)),vec3(1./2.2));
        if(level>1.5&&environment.y<1.5)rgb+=air(eye,p)*.72;
        if(ruins>.5){
            vec2 ashUV=vec2(p.x+.83*p.z,p.y+.51*p.z)*.49;
            float soot=noise(ashUV*3.6)*.6+.4*noise(ashUV*16.);
            vec3 coal=mix(texture(burnt,ashUV).rgb,texture(burnt,ashUV.yx*2.41).rgb,.33);
            float beam=exp(-abs(p.x-lane.x-.32*(lane.z-p.z))*2.);
            rgb=mix(rgb*.34,coal,clamp(.16+soot*.82,.13,.81));
            rgb*=vec3(.76,.84,.95)*(.69+moon*.42+beam*.65);
            rgb+=vec3(.26,.11,.045)*pow(soot,6.);
            rgb+=vec3(.12,.17,.21)*smoothstep(0.,6.,length(view_pos));
            if(level>1.5)rgb+=air(eye,p)*1.68;
        }
    }else{
        rgb*=vec3(.91,1.075,1.18)*(.74+.21*abs(n.y));
        if(finish==5){
           float veins=noise(p.xz*1.3);
           float shine=pow(1.-min(1.,1.65/max(1.,length(view_pos))),3.);
           rgb*=.79+.29*veins;
           vec3 sky=reflect(-v,n);
           rgb+=brdf(rgb*rgb,n,v,normalize(vec3(-.37,.28,.86)),rough,0.)*.31;
           rgb+=vec3(.15,.43,.61)*pow(1.-max(dot(n,v),0.),4.)*(1.-rough)*(.6+.4*sin(sky.x*7.+environment.x*.11));
           if(level>1.) rgb+=vec3(.025,.055,.067)*noise(p.xz*32.);
           rgb+=vec3(.10,.19,.25)*shine*veins;
           if(level>1.)rgb+=.12*pow(abs(sin(veins*8.5+p.x*.6)),72.);
        }
    }
    if(p.y<.07&&moving_shadow.w>0.){
        float sh=shadow(p.xz,moving_shadow.xy,vec2(.48,.65)*moving_shadow.w);
        rgb*=1.-.69*sh;
    }
    if(scorch>0.){
        float ash=noise(uvs*9.+p.xy*3.);
        float front=scorch*1.55-ash*.44;
        rgb=mix(rgb,texture(burnt,uvs+p.xz).rgb*.43,smoothstep(.08,.56,front));
        rgb+=vec3(.92,.16,.014)*(1.-smoothstep(.02,.11,abs(front-.26)));
    }
    base.rgb=clamp(rgb*environment.z,0.,1.);
    float f=smoothstep(mist_range.x,mist_range.y,length(view_pos));
    fragColor=vec4(mix(base.rgb,mist_color.rgb,f*mist_color.a),base.a);
}
''',default_input={'finish':0,'texture_scale':Vec2(1,1),'texture_offset':Vec2(0,0)})
