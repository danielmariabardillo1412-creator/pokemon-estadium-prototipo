            if(const auto root=std::getenv("PORT_HD_BIOCHAO_MAPS");root) {
                if(joinedGlbSha!="EXACT_GEOMETRY_SHA")throw std::runtime_error("Biochao sidecar geometry hash mismatch");
                BIND_MAP_SELECT
                if(g.args.auxPad1) {
                    const auto BioMap=[&](unsigned slot,const char* pin,UINT w,UINT h,bool srgb,bool nearest,unsigned wrap) {
                        auto v=roles::ReadGlbBytes(std::filesystem::path(root)/(std::string(pin)+".rgba"));
                        if(v.size()!=4u*w*h||roles::Sha256(v)!=pin)throw std::runtime_error("Biochao map hash mismatch");
                        D3D11_TEXTURE2D_DESC desc{};
                        desc.Width=w;desc.Height=h;desc.MipLevels=1;desc.ArraySize=1;desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;
                        desc.SampleDesc.Count=1;desc.Usage=D3D11_USAGE_IMMUTABLE;desc.BindFlags=D3D11_BIND_SHADER_RESOURCE;
                        D3D11_SUBRESOURCE_DATA sub{};sub.pSysMem=v.data();sub.SysMemPitch=4*w;
                        ComPtr<ID3D11Texture2D> t;Check(d->CreateTexture2D(&desc,&sub,t.GetAddressOf()),"Biochao upload");
                        Check(d->CreateShaderResourceView(t.Get(),nullptr,g.bioSRV.at(slot).GetAddressOf()),"Biochao shader view");
                        D3D11_SAMPLER_DESC ss{};
                        ss.Filter=nearest?D3D11_FILTER_MIN_MAG_MIP_POINT:D3D11_FILTER_MIN_MAG_LINEAR_MIP_POINT;
                        ss.AddressU=ss.AddressV=ss.AddressW=wrap==0?D3D11_TEXTURE_ADDRESS_WRAP:wrap==1?D3D11_TEXTURE_ADDRESS_CLAMP:wrap==2?D3D11_TEXTURE_ADDRESS_BORDER:D3D11_TEXTURE_ADDRESS_MIRROR;
                        ss.MaxLOD=0;ss.MaxAnisotropy=1;ss.ComparisonFunc=D3D11_COMPARISON_NEVER;
                        Check(d->CreateSamplerState(&ss,g.bioSampler.at(slot).GetAddressOf()),"Biochao sampler");
                    };
                    switch(g.args.auxPad1) {
                    #include "bio_maps.hpp"
                    default:throw std::runtime_error("Unknown Biochao material");
                    }
                    if(const auto dither=std::getenv("PORT_HD_BIOCHAO_DITHER_A2C");dither&&
                        std::string_view(dither)=="1"&&(DITHERED_MATERIALS)){
                        // Laboratory approximation of Blender DITHERED for the pinned near-opaque materials:
                        // MSAA coverage consumes source alpha, and visible surfaces write their own depth.
                        st=MaterialState(fastgltf::AlphaMode::Opaque,m.alphaCutoff);
                        st.blend.AlphaToCoverageEnable=TRUE;
                        g.args.mode=0;
                    }
                    std::fprintf(stderr,"[biochao-graph] material=%s program=%u\n",std::string(m.name).c_str(),g.args.auxPad1);
                }
            }
