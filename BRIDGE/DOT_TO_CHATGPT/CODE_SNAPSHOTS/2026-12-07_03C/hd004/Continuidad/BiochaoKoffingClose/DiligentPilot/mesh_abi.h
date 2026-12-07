#pragma once
#include <d3d11.h>
#include <cstddef>
struct StadiumMeshInit {
    ID3D11Device* device;
    ID3D11DeviceContext* context;
    const void* vs;
    size_t vsLen;
    const void* ps;
    size_t psLen;
};
struct StadiumMeshDraw {
    ID3D11RenderTargetView* color;
    ID3D11DepthStencilView* depthTarget;
    ID3D11Buffer* vb;
    ID3D11Buffer* ib;
    ID3D11Buffer* material;
    ID3D11Buffer* joints;
    ID3D11BlendState* blend;
    ID3D11DepthStencilState* depth;
    ID3D11RasterizerState* raster;
    ID3D11ShaderResourceView* tex[8];
    ID3D11SamplerState* sam[8];
    unsigned stride,count;
};
