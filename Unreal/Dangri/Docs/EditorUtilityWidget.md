Editor Utility Widget (EUW) — Dangri Tools

Goal
- Provide an in-editor panel and Tools menu entry to generate HUD and Blueprint stubs.

Quick use
- Output Log: `py Unreal/Dangri/Scripts/unreal/register_tools.py`
- Click: Tools > Dangri > Generate HUD & Blueprints

Panel (optional)
- The first generation pass also creates `/Game/Editor/EUW_DangriTools`.
- You can open it via: Tools > Editor Utility Widgets > EUW_DangriTools.
- In the EUW graph, add a Button ‘OnClicked’ event and a node “Execute Python Command” with:
  `import runpy, os, unreal; runpy.run_path(os.path.join(unreal.Paths.project_dir(), 'Scripts','unreal','generate_dangri.py'))`
- Compile and run the EUW to regenerate assets on demand.

Notes
- Requires plugins: Python Script, Editor Scripting Utilities, Editor Utility Widgets (enabled in `Dangri.uproject`).
- The generator only creates stubs and a minimal HUD tree — complete gameplay wiring follows `UE5_Blueprint_Steps.md`.
