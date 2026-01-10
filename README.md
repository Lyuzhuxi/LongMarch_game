# 长征（Python + Pygame）

> 目标：构建一个小型 2D 分关卡游戏，代码结构清晰，并体现设计模式。

## 1. 游戏概述

### 1.1 核心玩法
- 流程：菜单 -> 第一关 -> 第二关 -> 第三关 -> 结果页
- 移动与跳跃
- 收集、时间压力与环境危险机制

### 1.2 操作方式
- 移动：`A/D` 或 `←/→`（第1关允许使用`↑/↓`；第3关可以使用F键开火）
- 跳跃：`Space`（平台关卡支持二段跳）
- 暂停：`ESC`
- 菜单：方向键选择难度，`Enter` 确认
- 退出：`Q`

### 1.3 UI
- 左上角：HP（血量） / Supply（补给）/ Level（关卡）
- 第三关显示倒计时 Timer
- 失败界面：`R` 重试 / `M` 回菜单

## 2. 关卡规则

### 第一关：强渡大渡河
- 上下左右移动 + 跳跃
- 河流区域：除非玩家处于空中，否则触碰即失败
- 敌人“接近伤害”：距离越近，每秒伤害越高
- 触碰旗帜（终点）通关

### 第二关：雪山行军
- 雪山背景
- 1 个起始台阶 + 6 个安全台阶
- 离开起始台阶后：只有站在安全台阶上才不会触发“快速寒冷掉血”
- 掉出地图边界触发失败
- 不同难度的补给需求：
  - Easy：需要 4
  - Normal：需要 5
  - Hard：需要 6
- 补给满足条件后触碰旗帜通关

### 第三关：草地穿越
- 倒计时归零 -> 失败
- 沼泽减速，陷坑造成伤害
- 根据不同难度关卡开火击杀敌人：Easy：0敌人；Normal：1敌人；Hard：2敌人
- 在时间耗尽前触碰旗帜通关

## 3. 敌人伤害规则
- 伤害基于距离，而不仅仅是碰撞
- 在伤害半径内：距离越近，DPS 越高
- 难度会缩放最大 DPS：
  - Easy：0 ~ 5 / 秒
  - Normal：0 ~ 10 / 秒
  - Hard：0 ~ 20 / 秒

## 4. 架构 / 设计模式
- 单例（Singleton）：GameManager
- 状态机（State）：GameStateMachine（Menu / Playing / Paused / GameOver / Result）
- 观察者（Observer）：EventBus（HP/Supply/Timer/状态变化通知）
- 工厂（Factory）：EntityFactory（根据关卡配置生成实体）
- 策略（Strategy）：DifficultyConfig

## 5. 资源（Assets）
- 玩家：`longmarch/assets/sprites/Soldier.png`
- 敌人：`longmarch/assets/sprites/DeathSoldierTilesheet.png`
- 终点旗帜：`longmarch/assets/sprites/flag.png`
- 补给：`longmarch/assets/sprites/AK-12.png`
- 回血食物：`longmarch/assets/sprites/Cherry Marble.png`
- 第一关背景：`longmarch/assets/backgrounds/level1_daduhe.png`
- 第二关背景：`longmarch/assets/backgrounds/level2_xueshan.png`
- 第二关台阶贴图：`longmarch/assets/tiles/sgrass5-1.png`

## 6. 运行游戏

创建虚拟环境，安装pygame-ce包：
```shell
conda create -n LongMarch3 python==3.10
pip install pygame-ce
conda activate LongMarch3
```

在项目根目录运行：

```bash
python -m longmarch
```