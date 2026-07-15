"""
优雅五子棋 - 基础框架
使用 Python + Pygame 实现
"""

import sys
import os
import pygame

# ==================== 常量定义 ====================
WINDOW_WIDTH = 850       # 窗口宽度（加宽以容纳右侧面板）
WINDOW_HEIGHT = 620      # 窗口高度
TITLE = "优雅五子棋"      # 窗口标题

BOARD_ROWS = 15          # 棋盘行数
BOARD_COLS = 15          # 棋盘列数

# ---- 棋盘布局参数 ----
# 左侧棋盘整体区域（含边框）的左上角坐标
BOARD_AREA_LEFT = 28     # 棋盘整体区域左边界
BOARD_AREA_TOP = 28      # 棋盘整体区域上边界

# 棋盘边框层厚度
BORDER_OUTER = 10        # 最外层深色边框宽度
BORDER_MIDDLE = 12       # 中间层浅色边框宽度
BORDER_INNER = 6         # 内层边框宽度（木纹面与网格线之间的留白）

# 棋盘交叉点区域（网格线端点所在矩形）
# 由 BOARD_AREA + 各层边框 + INNER留白 计算得出
GRID_LEFT = BOARD_AREA_LEFT + BORDER_OUTER + BORDER_MIDDLE + BORDER_INNER
GRID_TOP = BOARD_AREA_TOP + BORDER_OUTER + BORDER_MIDDLE + BORDER_INNER

CELL_SIZE = 34           # 每格宽度（像素），精确值使交叉点间距一致
GRID_WIDTH = CELL_SIZE * (BOARD_COLS - 1)   # 网格总宽度
GRID_HEIGHT = CELL_SIZE * (BOARD_ROWS - 1)  # 网格总高度

GRID_RIGHT = GRID_LEFT + GRID_WIDTH    # 网格右边界
GRID_BOTTOM = GRID_TOP + GRID_HEIGHT   # 网格下边界

# 棋盘整体区域（含所有边框）的右下角
BOARD_AREA_RIGHT = GRID_RIGHT + BORDER_INNER + BORDER_MIDDLE + BORDER_OUTER
BOARD_AREA_BOTTOM = GRID_BOTTOM + BORDER_INNER + BORDER_MIDDLE + BORDER_OUTER

# 右侧面板起始 X 坐标
PANEL_X = BOARD_AREA_RIGHT + 30

# 颜色定义（RGB）
COLOR_BG = (250, 245, 235)          # 背景色：柔和的浅米色
COLOR_BOARD_BG = (222, 184, 135)    # 棋盘面底色：浅木色（网格区域底色）
COLOR_BORDER_OUTER = (101, 67, 33)  # 外边框：深胡桃木色
COLOR_BORDER_MID = (205, 170, 125)  # 中间边框：浅木色（带立体感）
COLOR_BORDER_MID_DARK = (185, 150, 105)  # 中间边框暗面
COLOR_BORDER_INNER = (210, 180, 140)  # 内边框/棋盘面底色
COLOR_LINE = (60, 40, 20)           # 棋盘线：深棕色
COLOR_BLACK = (30, 30, 30)          # 黑子颜色
COLOR_WHITE = (245, 245, 245)       # 白子颜色
COLOR_STAR = (60, 40, 20)           # 星位颜色
COLOR_SHADOW = (180, 160, 140)      # 边框阴影


