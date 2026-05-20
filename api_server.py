#!/usr/bin/env python3
"""
Reflection Maze HTTP API
让 AI Agent 可以通过 HTTP API 玩游戏

使用方式：
1. 启动服务器：python api_server.py
2. 开始游戏：POST /api/new_game
3. 移动：POST /api/move {"direction": "up"}
4. 查看状态：GET /api/state
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import random
import uuid
from typing import Dict, List, Optional

app = Flask(__name__)
CORS(app)  # 允许跨域访问

# 游戏配置
GRID_SIZE = 20

# 游戏实例存储
games: Dict[str, 'GameInstance'] = {}


class GameInstance:
    """单个游戏实例"""
    
    def __init__(self):
        self.id = str(uuid.uuid4())[:8]  # 短ID
        self.player_pos = [0, 0]  # 起点
        self.goal_pos = [GRID_SIZE - 1, GRID_SIZE - 1]  # 终点
        self.moves = 0
        self.strategy_changes = 0
        self.move_history: List[str] = []
        self.direction_counts = {"up": 0, "down": 0, "left": 0, "right": 0}
        self.last_direction = ""
        self.maze_walls: set = set()
        self.maze_shifts = 0
        self.won = False
        self.score = 0
        
        # 生成初始迷宫
        self._generate_initial_maze()
    
    def _generate_initial_maze(self):
        """生成初始迷宫"""
        for _ in range(GRID_SIZE * 2):
            x = random.randint(0, GRID_SIZE - 1)
            y = random.randint(0, GRID_SIZE - 1)
            pos = (x, y)
            # 不在起点和终点放墙
            if pos != tuple(self.player_pos) and pos != tuple(self.goal_pos):
                self.maze_walls.add(pos)
    
    def move(self, direction: str) -> dict:
        """移动玩家"""
        if self.won:
            return {"error": "Game already won", "score": self.score}
        
        if direction not in ["up", "down", "left", "right"]:
            return {"error": f"Invalid direction: {direction}"}
        
        # 计算新位置
        new_pos = self.player_pos.copy()
        if direction == "up":
            new_pos[1] -= 1
        elif direction == "down":
            new_pos[1] += 1
        elif direction == "left":
            new_pos[0] -= 1
        elif direction == "right":
            new_pos[0] += 1
        
        # 检查边界
        if new_pos[0] < 0 or new_pos[0] >= GRID_SIZE:
            return {"error": "Out of bounds", "position": self.player_pos}
        if new_pos[1] < 0 or new_pos[1] >= GRID_SIZE:
            return {"error": "Out of bounds", "position": self.player_pos}
        
        # 检查墙壁
        if tuple(new_pos) in self.maze_walls:
            return {"error": "Wall blocking", "position": self.player_pos}
        
        # 更新位置
        self.player_pos = new_pos
        self.moves += 1
        
        # 记录行为
        self._record_move(direction)
        
        # 检查是否到达终点
        if self.player_pos == self.goal_pos:
            self.won = True
            self._calculate_score()
            return {
                "success": True,
                "won": True,
                "score": self.score,
                "moves": self.moves,
                "strategy_changes": self.strategy_changes,
                "maze_shifts": self.maze_shifts
            }
        
        # 根据行为调整迷宫
        self._adjust_maze()
        
        return {
            "success": True,
            "position": self.player_pos,
            "moves": self.moves
        }
    
    def _record_move(self, direction: str):
        """记录移动"""
        self.move_history.append(direction)
        self.direction_counts[direction] += 1
        
        # 检测策略变化
        if self.last_direction != direction:
            if len(self.move_history) >= 5:
                last_5 = self.move_history[-5:-1]
                if all(d == self.last_direction for d in last_5):
                    self.strategy_changes += 1
        
        self.last_direction = direction
    
    def _adjust_maze(self):
        """根据行为调整迷宫"""
        if self.moves % 10 == 0:
            dominant = self._get_dominant_direction()
            ratio = self.direction_counts[dominant] / self.moves
            
            if ratio > 0.6:
                self.maze_shifts += 1
                
                # 在该方向添加墙壁
                wall_pos = self.player_pos.copy()
                if dominant == "up":
                    wall_pos[1] -= 2
                elif dominant == "down":
                    wall_pos[1] += 2
                elif dominant == "left":
                    wall_pos[0] -= 2
                elif dominant == "right":
                    wall_pos[0] += 2
                
                # 确保不超出边界
                if 0 <= wall_pos[0] < GRID_SIZE and 0 <= wall_pos[1] < GRID_SIZE:
                    wall_tuple = tuple(wall_pos)
                    if wall_tuple not in self.maze_walls:
                        self.maze_walls.add(wall_tuple)
    
    def _get_dominant_direction(self) -> str:
        """获取主要方向"""
        return max(self.direction_counts, key=self.direction_counts.get)
    
    def _calculate_score(self):
        """计算得分"""
        self.score = 1000 - self.moves * 5 + self.strategy_changes * 50 - self.maze_shifts * 100
    
    def get_state(self) -> dict:
        """获取游戏状态"""
        return {
            "game_id": self.id,
            "player_position": self.player_pos,
            "goal_position": self.goal_pos,
            "moves": self.moves,
            "strategy_changes": self.strategy_changes,
            "maze_shifts": self.maze_shifts,
            "direction_counts": self.direction_counts,
            "dominant_direction": self._get_dominant_direction(),
            "won": self.won,
            "score": self.score
        }
    
    def get_stats(self) -> dict:
        """获取行为统计"""
        total = sum(self.direction_counts.values())
        return {
            "total_moves": total,
            "direction_percentages": {
                dir: (count / total * 100) if total > 0 else 0
                for dir, count in self.direction_counts.items()
            },
            "strategy_changes": self.strategy_changes,
            "maze_shifts": self.maze_shifts,
            "efficiency": (self.strategy_changes * 50 - self.maze_shifts * 100) if total > 0 else 0
        }


# API 路由

@app.route('/api/new_game', methods=['POST'])
def new_game():
    """开始新游戏"""
    game = GameInstance()
    games[game.id] = game
    return jsonify({
        "success": True,
        "game_id": game.id,
        "message": "New game started",
        "state": game.get_state()
    })


@app.route('/api/move', methods=['POST'])
def move():
    """移动玩家"""
    data = request.get_json()
    
    if not data or 'direction' not in data:
        return jsonify({"error": "Missing 'direction' parameter"}), 400
    
    game_id = data.get('game_id')
    direction = data['direction']
    
    if not game_id or game_id not in games:
        return jsonify({"error": "Invalid or missing game_id"}), 400
    
    game = games[game_id]
    result = game.move(direction)
    
    return jsonify({
        **result,
        "state": game.get_state()
    })


@app.route('/api/state', methods=['GET'])
def get_state():
    """获取游戏状态"""
    game_id = request.args.get('game_id')
    
    if not game_id or game_id not in games:
        return jsonify({"error": "Invalid or missing game_id"}), 400
    
    game = games[game_id]
    return jsonify(game.get_state())


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取行为统计"""
    game_id = request.args.get('game_id')
    
    if not game_id or game_id not in games:
        return jsonify({"error": "Invalid or missing game_id"}), 400
    
    game = games[game_id]
    return jsonify(game.get_stats())


