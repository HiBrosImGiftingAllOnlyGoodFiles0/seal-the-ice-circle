
from ursina import Shader

knife_shader = Shader(
    name='bright_knife_metal',
    language=Shader.GLSL,
    vertex='''#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelViewMatrix;
uniform mat3 p3d_NormalMatrix;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
out vec3 normal_view;
out vec3 position_view;
void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    position_view = (p3d_ModelViewMatrix * p3d_Vertex).xyz;
    normal_view = normalize(p3d_NormalMatrix * p3d_Normal);
}
''',
    fragment='''#version 130
uniform float shine_time;
in vec3 normal_view;
in vec3 position_view;
out vec4 fragColor;
void main() {
    vec3 n = normalize(normal_view);
    vec3 eye = normalize(-position_view);
    vec3 light = normalize(vec3(.35, .8, -.5));
    float rim = pow(1.0 - abs(dot(n, eye)), 3.0);
    float specular = pow(abs(dot(reflect(-light, n), eye)), 18.0);
    float sweep = pow(.5 + .5 * sin(position_view.x * 16.0 + shine_time * 7.0), 14.0);
    vec3 silver = vec3(.62, .70, .78) + vec3(.34) * rim
                + vec3(.65) * specular + vec3(.24) * sweep;
    fragColor = vec4(clamp(silver, 0.0, 1.0), 1.0);
}
''',
    default_input={'shine_time': 0.0},
)
