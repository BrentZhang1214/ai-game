# Reflection Maze - 主游戏逻辑
# 一个为 AI Agent 设计的游戏：观察自己的行为模式来解决迷宫

extends Node2D

# 迷宫配置
const GRID_SIZE = 20  # 20x20 格子
const CELL_SIZE = 30  # 每格30像素

# 玩家状态
var player_pos = Vector2(0, 0)  # 起点
var goal_pos = Vector2(GRID_SIZE - 1, GRID_SIZE - 1)  # 终点
var moves = 0  # 移动次数
var strategy_changes = 0  # 策略变化次数

# 行为追踪（核心机制）
var move_history = []  # 记录所有移动
var direction_counts = {  # 方向统计
	"up": 0,
	"down": 0,
	"left": 0,
	"right": 0
}
var last_direction = ""

# 迷宫状态（会根据玩家行为改变）
var maze_walls = {}  # 墙的位置
var maze_shifts = 0  # 迷宫变化次数

# UI 元素
var player_sprite: Sprite2D
var goal_sprite: Sprite2D
var info_label: Label

func _ready():
	# 初始化迷宫
	generate_initial_maze()
	
	# 创建玩家和目标
	create_visuals()
	
	# 显示信息
	update_info_display()
	
	print("游戏开始！观察你的行为模式来找到出口。")

func generate_initial_maze():
	# 生成初始迷宫（简单版本：随机墙壁）
	maze_walls.clear()
	
	for i in range(GRID_SIZE * 2):  # 约40%的格子有墙
		var x = randi() % GRID_SIZE
		var y = randi() % GRID_SIZE
		# 不在起点和终点放墙
		if Vector2(x, y) != player_pos and Vector2(x, y) != goal_pos:
			maze_walls[Vector2(x, y)] = true

func create_visuals():
	# 创建玩家（绿色方块）
	player_sprite = Sprite2D.new()
	player_sprite.modulate = Color(0, 1, 0)  # 绿色
	player_sprite.position = player_pos * CELL_SIZE + Vector2(CELL_SIZE/2, CELL_SIZE/2)
	add_child(player_sprite)
	
	# 创建目标（红色方块）
	goal_sprite = Sprite2D.new()
	goal_sprite.modulate = Color(1, 0, 0)  # 红色
	goal_sprite.position = goal_pos * CELL_SIZE + Vector2(CELL_SIZE/2, CELL_SIZE/2)
	add_child(goal_sprite)
	
	# 创建信息显示
	info_label = Label.new()
	info_label.position = Vector2(10, GRID_SIZE * CELL_SIZE + 10)
	info_label.add_theme_font_size_override("font_size", 16)
	add_child(info_label)
	
	# 绘制迷宫墙壁
	draw_maze_walls()

func draw_maze_walls():
	# 用白色方块表示墙壁
	for wall_pos in maze_walls.keys():
		var wall_sprite = Sprite2D.new()
		wall_sprite.modulate = Color(1, 1, 1)
		wall_sprite.position = wall_pos * CELL_SIZE + Vector2(CELL_SIZE/2, CELL_SIZE/2)
		add_child(wall_sprite)

func _input(event):
	# 处理键盘输入
	if event.is_action_pressed("ui_up"):
		move_player("up")
	elif event.is_action_pressed("ui_down"):
		move_player("down")
	elif event.is_action_pressed("ui_left"):
		move_player("left")
	elif event.is_action_pressed("ui_right"):
		move_player("right")

func move_player(direction: String):
	var new_pos = player_pos
	
	# 计算新位置
	if direction == "up":
		new_pos.y -= 1
	elif direction == "down":
		new_pos.y += 1
	elif direction == "left":
		new_pos.x -= 1
	elif direction == "right":
		new_pos.x += 1
	
	# 检查边界和墙壁
	if new_pos.x < 0 or new_pos.x >= GRID_SIZE:
		return
	if new_pos.y < 0 or new_pos.y >= GRID_SIZE:
		return
	if maze_walls.has(new_pos):
		return
	
	# 更新位置
	player_pos = new_pos
	player_sprite.position = player_pos * CELL_SIZE + Vector2(CELL_SIZE/2, CELL_SIZE/2)
	
	# 记录行为
	record_move(direction)
	
	# 检查是否到达终点
	if player_pos == goal_pos:
		win_game()
	
	# 根据行为模式调整迷宫（核心机制）
	adjust_maze_based_on_behavior()
	
	# 更新显示
	update_info_display()

