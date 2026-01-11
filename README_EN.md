# Long March (LongMarch_game)

Read this in other languages: [English](README_EN.md), [中文](README.md)

> A software engineering course project.
>
> Goal: build a small 2D multi-level game with a clear code structure and demonstrated design patterns.

## 0. Installation

Get the source code:
```shell
git clone git@github.com:Lyuzhuxi/LongMarch_game.git
cd LongMarch_game
```

Create a virtual environment and install `pygame-ce`:
```shell
conda create -n LongMarch3 python==3.10
conda activate LongMarch3
pip install pygame-ce
```

Run from the project root:
```bash
python -m longmarch
```

## 1. Game Overview

### 1.1 Core Gameplay
- Flow: Menu -> Level 1 -> Level 2 -> Level 3 -> Result screen
- Movement and jumping
- Collection, time pressure, and environmental hazards

### 1.2 Controls
- Move: `A/D` or `Left/Right` (Level 1 also allows `Up/Down`; Level 3 allows `F` to fire)
- Jump: `Space` (platform levels support double jump)
- Pause: `ESC`
- Menu: arrow keys to select difficulty, `Enter` to confirm
- Quit: `Q`

### 1.3 UI
- Top-left: HP (health) / Supply / Level
- Level 3 shows a countdown timer
- Defeat screen: `R` to retry / `M` to return to menu

## 2. Level Rules

### Level 1: Crossing the Dadu River
- Move in four directions + jump
- River area: touching the river fails unless the player is in the air
- Enemy "proximity damage": the closer the enemy, the higher the damage per second
- Touch the flag (goal) to clear the level

### Level 2: Marching in the Snow Mountains
- Snow mountain background
- 1 starting platform + 6 safe platforms
- After leaving the starting platform: only standing on a safe platform prevents "rapid cold damage"
- Falling out of the map triggers failure
- Supply requirements by difficulty:
  - Easy: need 4
  - Normal: need 5
  - Hard: need 6
- After meeting supply requirements, touch the flag to clear the level

### Level 3: Crossing the Grasslands
- Countdown reaches zero -> failure
- Swamps slow movement; pits cause damage
- Enemy count by difficulty when firing is enabled: Easy: 0 enemies; Normal: 1 enemy; Hard: 2 enemies
- Touch the flag before time runs out to clear the level

## 3. Enemy Damage Rules
- Damage is based on distance, not only collision
- Within the damage radius: the closer the enemy, the higher the DPS
- Difficulty scales max DPS:
  - Easy: 0 ~ 5 / sec
  - Normal: 0 ~ 10 / sec
  - Hard: 0 ~ 20 / sec
