uniform mat4 bones[31];
uniform float mirror;
in vec3 position, normal;
in float material, bone;
out vec3 P,N,Q;
flat out int kind;
void main(){
    mat4 transform=bones[int(bone)];
    P=(transform*vec4(position,1)).xyz;
    N=mat3(transform)*normal;
    Q=position;
    kind=int(material);
    gl_Position=project(P*vec3(1.,1.,mirror));
}
