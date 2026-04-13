"""
Registers a Tools > Dangri menu entry inside UE5 that runs the generator.

Usage in UE5 (Output Log):
  py Unreal/Dangri/Scripts/unreal/register_tools.py
Then click: Tools > Dangri > Generate HUD & Blueprints
"""
import unreal

def register_menu():
    menus = unreal.ToolMenus.get()
    main_tools = menus.find_menu("LevelEditor.MainMenu.Tools")
    if not main_tools:
        unreal.log_error("Could not find Tools menu. Is LevelEditor loaded?")
        return

    # Add/Find a Dangri submenu
    submenu_name = "LevelEditor.MainMenu.Tools.Dangri"
    dangri = menus.find_menu(submenu_name)
    if not dangri:
        dangri = menus.add_sub_menu(main_tools, "Tools", "Dangri", "Dangri", "Dangri tools")

    entry = unreal.ToolMenuEntry(
        name="Dangri_Generate",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert(type=unreal.ToolMenuInsertType.FIRST)
    )
    entry.set_label("Generate HUD & Blueprints")
    entry.set_tool_tip("Creates Dangri Blueprint stubs and widgets")
    entry.set_string_command(
        type=unreal.ToolMenuStringCommandType.PYTHON,
        string=(
            "import runpy, os, unreal; "
            "runpy.run_path(os.path.join(unreal.Paths.project_dir(), 'Scripts','unreal','generate_dangri.py'))"
        )
    )

    # Avoid duplicates
    for e in dangri.get_entries():
        if e.name == entry.name:
            dangri.remove_entry(e.name)
            break
    dangri.add_menu_entry("Dangri", entry)
    menus.refresh_all_widgets()
    unreal.log("Dangri: Tools menu registered under Tools > Dangri")


if __name__ == "__main__":
    register_menu()
