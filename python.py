import tkinter as tk
from tkinter import messagebox
import heapq

ROWS = 14
COLS = 18
CELL_SIZE = 36

class SharkAStarSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("🦈 상어의 먹이 탐색 A* 알고리즘 시뮬레이션 (Python)")
        self.root.configure(bg="#e6f4fa")

        self.start_pos = (2, 2)
        self.target_pos = (11, 15)
        self.walls = set()
        self.mode = "wall"  # "wall", "shark", "fish"
        self.is_running = False

        # 상단 안내 문구
        tk.Label(
            root, text="🦈 상어의 먹이 탐색 A* 알고리즘 시뮬레이션",
            font=("맑은 고딕", 16, "bold"), bg="#e6f4fa", fg="#1e3a5f"
        ).pack(pady=(12, 2))

        tk.Label(
            root, text="마우스 클릭/드래그로 암초(🪨)를 설치하고 상어(🦈)와 먹이(🐟) 위치를 조절하세요.",
            font=("맑은 고딕", 10), bg="#e6f4fa", fg="#4a6b82"
        ).pack(pady=(0, 10))

        # 조작 버튼 프레임
        btn_frame = tk.Frame(root, bg="#e6f4fa")
        btn_frame.pack(pady=5)

        self.btn_wall = tk.Button(btn_frame, text="🪨 암초 배치", width=13, command=lambda: self.set_mode("wall"))
        self.btn_shark = tk.Button(btn_frame, text="🦈 상어 위치", width=13, command=lambda: self.set_mode("shark"))
        self.btn_fish = tk.Button(btn_frame, text="🐟 먹이 위치", width=13, command=lambda: self.set_mode("fish"))
        self.btn_start = tk.Button(btn_frame, text="▶ 탐색 시작", width=13, bg="#0077b6", fg="white", font=("맑은 고딕", 9, "bold"), command=self.start_astar)
        self.btn_clear = tk.Button(btn_frame, text="경로만 지우기", width=12, command=self.clear_path)
        self.btn_reset = tk.Button(btn_frame, text="전체 초기화", width=11, command=self.reset_all)

        for b in [self.btn_wall, self.btn_shark, self.btn_fish, self.btn_start, self.btn_clear, self.btn_reset]:
            b.pack(side="left", padx=3)

        # 바다 격자 캔버스
        self.canvas = tk.Canvas(
            root, width=COLS * CELL_SIZE, height=ROWS * CELL_SIZE,
            bg="white", highlightthickness=2, highlightbackground="#2b7a9e"
        )
        self.canvas.pack(padx=20, pady=12)

        # 마우스 클릭 및 드래그 이벤트 연결
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)

        # 하단 상태 표시줄
        self.status_label = tk.Label(
            root, text="탐색한 구역(Closed): 0칸  |  최단 이동 거리(g): 0칸",
            font=("맑은 고딕", 11, "bold"), bg="white", fg="#1e3a5f", padx=15, pady=5
        )
        self.status_label.pack(pady=(0, 15))

        self.rects = {}
        self.texts = {}
        self.init_grid()
        self.set_mode("wall")

    def set_mode(self, mode):
        self.mode = mode
        for btn, m in [(self.btn_wall, "wall"), (self.btn_shark, "shark"), (self.btn_fish, "fish")]:
            if m == mode:
                btn.configure(bg="#2b7a9e", fg="white", font=("맑은 고딕", 9, "bold"))
            else:
                btn.configure(bg="white", fg="black", font=("맑은 고딕", 9))

    def init_grid(self):
        self.canvas.delete("all")
        self.rects.clear()
        self.texts.clear()

        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c * CELL_SIZE, r * CELL_SIZE
                x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="#b0d4e8")
                txt = self.canvas.create_text(x1 + CELL_SIZE // 2, y1 + CELL_SIZE // 2, text="", font=("Segoe UI Emoji", 16))
                self.rects[(r, c)] = rect
                self.texts[(r, c)] = txt

        # 기본 샘플 암초 장애물 배치
        sample_walls = [
            (1, 6), (2, 6), (3, 6), (4, 6), (5, 6), (6, 6),
            (8, 10), (9, 10), (10, 10), (11, 10), (12, 10),
            (5, 12), (5, 13), (5, 14), (5, 15)
        ]
        self.walls = set(sample_walls)
        self.redraw_board()

    def redraw_board(self):
        for r in range(ROWS):
            for c in range(COLS):
                pos = (r, c)
                if pos in self.walls:
                    self.canvas.itemconfig(self.rects[pos], fill="#475569")
                    self.canvas.itemconfig(self.texts[pos], text="🪨")
                elif pos == self.start_pos:
                    self.canvas.itemconfig(self.rects[pos], fill="white")
                    self.canvas.itemconfig(self.texts[pos], text="🦈")
                elif pos == self.target_pos:
                    self.canvas.itemconfig(self.rects[pos], fill="white")
                    self.canvas.itemconfig(self.texts[pos], text="🐟")
                else:
                    self.canvas.itemconfig(self.rects[pos], fill="white")
                    self.canvas.itemconfig(self.texts[pos], text="")

    def on_canvas_click(self, event):
        if self.is_running:
            return
        r, c = event.y // CELL_SIZE, event.x // CELL_SIZE
        if not (0 <= r < ROWS and 0 <= c < COLS):
            return
        pos = (r, c)

        if self.mode == "wall":
            if pos == self.start_pos or pos == self.target_pos:
                return
            if pos in self.walls:
                self.walls.remove(pos)
            else:
                self.walls.add(pos)
            self.clear_path()
        elif self.mode == "shark":
            if pos not in self.walls and pos != self.target_pos:
                self.start_pos = pos
                self.clear_path()
        elif self.mode == "fish":
            if pos not in self.walls and pos != self.start_pos:
                self.target_pos = pos
                self.clear_path()

    def on_canvas_drag(self, event):
        if self.is_running or self.mode != "wall":
            return
        r, c = event.y // CELL_SIZE, event.x // CELL_SIZE
        if 0 <= r < ROWS and 0 <= c < COLS:
            pos = (r, c)
            if pos != self.start_pos and pos != self.target_pos and pos not in self.walls:
                self.walls.add(pos)
                self.canvas.itemconfig(self.rects[pos], fill="#475569")
                self.canvas.itemconfig(self.texts[pos], text="🪨")

    def clear_path(self):
        self.status_label.config(text="탐색한 구역(Closed): 0칸  |  최단 이동 거리(g): 0칸")
        self.redraw_board()

    def reset_all(self):
        if self.is_running:
            return
        self.start_pos = (2, 2)
        self.target_pos = (11, 15)
        self.status_label.config(text="탐색한 구역(Closed): 0칸  |  최단 이동 거리(g): 0칸")
        self.init_grid()

    # 맨해튼 거리 휴리스틱 함수 h(n)
    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    # A* 알고리즘 실행
    def start_astar(self):
        if self.is_running:
            return
        self.is_running = True
        self.clear_path()

        open_list = []
        heapq.heappush(open_list, (0, self.start_pos))  # (f(n), 좌표)
        came_from = {}
        g_score = {self.start_pos: 0}
        closed_set = set()

        def step():
            if not open_list:
                messagebox.showinfo("알림", "암초에 막혀 먹이까지 갈 수 있는 경로가 없습니다!")
                self.is_running = False
                return

            _, current = heapq.heappop(open_list)

            if current == self.target_pos:
                self.reconstruct_path(came_from)
                return

            if current in closed_set:
                self.root.after(15, step)
                return

            closed_set.add(current)
            self.status_label.config(text=f"탐색한 구역(Closed): {len(closed_set)}칸  |  최단 이동 거리(g): 계산 중...")

            if current != self.start_pos and current != self.target_pos:
                self.canvas.itemconfig(self.rects[current], fill="#7dd3fc")  # Closed List 색상

            # 상하좌우 4방향 탐색
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                neighbor = (current[0] + dr, current[1] + dc)
                if 0 <= neighbor[0] < ROWS and 0 <= neighbor[1] < COLS:
                    if neighbor in self.walls or neighbor in closed_set:
                        continue

                    temp_g = g_score[current] + 1
                    if temp_g < g_score.get(neighbor, float("inf")):
                        came_from[neighbor] = current
                        g_score[neighbor] = temp_g
                        f_score = temp_g + self.heuristic(neighbor, self.target_pos)
                        heapq.heappush(open_list, (f_score, neighbor))

                        if neighbor != self.target_pos:
                            self.canvas.itemconfig(self.rects[neighbor], fill="#bae6fd")  # Open List 색상

            self.root.after(20, step)

        step()

    # 최단 경로 역추적 및 상어 이동 애니메이션
    def reconstruct_path(self, came_from):
        path = []
        curr = self.target_pos
        while curr in came_from:
            path.append(curr)
            curr = came_from[curr]
        path.reverse()

        self.status_label.config(
            text=f"탐색 완료!  |  최단 이동 거리(g): {len(path)}칸"
        )
        self.canvas.itemconfig(self.rects[self.start_pos], fill="#fde047")

        def move_shark(idx, prev_pos):
            if idx >= len(path):
                self.is_running = False
                return
            pos = path[idx]
            self.canvas.itemconfig(self.texts[prev_pos], text="")
            self.canvas.itemconfig(self.rects[pos], fill="#fde047")
            self.canvas.itemconfig(self.texts[pos], text="🦈")
            self.root.after(110, move_shark, idx + 1, pos)

        move_shark(0, self.start_pos)

if __name__ == "__main__":
    root = tk.Tk()
    app = SharkAStarSimulator(root)
    root.mainloop()