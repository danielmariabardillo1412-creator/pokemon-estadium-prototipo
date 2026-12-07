// Lighting only. BiochaoProbe still owns colors, alpha and all masks.
float2 StadiumEnvUV(float3 v){
    return float2(frac(.5+atan2(v.x,v.z)/(2*PI)),acos(clamp(v.y,-1,1))/PI);
}
float3 StadiumNeutralEnv(float3 v,float level){
    // Luminance-only evaluation avoids adding the studio photograph's color cast.
    float3 c=coatNTex.SampleLevel(coatNSam,StadiumEnvUV(v),level).rgb;
    return dot(c,float3(.2126,.7152,.0722)).xxx;
}
float3 StadiumKoffingLight(BioMatVal m,Out o,bool front,uint variant){
    float3 N=SafeN(o.n,float3(0,1,0))*(front?1:-1);
    if(variant>=2)N=SurfaceNormal(o,N,o.uv0,m.packedNormal,m.normalStrength);
    float3 V=SafeN(eye.xyz-o.xyz,float3(0,0,1));
    float3 L=normalize(float3(-.72,.80,.85));
    SurfaceReflectanceInfo info;
    info.DiffuseColor=m.base; // already includes the original Blender AO mix
    info.Reflectance0=pow((1.45-1)/(1.45+1),2).xxx;
    info.Reflectance90=1.0.xxx;
    info.PerceptualRoughness=auxPad1==1u?
       clamp(dot(nTex.Sample(nSam,o.uv0).rgb,float3(.2126,.7152,.0722)),.12,1.):.5;
    float3 diff,spec;float nl;
    SmithGGX_BRDF(L,N,V,info,diff,spec,nl);
    float3 result=m.base*.56+2.10*(diff+spec)*nl;
    if(variant>=3){
        float3 r=reflect(-V,N);
        float3 amb=StadiumNeutralEnv(N,7.);
        float3 ref=StadiumNeutralEnv(r,2.+5.*info.PerceptualRoughness);
        float3 fres=SchlickReflection(saturate(dot(V,N)),info.Reflectance0,info.Reflectance90);
        // HDRI probe, not the Diligent prefiltered split-sum pipeline.
        result=(variant==4?0.80:0.56)*m.base*lerp(1,amb,.38)+
            (variant==4?0:2.10)*(diff+spec)*nl + .24*ref*fres;
    }
    return result;
}
