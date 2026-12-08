RWByteAddressBuffer qa08 : register(u1);
float4 QA08Pre(sample noperspective float4 p : SV_Position,uint id : SV_PrimitiveID,uint cov:SV_Coverage,uint sid:SV_SampleIndex) : SV_Target {
    if (uint(p.x)==547 && uint(p.y)==437 && (cov&(1u<<sid))) {
        const uint b=(id*4+sid)*32;
        uint was; qa08.InterlockedAdd(b,1,was);
        if(was==0) {
            qa08.Store4(b+4,uint4(id,sid,cov,asuint(p.z)));
            qa08.Store3(b+20,uint3(asuint(p.x),asuint(p.y),1));
        }
    }
    return float4(0,0,0,1);
}