class GobangGame:
    """五子棋游戏主类"""

    def __init__(self):
        """初始化游戏"""
        pygame.init()

        # 创建窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)

        # 时钟，控制帧率
        self.clock = pygame.time.Clock()

        # 棋盘状态：0=空，1=黑子，2=白子
        self.board = [[0 for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]

        # 当前执子方：1=黑子先手
        self.current_player = 1

        # 游戏模式： "pvp"=双人对战, "pve"=人机对战
        self.game_mode = "pvp"

        # 游戏是否结束
        self.game_over = False
        self.winner = 0  # 0=无胜者，1=黑胜，2=白胜

        # 走棋历史（用于标记最后一步 + 悔棋）
        self.last_move = None       # (row, col)
        self.move_history = []      # [(row, col, player), ...]  走棋历史栈
        self.move_count = 0         # 已走步数

        # AI 相关
        self.ai_thinking = False    # AI 是否正在思考
        self.ai_think_timer = 0     # AI 思考计时（帧数）

        # 鼠标悬停位置（用于预览效果）
        self.hover_pos = None       # (row, col) 或 None

        # 按钮区域（右侧面板下方），动态计算于 _get_button_rects
        self._button_rects = {}     # { "restart": Rect, "undo": Rect, "quit": Rect }
        self._hovered_button = None # 当前悬停的按钮名

        # 当前是否处于启动菜单
        self.in_menu = True
        # 是否处于难度选择子菜单
        self.in_level_menu = False
        # AI 难度等级："easy" / "medium" / "hard"
        self.ai_level = "medium"
        # 菜单按钮
        self._menu_button_rects = {}
        self._hovered_menu_button = None

        # 字体（使用中文字体回退机制）
        self.font_title = self._get_font(26)    # 面板标题
        self.font_title_large = self._get_font(52)  # 启动菜单大标题
        self.font_subtitle = self._get_font(28)  # 启动菜单副标题
        self.font = self._get_font(22)           # 正文
        self.font_small = self._get_font(17)     # 辅助文字
        self.font_tiny = self._get_font(14)      # 小提示
        self.font_large = self._get_font(48)     # 胜利标题大字
        self.font_bold = self._get_font_bold(22) # 粗体


    @staticmethod
    def _get_font(size):
        """获取支持中文的字体，优先使用系统中文字体文件"""
        # Windows 常见中文字体文件
        font_paths = [
            r"C:\Windows\Fonts\msyh.ttc",
            r"C:\Windows\Fonts\msyh.ttf",
            r"C:\Windows\Fonts\simhei.ttf",
            r"C:\Windows\Fonts\simsun.ttc",
            r"C:\Windows\Fonts\simfang.ttf",
            r"C:\Windows\Fonts\simkai.ttf",
            r"C:\Windows\Fonts\msjh.ttc",
            # Linux 常见中文字体
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            # macOS 常见中文字体
            "/System/Library/Fonts/PingFang.ttc",
            "/Library/Fonts/Arial Unicode.ttf",
        ]
        for path in font_paths:
            if path and os.path.exists(path):
                try:
                    return pygame.font.Font(path, size)
                except Exception:
                    continue
        return pygame.font.Font(None, size)

    @staticmethod
    def _get_font_bold(size):
        """获取支持中文的粗体字体"""
        font_paths = [
            r"C:\Windows\Fonts\msyhbd.ttc",
            r"C:\Windows\Fonts\msyhbd.ttf",
            r"C:\Windows\Fonts\simhei.ttf",
            r"C:\Windows\Fonts\simsun.ttc",
            r"C:\Windows\Fonts\msjhbd.ttc",
            # Linux
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            # macOS
            "/System/Library/Fonts/PingFang.ttc",
            "/Library/Fonts/Arial Unicode.ttf",
        ]
        for path in font_paths:
            if path and os.path.exists(path):
                try:
                    return pygame.font.Font(path, size)
                except Exception:
                    continue
        return pygame.font.Font(None, size)

    def run(self):
        """游戏主循环"""
        running = True

        while running:
            # ----- 事件处理 -----
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # 左键点击
                        if self.in_menu:
                            if self.in_level_menu:
                                self._handle_level_menu_click(event.pos)
                            else:
                                self._handle_menu_click(event.pos)
                        else:
                            self.handle_click(event.pos)

                elif event.type == pygame.MOUSEMOTION:
                    # 更新鼠标悬停位置
                    if self.in_menu:
                        self._hovered_menu_button = self._hit_menu_button(event.pos)
                    else:
                        self.hover_pos = self._screen_to_board(event.pos)
                        self._hovered_button = self._hit_button(event.pos)

                elif event.type == pygame.KEYDOWN:
                    if not self.in_menu and event.key == pygame.K_r:  # 按 R 键重新开始
                        self._restart()

            # ----- AI 思考计时（仅游戏中）-----
            if not self.in_menu and self.ai_thinking:
                self.ai_think_timer -= 1
                if self.ai_think_timer <= 0:
                    move = self._ai_make_move()
                    if move:
                        self._place_piece(move[0], move[1])
                    self.ai_thinking = False

            # ----- 绘制 -----
            if self.in_menu:
                if self.in_level_menu:
                    self._draw_level_menu()
                else:
                    self._draw_menu()
            else:
                self.draw()

            # ----- 刷新帧 -----
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


    def _restart(self):
        """重新开始游戏"""
        self.board = [[0 for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
        self.current_player = 1
        self.game_over = False
        self.winner = 0
        self.last_move = None
        self.move_history.clear()
        self.move_count = 0
        self.ai_thinking = False
        self.ai_think_timer = 0

    def _hit_menu_button(self, pos):
        """检测鼠标是否命中菜单按钮，返回按钮名或 None"""
        for name, rect in self._menu_button_rects.items():
            if rect.collidepoint(pos):
                return name
        return None

    def _handle_menu_click(self, pos):
        """处理启动菜单按钮点击"""
        btn = self._hit_menu_button(pos)
        if btn == "pvp":
            self.game_mode = "pvp"
            self.in_menu = False
            self._restart()
        elif btn == "pve":
            # 进入难度选择子菜单
            self.in_level_menu = True

    def _draw_menu(self):
        """绘制启动菜单：标题 + 模式选择按钮"""
        self.screen.fill(COLOR_BG)

        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2 - 40
        radius = 160

        # 中间装饰圆环（柔和光晕）
        for i in range(3):
            alpha = 30 - i * 8
            circle_surf = pygame.Surface((radius * 2 + 20, radius * 2 + 20), pygame.SRCALPHA)
            pygame.draw.circle(
                circle_surf, (210, 190, 160, alpha),
                (radius + 10, radius + 10), radius + i * 12
            )
            self.screen.blit(circle_surf, (center_x - radius - 10, center_y - radius - 10))

        # 标题
        title_surf = self.font_title_large.render("优雅五子棋", True, (120, 80, 50))
        title_rect = title_surf.get_rect(center=(center_x, center_y - 60))
        self.screen.blit(title_surf, title_rect)

        # 英文副标题
        subtitle_surf = self.font_subtitle.render("Gobang", True, (160, 130, 100))
        subtitle_rect = subtitle_surf.get_rect(center=(center_x, center_y - 10))
        self.screen.blit(subtitle_surf, subtitle_rect)

        # 提示文字
        hint_surf = self.font.render("请选择对战模式", True, (140, 120, 100))
        hint_rect = hint_surf.get_rect(center=(center_x, center_y + 50))
        self.screen.blit(hint_surf, hint_rect)

        # 按钮
        btn_w = 220
        btn_h = 48
        btn_gap = 16
        start_y = center_y + 90
        btn_x = center_x - btn_w // 2
        font_btn = self._get_font(22)

        buttons = [
            ("pvp", "双人对战"),
            ("pve", "人机对战"),
        ]

        self._menu_button_rects.clear()
        for name, label in buttons:
            rect = pygame.Rect(btn_x, start_y, btn_w, btn_h)
            self._menu_button_rects[name] = rect
            is_hovered = (self._hovered_menu_button == name)

            if is_hovered:
                bg_color = (145, 120, 90)
                text_color = (255, 248, 240)
                border_color = (120, 95, 65)
            else:
                bg_color = (185, 160, 130)
                text_color = (60, 40, 20)
                border_color = (160, 135, 105)

            # 阴影
            shadow_rect = rect.copy()
            shadow_rect.x += 2
            shadow_rect.y += 2
            pygame.draw.rect(self.screen, (160, 135, 105), shadow_rect, border_radius=12)

            # 主体
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=12)
            pygame.draw.rect(self.screen, border_color, rect, width=1, border_radius=12)

            # 极淡顶部高光，接近参考图的柔和纯色按钮
            highlight_rect = pygame.Rect(rect.x + 4, rect.y + 3, rect.width - 8, 8)
            highlight_surf = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
            highlight_surf.fill((255, 255, 255, 18 if is_hovered else 28))
            self.screen.blit(highlight_surf, (highlight_rect.x, highlight_rect.y))

            # 文字居中
            text_surf = font_btn.render(label, True, text_color)
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)

            start_y += btn_h + btn_gap

        pygame.display.flip()

    def _handle_level_menu_click(self, pos):
        """处理难度选择菜单按钮点击"""
        btn = self._hit_menu_button(pos)
        if btn == "easy":
            self.ai_level = "easy"
            self.game_mode = "pve"
            self.in_level_menu = False
            self.in_menu = False
            self._restart()
        elif btn == "medium":
            self.ai_level = "medium"
            self.game_mode = "pve"
            self.in_level_menu = False
            self.in_menu = False
            self._restart()
        elif btn == "hard":
            self.ai_level = "hard"
            self.game_mode = "pve"
            self.in_level_menu = False
            self.in_menu = False
            self._restart()
        elif btn == "back":
            self.in_level_menu = False

    def _draw_level_menu(self):
        """绘制难度选择子菜单"""
        self.screen.fill(COLOR_BG)

        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2 - 60

        # 中间装饰圆环
        for i in range(3):
            alpha = 30 - i * 8
            radius = 160
            circle_surf = pygame.Surface((radius * 2 + 20, radius * 2 + 20), pygame.SRCALPHA)
            pygame.draw.circle(
                circle_surf, (210, 190, 160, alpha),
                (radius + 10, radius + 10), radius + i * 12
            )
            self.screen.blit(circle_surf, (center_x - radius - 10, center_y - radius - 10))

        # 标题
        title_surf = self.font_title_large.render("选择难度", True, (120, 80, 50))
        title_rect = title_surf.get_rect(center=(center_x, center_y - 50))
        self.screen.blit(title_surf, title_rect)

        # 副标题
        subtitle_surf = self.font_subtitle.render("人机对战", True, (160, 130, 100))
        subtitle_rect = subtitle_surf.get_rect(center=(center_x, center_y))
        self.screen.blit(subtitle_surf, subtitle_rect)

        # 按钮
        btn_w = 220
        btn_h = 48
        btn_gap = 14
        start_y = center_y + 40
        btn_x = center_x - btn_w // 2
        font_btn = self._get_font(22)

        levels = [
            ("easy",    "简单"),
            ("medium",  "中等"),
            ("hard",    "困难"),
        ]

        self._menu_button_rects.clear()
        for name, label in levels:
            rect = pygame.Rect(btn_x, start_y, btn_w, btn_h)
            self._menu_button_rects[name] = rect
            is_hovered = (self._hovered_menu_button == name)

            if is_hovered:
                bg_color = (145, 120, 90)
                text_color = (255, 248, 240)
                border_color = (120, 95, 65)
            else:
                bg_color = (185, 160, 130)
                text_color = (60, 40, 20)
                border_color = (160, 135, 105)

            shadow_rect = rect.copy()
            shadow_rect.x += 2
            shadow_rect.y += 2
            pygame.draw.rect(self.screen, (160, 135, 105), shadow_rect, border_radius=12)
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=12)
            pygame.draw.rect(self.screen, border_color, rect, width=1, border_radius=12)

            highlight_rect = pygame.Rect(rect.x + 4, rect.y + 3, rect.width - 8, 8)
            highlight_surf = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
            highlight_surf.fill((255, 255, 255, 18 if is_hovered else 28))
            self.screen.blit(highlight_surf, (highlight_rect.x, highlight_rect.y))

            text_surf = font_btn.render(label, True, text_color)
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)

            start_y += btn_h + btn_gap

        # 返回按钮
        back_rect = pygame.Rect(btn_x, start_y + 4, btn_w, btn_h)
        self._menu_button_rects["back"] = back_rect
        is_back_hovered = (self._hovered_menu_button == "back")
        if is_back_hovered:
            bg_color = (200, 185, 170)
            text_color = (80, 60, 40)
            border_color = (170, 150, 130)
        else:
            bg_color = (220, 210, 195)
            text_color = (130, 110, 90)
            border_color = (195, 180, 160)

        shadow_rect2 = back_rect.copy()
        shadow_rect2.x += 2
        shadow_rect2.y += 2
        pygame.draw.rect(self.screen, (190, 175, 155), shadow_rect2, border_radius=12)
        pygame.draw.rect(self.screen, bg_color, back_rect, border_radius=12)
        pygame.draw.rect(self.screen, border_color, back_rect, width=1, border_radius=12)
        back_text = font_btn.render("返回", True, text_color)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)

        pygame.display.flip()

    def handle_click(self, pos):

        """
        处理鼠标点击事件
        优先检查按钮点击，再处理棋盘落子
        """
        # 先检查按钮
        btn = self._hit_button(pos)
        if btn == "restart":
            self._restart()
            return
        elif btn == "undo":
            self._undo_move()
            return
        elif btn == "quit":
            pygame.quit()
            sys.exit()
        elif btn == "mode":
            self._toggle_mode()
            return

        # 再处理棋盘落子
        if self.game_over or self.ai_thinking:
            return

        row, col = self._screen_to_board(pos)

        # 人机模式：只允许玩家（黑方）落子
        if self.game_mode == "pve" and self.current_player != 1:
            return

        # 检查坐标是否有效且该位置为空
        if row is not None and self.board[row][col] == 0:
            self._place_piece(row, col)

            # 人机模式且游戏未结束：AI 思考
            if self.game_mode == "pve" and not self.game_over:
                self.ai_thinking = True
                self.ai_think_timer = 15  # 延迟约 0.25 秒（60fps）

    def _undo_move(self):
        """悔棋：人机模式下撤销两步（玩家+AI），双人模式撤销一步"""
        if self.game_mode == "pve":
            # 人机模式：撤回两步
            if len(self.move_history) < 2:
                return
            for _ in range(2):
                row, col, player = self.move_history.pop()
                self.board[row][col] = 0
                self.move_count -= 1
            self.current_player = 1
            self.game_over = False
            self.winner = 0
            self.ai_thinking = False
            self.ai_think_timer = 0
        else:
            # 双人模式：撤回一步
            if not self.move_history:
                return
            row, col, player = self.move_history.pop()
            self.board[row][col] = 0
            self.move_count -= 1
            self.current_player = player
            self.game_over = False
            self.winner = 0
        # 更新 last_move
        if self.move_history:
            self.last_move = (self.move_history[-1][0], self.move_history[-1][1])
        else:
            self.last_move = None

    def _place_piece(self, row, col):
        """在指定位置落子并检测结果"""
        self.board[row][col] = self.current_player
        self.move_history.append((row, col, self.current_player))
        self.last_move = (row, col)
        self.move_count += 1

        if self._check_win(row, col):
            self.game_over = True
            self.winner = self.current_player
        elif self.move_count >= BOARD_ROWS * BOARD_COLS:
            self.game_over = True
            self.winner = 0
        else:
            self.current_player = 3 - self.current_player

    def _toggle_mode(self):
        """切换游戏模式：双人 ↔ 人机"""
        self.game_mode = "pve" if self.game_mode == "pvp" else "pvp"
        self._restart()

    def _hit_button(self, pos):
        """检测鼠标点击是否命中按钮，返回按钮名或 None"""
        x, y = pos
        for name, rect in self._button_rects.items():
            if rect.collidepoint(x, y):
                return name
        return None

    def _screen_to_board(self, pos):
        """
        将屏幕坐标转换为棋盘坐标
        :param pos: 鼠标位置 (x, y)
        :return: (row, col) 或 None（表示不在有效区域）
        """
        x, y = pos

        # 计算最近的交叉点
        col = round((x - GRID_LEFT) / CELL_SIZE)
        row = round((y - GRID_TOP) / CELL_SIZE)

        # 检查行列是否在范围内
        if 0 <= row < BOARD_ROWS and 0 <= col < BOARD_COLS:
            # 检查鼠标是否足够靠近交叉点（容差为半个格子）
            nearest_x = GRID_LEFT + col * CELL_SIZE
            nearest_y = GRID_TOP + row * CELL_SIZE
            if abs(x - nearest_x) <= CELL_SIZE // 2 and abs(y - nearest_y) <= CELL_SIZE // 2:
                return row, col

        return None, None

    def _check_win(self, row, col):
        """
        判断胜负：检查横、竖、左斜(↘)、右斜(↙)四个方向是否五子连珠
        任意一方连成5子立即返回 True
        """
        player = self.board[row][col]
        # 四个方向向量：(行偏移, 列偏移)
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            count = 1
            # 正方向计数
            for step in range(1, 5):
                r, c = row + dr * step, col + dc * step
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] == player:
                    count += 1
                else:
                    break
            # 反方向计数
            for step in range(1, 5):
                r, c = row - dr * step, col - dc * step
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] == player:
                    count += 1
                else:
                    break
            if count >= 5:
                return True
        return False

    # ==================== AI 引擎 ====================

    def _ai_make_move(self):
        """AI 落子：根据难度等级采用不同策略"""
        if self.ai_level == "easy":
            return self._ai_easy_move()
        elif self.ai_level == "medium":
            return self._ai_medium_move()
        else:
            return self._ai_hard_move()

    # ---------- 简单难度：随机在棋子附近落子，不主动防守 ----------
    def _ai_easy_move(self):
        """简单 AI：随机在已有棋子 2 格内落子，中心优先，有 30% 概率完全随机"""
        import random

        # 30% 概率完全随机下在任意空位（模拟新手犯错）
        if random.random() < 0.3:
            empty_cells = [(r, c) for r in range(BOARD_ROWS) for c in range(BOARD_COLS)
                           if self.board[r][c] == 0]
            if empty_cells:
                return random.choice(empty_cells)

        # 其余情况在棋子附近落子
        return self._ai_nearby_move()

    # ---------- 中等难度：防守为主，偶尔进攻 ----------
    def _ai_medium_move(self):
        """中等 AI：优先堵截对手四连，其次尝试自己四连，否则下棋子附近"""
        import random

        # 20% 概率随机在附近落子（保留一定不确定性）
        if random.random() < 0.2:
            return self._ai_nearby_move()

        # 检查对手活四/冲四（防守优先）
        block4 = self._ai_find_best(1, 4)
        if block4:
            return block4

        # 检查自己活四
        my4 = self._ai_find_best(2, 4)
        if my4:
            return my4

        # 堵对手活三
        block3 = self._ai_find_best(1, 3)
        if block3:
            return block3

        # 附近落子
        return self._ai_nearby_move()

    # ---------- 困难难度：完整策略链（进攻+防守+评估） ----------
    def _ai_hard_move(self):
        """困难 AI：完整五子棋策略，使用评分制选择最佳落子"""
        # 1. 直接获胜
        win_move = self._ai_find_best(2, 5)
        if win_move:
            return win_move

        # 2. 堵截对手五连
        block_move = self._ai_find_best(1, 5)
        if block_move:
            return block_move

        # 3. 对手活四/冲四
        block4_move = self._ai_find_best(1, 4)
        if block4_move:
            return block4_move

        # 4. 自己的活四/冲四
        my4_move = self._ai_find_best(2, 4)
        if my4_move:
            return my4_move

        # 5. 堵对手活三
        block3_move = self._ai_find_best(1, 3)
        if block3_move:
            return block3_move

        # 6. 自己的活三
        my3_move = self._ai_find_best(2, 3)
        if my3_move:
            return my3_move

        # 7. 使用综合评分选择最佳落子
        return self._ai_scored_move()

    def _ai_scored_move(self):
        """综合评分制落子：对每个空位计算进攻+防守分数，取最高分"""
        best_move = None
        best_score = -999999

        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                if self.board[row][col] != 0:
                    continue
                # 只评估周围 2 格内有棋子的空位（性能优化）
                if not self._has_neighbor(row, col, 2):
                    continue
                score = self._score_position(row, col)
                if score > best_score:
                    best_score = score
                    best_move = (row, col)

        if best_move is None:
            return self._ai_nearby_move()
        return best_move

    def _score_position(self, row, col):
        """对空位计算综合评分（进攻分 + 防守分）"""
        # 攻击分：假设下 AI(2) 子的评分
        attack_score = self._evaluate_position_full(row, col, 2)
        # 防守分：假设下玩家(1) 子的评分 × 1.1（略微偏防守）
        defense_score = int(self._evaluate_position_full(row, col, 1) * 1.1)
        return attack_score + defense_score

    def _evaluate_position_full(self, row, col, player):
        """全面评估某位置对 player 的价值（考虑连子数量、开放度、位置权重）"""
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        total_score = 0
        center = BOARD_ROWS // 2
        center_dist = abs(row - center) + abs(col - center)

        for dr, dc in directions:
            # 计算该方向上的连子数和开放端数
            count = 1           # 含当前空位（假设已落该 player 子）
            open_ends = 0

            # 正方向
            blocked_pos = False
            for step in range(1, 5):
                r, c = row + dr * step, col + dc * step
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS:
                    if self.board[r][c] == player:
                        count += 1
                    elif self.board[r][c] == 0:
                        open_ends += 1
                        break
                    else:
                        blocked_pos = True
                        break
                else:
                    break

            # 反方向
            blocked_neg = False
            for step in range(1, 5):
                r, c = row - dr * step, col - dc * step
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS:
                    if self.board[r][c] == player:
                        count += 1
                    elif self.board[r][c] == 0:
                        open_ends += 1
                        break
                    else:
                        blocked_neg = True
                        break
                else:
                    break

            # 评分规则（基于连子数和开放度）
            if count >= 5:
                total_score += 100000  # 必胜
            elif count == 4:
                if open_ends == 2:
                    total_score += 50000   # 活四
                elif open_ends == 1:
                    total_score += 5000    # 冲四
            elif count == 3:
                if open_ends == 2:
                    total_score += 3000    # 活三
                elif open_ends == 1:
                    total_score += 500     # 眠三
            elif count == 2:
                if open_ends == 2:
                    total_score += 200     # 活二
                elif open_ends == 1:
                    total_score += 50      # 眠二
            elif count == 1:
                if open_ends == 2:
                    total_score += 10      # 活一

        # 靠近中心加分（鼓励占据有利位置）
        total_score += max(0, (14 - center_dist) * 5)

        return total_score

    def _has_neighbor(self, row, col, dist):
        """检查 (row, col) 周围 dist 格内是否有棋子"""
        for dr in range(-dist, dist + 1):
            for dc in range(-dist, dist + 1):
                if dr == 0 and dc == 0:
                    continue
                r, c = row + dr, col + dc
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] != 0:
                    return True
        return False

    def _ai_find_best(self, player, target_count):
        """寻找使 player 在某个方向上连成 target_count 子的空位"""
        best_move = None
        best_score = -1

        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                if self.board[row][col] != 0:
                    continue
                score = self._evaluate_position(row, col, player, target_count)
                if score > best_score:
                    best_score = score
                    best_move = (row, col)

        return best_move if best_score > 0 else None

    def _evaluate_position(self, row, col, player, target_count):
        """评估某空位对 player 形成 target_count 连珠的潜力"""
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        total_score = 0

        for dr, dc in directions:
            count = 1
            open_ends = 0

            # 正方向
            for step in range(1, target_count):
                r, c = row + dr * step, col + dc * step
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] == player:
                    count += 1
                elif 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] == 0:
                    open_ends += 1
                    break
                else:
                    break

            # 反方向
            for step in range(1, target_count):
                r, c = row - dr * step, col - dc * step
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] == player:
                    count += 1
                elif 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] == 0:
                    open_ends += 1
                    break
                else:
                    break

            if count >= target_count:
                total_score += 100  # 已达成目标
            elif count == target_count - 1 and open_ends >= 1:
                total_score += 10   # 接近目标且至少一端开放

        return total_score

    def _ai_nearby_move(self):
        """在已有棋子附近找空位，优先中心区域"""
        center = BOARD_ROWS // 2
        best_move = None
        best_dist = 999

        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                if self.board[row][col] != 0:
                    continue
                # 检查周围 2 格内是否有棋子
                has_neighbor = False
                for dr in range(-2, 3):
                    for dc in range(-2, 3):
                        if dr == 0 and dc == 0:
                            continue
                        r, c = row + dr, col + dc
                        if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS and self.board[r][c] != 0:
                            has_neighbor = True
                            break
                    if has_neighbor:
                        break

                if has_neighbor:
                    dist = abs(row - center) + abs(col - center)
                    if dist < best_dist:
                        best_dist = dist
                        best_move = (row, col)

        # 如果全空，下中心
        if best_move is None:
            best_move = (center, center)

        return best_move

    def draw(self):
        """绘制整个画面"""
        # 填充背景色
        self.screen.fill(COLOR_BG)

        # 绘制棋盘
        self._draw_board()

        # 绘制棋子
        self._draw_pieces()

        # 绘制鼠标悬停预览（在棋子上方，便于看到落子位置）
        self._draw_hover_preview()

        # 绘制信息面板（右侧）
        self._draw_panel()

        # 胜利时在界面顶部绘制大字横幅
        if self.game_over and self.winner != 0:
            self._draw_victory_banner()

        # 更新显示
        pygame.display.flip()

    def _draw_victory_banner(self):
        """在窗口顶部居中显示醒目的胜利横幅"""
        winner_text = "黑棋胜利！" if self.winner == 1 else "白棋胜利！"
        # 醒目的颜色
        text_color = (50, 50, 50) if self.winner == 1 else (220, 190, 60)

        # 渲染主文字（大号）
        text_surface = self.font_large.render(winner_text, True, text_color)
        # 渲染阴影文字
        shadow_surface = self.font_large.render(winner_text, True, (0, 0, 0))

        # 计算位置（窗口顶部居中）
        text_w, text_h = text_surface.get_size()
        banner_x = (WINDOW_WIDTH - text_w) // 2
        banner_y = 10

        # 半透明毛玻璃背景条
        banner_padding_x = 30
        banner_padding_y = 10
        banner_rect = pygame.Rect(
            banner_x - banner_padding_x,
            banner_y - banner_padding_y,
            text_w + banner_padding_x * 2,
            text_h + banner_padding_y * 2,
        )
        # 主背景
        banner_bg = pygame.Surface((banner_rect.width, banner_rect.height), pygame.SRCALPHA)
        banner_bg.fill((250, 245, 230, 235))
        self.screen.blit(banner_bg, (banner_rect.x, banner_rect.y))

        # 金色边框（白棋胜利时更亮）
        border_color = (180, 130, 60, 200) if self.winner == 1 else (220, 180, 40, 230)
        border_surf = pygame.Surface((banner_rect.width, banner_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(border_surf, border_color, border_surf.get_rect(), width=3, border_radius=8)
        self.screen.blit(border_surf, (banner_rect.x, banner_rect.y))

        # 顶部装饰线
        deco_color = (100, 60, 20) if self.winner == 1 else (200, 160, 30)
        pygame.draw.line(
            self.screen, deco_color,
            (banner_rect.x + 15, banner_rect.y + 4),
            (banner_rect.x + banner_rect.width - 15, banner_rect.y + 4),
            2,
        )
        # 底部装饰线
        pygame.draw.line(
            self.screen, deco_color,
            (banner_rect.x + 15, banner_rect.y + banner_rect.height - 4),
            (banner_rect.x + banner_rect.width - 15, banner_rect.y + banner_rect.height - 4),
            2,
        )

        # 绘制文字阴影 + 主文字
        self.screen.blit(shadow_surface, (banner_x + 2, banner_y + 2))
        self.screen.blit(text_surface, (banner_x, banner_y))

    def _draw_hover_preview(self):
        """鼠标悬停时显示半透明棋子预览（AI思考时不显示）"""
        if self.game_over or self.ai_thinking or self.hover_pos is None:
            return
        row, col = self.hover_pos
        if row is None or col is None or self.board[row][col] != 0:
            return

        cx = GRID_LEFT + col * CELL_SIZE
        cy = GRID_TOP + row * CELL_SIZE
        piece_radius = CELL_SIZE // 2 - 3

        # 创建半透明表面
        preview = pygame.Surface((piece_radius * 2 + 4, piece_radius * 2 + 4), pygame.SRCALPHA)
        center = (piece_radius + 2, piece_radius + 2)

        if self.current_player == 1:
            # 半透明黑子预览
            pygame.draw.circle(preview, (30, 30, 30, 140), center, piece_radius)
            pygame.draw.circle(preview, (90, 90, 90, 100),
                               (center[0] - 3, center[1] - 3), piece_radius // 3)
        else:
            # 半透明白子预览
            pygame.draw.circle(preview, (245, 245, 245, 150), center, piece_radius)
            pygame.draw.circle(preview, (170, 165, 155, 120), center, piece_radius, 1)

        self.screen.blit(preview, (cx - piece_radius - 2, cy - piece_radius - 2))

    def _draw_board(self):
        """绘制仿真实木棋盘：多层边框 + 网格线 + 星位"""
        # ============ 第0层：外边框阴影 ============
        shadow_rect = pygame.Rect(
            BOARD_AREA_LEFT + 3,
            BOARD_AREA_TOP + 3,
            BOARD_AREA_RIGHT - BOARD_AREA_LEFT,
            BOARD_AREA_BOTTOM - BOARD_AREA_TOP,
        )
        pygame.draw.rect(self.screen, COLOR_SHADOW, shadow_rect, border_radius=8)

        # ============ 第1层：深色外边框（胡桃木色） ============
        outer_rect = pygame.Rect(
            BOARD_AREA_LEFT,
            BOARD_AREA_TOP,
            BOARD_AREA_RIGHT - BOARD_AREA_LEFT,
            BOARD_AREA_BOTTOM - BOARD_AREA_TOP,
        )
        pygame.draw.rect(self.screen, COLOR_BORDER_OUTER, outer_rect, border_radius=8)

        # ============ 第2层：中间浅木色边框（带立体高光/暗面） ============
        mid_rect = pygame.Rect(
            BOARD_AREA_LEFT + BORDER_OUTER,
            BOARD_AREA_TOP + BORDER_OUTER,
            BOARD_AREA_RIGHT - BOARD_AREA_LEFT - BORDER_OUTER * 2,
            BOARD_AREA_BOTTOM - BOARD_AREA_TOP - BORDER_OUTER * 2,
        )
        # 上侧与左侧高光
        pygame.draw.rect(self.screen, COLOR_BORDER_MID, mid_rect)
        # 下侧与右侧暗面（立体感）
        pygame.draw.line(
            self.screen, COLOR_BORDER_MID_DARK,
            (mid_rect.left, mid_rect.bottom - 1),
            (mid_rect.right - 1, mid_rect.bottom - 1),
            BORDER_MIDDLE,
        )
        pygame.draw.line(
            self.screen, COLOR_BORDER_MID_DARK,
            (mid_rect.right - 1, mid_rect.top),
            (mid_rect.right - 1, mid_rect.bottom - 1),
            BORDER_MIDDLE,
        )

        # ============ 第3层：内边框留白（棋盘面底色区域） ============
        inner_rect = pygame.Rect(
            BOARD_AREA_LEFT + BORDER_OUTER + BORDER_MIDDLE,
            BOARD_AREA_TOP + BORDER_OUTER + BORDER_MIDDLE,
            BOARD_AREA_RIGHT - BOARD_AREA_LEFT - (BORDER_OUTER + BORDER_MIDDLE) * 2,
            BOARD_AREA_BOTTOM - BOARD_AREA_TOP - (BORDER_OUTER + BORDER_MIDDLE) * 2,
        )
        pygame.draw.rect(self.screen, COLOR_BOARD_BG, inner_rect)

        # ============ 第4层：网格线区域底色（比内边框略浅，形成细微对比） ============
        grid_bg_rect = pygame.Rect(
            GRID_LEFT,
            GRID_TOP,
            GRID_WIDTH,
            GRID_HEIGHT,
        )
        pygame.draw.rect(self.screen, COLOR_BOARD_BG, grid_bg_rect)

        # ============ 第5层：绘制网格线 ============
        for i in range(BOARD_ROWS):
            # ---- 水平线 ----
            y = GRID_TOP + i * CELL_SIZE
            pygame.draw.line(
                self.screen, COLOR_LINE,
                (GRID_LEFT, y), (GRID_RIGHT, y), 1,
            )
            # ---- 竖直线 ----
            x = GRID_LEFT + i * CELL_SIZE
            pygame.draw.line(
                self.screen, COLOR_LINE,
                (x, GRID_TOP), (x, GRID_BOTTOM), 1,
            )

        # ============ 第6层：绘制星位 ============
        star_points = [
            (3, 3), (3, 7), (3, 11),
            (7, 3), (7, 7), (7, 11),
            (11, 3), (11, 7), (11, 11),
        ]
        for r, c in star_points:
            cx = GRID_LEFT + c * CELL_SIZE
            cy = GRID_TOP + r * CELL_SIZE
            # 星位：实心小圆点
            pygame.draw.circle(self.screen, COLOR_STAR, (cx, cy), 4)

    def _draw_pieces(self):
        """绘制所有棋子：圆形、带多层阴影和高光，立体好看"""
        piece_radius = CELL_SIZE // 2 - 3  # 棋子半径，略小于半格避免遮挡网格线

        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                if self.board[row][col] != 0:
                    cx = GRID_LEFT + col * CELL_SIZE
                    cy = GRID_TOP + row * CELL_SIZE

                    if self.board[row][col] == 1:
                        # ----- 黑子：多层阴影 + 渐变光泽 -----
                        # 阴影层1：较淡较大的阴影
                        pygame.draw.circle(
                            self.screen, (180, 160, 140),
                            (cx + 2, cy + 3), piece_radius,
                        )
                        # 阴影层2：较深的投影
                        pygame.draw.circle(
                            self.screen, (60, 50, 40),
                            (cx + 1, cy + 2), piece_radius,
                        )
                        # 棋子主体
                        pygame.draw.circle(
                            self.screen, COLOR_BLACK,
                            (cx, cy), piece_radius,
                        )
                        # 左上高光（模拟光泽反射）
                        pygame.draw.circle(
                            self.screen, (90, 90, 90),
                            (cx - 3, cy - 4), piece_radius // 3,
                        )
                        # 更亮的小高光点
                        pygame.draw.circle(
                            self.screen, (130, 130, 130),
                            (cx - 4, cy - 5), max(2, piece_radius // 5),
                        )
                    else:
                        # ----- 白子：多层阴影 + 边缘描边 + 高光 -----
                        # 阴影层1
                        pygame.draw.circle(
                            self.screen, (170, 155, 135),
                            (cx + 2, cy + 3), piece_radius,
                        )
                        # 阴影层2
                        pygame.draw.circle(
                            self.screen, (180, 170, 155),
                            (cx + 1, cy + 2), piece_radius,
                        )
                        # 棋子主体
                        pygame.draw.circle(
                            self.screen, COLOR_WHITE,
                            (cx, cy), piece_radius,
                        )
                        # 边缘线（让白子在浅色棋盘上清晰可见）
                        pygame.draw.circle(
                            self.screen, (170, 165, 155),
                            (cx, cy), piece_radius, 1,
                        )
                        # 左上高光
                        pygame.draw.circle(
                            self.screen, (255, 255, 255),
                            (cx - 3, cy - 4), piece_radius // 3,
                        )

                    # ----- 最后落子标记：小红点 -----
                    if self.last_move == (row, col):
                        pygame.draw.circle(
                            self.screen, (220, 60, 50),
                            (cx, cy), 4,
                        )

    def _draw_panel(self):
        """绘制右侧控制面板 —— 美观的信息展示区 + 功能按钮"""
        panel_w = 200
        panel_y = GRID_TOP + 10
        panel_height = 300

        # ---- 面板背景（浅色圆角卡片 + 柔和阴影） ----
        panel_rect = pygame.Rect(PANEL_X - 10, panel_y - 10, panel_w, panel_height)
        # 阴影
        shadow_rect = panel_rect.copy()
        shadow_rect.x += 2
        shadow_rect.y += 2
        pygame.draw.rect(self.screen, (210, 200, 185), shadow_rect, border_radius=12)
        # 主体
        pygame.draw.rect(self.screen, (248, 244, 235), panel_rect, border_radius=12)
        # 细边框
        pygame.draw.rect(self.screen, (190, 170, 140), panel_rect, width=1, border_radius=12)

        # ---- 标题栏（顶部彩色条） ----
        title_bar = pygame.Rect(PANEL_X - 10, panel_y - 10, panel_w, 44)
        title_bar_surf = pygame.Surface((title_bar.width, title_bar.height), pygame.SRCALPHA)
        title_bar_surf.fill((185, 145, 105, 180))
        self.screen.blit(title_bar_surf, (title_bar.x, title_bar.y))
        # 标题文字
        title_text = self.font_title.render("优雅五子棋", True, (50, 30, 10))
        self.screen.blit(title_text, (PANEL_X + 10, panel_y))

        # ======== 信息内容区 ========
        content_y = panel_y + 42
        inner_x = PANEL_X + 8  # 内容区左边距

        # ---- 对战模式 ----
        mode_label = self.font_tiny.render("对战模式", True, (150, 130, 110))
        self.screen.blit(mode_label, (inner_x, content_y))
        content_y += 20
        if self.game_mode == "pvp":
            mode_str = "双人对战"
        else:
            mode_str = "人机对战"
        mode_badge_rect = pygame.Rect(inner_x, content_y, 108, 26)
        pygame.draw.rect(self.screen, (215, 200, 175), mode_badge_rect, border_radius=13)
        mode_text = self.font_small.render(mode_str, True, (80, 60, 35))
        self.screen.blit(mode_text, (inner_x + 8, content_y + 2))
        content_y += 42

        # ---- AI 难度（仅人机模式显示）----
        if self.game_mode == "pve":
            level_label = self.font_tiny.render("AI 难度", True, (150, 130, 110))
            self.screen.blit(level_label, (inner_x, content_y))
            content_y += 20
            level_names = {"easy": "简单", "medium": "中等", "hard": "困难"}
            level_colors = {
                "easy":   (80, 150, 60),    # 绿色
                "medium": (200, 150, 40),    # 橙色
                "hard":   (190, 60, 40),     # 红色
            }
            level_name = level_names.get(self.ai_level, "中等")
            level_color = level_colors.get(self.ai_level, (200, 150, 40))
            level_badge_rect = pygame.Rect(inner_x, content_y, 60, 26)
            pygame.draw.rect(self.screen, (215, 200, 175), level_badge_rect, border_radius=13)
            level_text = self.font_small.render(level_name, True, level_color)
            self.screen.blit(level_text, (inner_x + 8, content_y + 2))
            content_y += 42

        # ---- 当前回合（醒目显示） ----
        turn_label = self.font_tiny.render("当前回合", True, (150, 130, 110))
        self.screen.blit(turn_label, (inner_x, content_y))
        content_y += 20

        if not self.game_over:
            if self.ai_thinking:
                # AI 思考中
                turn_badge_w = 175
                turn_badge_h = 36
                turn_badge = pygame.Rect(inner_x, content_y, turn_badge_w, turn_badge_h)
                pygame.draw.rect(self.screen, (230, 225, 215), turn_badge, border_radius=18)
                think_text = self.font.render("AI 思考中...", True, (140, 110, 70))
                self.screen.blit(think_text, (inner_x + 24, content_y + 5))
            else:
                # 回合信息卡片
                turn_badge_w = 175
                turn_badge_h = 36
                turn_badge = pygame.Rect(inner_x, content_y, turn_badge_w, turn_badge_h)
                if self.current_player == 1:
                    badge_color = (65, 55, 45)
                    # 黑色棋子图标
                    icon_cx = inner_x + 28
                    icon_cy = content_y + turn_badge_h // 2
                    pygame.draw.circle(self.screen, (50, 50, 50), (icon_cx, icon_cy), 12)
                    pygame.draw.circle(self.screen, (110, 110, 110), (icon_cx - 3, icon_cy - 4), 4)
                    turn_str = "黑棋回合"
                    turn_color = (50, 50, 50)
                else:
                    badge_color = (230, 225, 215)
                    icon_cx = inner_x + 28
                    icon_cy = content_y + turn_badge_h // 2
                    pygame.draw.circle(self.screen, (250, 250, 250), (icon_cx, icon_cy), 12)
                    pygame.draw.circle(self.screen, (180, 175, 165), (icon_cx, icon_cy), 12, 1)
                    pygame.draw.circle(self.screen, (255, 255, 255), (icon_cx - 3, icon_cy - 4), 4)
                    turn_str = "白棋回合"
                    turn_color = (160, 140, 100)

                # 回合背景条
                pygame.draw.rect(self.screen, badge_color, turn_badge, border_radius=18)
                # 回合文字
                turn_text = self.font.render(turn_str, True, turn_color if self.current_player == 2 else (240, 235, 225))
                self.screen.blit(turn_text, (inner_x + 42, content_y + 5))
        content_y += 48

        # ---- 分隔线 ----
        sep_y = content_y
        pygame.draw.line(
            self.screen, (210, 195, 170),
            (inner_x, sep_y), (PANEL_X + panel_w - 20, sep_y), 1,
        )
        content_y += 14

        # ---- 步数统计 ----
        steps_label = self.font_tiny.render("走棋步数", True, (150, 130, 110))
        self.screen.blit(steps_label, (inner_x, content_y))
        content_y += 18
        steps_text = self.font_bold.render(str(self.move_count), True, (100, 75, 50))
        self.screen.blit(steps_text, (inner_x, content_y))
        steps_unit = self.font_small.render(" 步", True, (140, 120, 100))
        self.screen.blit(steps_unit, (inner_x + steps_text.get_width() + 2, content_y + 2))
        content_y += 34

        # ---- 分隔线 ----
        sep_y2 = content_y
        pygame.draw.line(
            self.screen, (210, 195, 170),
            (inner_x, sep_y2), (PANEL_X + panel_w - 20, sep_y2), 1,
        )
        content_y += 14

        # ---- 游戏状态 / 操作提示 ----
        if self.game_over:
            if self.winner == 0:
                # 平局
                result_text = self.font.render("平局", True, (130, 90, 50))
                self.screen.blit(result_text, (inner_x, content_y))
            else:
                winner_icon = "●" if self.winner == 1 else "○"
                winner_name = "黑方" if self.winner == 1 else "白方"
                result_text = self.font.render(f"{winner_icon} {winner_name} 获胜！", True, (185, 50, 40))
                self.screen.blit(result_text, (inner_x, content_y))
            content_y += 30
            # 重新开始提示
            restart_hint = self.font_tiny.render("按 [R] 键重新开始", True, (150, 130, 110))
            self.screen.blit(restart_hint, (inner_x, content_y))
        else:
            # 操作提示
            hint_text = self.font_tiny.render("点击棋盘交叉点落子", True, (140, 120, 100))
            self.screen.blit(hint_text, (inner_x, content_y))
            content_y += 22
            hint2_text = self.font_tiny.render("按 [R] 键重新开始", True, (160, 145, 130))
            self.screen.blit(hint2_text, (inner_x, content_y))

        # ======== 功能按钮区（面板下方） ========
        self._draw_buttons(panel_y + panel_height + 6)

    # ==================== 按钮系统 ====================

    def _draw_buttons(self, start_y):
        """绘制功能按钮：切换模式、再来一局、悔棋、退出游戏"""
        btn_w = 180
        btn_h = 38
        btn_gap = 8
        btn_x = PANEL_X
        font_btn = self._get_font(18)

        mode_label = "双人对战" if self.game_mode == "pvp" else "人机对战"
        buttons = [
            ("mode",    f"切换：{mode_label}"),
            ("restart", "再来一局"),
            ("undo",    "悔    棋"),
            ("quit",    "退出游戏"),
        ]

        # 重建按钮区域字典
        self._button_rects.clear()
        y = start_y

        for name, label in buttons:
            rect = pygame.Rect(btn_x, y, btn_w, btn_h)
            self._button_rects[name] = rect

            # 悬停效果
            is_hovered = (self._hovered_button == name)
            if name == "mode":
                if is_hovered:
                    bg_color = (155, 130, 100)
                    text_color = (255, 248, 240)
                    border_color = (130, 105, 75)
                else:
                    bg_color = (200, 175, 145)
                    text_color = (60, 40, 20)
                    border_color = (175, 150, 120)
            else:
                if is_hovered:
                    bg_color = (145, 115, 85)
                    text_color = (255, 248, 240)
                    border_color = (120, 90, 60)
                else:
                    bg_color = (185, 155, 125)
                    text_color = (50, 35, 20)
                    border_color = (160, 130, 100)

            shadow_offset = 2 if is_hovered else 1

            # 按钮阴影
            shadow_rect = rect.copy()
            shadow_rect.x += shadow_offset
            shadow_rect.y += shadow_offset
            pygame.draw.rect(self.screen, (160, 135, 105), shadow_rect, border_radius=10)

            # 按钮主体
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=10)
            pygame.draw.rect(self.screen, border_color, rect, width=1, border_radius=10)

            # 按钮顶部极淡高光，柔和不突兀
            highlight_rect = pygame.Rect(rect.x + 4, rect.y + 3, rect.width - 8, 8)
            highlight_surf = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
            highlight_surf.fill((255, 255, 255, 18 if is_hovered else 28))
            self.screen.blit(highlight_surf, (highlight_rect.x, highlight_rect.y))

            # 按钮文字（居中）
            text_surf = font_btn.render(label, True, text_color)
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)

            y += btn_h + btn_gap


# ==================== 程序入口 ====================
if __name__ == "__main__":
    game = GobangGame()
    game.run()
