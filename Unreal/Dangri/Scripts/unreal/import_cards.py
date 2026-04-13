"""
Run this inside UE5 (Python enabled):
- Window > Developer Tools > Output Log, then `py` command
- Or Editor > Tools > Execute Python Script

Imports PNG card images from the repository Assets folder into the project as Texture2D assets.
Also creates simple unlit materials for each card texture (optional, used if you prefer material-driven widgets/meshes).
"""

import os
import unreal

EDITOR_UTILS = unreal.EditorAssetLibrary
ASSET_TOOLS = unreal.AssetToolsHelpers.get_asset_tools()

def project_root() -> str:
    return unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())

def repo_root_guess() -> str:
    # Assumes this UE project lives under repo at Unreal/Dangri
    prj = project_root()
    # Strip '/Unreal/Dangri/' or '\Unreal\Dangri\'
    for marker in ["/Unreal/Dangri/", "\\Unreal\\Dangri\\"]:
        if marker in prj:
            return prj.split(marker)[0]
    return prj

def import_textures_from_assets(src_dir: str, dest_path: str = "/Game/Cards/Textures"):
    if not os.path.isdir(src_dir):
        raise RuntimeError(f"Assets folder not found: {src_dir}")

    tasks = []
    for name in sorted(os.listdir(src_dir)):
        if not name.lower().endswith(".png"):
            continue
        task = unreal.AssetImportTask()
        task.set_editor_property("filename", os.path.join(src_dir, name))
        task.set_editor_property("destination_path", dest_path)
        task.set_editor_property("destination_name", os.path.splitext(name)[0])
        task.set_editor_property("replace_existing", True)
        task.set_editor_property("automated", True)
        task.set_editor_property("save", True)
        options = unreal.TextureFactory()
        task.set_editor_property("factory", options)
        tasks.append(task)

    if tasks:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
        unreal.log(f"Imported {len(tasks)} textures into {dest_path}")
    else:
        unreal.log_warning("No .png files found to import.")

def make_materials_for_textures(texture_folder: str = "/Game/Cards/Textures", materials_folder: str = "/Game/Cards/Materials"):
    assets = EDITOR_UTILS.list_assets(texture_folder, True, False)
    created = 0
    for tex_path in assets:
        if not tex_path.lower().endswith(".texture2d"):
            continue
        tex = EDITOR_UTILS.load_asset(tex_path)
        if not tex:
            continue
        base_name = os.path.basename(tex_path).split(".")[0]
        mat_name = f"MI_{base_name}"
        pkg_path = f"{materials_folder}/{mat_name}"
        if EDITOR_UTILS.does_asset_exist(pkg_path):
            continue
        mat_factory = unreal.MaterialFactoryNew()
        material = ASSET_TOOLS.create_asset(mat_name, materials_folder, unreal.Material, mat_factory)
        # Create simple unlit material and hook up base color + opacity mask
        # Nodes via material editor utility
        unreal.MaterialEditingLibrary.set_material_shading_model(material, unreal.MaterialShadingModel.UNLIT)
        unreal.MaterialEditingLibrary.set_use_material_attributes(material, False)
        tex_sample = unreal.MaterialEditingLibrary.create_material_expression(material, unreal.MaterialExpressionTextureSample, -400, 0)
        tex_sample.texture = tex
        unreal.MaterialEditingLibrary.connect_material_property(tex_sample, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        # If textures have alpha for card shape
        unreal.MaterialEditingLibrary.connect_material_property(tex_sample, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
        material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        EDITOR_UTILS.save_loaded_asset(material)
        created += 1
    unreal.log(f"Created {created} materials in {materials_folder}")

def main():
    src_dir = os.path.join(repo_root_guess(), "Assets")
    import_textures_from_assets(src_dir)
    make_materials_for_textures()

if __name__ == "__main__":
    main()

