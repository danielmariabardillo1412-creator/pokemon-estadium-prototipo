            if(p.ib){
                c->IASetIndexBuffer(p.ib.Get(),DXGI_FORMAT_R32_UINT,0);
                if(gpu.auxPad1==QA_PROG){
                    ComPtr<ID3D11Buffer> bound; UINT off=0; DXGI_FORMAT fmt{};
                    c->IAGetIndexBuffer(bound.GetAddressOf(),&fmt,&off);
                    D3D11_BUFFER_DESC desc{}; bound->GetDesc(&desc);
                    D3D11_PRIMITIVE_TOPOLOGY topology{}; c->IAGetPrimitiveTopology(&topology);
                    if(bound.Get()!=p.ib.Get() || off || fmt!=DXGI_FORMAT_R32_UINT ||
                       topology!=D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST ||
                       desc.ByteWidth!=p.count*4 || p.count!=QA_COUNT || desc.BindFlags!=D3D11_BIND_INDEX_BUFFER ||
                       desc.Usage!=D3D11_USAGE_IMMUTABLE || desc.CPUAccessFlags || desc.MiscFlags || desc.StructureByteStride)
                       throw std::runtime_error("IB descriptor/binding mismatch");
                    ComPtr<ID3D11GeometryShader> gs; ComPtr<ID3D11HullShader> hs; ComPtr<ID3D11DomainShader> ds;
                    c->GSGetShader(gs.GetAddressOf(),nullptr,nullptr);
                    c->HSGetShader(hs.GetAddressOf(),nullptr,nullptr);
                    c->DSGetShader(ds.GetAddressOf(),nullptr,nullptr);
                    bool aux=bool(gs)||bool(hs)||bool(ds);
                    ID3D11Buffer* so[4]{}; c->SOGetTargets(4,so);
                    for(auto a:so)if(a){aux=true;a->Release();}
                    ID3D11UnorderedAccessView* ua[8]{};
                    c->OMGetRenderTargetsAndUnorderedAccessViews(0,nullptr,nullptr,0,8,ua);
                    for(auto a:ua)if(a){aux=true;a->Release();}
                    ID3D11RenderTargetView* rt[8]{}; c->OMGetRenderTargets(8,rt,nullptr);
                    if(!rt[0])aux=true;
                    for(unsigned i=0;i<8;i++)if(rt[i]){if(i)aux=true;rt[i]->Release();}
                    if(aux)throw std::runtime_error("pipeline side effect or multiple RT");
                    ComPtr<ID3D11Device> device; bound->GetDevice(device.GetAddressOf());
                    const auto readIB=[&](ID3D11Buffer* buffer){
                        D3D11_BUFFER_DESC sd{};sd.ByteWidth=desc.ByteWidth;sd.Usage=D3D11_USAGE_STAGING;sd.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
                        ComPtr<ID3D11Buffer> staging;Check(device->CreateBuffer(&sd,nullptr,staging.GetAddressOf()),"IB staging");
                        c->CopyResource(staging.Get(),buffer);
                        std::vector<uint32_t> result(p.count);D3D11_MAPPED_SUBRESOURCE map{};
                        Check(c->Map(staging.Get(),0,D3D11_MAP_READ,0,&map),"IB staging map");
                        std::memcpy(result.data(),map.pData,desc.ByteWidth);c->Unmap(staging.Get(),0);
                        return result;
                    };
                    const auto src=readIB(bound.Get());
                    if(src.at(QA_TRI*3)!=QA_A || src.at(QA_TRI*3+1)!=QA_B || src.at(QA_TRI*3+2)!=QA_C)
                        throw std::runtime_error("focal original triplet mismatch");
                    const char* mode=std::getenv("PORT_HD_QA_CLONE");
                    const char* dir=std::getenv("PORT_HD_QA_CLONE_OUT");
                    if(!mode||!dir)throw std::runtime_error("missing audit mask or output directory");
                    auto edited=src;const std::string_view flag(mode);
                    const bool original=flag=="original";
                    if(flag=="cut"){
                        edited[QA_TRI*3+1]=edited[QA_TRI*3];
                        edited[QA_TRI*3+2]=edited[QA_TRI*3];
                    }else if(flag.starts_with("keep:")){
                        std::vector<uint8_t> keep(p.count/3,0);
                        std::string_view rem=flag.substr(5);
                        int prev=-1;
                        while(!rem.empty()) {
                            const size_t j=rem.find(',');
                            std::string v(rem.substr(0,j));size_t consumed=0;
                            auto id=std::stoul(v,&consumed);
                            if(consumed!=v.size()||id>=keep.size()||int(id)<=prev)throw std::runtime_error("invalid retained IDs");
                            prev=int(id);keep[id]=1;
                            if(j==std::string_view::npos)break;
                            rem.remove_prefix(j+1);
                        }
                        for(size_t i=0;i<keep.size();++i) if(!keep[i])edited[i*3+1]=edited[i*3+2]=edited[i*3];
                    }else if(!original&&flag!="clone")throw std::runtime_error("unknown clone mode");
                    ComPtr<ID3D11Buffer> clone;
                    if(!original){
                        D3D11_SUBRESOURCE_DATA init{}; init.pSysMem=edited.data();
                        Check(device->CreateBuffer(&desc,&init,clone.GetAddressOf()),"IB clone");
                        c->IASetIndexBuffer(clone.Get(),fmt,off);
                    }
                    ComPtr<ID3D11Buffer> actual;DXGI_FORMAT actualFmt{};UINT actualOff=0;
                    c->IAGetIndexBuffer(actual.GetAddressOf(),&actualFmt,&actualOff);
                    auto expected=original?bound.Get():clone.Get();
                    if(actual.Get()!=expected||actualFmt!=fmt||actualOff!=off)throw std::runtime_error("candidate binding mismatch");
                    D3D11_BUFFER_DESC ad{};actual->GetDesc(&ad);
                    if(ad.ByteWidth!=desc.ByteWidth||ad.Usage!=desc.Usage||ad.BindFlags!=desc.BindFlags||
                       ad.CPUAccessFlags!=desc.CPUAccessFlags||ad.MiscFlags!=desc.MiscFlags||ad.StructureByteStride!=desc.StructureByteStride)
                        throw std::runtime_error("candidate descriptor mismatch");
                    auto used=original?src:readIB(actual.Get());
                    if(used!=edited)throw std::runtime_error("clone readback differs");
                    const auto dump=[&](const char* suffix,const auto& bytes){
                        const auto dest=std::filesystem::path(dir)/(std::to_string(tick)+suffix);
                        std::ofstream f(dest,std::ios::binary);
                        f.write(reinterpret_cast<const char*>(bytes.data()),desc.ByteWidth);
                        if(!f)throw std::runtime_error("IB receipt write failed");
                    };
                    dump("-original.ib",src);dump("-bound.ib",used);
                    std::fprintf(stderr,"[qa-clone] tick=%llu program=%u nodes=%zu,%zu,%zu src=%p bound=%p format=%u offset=%u first=0 count=%u base=0 bytes=%u usage=%u flags=%u cpu=%u misc=%u stride=%u topology=%u side=0 calls=1\n",
                       (unsigned long long)tick,gpu.auxPad1,p.sourceOccurrence.node,p.sourceOccurrence.mesh,p.sourceOccurrence.prim,
                       static_cast<void*>(bound.Get()),static_cast<void*>(actual.Get()),unsigned(fmt),off,p.count,desc.ByteWidth,
                       unsigned(desc.Usage),desc.BindFlags,desc.CPUAccessFlags,desc.MiscFlags,desc.StructureByteStride,unsigned(topology));
                    c->DrawIndexed(p.count,0,0);
                }else c->DrawIndexed(p.count,0,0);
            }else c->Draw(p.count,0);

