uniform vec3 eye;
uniform vec2 facing;
uniform float lens, horizon, time;
uniform vec2 pixels;
vec2 rightward() {return vec2(facing.y,-facing.x);}
vec4 project(vec3 p) {
    vec3 dp=p-eye;
    float z=dot(dp.xy,facing);
    return vec4(2.*lens*dot(dp.xy,rightward()), 2.*lens*dp.z*16./9.+(2.*horizon-1.)*z, z-.12,z);
}
