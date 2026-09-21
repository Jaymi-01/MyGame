# ⚔️ Hollow Knight & Silksong: Hallownest Depths

An expansive 2D combat adventure built with **Python** and **Pygame-CE**, featuring official **Hollow Knight controls**, an **in-game world map**, **6 chambers across Hallownest**, and playable as either **The Knight** or **Hornet**!

---

## 🗺️ 6 Expansive Stages Across Hallownest

1. **Stage 1: King's Pass** — The desolate entrance cliffs, crumbling masonry, introductory bench, and Geo deposits.
2. **Stage 2: Forgotten Crossroads** — Deep winding caverns, aggressive husks, swimming waterways, and pogo spikes.
3. **Stage 3: Greenpath** — Overgrown acid/water waterways, mossy ledges, and diving Vengeflies.
4. **Stage 4: Fungal Wastes** — Bouncy spore ledges, narrow vertical climbing shafts, and chasms.
5. **Stage 5: City of Tears** — Grand spires, multi-tiered platforms, water basins, and husk sentries.
6. **Stage 6: The Ancient Basin** — The grand arena where you face **The Great Husk Guard**!

---

## 🗺️ In-Game World Map System
- Press **`[TAB]`** or **`[M]`** at any time during gameplay to open the **Hallownest World Map**!
- Shows all chambers, connecting tunnels, explored rooms, resting benches, water pools, and your real-time position.

---

## 🕹️ Control Schemes (Zero Conflict — Press [F1] to Toggle!)

Press **`[F1]`** at any time to switch between **Official Hollow Knight** and **Modern WASD** modes.

### Mode 1: Official Hollow Knight Scheme (Default)
*Designed for Left hand on Actions (`Z, X, C, A, S, D`) and Right hand on `Arrow Keys` — zero conflict between `A` (Heal) and movement!*

| Action | Control (Hollow Knight Mode) | Alternate | Mouse |
| :--- | :--- | :--- | :--- |
| **Move Left / Right** | `Left` / `Right Arrow` | - | - |
| **Aim Up / Down** | `Up` / `Down Arrow` *(Up for Up-Slash, Down in air for Pogo)* | - | - |
| **Jump** | **`Z`** | `Space` | - |
| **Nail / Needle Attack** | **`X`** | - | `Left Click` |
| **Dash (Mothwing Cloak)** | **`C`** | - | `Right Click` |
| **Focus / Heal** | **Hold `A`** *(Channels SOUL/Silk into Masks)* | - | - |
| **Quick Cast / Spell** | **`S`**, **`D`**, or **`F`** *(Vengeful Spirit / Needle Throw)* | - | `Middle Click` |
| **Rest at Bench** | `Up Arrow` (when near bench) | - | - |
| **World Map** | **`Tab`** or **`M`** | - | - |
| **Toggle Scheme** | **`F1`** *(Switches to WASD Mode)* | - | - |

---

### Mode 2: Modern WASD Scheme
*Designed for Left hand on `WASD` movement — `A` & `D` are strictly movement, while Heal is `E` / `Q` and Spell is `U` / `I`!*

| Action | Control (WASD Mode) | Alternate | Mouse |
| :--- | :--- | :--- | :--- |
| **Move Left / Right** | **`A`** (Left) / **`D`** (Right) | `Left` / `Right Arrow` | - |
| **Aim Up / Down** | **`W`** (Up) / **`S`** (Down) | `Up` / `Down Arrow` | - |
| **Jump** | **`Space`** | - | - |
| **Nail / Needle Attack** | **`J`** | - | `Left Click` |
| **Dash (Mothwing Cloak)** | **`K`** | `Left Shift` / `Right Shift` | `Right Click` |
| **Focus / Heal** | **Hold `E`** or **Hold `Q`** *(Channels SOUL/Silk)* | `H` | - |
| **Cast Spell** | **`U`** or **`I`** *(D and S NEVER trigger spells)* | - | `Middle Click` |
| **Rest at Bench** | `W` (when near bench) | - | - |
| **World Map** | **`Tab`** or **`M`** | - | - |
| **Toggle Scheme** | **`F1`** *(Switches to Hollow Knight Mode)* | - | - |

---

## ⚙️ Physics & Mechanics Updates

- **Spike Hazard Safe Respawn (No Dragging!)**:
  - Falling into spikes now takes 1 Mask damage and **immediately warps you safely back onto the last solid ledge you stood on**, just like in Hollow Knight! You will never get dragged or trapped.
- **Enemies Die in Spikes**:
  - Any enemy (Wandering Husk, Vengefly, or Boss) that falls or gets knocked back into hazard spikes takes catastrophic damage and **dies instantly**!
- **Instant Healing**:
  - You spawn with **66 SOUL / Silk** from the start (enough for 2 instant heals or spells).
  - Holding **`A`** displays a visible charging ring and completes in ~0.5s.
  - Resting at any bench instantly restores **all health Masks** and **100% SOUL**.
- **Playable Hornet & The Knight**:
  - Hornet has faster sprint speed (`6.8`), higher leaps (`-13.2`), and throws her needle tethered to spider silk!
  - Both characters have dynamic **Verlet cloth physics** on their cloaks that flutter and stream in the wind.

---

## 🚀 How to Run

```powershell
.\.venv\Scripts\python.exe main.py
```
