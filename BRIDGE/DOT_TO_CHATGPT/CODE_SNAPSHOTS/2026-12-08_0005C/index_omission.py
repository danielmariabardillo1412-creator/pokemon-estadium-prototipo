"""Preserve original PS: full / range-split control / omit one nominated triangle."""
from pathlib import Path
import sys,shutil,json
C=Path(__file__).parent
sys.path.insert(0,str(C))
import depth_candidate as tie
D=C/'IndexOmission'
tie.D=D
D.mkdir(exist_ok=True)
MARK='            if(p.ib){c->IASetIndexBuffer(p.ib.Get(),DXGI_FORMAT_R32_UINT,0);c->DrawIndexed(p.count,0,0);}\n            else c->Draw(p.count,0);'
PATCH=r'''            if(p.ib){
                c->IASetIndexBuffer(p.ib.Get(),DXGI_FORMAT_R32_UINT,0);
                const auto* control=std::getenv("PORT_HD_QA_INDEX_CONTROL");
                if(!control||gpu.auxPad1!=CALPROGRAM||std::string_view(control)=="full")c->DrawIndexed(p.count,0,0);
                else{
                    const std::string_view flag(control);
                    const bool cut=flag.starts_with("cut:");
                    if(!cut&&!flag.starts_with("split:"))throw std::runtime_error("invalid QA range mode");
                    const std::string tri(flag.substr(cut?4:6));
                    size_t consumed=0;
                    const auto id=std::stoul(tri,&consumed);
                    if(consumed!=tri.size()||id>=p.count/3||p.count%3)throw std::runtime_error("invalid QA range bounds");
                    const unsigned offset=3u*unsigned(id);
                    if(offset)c->DrawIndexed(offset,0,0);
                    if(!cut)c->DrawIndexed(3,offset,0);
                    if(p.count>offset+3u)c->DrawIndexed(p.count-offset-3u,offset+3u,0);
                    std::fprintf(stderr,"[qa-index] epoch=%llu program=%u skip=%u tri=%lu idx=%u count=%u\n",
                        (unsigned long long)tick,gpu.auxPad1,unsigned(cut),(unsigned long)id,offset,p.count);
                }
            }else c->Draw(p.count,0);
'''
nominees={10:(6,108,98),11:(2,76,148)}
d=int(sys.argv[1]); program,*tris=nominees[d]
if sys.argv[2]=='build':
    original=tie.base.dll_source
    tie.base.dll_source=lambda t:tie.one(original(t),MARK,PATCH.replace('CALPROGRAM',str(program)+'u'))
    tie.build(d)
else:
    from compare_family import v
    original=v.stage
    for name,value in [('Full','full')]+[(f'{rule}{t}',f'{rule}:{t}') for t in tris for rule in ('split','cut')]:
        def stage(*a,**kw):
            env=original(*a,**kw);env['PORT_HD_QA_INDEX_CONTROL']=value;return env
        v.stage=stage
        tie.run(d,name,'last')

