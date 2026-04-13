Dangri UE5 Blueprint Project — Quick Start

Prereqs
- Unreal Engine 5.3+ with Python and Editor Scripting Utilities enabled.

Steps
1) Open `Unreal/Dangri/Dangri.uproject`.
2) In Output Log run: `py Unreal/Dangri/Scripts/unreal/import_cards.py`.
3) Create structs/enums as in `Docs/UE5_Blueprint_Steps.md`.
4) Import `Unreal/Dangri/Data/Deck.csv` as DataTable (struct `FCard`).
5) Import `Unreal/Dangri/Data/Territories.csv` as DataTable (struct `FTerritoryRow`).
6) Option A — Auto‑generate stubs:
   - Run: `py Unreal/Dangri/Scripts/unreal/register_tools.py` once.
   - Click menu: Tools > Dangri > Generate HUD & Blueprints.
   - This creates: `BP_GameInstance_Dangri`, `BP_GameMode_Dangri`, `BP_PlayerController_Dangri`, `BP_Territory`, `BP_HUD_Dangri`, and widgets `WBP_HUD_Dangri`, `WBP_Card`, `WBP_TerritoryInfo`. It also seeds a minimal HUD layout.
   - An Editor Utility Widget `EUW_DangriTools` is created under `/Game/Editor` if you prefer a panel.
6) Option B — Manual:
   - Build Blueprints and UMG following `Docs/UE5_Blueprint_Steps.md`.
7) Set default maps to `Main` in Project Settings (or use provided if created).
8) Play In Editor to test; then Package for Windows.

Notes
- The Assets folder in the repo provides card art; the import script will ingest them.
- If texture names don’t align 1:1 with deck rows, adjust `Deck.csv` TexturePath entries or rename assets in UE.
