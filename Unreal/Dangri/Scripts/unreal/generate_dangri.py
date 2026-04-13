"""
Dangri UE5 content generator

Usage in UE5 (Output Log):
  py Unreal/Dangri/Scripts/unreal/generate_dangri.py

Or after running register_tools.py, use Tools > Dangri > Generate HUD & Blueprints

Creates Blueprint and Widget Blueprint stubs and (optionally) seeds a minimal HUD tree.
"""
import unreal

ASSET_TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
EDITOR_LIB = unreal.EditorAssetLibrary
KISMET_UTILS = unreal.KismetEditorUtilities


def ensure_folder(path: str) -> None:
    if not EDITOR_LIB.does_directory_exist(path):
        EDITOR_LIB.make_directory(path)


def create_blueprint(asset_name: str, folder: str, parent_class: type) -> unreal.Blueprint:
    ensure_folder(folder)
    if EDITOR_LIB.does_asset_exist(f"{folder}/{asset_name}"):
        return EDITOR_LIB.load_asset(f"{folder}/{asset_name}")
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("ParentClass", parent_class)
    bp = ASSET_TOOLS.create_asset(asset_name, folder, unreal.Blueprint, factory)
    if isinstance(bp, unreal.Blueprint):
        try:
            KISMET_UTILS.compile_blueprint(bp)
        except Exception as e:
            unreal.log_warning(f"Compile failed for {asset_name}: {e}")
        EDITOR_LIB.save_asset(f"{folder}/{asset_name}", only_if_is_dirty=False)
    return bp


def create_widget_blueprint(asset_name: str, folder: str) -> unreal.WidgetBlueprint:
    ensure_folder(folder)
    asset_path = f"{folder}/{asset_name}"
    if EDITOR_LIB.does_asset_exist(asset_path):
        return EDITOR_LIB.load_asset(asset_path)
    factory = unreal.WidgetBlueprintFactory()
    factory.set_editor_property("ParentClass", unreal.UserWidget)
    wb = ASSET_TOOLS.create_asset(asset_name, folder, unreal.WidgetBlueprint, factory)
    if isinstance(wb, unreal.WidgetBlueprint):
        try:
            KISMET_UTILS.compile_blueprint(wb)
        except Exception as e:
            unreal.log_warning(f"Compile failed for {asset_name}: {e}")
        EDITOR_LIB.save_asset(asset_path, only_if_is_dirty=False)
    return wb


def create_editor_utility_widget(asset_name: str, folder: str) -> unreal.EditorUtilityWidgetBlueprint:
    ensure_folder(folder)
    asset_path = f"{folder}/{asset_name}"
    if EDITOR_LIB.does_asset_exist(asset_path):
        return EDITOR_LIB.load_asset(asset_path)
    try:
        factory = unreal.EditorUtilityWidgetBlueprintFactory()
        factory.set_editor_property("ParentClass", unreal.EditorUtilityWidget)
        euw = ASSET_TOOLS.create_asset(asset_name, folder, unreal.EditorUtilityWidgetBlueprint, factory)
        # Seed a simple UI tree with a Button and Text if possible
        try:
            wt = euw.widget_tree
            if wt.get_editor_property("root_widget") is None:
                root = wt.construct_widget(unreal.CanvasPanel, "Root")
                wt.set_editor_property("root_widget", root)
            # Add a vertical box with a generate button
            vb = wt.construct_widget(unreal.VerticalBox, "Layout")
            root_slot = wt.get_editor_property("root_widget").add_child(vb)
            btn = wt.construct_widget(unreal.Button, "BtnGenerate")
            vb.add_child_to_vertical_box(btn)
            lbl = wt.construct_widget(unreal.TextBlock, "LblInfo")
            try:
                lbl.set_editor_property("text", unreal.Text("Click button then use 'Execute Python Command' node to call: import generate_dangri; generate_dangri.generate_all()"))
            except Exception:
                pass
            vb.add_child_to_vertical_box(lbl)
        except Exception as e:
            unreal.log_warning(f"Could not seed EUW designer tree: {e}")
        KISMET_UTILS.compile_blueprint(euw)
        EDITOR_LIB.save_asset(asset_path, only_if_is_dirty=False)
        return euw
    except Exception as e:
        unreal.log_error(f"Failed creating Editor Utility Widget: {e}")
        raise


def setup_minimal_hud_tree(wb: unreal.WidgetBlueprint) -> None:
    """Optional: add a basic layout to WBP_HUD_Dangri if empty."""
    try:
        wt = wb.widget_tree
        if wt.get_editor_property("root_widget") is not None:
            return
        root = wt.construct_widget(unreal.CanvasPanel, "Root")
        wt.set_editor_property("root_widget", root)
        # Hand row
        hand_box = wt.construct_widget(unreal.HorizontalBox, "HandBox")
        root.add_child(hand_box)
        # Action buttons box
        actions = wt.construct_widget(unreal.HorizontalBox, "ActionsBox")
        root.add_child(actions)
        for label in ["Trade", "Recruit", "Fortify", "Conquer", "EndTurn"]:
            btn = wt.construct_widget(unreal.Button, f"Btn_{label}")
            actions.add_child_to_horizontal_box(btn)
            txt = wt.construct_widget(unreal.TextBlock, f"Txt_{label}")
            try:
                txt.set_editor_property("text", unreal.Text(label))
            except Exception:
                pass
            btn.add_child(txt)
        KISMET_UTILS.compile_blueprint(wb)
        EDITOR_LIB.save_asset(EDITOR_LIB.get_path_name_for_loaded_asset(wb), only_if_is_dirty=False)
    except Exception as e:
        unreal.log_warning(f"HUD seeding skipped: {e}")


def generate_all():
    # Folders
    ensure_folder("/Game/Blueprints")
    ensure_folder("/Game/Widgets")
    ensure_folder("/Game/Editor")

    # Core Blueprints
    gi = create_blueprint("BP_GameInstance_Dangri", "/Game/Blueprints", unreal.GameInstance)
    gm = create_blueprint("BP_GameMode_Dangri", "/Game/Blueprints", unreal.GameModeBase)
    pc = create_blueprint("BP_PlayerController_Dangri", "/Game/Blueprints", unreal.PlayerController)
    terr = create_blueprint("BP_Territory", "/Game/Blueprints", unreal.Actor)
    hud = create_blueprint("BP_HUD_Dangri", "/Game/Blueprints", unreal.HUD)

    # Widgets
    wbp_hud = create_widget_blueprint("WBP_HUD_Dangri", "/Game/Widgets")
    create_widget_blueprint("WBP_Card", "/Game/Widgets")
    create_widget_blueprint("WBP_TerritoryInfo", "/Game/Widgets")

    # Optionally seed a very minimal HUD layout
    setup_minimal_hud_tree(wbp_hud)

    # Editor Utility Widget (tool panel)
    create_editor_utility_widget("EUW_DangriTools", "/Game/Editor")

    unreal.log("Dangri: Generated core Blueprint and Widget stubs.")


if __name__ == "__main__":
    generate_all()

