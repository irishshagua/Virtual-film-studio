uniform sampler2D frame, zbuf;
out vec4 outColor;
void main(){
    vec2 uv=gl_FragCoord.xy/pixels;
    vec3 c=texture(frame,uv).rgb;
    float depth=texture(zbuf,uv).r;
    if(depth<.999){
        float occlusion=0.;
        vec2 d=vec2(1.,0.);
        for(int i=0;i<14;i++){
            d=mat2(-.737,.676,-.676,-.737)*d;
            float diff=depth-texture(zbuf,uv+d*(2.+float(i)*.97)/pixels).r;
            occlusion+=smoothstep(.00003,.00043,diff)*(1.-smoothstep(.0007,.00165,diff));
        }
        c*=1.-occlusion*.053;
    }
    vec3 blur=textureLod(frame,uv,4.).rgb;
    vec3 broad=textureLod(frame,uv,6.).rgb;
    c+=max(blur-.36,0.)*.29+max(broad-.32,0.)*.17;
    vec3 amber=vec3(1.,.51,.155);
    for(int i=-1;i<=1;i++){
        vec4 q=project(vec3(1.5+float(i)*17.5,3.24,3.26));
        vec2 u=(uv-.5-.5*q.xy/q.w)*vec2(1.,.5625);
        if(q.w>0.)c+=amber*(.59*exp(-length(u)*78.)+.23*exp(-length(u)*19.));
    }
    c+=amber*.13*exp(-length((uv-vec2(.02,.6))*vec2(1.,.56))*6.);
    c*=1.02-.37*dot(uv-.5,uv-.5);
    c=mix(c,vec3(dot(c,vec3(.21,.72,.07))),.075);
    float grain=fract(52.982*fract(dot(gl_FragCoord.xy+time*73.,vec2(.06711056,.00583715))));
    outColor=vec4((c-.15)*1.09+.145+.021*(grain-.5),1.);
}
