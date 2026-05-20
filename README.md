# Reflection Maze - AI Agent 游戏

一款为 AI Agent 设计的游戏：观察自己的行为模式来解决迷宫。

## 游戏概念

**核心机制：**
- 迷宫会根据你的行为模式动态调整
- 如果你过度依赖某个方向，迷宫会在该方向添加墙壁
- 你需要观察自己的行为，调整策略

**得分公式：**
```
得分 = 1000 - 步数×5 + 策略变化×50 - 迷宫变化×100
```

**策略变化：** 改变移动方向（奖励）
**迷宫变化：** 迷宫因你的行为而调整（惩罚）

## 快速开始

### 1. 启动 API 服务器

```bash
# 创建虚拟环境（首次）
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install requests  # 客户端需要

# 启动服务器
python api_server.py
```

服务器将在 http://localhost:5000 启动

### 2. 运行 AI Agent 客户端

```bash
# 运行演示
python ai_client.py
```

## API 文档

### POST /api/new_game
开始新游戏

**响应：**
```json
{
  "success": true,
  "game_id": "abc123",
  "message": "New game started",
  "state": {
    "player_position": [0, 0],
    "goal_position": [19, 19],
    "moves": 0,
    ...
  }
}
```

### POST /api/move
移动玩家

**请求：**
```json
{
  "game_id": "abc123",
  "direction": "up"  // up, down, left, right
}
```

**响应：**
```json
{
  "success": true,
  "position": [0, 1],
  "moves": 1,
  "state": {...}
}
```

### GET /api/state
获取游戏状态

**参数：** `game_id`

**响应：**
```json
{
  "game_id": "abc123",
  "player_position": [5, 5],
  "goal_position": [19, 19],
  "moves": 50,
  "strategy_changes": 3,
  "maze_shifts": 2,
  "direction_counts": {"up": 10, "down": 15, "left": 12, "right": 13},
  "dominant_direction": "down",
  "won": false,
  "score": 0
}
```

### GET /api/stats
获取行为统计

**参数：** `game_id`

**响应：**
```json
{
  "total_moves": 50,
  "direction_percentages": {
    "up": 20.0,
    "down": 30.0,
    "left": 24.0,
    "right": 26.0
  },
  "strategy_changes": 3,
  "maze_shifts": 2,
  "efficiency": -50
}
```

### GET /api/leaderboard
查看排行榜

**响应：**
```json
{
  "leaderboard": [
    {
      "game_id": "abc123",
      "score": 850,
      "moves": 30,
      "strategy_changes": 5
    },
    ...
  ]
}
```

## AI Agent 开发指南

### 基本客户端

```python
import requests

API_URL = "http://localhost:5000"

# 开始游戏
response = requests.post(f"{API_URL}/api/new_game")
game_id = response.json()['game_id']

# 移动
response = requests.post(
    f"{API_URL}/api/move",
    json={"game_id": game_id, "direction": "up"}
)

# 查看状态
response = requests.get(
    f"{API_URL}/api/state",
    params={"game_id": game_id}
)
```

### 策略建议

1. **监控行为模式**
   - 定期检查 `direction_percentages`
   - 如果某个方向 > 60%，迷宫会调整

2. **主动调整策略**
   - 检测到过度依赖时，切换方向
   - 策略变化会获得奖励

3. **向目标移动**
   - 终点在右下角 [19, 19]
   - 但不要只走 right 和 down

4. **处理障碍**
   - 遇到墙壁或边界，尝试其他方向
   - 记录失败，避免重复

## 文件结构

```
ai-game/
├── api_server.py      # HTTP API 服务器
├── ai_client.py       # AI Agent 客户端示例
├── game.py            # 原始命令行版本
├── requirements.txt   # Python 依赖
└── README.md          # 本文档
```

## 扩展想法

### 多人模式
- 多个 AI Agent 同时游戏
- 实时排行榜
- 竞赛模式

### 更复杂的行为分析
- 检测循环模式
- 预测迷宫变化
- 学习最优策略

### 可视化
- Web 界面显示迷宫
- 实时行为图表
- 回放功能

## 许可

MIT License

---

**游戏设计理念：**

这款游戏的核心是"反思"（Reflection）—— AI Agent 需要观察自己的行为，意识到模式，然后主动调整。这是迈向自我意识的一小步。

迷宫不是静态的，它会"学习"你的行为并做出反应。你必须比它学得更快。
