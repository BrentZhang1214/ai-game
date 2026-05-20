#!/usr/bin/env python3
"""
爱马仕玩游戏 - 真正的 AI Agent 决策过程
通过 HTTP API 与游戏交互，展示完整的思考、决策、学习过程

运行方式：
python hermes-plays.py
"""

import requests
import time
import json
from typing import List, Dict, Tuple

API_URL = "http://localhost:5000"


class HermesPlayer:
    """爱马仕 - 真正的 AI Agent 玩家"""
    
    def __init__(self):
        self.game_id = None
        self.move_count = 0
        self.directions = ['up', 'down', 'left', 'right']
        self.direction_counts = {'up': 0, 'down': 0, 'left': 0, 'right': 0}
        self.last_positions = []  # 记录最近位置，检测是否卡住
        self.stuck_count = 0  # 卡住次数
        
    def think_aloud(self, thought: str):
        """大声思考 - 让用户看到我的决策过程"""
        print(f"\n💭 爱马仕思考：{thought}")
        
    def analyze_situation(self, state: Dict) -> str:
        """分析当前局势，返回思考结果"""
        player_pos = state['player_position']
        goal_pos = state['goal_position']
        behavior = state.get('behavior_analysis', {})
        
        # 计算到终点的方向
        dx = goal_pos[0] - player_pos[0]
        dy = goal_pos[1] - player_pos[1]
        
        thoughts = []
        thoughts.append(f"当前位置：{player_pos}，终点：{goal_pos}")
        thoughts.append(f"距离终点：横向 {abs(dx)} 步，纵向 {abs(dy)} 步")
        
        # 分析行为模式
        if behavior:
            dominant = behavior.get('dominant_direction')
            diversity = behavior.get('direction_diversity', 0)
            thoughts.append(f"行为分析：主导方向 '{dominant}'，多样性 {diversity:.2f}")
            
            if diversity < 0.5:
                thoughts.append("⚠️ 警告：方向多样性过低，迷宫可能添加墙壁！")
        
        # 检测是否卡住
        if len(self.last_positions) >= 5:
            recent = self.last_positions[-5:]
            if len(set(map(tuple, recent))) <= 2:
                self.stuck_count += 1
                thoughts.append(f"🚨 检测到卡住！已尝试 {self.stuck_count} 次脱困")
        
        return "\n   ".join(thoughts)
    
    def decide_move(self, state: Dict) -> str:
        """决策下一步移动方向"""
        player_pos = state['player_position']
        goal_pos = state['goal_position']
        behavior = state.get('behavior_analysis', {})
        
        # 计算理想方向
        dx = goal_pos[0] - player_pos[0]
        dy = goal_pos[1] - player_pos[1]
        
        ideal_directions = []
        if dx > 0:
            ideal_directions.append('right')
        elif dx < 0:
            ideal_directions.append('left')
        if dy > 0:
            ideal_directions.append('down')
        elif dy < 0:
            ideal_directions.append('up')
        
        # 考虑行为多样性
        dominant = behavior.get('dominant_direction')
        diversity = behavior.get('direction_diversity', 1.0)
        
        # 如果多样性低，强制选择非主导方向
        if diversity < 0.6 and dominant and dominant in ideal_directions:
            self.think_aloud(f"为了增加多样性，避免过度依赖 '{dominant}' 方向")
            # 选择其他理想方向，或随机方向
            other_directions = [d for d in ideal_directions if d != dominant]
            if other_directions:
                chosen = other_directions[0]
            else:
                # 如果没有其他理想方向，随机选一个非主导方向
                non_dominant = [d for d in self.directions if d != dominant]
                chosen = non_dominant[0] if non_dominant else self.directions[0]
        else:
            # 正常选择：优先理想方向
            if ideal_directions:
                chosen = ideal_directions[0]
            else:
                chosen = 'right'  # 默认向右
        
        # 如果卡住，尝试不同策略
        if self.stuck_count > 0:
            self.think_aloud(f"卡住了！尝试随机方向脱困...")
            available = [d for d in self.directions if d != chosen]
            chosen = available[self.move_count % len(available)]
        
        return chosen
    
    def make_move(self, direction: str) -> Dict:
        """执行移动"""
        response = requests.post(
            f"{API_URL}/api/move",
            json={
                "game_id": self.game_id,
                "direction": direction
            }
        )
        return response.json()
    
    def reflect_on_result(self, result: Dict, direction: str):
        """反思移动结果"""
        success = result.get('success', False)
        new_pos = result.get('new_position')
        behavior = result.get('behavior_analysis', {})
        
        if success:
            self.direction_counts[direction] += 1
            self.last_positions.append(new_pos)
            
            # 保持最近位置列表长度
            if len(self.last_positions) > 10:
                self.last_positions.pop(0)
            
            # 每5步反思一次
            if self.move_count % 5 == 0:
                total = sum(self.direction_counts.values())
                if total > 0:
                    dist = {d: c/total for d, c in self.direction_counts.items()}
                    self.think_aloud(
                        f"阶段性反思：已走 {self.move_count} 步\n"
                        f"   方向分布：{json.dumps(dist, indent=2)}"
                    )
        else:
            self.think_aloud(f"❌ 移动失败！方向 '{direction}' 被墙壁阻挡")
    
    def play_game(self):
        """开始玩游戏"""
        print("\n" + "=" * 60)
        print("🎮 爱马仕开始玩 Reflection Maze")
        print("=" * 60)
        print("我将展示完整的思考、决策、学习过程")
        print("你可以看到我如何分析局势、制定策略、调整行为\n")
        
        # 开始新游戏
        response = requests.post(f"{API_URL}/api/new_game")
        data = response.json()
        self.game_id = data['game_id']
        state = data['state']
        
        print(f"游戏ID: {self.game_id}")
        print(f"起点: {state['player_position']}")
        print(f"终点: {state['goal_position']}\n")
        
        self.think_aloud(
            "游戏开始！\n"
            f"   目标：从 {state['player_position']} 走到 {state['goal_position']}\n"
            "   策略：向右和向下移动，但保持方向多样性\n"
            "   注意：过度依赖某个方向会触发迷宫惩罚"
        )
        
        # 游戏循环
        max_moves = 200
        while self.move_count < max_moves:
            # 获取当前状态
            response = requests.get(f"{API_URL}/api/state", params={"game_id": self.game_id})
            state = response.json()  # 直接返回状态对象
            
            # 检查是否获胜
            if state['player_position'] == state['goal_position']:
                print("\n" + "=" * 60)
                print("🎉 我赢了！")
                print("=" * 60)
                print(f"总步数：{self.move_count}")
                print(f"得分：{state.get('score', 'N/A')}")
                print(f"\n方向分布：")
                total = sum(self.direction_counts.values())
                if total > 0:
                    for d, c in self.direction_counts.items():
                        pct = c / total * 100
                        print(f"  {d}: {c} 次 ({pct:.1f}%)")
                break
            
            # 分析局势
            analysis = self.analyze_situation(state)
            self.think_aloud(analysis)
            
            # 决策
            direction = self.decide_move(state)
            self.think_aloud(f"决策：选择 '{direction}' 方向")
            
            # 执行移动
            result = self.make_move(direction)
            self.move_count += 1
            
            # 反思结果
            self.reflect_on_result(result, direction)
            
            # 显示当前状态
            print(f"\n📍 第 {self.move_count} 步：{result.get('old_position')} → {result.get('new_position')}")
            
            # 短暂延迟，让用户能看清
            time.sleep(0.5)
        
        if self.move_count >= max_moves:
            print("\n⚠️ 达到最大步数限制，游戏结束")
        
        print("\n感谢观看！这是我（爱马仕）的真实决策过程 😊")


if __name__ == "__main__":
    player = HermesPlayer()
    player.play_game()
