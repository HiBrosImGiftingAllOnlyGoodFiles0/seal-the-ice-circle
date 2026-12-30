from ursina import Shader


# Animate reflected light on the surface without moving the fitted rim.
bath_water_shader = Shader(
    name='bath_water_ripples',
    language=Shader.GLSL,
    vertex='''#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 capture_mvp;
in vec4 p3d_Vertex;
out vec2 surface_position;
out vec4 projected;

void main() {
    surface_position = p3d_Vertex.xz;
    projected=capture_mvp*p3d_Vertex;
    gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
''',
    fragment='''#version 130
uniform vec4 p3d_ColorScale;
uniform float fill_time;
uniform float ripple_amount;
in vec2 surface_position;
in vec4 projected;
uniform sampler2D reflected;
out vec4 color;

void main() {
    // Ripples travel from the faucet and soften toward the far end of the tub.
    vec2 faucet = vec2(-0.74, 0.61);
    float distance_to_faucet = length(surface_position - faucet);
    float attenuation = exp(-0.85 * distance_to_faucet);
    float rings = sin(27.0 * distance_to_faucet - 10.0 * fill_time);
    float surface_wave = sin(dot(vec2(7.0, 9.0), surface_position) - 2.8 * fill_time);
    float light = (0.105 * attenuation * rings + 0.018 * surface_wave) * ripple_amount;
    float glint=pow(abs(sin(surface_position.x*5.+surface_position.y*3.+rings*.09+surface_wave*.16)),18.);
    vec2 uv = projected.xy/projected.w*.5+.5;
    vec2 grad = normalize(surface_position-faucet+vec2(.001))*rings*attenuation;
    vec2 warp = grad*.034*ripple_amount+vec2(.003,.006)*surface_wave;
    vec3 image = texture(reflected,clamp(uv+warp,.002,.998)).rgb;
    float fresnel=.38+.22*smoothstep(.6,2.2,projected.w);
    vec3 base=mix(p3d_ColorScale.rgb*.68,image*vec3(.77,.94,1.),fresnel);
    color=vec4(base+light+vec3(.09,.16,.17)*glint,.89);
}
''',
    default_input={'fill_time': 0.0, 'ripple_amount': 0.0},
)