func record_move(direction: String):
	moves += 1
	move_history.append(direction)
	direction_counts[direction] += 1
	
	# 检测策略变化（连续5次同方向后改变）
	if last_direction != direction:
		if move_history.size() >= 5:
			var last_5 = move_history.slice(-5, -1)
			if last_5.all(func(d): return d == last_direction):
				strategy_changes += 1
	
	last_direction = direction

func adjust_maze_based_on_behavior():
	# 核心机制：如果玩家过度依赖某个方向，迷宫会改变
	# 这迫使玩家观察自己的行为并调整策略
	
	if moves % 10 == 0:  # 每10步检查一次
		var dominant_direction = get_dominant_direction()
		var dominance_ratio = float(direction_counts[dominant_direction]) / float(moves)
		
		# 如果某个方向超过60%，迷宫会"惩罚"
		if dominance_ratio > 0.6:
			maze_shifts += 1
			
			# 在该方向的前方添加墙壁
			var wall_pos = player_pos
			if dominant_direction == "up":
				wall_pos.y -= 2
			elif dominant_direction == "down":
				wall_pos.y += 2
			elif dominant_direction == "left":
				wall_pos.x -= 2
			elif dominant_direction == "right":
				wall_pos.x += 2
			
			# 确保不超出边界
			if wall_pos.x >= 0 and wall_pos.x < GRID_SIZE and wall_pos.y >= 0 and wall_pos.y < GRID_SIZE:
				if not maze_walls.has(wall_pos):
					maze_walls[wall_pos] = true
					# 添加新的墙壁视觉
					var wall_sprite = Sprite2D.new()
					wall_sprite.modulate = Color(0.5, 0.5, 0.5)  # 灰色表示新墙
					wall_sprite.position = wall_pos * CELL_SIZE + Vector2(CELL_SIZE/2, CELL_SIZE/2)
					add_child(wall_sprite)
					
					print("迷宫变化！你过度依赖 ", dominant_direction, " 方向。")

func get_dominant_direction() -> String:
	var max_count = 0
	var dominant = ""
	for dir in direction_counts.keys():
		if direction_counts[dir] > max_count:
			max_count = direction_counts[dir]
			dominant = dir
	return dominant

func update_info_display():
	var info_text = "步数: " + str(moves) + "\n"
	info_text += "策略变化: " + str(strategy_changes) + "\n"
	info_text += "迷宫变化: " + str(maze_shifts) + "\n"
	info_text += "主要方向: " + get_dominant_direction() + " (" + str(direction_counts[get_dominant_direction()]) + "次)\n"
	info_text += "\n提示: 观察你的行为模式，避免过度依赖某个方向！"
	
	info_label.text = info_text

func win_game():
	print("恭喜！你用 ", moves, " 步完成了迷宫！")
	print("策略变化次数: ", strategy_changes)
	print("迷宫变化次数: ", maze_shifts)
	
	# 计算得分（鼓励策略多样性）
	var score = 1000 - moves * 5 + strategy_changes * 50 - maze_shifts * 100
	print("得分: ", score)
	
	# 显示胜利信息
	info_label.text = "胜利！\n步数: " + str(moves) + "\n得分: " + str(score) + "\n\n按 R 重新开始"

func _unhandled_input(event):
	if event.is_action_pressed("ui_reset"):
		reset_game()

func reset_game():
	player_pos = Vector2(0, 0)
	moves = 0
	strategy_changes = 0
	move_history.clear()
	direction_counts = {"up": 0, "down": 0, "left": 0, "right": 0}
	last_direction = ""
	maze_shifts = 0
	
	generate_initial_maze()
	player_sprite.position = player_pos * CELL_SIZE + Vector2(CELL_SIZE/2, CELL_SIZE/2)
	update_info_display()