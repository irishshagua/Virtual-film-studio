uniform sampler2D bank, paving, bumpTex, roughTex, reflection;
uniform vec4 feet[4];
uniform bool approach;
out vec4 outColor;
const vec3 amber=vec3(1.,.49,.18);

vec3 skyline(vec2 uv) {
    float x=(uv.x-.5)/lens;
    float y=(uv.y-horizon)*.5625/lens;
    float a=atan(-facing.x,facing.y)-.606;
    float z=cos(a)+x*sin(a);
    vec2 st=vec2(.5+ .49778*((x*cos(a)-sin(a))/z-.0043*(eye.x-7.)),
                 .5+.919*y/z);
    float water=1.-smoothstep(.463,.483,st.y);
    float ripple=texture(bumpTex,vec2(st.x*2.,st.y*19.+time*.13)).r;
    vec2 src=vec2(st.x,st.y);
    src.y=mix(src.y,.463+(.467-src.y)*.8+ripple*.035,water);
    src.x+=water*(ripple-.5)*.045;
    vec3 b=texture(bank,clamp(src,.001,.999)).rgb;
    float glow=smoothstep(.64,.99,b.r);
    vec3 c=b*vec3(.595,.725,.833)+vec3(.018,.038,.061);
    c+=glow*vec3(.36,.16,.022);
    c+=vec3(.18,.094,.035)*exp(-abs(st.y-.51)*8.)*(1.-st.x);
    c=mix(c,vec3(.038,.081,.109)+c*.55+(ripple-.5)*.111,water);
    return c;
}

void main(){
    vec2 uv=gl_FragCoord.xy/pixels;
    float k=(horizon-uv.y)*.5625/lens;
    vec2 ray=facing+rightward()*(uv.x-.5)/lens;
    vec2 world=eye.xy+ray*(eye.z/max(.0001,k));
    if(k<=0.||world.y>3.64||(approach ? (world.x< -106.||world.x>33.) : abs(world.x)>31.)) {
        outColor=vec4(skyline(uv),1.);
        return;
    }
    vec2 tex=world/2.24;
    vec3 stone=texture(paving,tex).rgb;
    vec3 b=texture(bumpTex,tex).rgb-.5;
    float ground=texture(roughTex,tex).r;
    float puddle=smoothstep(.34,.66,texture(roughTex,tex*.32).r-.18*b.y);
    vec2 wobble=(b.xy+.22*(texture(bumpTex,tex*5.1+time*.003).xy-.5))*
                vec2(.035,.12)*(.49+puddle);
    vec3 diffuse=stone*vec3(.37,.47,.59)+vec3(.018,.027,.039);
    float ao=1.,shadow=1.;
    for(int j=0;j<4;j++){
        vec2 foot=feet[j].xy+vec2(.052,0.);
        vec2 d=(world-foot)*vec2(4.5,8.);
        ao*=1.-.91*exp(-dot(d,d)-feet[j].z*10.);
        vec2 s=world-foot-vec2(.28,-.45);
        shadow*=1.-.26*exp(-dot(s,s)*2.5);
    }
    if(approach) {
        vec2 post=vec2(mod(world.x+1.425,2.85)-1.425,world.y+4.45);
        ao*=1.-.84*exp(-dot(post,post)*25.);
    }
    vec4 r=texture(reflection,uv+wobble*.64);
    vec3 env=vec3(.127,.195,.267)+b.y*.205+vec3(.032,.027,.021)*sin(tex.y*19.);
    float detail=textureLod(bumpTex,tex*1.35,1.).r-.5;
    float grit=textureLod(paving,tex*.72,0.).g;
    float near=clamp(k*.8,.0,.4);
    vec3 lights=vec3(0);
    float fleck=texture(bumpTex,tex*1.7).g-.5;
    float grazing=exp(-abs(uv.x-.039+fleck*.55)*6.);
    lights+=amber*(.15+.46*puddle)*grazing*(.5+fleck*2.);
    diffuse+=fleck*.23+b.x*.14;
    lights*=clamp(.65+detail*2.7+grit*.9,.2,1.85);
    float seams=1.-smoothstep(.0,.011,min(abs(fract(tex.x*4.)-.5),abs(fract(tex.y*4.)-.5)));
    diffuse*=1.-.44*seams;
    for(int i=-1;i<=1;i++){
        vec3 L=vec3(1.5+float(i)*17.5,3.24,3.27);
        vec3 V=normalize(eye-vec3(world,0.));
        vec3 lv=L-vec3(world,0.);
        vec3 n=normalize(vec3(b.xy*.45,1.));
        float highlight=pow(max(0.,dot(n,normalize(V+normalize(lv)))),32.);
        lights+=amber*(.12+highlight)*19./(dot(lv,lv)+1.);
    }
    vec3 wet=env*(1.-r.a)+r.rgb*.62;
    wet=(wet+detail*.13)*(1.-.32*seams);
    vec3 c=mix(diffuse,wet,.36+.38*puddle-near)+lights*(1.-.86*r.a);
    outColor=vec4(c*(.22+.78*ao)*shadow*(.83+.24*ground),1.);
}
