in vec3 P,N,Q;
flat in int kind;
out vec4 outColor;
uniform sampler2D dirt,bank;
uniform float mirror;
const vec3 base[10]=vec3[](
    vec3(.115,.132,.155),vec3(.49,.488,.467),vec3(.18,.205,.226),
    vec3(.032,.054,.072),vec3(.98,.37,.075),vec3(.25,.85,1.),
    vec3(.38,.39,.395),vec3(.08,.091,.11),vec3(1.,.85,.54),vec3(.24,.25,.26));
void main(){
    vec3 V=normalize(eye-P);
    vec3 n=normalize(N);
    if(dot(n,V)<0.)n=-n;
    vec2 uv=vec2(Q.x+Q.y*.67,Q.z+Q.y*.42);
    vec3 gr=texture(dirt,uv*.72).rgb-.5;
    bool fabric=kind==0;
    bool visor=kind==3;
    n=normalize(n+gr*(fabric?.6:visor?.03:.24));
    vec3 R=reflect(-V,n);
    float dirtMask=texture(dirt,uv*.29).g;
    float rim=pow(1.-clamp(dot(n,V),0.,1.),3.);
    vec3 albedo=base[kind]*(1.+gr.z*.6+(dirtMask-.5)*.51);
    if(fabric) albedo*=1.+.18*sin(117.*Q.z+5.*sin(18.*Q.x+8.*Q.z));
    float top=clamp(.36+.51*n.z,0.,1.);
    vec3 c=albedo*mix(vec3(.33,.365,.4),vec3(.74,.87,1.03),top);
    vec3 key=normalize(vec3(-.69,.55,.49));
    vec3 sun=vec3(1.,.61,.26);
    c+=albedo*sun*.47*max(dot(key,n),0.);
    c+=vec3(.13,.16,.18)*(top*.09+rim*.66);
    c+=sun*pow(max(0.,dot(R,key)),24.)*.37;
    float shine=kind==0?.04:kind==7?.11:kind==1?.25:.4;
    float gloss=smoothstep(-.04,.23,R.z);
    c+=vec3(.62,.75,.9)*gloss*shine*(.19+.44*rim);
    if(visor){
        vec2 st=vec2(.5+R.x*.41,.36+R.z*.67);
        vec3 city=texture(bank,clamp(st,.01,.99)).rgb;
        c=vec3(.018,.04,.055)+city*vec3(.29,.43,.58)+rim*.43+gloss*.062;
        c+=sun*pow(max(dot(R,key),0.),40.);
        c+=sun*smoothstep(.86,.99,cos(R.x*55.))*exp(-abs(R.z-.08)*95.);
    }
    for(int i=-1;i<=1;i++){
        vec3 l=vec3(1.5+float(i)*17.5,3.24,3.27)-P;
        float power=7./(4.+dot(l,l));
        vec3 L=normalize(l);
        c+=sun*power*(albedo*max(dot(n,L),0.)*.83+
             (shine+.15)*pow(max(dot(R,L),0.),27.)+rim*.17);
    }
    if(kind==5||kind==8)c=base[kind];
    if(kind!=8 && kind!=5){
        c*=.93;
        c+=sun*max(0.,-n.x)*(.07+rim*.115);
        if(P.y>3.)c*=.75;
    }
    c*=mix(.48,1.,smoothstep(0.,.26,P.z));
    float haze=clamp((distance(P,eye)-3.)*.017,0.,.19);
    c=mix(c,vec3(.38,.46,.54),haze);
    outColor=vec4(c,1.);
}
