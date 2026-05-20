#!/usr/bin/env python3
"""
自我对弈模式 - AI Agent 玩 Reflection Maze
展示完整的决策过程、行为分析、策略调整

运行方式：
python self-play.py
"""

import requests
import time
import random
from typing import List, Dict

API_URL = "http://localhost:5000"


class SelfPlayingAgent:
    """自我对弈的 AI Agent"""
    
    def __init__(self):
        self.game_id = None
        self.move_history: List[str] = []
        self.thoughts: List[str] = []  # 记录思考过程
        
    def think(self, thought: str):
        """记录思考过程"""
        self.thoughts.append(thought)
        print(f"💭 {thought}")
    
    def start_game(self):
        """开始游戏"""
        response = requests.post(f"{API_URL}/api/new_game")
        data = response.json()
        self.game_id = data['game_id']
        
        print("\n" + "=" * 60)
        print("🎮 开始新游戏")
        print("=" * 60)
        print(f"游戏ID: {self.game_id}")
        print(f"起点: {data['state']['player_position']}")
        print(f"终点: {data['state']['goal_position']}")
        print()
        
        self.think("游戏开始！终点在右下角 [19, 19]，我需要向右和向下移动")
        self.think("但要注意：如果过度依赖某个方向，迷宫会添加墙壁")
        self.think("策略：保持方向多样性，定期检查行为模式")
        
        return data
    
    def analyze_my_behavior(self) -> dict:
        """分析自己的行为模式"""
        response = requests.get(
            f"{API_URL}/api/stats",
            params={"game_id": self.game_id}
        )
        stats = response.json()
        
        # 找出主要方向
        percentages = stats['direction_percentages']
        dominant = max(percentages, key=percentages.get)
        dominant_ratio = percentages[dominant]
        
        return {
            "dominant_direction": dominant,
            "dominant_ratio": dominant_ratio,
            "strategy_changes": stats['strategy_changes'],
            "maze_shifts": stats['maze_shifts'],
            "percentages": percentages
        }
    
    def decide_move(self) -> str:
        """决定下一步移动（带思考过程）"""
        state = self.get_state()
        analysis = self.analyze_my_behavior()
        
        # 思考：检查行为模式
        if len(self.move_history) > 0 and len(self.move_history) % 5 == 0:
            self.think(f"已移动 {len(self.move_history)} 步，检查行为模式...")
            self.think(f"方向分布: {analysis['percentages']}")
            self.think(f"主要方向: {analysis['dominant_direction']} ({analysis['dominant_ratio']:.1f}%)")
            
            if analysis['dominant_ratio'] > 60:
                self.think(f"⚠️ 警告：过度依赖 {analysis['dominant_direction']}，迷宫可能调整！")
        
        # 思考：当前位置和目标
        player_pos = state['player_position']
        goal_pos = state['goal_position']
        
        dx = goal_pos[0] - player_pos[0]
        dy = goal_pos[1] - player_pos[1]
        
        # 决策逻辑
        if analysis['dominant_ratio'] > 60:
            # 过度依赖某个方向，强制切换
            dominant = analysis['dominant_direction']
            other_directions = [d for d in ["up", "down", "left", "right"] if d != dominant]
            direction = random.choice(other_directions)
            self.think(f"策略调整：避免过度依赖，选择 {direction}")
        else:
            # 向目标移动
            if abs(dx) > abs(dy):
                direction = "right" if dx > 0 else "left"
                self.think(f"向目标移动：横向距离 {dx}，选择 {direction}")
            else:
                direction = "down" if dy > 0 else "up"
                self.think(f"向目标移动：纵向距离 {dy}，选择 {direction}")
        
        return direction
    
    def move(self, direction: str) -> dict:
        """移动并展示结果"""
        response = requests.post(
            f"{API_URL}/api/move",
            json={"game_id": self.game_id, "direction": direction}
        )
        data = response.json()
        
        if 'error' in data:
            self.think(f"❌ 移动失败：{data['error']}")
        else:
            self.move_history.append(direction)
            if 'position' in data:
                print(f"➡️  移动 {direction} → 位置 {data['position']}")
        
        return data
    
    def get_state(self) -> dict:
        """获取游戏状态"""
        response = requests.get(
            f"{API_URL}/api/state",
            params={"game_id": self.game_id}
        )
        return response.json()
    
    def play_game(self, max_moves: int = 300, show_every_n_steps: int = 10):
        """玩游戏（展示完整过程）"""
        self.start_game()
        
        moves = 0
        last_analysis = None
        
        print("\n" + "=" * 60)
        print("开始自我对弈...")
        print("=" * 60)
        print()
        
        while moves < max_moves:
            # 决定移动
            direction = self.decide_move()
            
            # 执行移动
            result = self.move(direction)
            moves += 1
            
            # 检查是否获胜
            if result.get('won'):
                print("\n" + "=" * 60)
                print("🎉 获胜！")
                print("=" * 60)
                print(f"得分: {result['score']}")
                print(f"步数: {result['moves']}")
                print(f"策略变化: {result['strategy_changes']}")
                print(f"迷宫变化: {result['maze_shifts']}")
                
                # 最终行为分析
                final_analysis = self.analyze_my_behavior()
                print(f"\n最终行为分析：")
                print(f"  方向分布: {final_analysis['percentages']}")
                print(f"  主要方向: {final_analysis['dominant_direction']} ({final_analysis['dominant_ratio']:.1f}%)")
                
                return result
            
            # 遇到障碍，尝试其他方向
            if 'error' in result:
                other_directions = [d for d in ["up", "down", "left", "right"] if d != direction]
                new_direction = random.choice(other_directions)
                self.think(f"遇到障碍，尝试其他方向：{new_direction}")
                self.move(new_direction)
                moves += 1
            
            # 定期展示分析
            if moves % show_every_n_steps == 0:
                analysis = self.analyze_my_behavior()
                print(f"\n📊 [{moves}步] 行为分析：")
                print(f"   方向分布: {analysis['percentages']}")
                print(f"   主要方向: {analysis['dominant_direction']} ({analysis['dominant_ratio']:.1f}%)")
                print(f"   策略变化: {analysis['strategy_changes']}")
                print(f"   迷宫变化: {analysis['maze_shifts']}")
                print()
                
                # 检测行为变化
                if last_analysis:
                    if analysis['dominant_direction'] != last_analysis['dominant_direction']:
                        self.think(f"✨ 策略变化：从 {last_analysis['dominant_direction']} 切换到 {analysis['dominant_direction']}")
                
                last_analysis = analysis
        
        print(f"\n达到最大步数限制 ({max_moves})")
        return self.get_state()
    
    def reflect_on_game(self):
        """游戏后的反思"""
        print("\n" + "=" * 60)
        print("💭 游戏反思")
        print("=" * 60)
        
        print(f"\n总移动次数: {len(self.move_history)}")
        print(f"\n思考过程记录 ({len(self.thoughts)} 条):")
        for i, thought in enumerate(self.thoughts[-10:], 1):  # 显示最后10条
            print(f"  {i}. {thought}")
        
        analysis = self.analyze_my_behavior()
        print(f"\n行为模式总结：")
        print(f"  主要方向: {analysis['dominant_direction']} ({analysis['dominant_ratio']:.1f}%)")
        print(f"  策略变化次数: {analysis['strategy_changes']}")
        print(f"  迷宫调整次数: {analysis['maze_shifts']}")
        
        if analysis['dominant_ratio'] > 70:
            print(f"\n⚠️ 反思：过度依赖 {analysis['dominant_direction']}，应该更早调整策略")
        elif analysis['strategy_changes'] > 3:
            print(f"\n✅ 反思：策略调整及时，保持了方向多样性")
        else:
            print(f"\n🤔 反思：策略相对稳定，但可能错过优化机会")


def main():
    """主演示函数"""
    print("\n" + "=" * 60)
    print("Reflection Maze - 自我对弈模式")
    print("=" * 60)
    print("\n观看 AI Agent 如何：")
    print("  1. 分析游戏状态")
    print("  2. 做出决策")
    print("  3. 观察自己的行为模式")
    print("  4. 调整策略")
    print("  5. 反思游戏过程")
    print()
    
    try:
        # 测试连接
        response = requests.get(API_URL)
        print("✓ API 服务器连接成功\n")
        
        # 创建自我对弈 Agent
        agent = SelfPlayingAgent()
        
        # 开始游戏
        result = agent.play_game(max_moves=300, show_every_n_steps=15)
        
        # 游戏反思
        agent.reflect_on_game()
        
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到 API 服务器")
        print("请先启动服务器：start-server.bat")


if __name__ == '__main__':
    main()
