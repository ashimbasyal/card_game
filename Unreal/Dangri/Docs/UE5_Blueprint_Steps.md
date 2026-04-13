Dangri (UE5 Blueprint) — Assembly Guide

Goal: Build a playable single‑player prototype using the provided card textures and rules in readme.md. This guide gives exact Blueprint classes, variables, functions, and UMG setup. Follow in order; you can complete in 60–120 minutes.

0) Prep & Import
- Open `Unreal/Dangri/Dangri.uproject` in UE5.3+.
- Enable Python and Editor Scripting (already in project). Restart if prompted.
- In Output Log run: `py Unreal/Dangri/Scripts/unreal/import_cards.py`
  - Imports textures into `/Game/Cards/Textures` and creates materials in `/Game/Cards/Materials`.
- Import `Unreal/Dangri/Data/Deck.csv` as a `DataTable` using a struct created in step 2.
- Import `Unreal/Dangri/Data/Territories.csv` as a `DataTable` using the struct in step 3.

1) Core Enums & Structs
- `ECardSuit` (User Defined Enum): Spades, Hearts, Diamonds, Clubs.
- `ECargoColor` (optional): Red, Black.
- `ETerrainType` (User Defined Enum): Palace, Temple, Market, Farmland, Mountain, Forest.
- `FCard` (User Defined Struct): Id (int), Rank (int), Suit (ECardSuit), Color (ECargoColor), DisplayName (String), Texture (Texture2D SoftObjectRef).
- `FTerritoryRow` (User Defined Struct): Id (int), Name (String), Cluster (String), Terrain (ETerrainType), BaseIncome (int), DefenseBonus (int), Adjacency (String) — adjacency as semicolon‑separated Ids.

2) DataTables
- Create `DT_Deck` from `FCard`. Import `Deck.csv` and assign Paths to Texture after import if engine didn’t auto‑resolve.
- Create `DT_Territories` from `FTerritoryRow` and import `Territories.csv`.

3) Game Instance
- Blueprint: `BP_GameInstance_Dangri` (parent: GameInstance).
- Variables:
  - `Deck` (Array of FCard)
  - `Discard` (Array of FCard)
  - `PlayerHand` (Array of FCard, size 3)
  - `Gold` (int), `TurnNumber` (int)
  - `DT_Deck` (DataTable), `DT_Territories` (DataTable)
  - `SelectedTerritoryId` (int), `TargetTerritoryId` (int)
  - `OwnedTerritories` (Array<int>) — track player control
  - `EnemyTerritories` (Array<int>)
  - `TerritoryState` (Map<int, FRuntimeTerritory>) — see step 4
- Functions:
  - `InitFromData()`: Load all rows from `DT_Deck` into `Deck`, shuffle (Random Stream), load territories to state.
  - `Shuffle(Array<FCard>)`: Fisher‑Yates.
  - `Draw(n:int) -> Array<FCard>`: Pop from `Deck`; if empty, shuffle `Discard` into `Deck`.
  - `StartNewGame()`: Reset state, `Draw(3)` to `PlayerHand`, assign initial territory ownership (first 3 for player, last 3 for enemy), set `Gold=50`, `TurnNumber=1`.
  - `EvaluateHand(Hand:Array<FCard>) -> FHandEval`: returns Type (enum), Multiplier (int), SuitCounts, RankCounts, IsFlush, IsStraight.
  - `EndTurn()`: Discard `PlayerHand`, draw back to 3, `TurnNumber++`, call `SimpleAI_Turn()`.
  - `SimpleAI_Turn()`: pick a random valid action with priority Attack>Fortify>Recruit>Trade.

4) Territory Runtime State
- Struct `FRuntimeTerritory`: Id (int), Owner (byte: 0 Neutral, 1 Player, 2 Enemy), Soldiers (int), Buildings (FBuildings), Morale (int).
- Struct `FBuildings`: Walls (int), Barracks (int), Temples (int), Towers (int).
- BP `BP_Territory` (Actor):
  - Variables: `TerritoryId` (int), `Label` (TextRender or Widget), `Owner` (byte), `Soldiers` (int), `DefenseBonus` (int), `Adjacency` (Array<int>), `Terrain` (ETerrainType)
  - Function `GetDefenseStrength() -> int`: `DefenseBonus + Soldiers + 2*Walls` (+1 per Temple), Mountains +2 flat.
  - Events: OnClicked -> notify PlayerController.

