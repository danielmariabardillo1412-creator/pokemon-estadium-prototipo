#include "editor_overlay.hpp"
#include <imgui.h>
#include "ImGuizmo/ImGuizmo.h"
#include <algorithm>
#include <cmath>
#include <utility>

namespace stadium::editor {
void DrawOverlay(EditorState& s, CommandSink sink, void* ctx) {
    if (!sink || !ImGui::GetCurrentContext()) return;
    auto emit = [&](Command c){ sink(ctx, c); };
    ImGuizmo::BeginFrame();
    ImGui::SetNextWindowSize(ImVec2(360, 460), ImGuiCond_FirstUseEver);
    if (ImGui::Begin("Stadium HD - laboratorio DX11")) {
        if (ImGui::Button("Koffing")) emit({Action::LoadSpecies, 109});
        ImGui::SameLine();
        if (ImGui::Button("Weezing")) emit({Action::LoadSpecies, 110});
        ImGui::SameLine();
        if (ImGui::Button("Magmar")) emit({Action::LoadSpecies, 126});
        ImGui::SameLine();
        if (ImGui::Button("Zapdos")) emit({Action::LoadSpecies, 145});
        ImGui::Text("Especie: %u", s.species);
        ImGui::TextWrapped("%s", s.status.c_str());
        const char* ops[] = {"Mover", "Rotar", "Escalar"};
        ImGui::Combo("Transformar", &s.operation, ops, 3);
        ImGui::Checkbox("Ejes locales", &s.local);
        const char* label = s.currentClip < s.clips.size() ? s.clips[s.currentClip].c_str() : "(sin clip)";
        if (ImGui::BeginCombo("Animacion", label)) {
            for (unsigned i = 0; i < s.clips.size(); ++i) {
                ImGui::PushID(static_cast<int>(i));
                if (ImGui::Selectable(s.clips[i].c_str(), i == s.currentClip)) emit({Action::SelectClip, i});
                ImGui::PopID();
            }
            ImGui::EndCombo();
        }
        if (!s.clips.empty()) {
            float t = s.seconds;
            if (s.duration > 0 && std::isfinite(s.duration) && ImGui::SliderFloat("Tiempo", &t, 0, s.duration, "%.3f s"))
                emit({Action::SeekSeconds, 0, t});
            if (ImGui::Button(s.playing ? "Pausar" : "Reproducir"))
                emit({Action::Play, static_cast<unsigned>(!s.playing)});
        }
        if (s.legacyMaterialPanelVisible) {
        ImGui::BeginDisabled(!s.materialsAvailable);
        auto slider = [&](const char* name, float value, float maximum, MaterialField f) {
            if (ImGui::SliderFloat(name, &value, 0, maximum)) emit({Action::SetMaterial, static_cast<unsigned>(f), value});
        };
        slider("Exposicion", s.exposure, 4, MaterialField::Exposure);
        slider("Ambiente", s.ambient, 4, MaterialField::Ambient);
        slider("Direccional", s.directional, 4, MaterialField::Directional);
        auto path = [&](const char* name, auto& buffer, MaterialField f) {
            if (ImGui::InputText(name, buffer.data(), buffer.size(), ImGuiInputTextFlags_EnterReturnsTrue)) {
                Command c{Action::SetMaterial, static_cast<unsigned>(f)};
                c.text = buffer.data();
                emit(std::move(c));
            }
        };
        path("Textura (Intro)", s.texturePath, MaterialField::TexturePath);
        path("Mascara (Intro)", s.maskPath, MaterialField::MaskPath);
        ImGui::EndDisabled();
        if (!s.materialsAvailable) ImGui::TextDisabled("Materiales: pendientes de conexion");
        }
        if (s.reloadAvailable && ImGui::Button("Recargar HLSL")) emit({Action::ReloadShaders});
        if (s.saveAvailable && ImGui::Button("Guardar perfil")) emit({Action::SavePreset});
        if (s.captureAvailable && ImGui::Button("Capturar")) emit({Action::Capture});
        if (ImGui::Button("Restablecer")) emit({Action::Reset});
        ImGui::TextWrapped("%s", s.panAvailable ? "Camara: derecho = orbita, central = desplazar, rueda = acercar." : "Camara: derecho = orbita, rueda = acercar.");
    }
    ImGui::End();
    if (!s.matricesValid || s.viewportWidth <= 0 || s.viewportHeight <= 0) return;
    ImGuizmo::SetDrawlist(ImGui::GetForegroundDrawList());
    ImGuizmo::SetRect(s.viewportX, s.viewportY, s.viewportWidth, s.viewportHeight);
    const auto &io = ImGui::GetIO();
    const auto mouse = io.MousePos;
    const bool inside = mouse.x >= s.viewportX && mouse.x < s.viewportX+s.viewportWidth &&
                        mouse.y >= s.viewportY && mouse.y < s.viewportY+s.viewportHeight;
    const bool sceneInput = inside && !io.WantTextInput &&
        !ImGui::IsWindowHovered(ImGuiHoveredFlags_AnyWindow) &&
        !ImGui::IsAnyItemActive();
    const auto op = s.operation == 1 ? ImGuizmo::ROTATE : s.operation == 2 ? ImGuizmo::SCALE : ImGuizmo::TRANSLATE;
    const auto mode = s.local || s.operation == 2 ? ImGuizmo::LOCAL : ImGuizmo::WORLD;
    ImGuizmo::Enable(sceneInput || ImGuizmo::IsUsing());
    Command edit{Action::SetTransform};
    edit.matrix = s.model;
    if (ImGuizmo::Manipulate(s.view.data(), s.projection.data(), op, mode, edit.matrix.data())) emit(std::move(edit));
    if (sceneInput && !ImGuizmo::IsOver() && !ImGuizmo::IsUsing()) {
        if (io.MouseDelta.x != 0 || io.MouseDelta.y != 0) {
            if (ImGui::IsMouseDragging(ImGuiMouseButton_Right, 0)) emit({Action::OrbitCamera, 0, io.MouseDelta.x, io.MouseDelta.y});
            if (s.panAvailable && ImGui::IsMouseDragging(ImGuiMouseButton_Middle, 0)) emit({Action::PanCamera, 0, io.MouseDelta.x, io.MouseDelta.y});
        }
        if (io.MouseWheel != 0) emit({Action::ZoomCamera, 0, io.MouseWheel});
    }
}
}



