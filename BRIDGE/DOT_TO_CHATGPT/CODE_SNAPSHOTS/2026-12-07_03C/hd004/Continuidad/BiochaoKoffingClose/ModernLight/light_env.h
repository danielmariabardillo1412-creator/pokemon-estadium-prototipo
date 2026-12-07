#pragma once
struct KoffingStudioView {
    ComPtr<ID3D11ShaderResourceView> image;
    ComPtr<ID3D11SamplerState> sampler;
    void load(ID3D11Device* d,const char* path) {
        const auto blob=roles::ReadGlbBytes(std::filesystem::path(path));
        if(roles::Sha256(blob)!=PHASE02_HDR_HASH)throw std::runtime_error("Koffing studio probe hash mismatch");
        std::vector<D3D11_SUBRESOURCE_DATA> source;
        for(auto m: kStudioMips){
            if(m.offset+m.w*m.h*8u>blob.size())throw std::runtime_error("Koffing probe mip outside resource");
            source.push_back({blob.data()+m.offset,m.w*8u,m.w*m.h*8u});
        }
        D3D11_TEXTURE2D_DESC t{};
        t.Width=kStudioMips[0].w;t.Height=kStudioMips[0].h;t.MipLevels=unsigned(source.size());t.ArraySize=1;
        t.Format=DXGI_FORMAT_R16G16B16A16_FLOAT;t.SampleDesc.Count=1;t.Usage=D3D11_USAGE_IMMUTABLE;t.BindFlags=D3D11_BIND_SHADER_RESOURCE;
        ComPtr<ID3D11Texture2D> texture;
        Check(d->CreateTexture2D(&t,source.data(),texture.GetAddressOf()),"HDRI preview");
        Check(d->CreateShaderResourceView(texture.Get(),nullptr,image.GetAddressOf()),"HDRI view");
        D3D11_SAMPLER_DESC ss{};
        ss.Filter=D3D11_FILTER_MIN_MAG_MIP_LINEAR;ss.AddressU=D3D11_TEXTURE_ADDRESS_WRAP;ss.AddressV=ss.AddressW=D3D11_TEXTURE_ADDRESS_CLAMP;
        ss.MaxLOD=float(t.MipLevels-1);ss.MaxAnisotropy=1;ss.ComparisonFunc=D3D11_COMPARISON_NEVER;
        Check(d->CreateSamplerState(&ss,sampler.GetAddressOf()),"HDRI sampler");
    }
};