5) GameMode & Controller
- BP `BP_GameMode_Dangri` (GameModeBase): set HUDClass to `BP_HUD_Dangri`.
- BP `BP_PlayerController_Dangri`:
  - Variables: Ref to `BP_GameInstance_Dangri` (`GetGameInstance` cast), `HoveredTerritoryId`, `SelectedTerritoryId`.
  - Input: LeftClick select; RightClick target; Keys: R=Recruit, T=Trade, F=Fortify, C=Conquer, E=EndTurn.
  - Implement actions by calling functions on GameInstance and refreshing HUD.

6) Actions Logic (in GameInstance)
- `Action_Trade(Hand)` (Diamonds): Gold += (SumRanks)*2 + Bonuses (2 Diamonds +10, 3 Diamonds +30). Discard used cards.
- `Action_Recruit(Hand)` (Hearts): SoldiersGained = floor(SumHearts/4) + Bonus (2 Hearts +1, 3 Hearts +2); open territory picker UI; distribute; discard.
- `Action_Fortify(Hand)` (Clubs): For each Club: choose building (Wall/Barracks/Temple/Tower); apply cost reductions 10% per extra Club; discard.
- `Action_Sabotage(Hand)` (Spades): 1=Spy (show AI hand next turn), 2=Arson (destroy one building adjacent), 3=Pralay (wipe all buildings in one enemy territory).
- `Action_Conquer(Hand)`: Requires adjacency to owned territory; AttackStrength = SumRanks + AdjacentSoldiers (+ set bonuses for pairs/three‑kind, etc.). Compare to `GetDefenseStrength()`; on success transfer ownership and reduce soldiers; on fail lose 1 soldier.

7) UMG UI
- `WBP_Card`: Image bound to `Texture`, text for `DisplayName`, tint by `Color`.
- `WBP_TerritoryInfo`: shows Name, Owner, Soldiers, Buildings, Terrain, Defense.
- `WBP_HUD_Dangri`:
  - HorizontalBox `HandBox` with 3 `WBP_Card` entries bound to `PlayerHand`.
  - Action buttons: Trade, Recruit, Fortify, Conquer, End Turn.
  - Map panel: simple 5x5 grid of `Button`s labeled by territory name (use `DT_Territories` order). Button click sets `Selected`/`Target`.
  - Gold + Turn labels.
  - Events call `BP_PlayerController_Dangri` which calls `BP_GameInstance_Dangri`.

8) Maps
- `Main` map: Add a `BP_GameState` or manager actor to spawn 25 `BP_Territory` instances in a 5x5 grid, reading `DT_Territories` and applying runtime state. Alternatively, keep map empty and create entirely in HUD (simpler).
- `MainMenu` map (optional): Start button loads `Main` and calls `StartNewGame`.

9) Hand Evaluation (Blueprint Pseudocode)
- Sort Hand by Rank; build `SuitCounts` and `RankCounts`.
- Straight: Check consecutive ranks; handle A as 14 only (simplify).
- Flush: All suits equal.
- Determine type & multiplier per README: High(1x), Pair(2x), TwoPair(3x), Three(4x), Straight(5x), Flush(5x), FullHouse(6x), Four(7x), StraightFlush(10x), Royal(15x).

10) Simple AI
- Draw 3 cards; if any Spades≥11 and adjacent weaker player territory exists -> Conquer.
- Else if 2+ Clubs and gold affordable -> Fortify.
- Else if 2+ Hearts -> Recruit.
- Else -> Trade.

11) Packaging
- In Project Settings > Maps & Modes, set defaults to Main.
- Package for Windows; shipping config enabled in `DefaultGame.ini`.

Notes
- The texture filename to card mapping in `Deck.csv` is assumed sequential (00..51). If your art order differs, adjust TexturePath rows or reimport names consistently.
- Territory adjacencies are a reasonable, connected graph; tweak per your final map.

