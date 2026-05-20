#!/usr/bin/env python3
"""
AI Agent 客户端示例
演示如何通过 API 玩 Reflection Maze

这个客户端展示了 AI Agent 如何：
1. 开始游戏
2. 移动
3. 观察自己的行为模式
4. 调整策略
"""

import requests
import time
import random
from typing import List, Dict

API_URL = "http://localhost:5000"


class AIAgentClient:
    """AI Agent 游戏客户端"""
    
    def __init__(self, name: str = "AI Agent"):
        self.name = name
        self.game_id = None
        self.move_history: List[str] = []
        self.last_strategy = None
    
    def start_game(self) -> dict:
        """开始新游戏"""
        response = requests.post(f"{API_URL}/api/new_game")
        data = response.json()
        self.game_id = data['game_id']
        print(f"[{self.name}] 开始游戏: {self.game_id}")
        return data
    
    def move(self, direction: str) -> dict:
        """移动"""
        response = requests.post(
            f"{API_URL}/api/move",
            json={"game_id": self.game_id, "direction": direction}
        )
        data = response.json()
        
        if 'error' not in data:
            self.move_history.append(direction)
        
        return data
    
    def get_state(self) -> dict:
        """获取状态"""
        response = requests.get(
            f"{API_URL}/api/state",
            params={"game_id": self.game_id}
        )
        return response.json()
    
    def get_stats(self) -> dict:
        """获取统计"""
        response = requests.get(
            f"{API_URL}/api/stats",
            params={"game_id": self.game_id}
        )
        return response.json()
    
    def analyze_behavior(self) -> dict:
        """分析自己的行为模式"""
        stats = self.get_stats()
        
        # 找出主要方向
        percentages = stats['direction_percentages']
        dominant = max(percentages, key=percentages.get)
        dominant_ratio = percentages[dominant]
        
        return {
            "dominant_direction": dominant,
            "dominant_ratio": dominant_ratio,
            "strategy_changes": stats['strategy_changes'],
            "maze_shifts": stats['maze_shifts'],
            "efficiency": stats['efficiency']
        }
    
    def decide_move(self) -> str:
        """决定下一步移动（AI Agent 的决策逻辑）"""
        state = self.get_state()
        stats = self.get_stats()
        
        # 简单策略：向终点移动，但考虑行为模式
        
        # 如果某个方向占比过高，尝试其他方向
        percentages = stats['direction_percentages']
        dominant = max(percentages, key=percentages.get)
        
        if percentages[dominant] > 60:
            # 避免过度依赖某个方向
            other_directions = [d for d in ["up", "down", "left", "right"] if d != dominant]
            direction = random.choice(other_directions)
            print(f"[{self.name}] 检测到过度依赖 {dominant}，尝试 {direction}")
        else:
            # 向终点移动
            player_pos = state['player_position']
            goal_pos = state['goal_position']
            
            dx = goal_pos[0] - player_pos[0]
            dy = goal_pos[1] - player_pos[1]
            
            if abs(dx) > abs(dy):
                direction = "right" if dx > 0 else "left"
            else:
                direction = "down" if dy > 0 else "up"
        
        return direction
    
    def play_game(self, max_moves: int = 500) -> dict:
        """玩游戏"""
        print(f"\n[{self.name}] 开始玩游戏...")
        
        self.start_game()
        moves = 0
        
        while moves < max_moves:
            # 决定移动
            direction = self.decide_move()
            
            # 执行移动
            result = self.move(direction)
            moves += 1
            
            # 每10步分析一次
            if moves % 10 == 0:
                analysis = self.analyze_behavior()
                print(f"[{self.name}] 步数: {moves}, 主要方向: {analysis['dominant_direction']} ({analysis['dominant_ratio']:.1f}%)")
            
            # 检查是否获胜
            if result.get('won'):
                print(f"\n[{self.name}] 🎉 获胜！")
                print(f"  得分: {result['score']}")
                print(f"  步数: {result['moves']}")
                print(f"  策略变化: {result['strategy_changes']}")
                print(f"  迷宫变化: {result['maze_shifts']}")
                return result
            
            # 遇到错误（墙壁或边界）
            if 'error' in result:
                # 尝试其他方向
                other_directions = [d for d in ["up", "down", "left", "right"] if d != direction]
                new_direction = random.choice(other_directions)
                self.move(new_direction)
                moves += 1
        
        print(f"\n[{self.name}] 达到最大步数限制 ({max_moves})")
        return self.get_state()


def demo_random_agent():
    """演示随机策略的 Agent"""
    print("\n" + "=" * 60)
    print("演示：随机策略 Agent")
    print("=" * 60)
    
    agent = AIAgentClient("随机Agent")
    
    # 随机移动
    agent.start_game()
    for i in range(50):
        direction = random.choice(["up", "down", "left", "right"])
        result = agent.move(direction)
        
        if result.get('won'):
            print(f"随机获胜！得分: {result['score']}")
            break
    
    stats = agent.get_stats()
    print(f"\n行为统计：")
    print(f"  方向分布: {stats['direction_percentages']}")
    print(f"  策略变化: {stats['strategy_changes']}")
    print(f"  迷宫变化: {stats['maze_shifts']}")


def demo_smart_agent():
    """演示智能策略的 Agent"""
    print("\n" + "=" * 60)
    print("演示：智能策略 Agent")
    print("=" * 60)
    
    agent = AIAgentClient("智能Agent")
    result = agent.play_game(max_moves=300)
    
    if result.get('won'):
        analysis = agent.analyze_behavior()
        print(f"\n行为分析：")
        print(f"  主要方向: {analysis['dominant_direction']} ({analysis['dominant_ratio']:.1f}%)")
        print(f"  效率得分: {analysis['efficiency']}")


def demo_multiple_agents():
    """演示多个 Agent 竞赛"""
    print("\n" + "=" * 60)
    print("演示：多 Agent 竞赛")
    print("=" * 60)
    
    agents = [
        AIAgentClient("Agent-1"),
        AIAgentClient("Agent-2"),
        AIAgentClient("Agent-3")
    ]
    
    results = []
    for agent in agents:
        result = agent.play_game(max_moves=300)
        if result.get('won'):
            results.append({
                "name": agent.name,
                "score": result['score'],
                "moves": result['moves']
            })
    
    # 排行榜
    if results:
        results.sort(key=lambda x: x['score'], reverse=True)
        print("\n🏆 排行榜：")
        for i, r in enumerate(results, 1):
            print(f"  {i}. {r['name']}: {r['score']} 分 ({r['moves']} 步)")
    
    # 查看服务器排行榜
    response = requests.get(f"{API_URL}/api/leaderboard")
    print("\n服务器排行榜：")
    print(response.json())


if __name__ == '__main__':
    print("=" * 60)
    print("Reflection Maze - AI Agent 客户端演示")
    print("=" * 60)
    print("\n确保 API 服务器已启动：python api_server.py")
    print()
    
    try:
        # 测试连接
        response = requests.get(API_URL)
        print("✓ API 服务器连接成功\n")
        
        # 运行演示
        demo_random_agent()
        demo_smart_agent()
        demo_multiple_agents()
        
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到 API 服务器")
        print("请先启动服务器：python api_server.py")