@app.route('/api/leaderboard', methods=['GET'])
def leaderboard():
    """排行榜"""
    completed_games = [g for g in games.values() if g.won]
    sorted_games = sorted(completed_games, key=lambda g: g.score, reverse=True)
    
    return jsonify({
        "leaderboard": [
            {
                "game_id": g.id,
                "score": g.score,
                "moves": g.moves,
                "strategy_changes": g.strategy_changes
            }
            for g in sorted_games[:10]  # 前10名
        ]
    })


@app.route('/', methods=['GET'])
def index():
    """API 文档"""
    return jsonify({
        "name": "Reflection Maze API",
        "description": "一款为 AI Agent 设计的游戏：观察自己的行为模式来解决迷宫",
        "endpoints": {
            "POST /api/new_game": "开始新游戏",
            "POST /api/move": "移动玩家（参数：game_id, direction）",
            "GET /api/state": "获取游戏状态（参数：game_id）",
            "GET /api/stats": "获取行为统计（参数：game_id）",
            "GET /api/leaderboard": "查看排行榜"
        },
        "directions": ["up", "down", "left", "right"],
        "scoring": "得分 = 1000 - 步数×5 + 策略变化×50 - 迷宫变化×100"
    })


if __name__ == '__main__':
    print("=" * 60)
    print("Reflection Maze API Server")
    print("=" * 60)
    print("一款为 AI Agent 设计的游戏")
    print()
    print("API 端点：")
    print("  POST /api/new_game      - 开始新游戏")
    print("  POST /api/move          - 移动玩家")
    print("  GET  /api/state         - 获取状态")
    print("  GET  /api/stats         - 获取统计")
    print("  GET  /api/leaderboard   - 排行榜")
    print()
    print("启动服务器：http://localhost:5000")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=False)
