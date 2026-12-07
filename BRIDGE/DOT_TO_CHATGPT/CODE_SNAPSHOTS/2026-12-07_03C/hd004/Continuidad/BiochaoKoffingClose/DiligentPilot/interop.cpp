#include <d3d11_1.h>
#include <wrl/client.h>
#include <memory>
#include <stdexcept>
#include <cstdio>
#include "EngineFactoryD3D11.h"
#include "RenderDeviceD3D11.h"
#include "DeviceContextD3D11.h"
#include "TextureD3D11.h"
#include "PostFXContext.hpp"

#ifdef __MINGW32__
#include <atlbase.h>
#include <dxgi1_6.h>
#include <d3d11shader.h>
// MinGW IID_PPV_ARGS inspects decltype(**pp), before COM-pointer conversion.
#define STADIUM_COM_IID(T) template<> const GUID& __mingw_uuidof<CComPtr<T>>() {return __uuidof(T);}
STADIUM_COM_IID(IDXGIDevice)
STADIUM_COM_IID(IDXGIDevice1)
STADIUM_COM_IID(IDXGIFactory1)
STADIUM_COM_IID(IDXGIFactory2)
STADIUM_COM_IID(IDXGIFactory5)
template<> const GUID& __mingw_uuidof<CComPtr<ID3D11ShaderReflection>>() {
    // IID_ID3D11ShaderReflection_v46, also used by d3dcompiler_47.
    static constexpr GUID id{0x8d536ca1,0x0cca,0x4956,{0xa8,0x37,0x78,0x69,0x63,0x75,0x55,0x84}};
    return id;
}
#undef STADIUM_COM_IID
#endif

using namespace Diligent;
using Microsoft::WRL::ComPtr;
static void check(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
struct NativeState {
    ID3D11DeviceContext1* c;
    ComPtr<ID3DDeviceContextState> saved;
    NativeState(ID3D11DeviceContext1* ctx, ID3DDeviceContextState* blank):c(ctx) {
        c->SwapDeviceContextState(blank, saved.GetAddressOf());
    }
    ~NativeState(){c->SwapDeviceContextState(saved.Get(),nullptr);}
};
struct Bridge {
    RefCntAutoPtr<IRenderDevice> render;
    RefCntAutoPtr<IDeviceContext> ctx;
    RefCntAutoPtr<IRenderDeviceD3D11> native;
    RefCntAutoPtr<ITexture> in, out;
    ComPtr<ID3D11DeviceContext1> nativeCtx;
    ComPtr<ID3DDeviceContextState> clean;
    ComPtr<ID3D11Texture2D> inNative, outNative;
    std::unique_ptr<PostFXContext> fx;
    unsigned copies=0;
    Bridge(ID3D11Device* d, ID3D11DeviceContext* c, ID3D11Texture2D* i, ID3D11Texture2D* o) {
        check(d&&c&&i&&o&&i!=o,"invalid bridge objects");
        ComPtr<ID3D11Device> di,do_,dc;
        i->GetDevice(di.GetAddressOf());o->GetDevice(do_.GetAddressOf());c->GetDevice(dc.GetAddressOf());
        check(di.Get()==d&&do_.Get()==d&&dc.Get()==d,"device mismatch");
        ComPtr<ID3D11Device1> d1;
        check(SUCCEEDED(d->QueryInterface(IID_PPV_ARGS(d1.GetAddressOf()))),"ID3D11Device1");
        check(SUCCEEDED(c->QueryInterface(IID_PPV_ARGS(nativeCtx.GetAddressOf()))),"ID3D11DeviceContext1");
        const auto level=d->GetFeatureLevel();
        check(SUCCEEDED(d1->CreateDeviceContextState(0,&level,1,D3D11_SDK_VERSION,
              __uuidof(ID3D11Device),nullptr,clean.GetAddressOf())),"CreateDeviceContextState");
        NativeState isolated(nativeCtx.Get(),clean.Get());
        EngineD3D11CreateInfo ci{};
        GetEngineFactoryD3D11()->AttachToD3D11Device(d,c,ci,&render,&ctx);
        check(render&&ctx,"AttachToD3D11Device did not return both interfaces");
        render->QueryInterface(IID_RenderDeviceD3D11,native.RawDblPtr<IObject>());
        RefCntAutoPtr<IDeviceContextD3D11> verifyCtx;
        ctx->QueryInterface(IID_DeviceContextD3D11,verifyCtx.RawDblPtr<IObject>());
        check(native&&verifyCtx&&native->GetD3D11Device()==d&&verifyCtx->GetD3D11DeviceContext()==c,
              "native Diligent attach identity mismatch");
        inNative=i;outNative=o;
        native->CreateTexture2DFromD3DResource(i,RESOURCE_STATE_UNKNOWN,&in);
        native->CreateTexture2DFromD3DResource(o,RESOURCE_STATE_UNKNOWN,&out);
        check(in&&out&&in->GetDefaultView(TEXTURE_VIEW_SHADER_RESOURCE)&&out->GetDefaultView(TEXTURE_VIEW_RENDER_TARGET),"could not wrap host textures");
        RefCntAutoPtr<ITextureD3D11> inProbe,outProbe;
        in->QueryInterface(IID_TextureD3D11,inProbe.RawDblPtr<IObject>());
        out->QueryInterface(IID_TextureD3D11,outProbe.RawDblPtr<IObject>());
        check(inProbe&&outProbe&&inProbe->GetD3D11Texture()==i&&outProbe->GetD3D11Texture()==o,"wrapped texture identity mismatch");
        fx=std::make_unique<PostFXContext>(render,PostFXContext::CreateInfo{});
        std::puts("DILIGENT_ATTACHED same-device=1 same-context=1 reused-SRV-and-RTV-textures=1");
        std::fflush(stdout);
    }
    void copy() {
        NativeState isolated(nativeCtx.Get(),clean.Get());
        ctx->InvalidateState();
        try {
            PostFXContext::TextureOperationAttribs a{};
            a.pDevice=render;a.pDeviceContext=ctx;
            fx->CopyTextureColor(a,in->GetDefaultView(TEXTURE_VIEW_SHADER_RESOURCE),
                                   out->GetDefaultView(TEXTURE_VIEW_RENDER_TARGET));
            ++copies;
            ctx->InvalidateState();
        } catch(...) {ctx->InvalidateState();throw;}
    }
    ~Bridge(){
        if(ctx&&clean){
            NativeState isolated(nativeCtx.Get(),clean.Get());
            ctx->InvalidateState();fx.reset();in.Release();out.Release();ctx.Release();
        }
        std::printf("DILIGENT_FX_COPIES=%u\n",copies);
    }
};
extern "C" __declspec(dllexport) void* StadiumDiligentAttach(ID3D11Device* d,ID3D11DeviceContext* c,
                                                              ID3D11Texture2D* i,ID3D11Texture2D* o) noexcept {
    try{return new Bridge(d,c,i,o);}
    catch(const std::exception& e){std::fprintf(stderr,"DILIGENT_ATTACH_FAILED %s\n",e.what());return nullptr;}
    catch(...){return nullptr;}
}
extern "C" __declspec(dllexport) int StadiumDiligentCopy(void* x) noexcept {
    if(!x)return 0;
    try{static_cast<Bridge*>(x)->copy();return 1;}
    catch(const std::exception& e){std::fprintf(stderr,"DILIGENT_FX_FAILED %s\n",e.what());return 0;}
    catch(...){return 0;}
}
extern "C" __declspec(dllexport) void StadiumDiligentRelease(void* x) noexcept { delete static_cast<Bridge*>(x); }
