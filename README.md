# PrimoCalc

A **Genshin Impact Character Event Wish** Monte Carlo simulator and probability calculator built with Python and Tkinter.

PrimoCalc runs up to **1,000,000 simulated wish sessions** (default: `100,000`) to estimate your exact and cumulative constellation odds, effective wish budget with Starglitter refunds, Capturing Radiance triggers, most likely / worst-case outcomes, and custom multi-character pull targets.

---

## Features

- **Accurate Genshin Impact Pity Rules**
  - **5★:** `0.6%` base rate, soft pity ramping `+6%` per pull starting at pull `74`, hard pity at `90`.
  - **4★:** `5.1%` base rate, soft pity at pull `9`, hard pity at `10`, with 50/50 featured vs. off-banner guarantee tracking.
- **Capturing Radiance (v5.0+ Counter Model)**
  - Implements the community-verified **0–3 Counter** mechanism yielding the official **55.00%** long-term consolidated 50/50 win rate.
- **Starglitter & Stardust Tracking**
  - Optionally reinvest Masterless Starglitter (`5 SG = 1 Wish`) during pulls and track accumulated Masterless Stardust.
- **Detailed Probability Breakdown**
  - Tracks **Target 5★**, **Target 4★**, **Side 4★-1**, and **Side 4★-2** with average copies, exact constellation odds (*Stay at Cons*), and cumulative odds (*Reach Cons*).
- **Scenario Analysis & Custom Queries**
  - Displays the **Most Likely Scenario**, **Worst Case Scenario**, and a **Custom Query** panel showing success probability, average wishes required, and expected end-of-budget pity/guarantee states.
- **Locked 16:9 Desktop UI**
  - Strictly maintains a 16:9 layout with proportional corner resizing and fullscreen support (`F11` to toggle, `Esc` to exit), centered cleanly on any display aspect ratio.
- **Zero External Runtime Dependencies**
  - Uses only the Python standard library (`tkinter`, `random`, `threading`, `collections`, `ctypes`).

---

## Quick Start

### Option 1: One-Click Executable (Windows)
Double-click **`PrimoCalc.exe`** in the repository root to launch the GUI directly — no Python installation or IDE required.

### Option 2: Run from Source (Python 3.10+)

**GUI Application:**
```bash
python App/genshingachasm.py
```

**CLI Version:**
```bash
python "App/genshin algoritma.py"
```

---

## Input Reference

| Field | Valid Range | Default | Description |
| :--- | :---: | :---: | :--- |
| **5★ Pity** | `0` – `89` | `0` | Current pulls since your last 5★ |
| **5★ Guar (Y/N)** | `Y` / `N` | `N` | Whether your next 5★ is guaranteed to be featured |
| **CR Counter (0-3)** | `0` – `3` | `0` | Current Capturing Radiance counter (`3` = next 50/50 is 100% CR) |
| **4★ Pity** | `0` – `9` | `0` | Current pulls since your last 4★ |
| **4★ Guar (Y/N)** | `Y` / `N` | `N` | Whether your next 4★ is guaranteed to be a featured 4★ |
| **Budget (Wishes)** | `>= 0` | `0` | Starting Intertwined Fates / wishes |
| **Current SG** | `>= 0` | `0` | Starting Masterless Starglitter |
| **Spend SG (Y/N)** | `Y` / `N` | `N` | Convert Starglitter into extra wishes (`5 SG` each) during the simulation |
| **5★ / 4★ Cons** | `-1` – `6` | `0` | Starting constellation (`-1` = do not own the character yet) |
| **Trials** | `1` – `1,000,000` | `100000` | Number of Monte Carlo simulation trials |

---

## Capturing Radiance Model

PrimoCalc simulates the v5.0+ Capturing Radiance hidden counter (`0` to `3`):

- **Guaranteed 5★ (`5★ Guar = Y`):** Awards the featured 5★ and **does not** modify the CR counter.
- **Counter `0` or `1` (50/50):** Standard 50/50. Winning decreases the counter by `1` (floor `0`); losing increases it by `+1`.
- **Counter `2` (50/50):** `50%` normal win (`counter → 1`). On a failed 50/50, Capturing Radiance rescues the pull with `1/11` (~`9.09%`) probability (`counter → 1`); otherwise you receive a Standard 5★ and `counter → 3`.
- **Counter `3` (50/50):** **100% guaranteed** Capturing Radiance trigger, awarding the featured 5★ and resetting the counter to `1`.

---

## Building the Executable Yourself

To rebuild `PrimoCalc.exe` from source using [PyInstaller](https://pyinstaller.org/):

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --clean --name PrimoCalc --distpath . App/genshingachasm.py
```

---

## Project Structure

```text
PrimoCalc/
├── PrimoCalc.exe             # Standalone Windows executable (GUI)
├── App/
│   ├── genshingachasm.py     # Tkinter desktop GUI application
│   └── genshin algoritma.py  # Command-line (CLI) simulator
├── LICENSE                   # MIT License
└── README.md
```

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
