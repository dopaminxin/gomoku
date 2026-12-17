import random
import tkinter as tk

N = 15                                        
CELL = 40                                    
MARGIN = 32                                   
CANVAS_SIZE = MARGIN * 2 + CELL * (N - 1)     
WINDOW_W = CANVAS_SIZE + 60
WINDOW_H = CANVAS_SIZE + 120

BLACK, WHITE, EMPTY = 1, 2, 0
DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]

FONT = "Microsoft YaHei"


class Gomoku:
    def __init__(self, root):
        self.root = root
        self.root.title("五子棋")
        self.root.resizable(False, False)

        self.main_frame = tk.Frame(root)
        self.main_frame.pack(fill="both", expand=True)

        self.mode = None           
        self.board = None
        self.current = BLACK
        self.game_over_flag = False
        self.move_count = 0
        self.player_color = BLACK
        self.ai_color = WHITE

        self.show_menu()

    #界面切换
    def clear(self):
        for w in self.main_frame.winfo_children():
            w.destroy()

    def show_menu(self):
        self.clear()
        self.root.geometry(f"{WINDOW_W}x{WINDOW_H}")

        box = tk.Frame(self.main_frame)
        box.pack(expand=True)

        tk.Label(box, text="五 子 棋", font=(FONT, 34, "bold")).pack(pady=(0, 45))

        tk.Button(box, text="人机模式", font=(FONT, 16), width=16, height=2,
                  cursor="hand2",
                  command=lambda: self.start_game("ai")).pack(pady=12)

        tk.Button(box, text="单人模式", font=(FONT, 16), width=16, height=2,
                  cursor="hand2",
                  command=lambda: self.start_game("pvp")).pack(pady=12)

    def start_game(self, mode):
        self.mode = mode
        self.clear()
        self.root.geometry(f"{WINDOW_W}x{WINDOW_H}")
        self.board = [[EMPTY] * N for _ in range(N)]
        self.game_over_flag = False
        self.move_count = 0
        self.current = BLACK          

        self.status = tk.Label(self.main_frame, text="", font=(FONT, 14))
        self.status.pack(pady=(14, 6))

        self.canvas = tk.Canvas(self.main_frame, width=CANVAS_SIZE,
                                height=CANVAS_SIZE, bg="#E8B96A",
                                highlightthickness=0)
        self.canvas.pack()
        self.draw_board()
        self.canvas.bind("<Button-1>", self.on_click)

        if mode == "ai":
            self.player_color = random.choice([BLACK, WHITE])
            self.ai_color = BLACK if self.player_color == WHITE else WHITE

        self.update_status()

        if mode == "ai" and self.current == self.ai_color:
            self.root.after(500, self.ai_turn)

    #绘制 
    def draw_board(self):
        end = MARGIN + CELL * (N - 1)
        for i in range(N):
            p = MARGIN + i * CELL
            self.canvas.create_line(MARGIN, p, end, p, fill="#3B2A17")
            self.canvas.create_line(p, MARGIN, p, end, fill="#3B2A17")

        for r, c in [(3, 3), (3, 11), (11, 3), (11, 11), (7, 7)]:
            x = MARGIN + c * CELL
            y = MARGIN + r * CELL
            self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4,
                                    fill="#3B2A17", outline="")

    def draw_piece(self, r, c, color):
        x = MARGIN + c * CELL
        y = MARGIN + r * CELL
        rad = CELL * 0.42
        if color == BLACK:
            self.canvas.create_oval(x - rad, y - rad, x + rad, y + rad,
                                    fill="black", outline="black")
        else:
            self.canvas.create_oval(x - rad, y - rad, x + rad, y + rad,
                                    fill="white", outline="#444444")

    def update_status(self):
        if self.mode == "ai":
            if self.current == self.player_color:
                who = "黑棋" if self.player_color == BLACK else "白棋"
                self.status.config(text=f"轮到你落子（{who}）")
            else:
                who = "黑棋" if self.ai_color == BLACK else "白棋"
                self.status.config(text=f"电脑思考中（{who}）…")
        else:
            who = "黑棋" if self.current == BLACK else "白棋"
            self.status.config(text=f"轮到{who}落子")

    #交互
    def on_click(self, event):
        if self.game_over_flag:
            return
        if self.mode == "ai" and self.current != self.player_color:
            return

        c = round((event.x - MARGIN) / CELL)
        r = round((event.y - MARGIN) / CELL)
        if not (0 <= r < N and 0 <= c < N):
            return
        if self.board[r][c] != EMPTY:
            return

        self.place(r, c)

        if not self.game_over_flag and self.mode == "ai":
            self.root.after(250, self.ai_turn)

    def place(self, r, c):
        color = self.current
        self.board[r][c] = color
        self.move_count += 1
        self.draw_piece(r, c, color)

        if self.check_win(r, c, color):
            self.game_over_flag = True
            self.show_result(color)
            return

        if self.move_count == N * N:
            self.game_over_flag = True
            self.show_result(0)
            return

        self.current = WHITE if color == BLACK else BLACK
        self.update_status()

    def check_win(self, r, c, color):
        for dr, dc in DIRS:
            cnt = 1
            for sign in (1, -1):
                i = 1
                while True:
                    nr, nc = r + dr * i * sign, c + dc * i * sign
                    if 0 <= nr < N and 0 <= nc < N and self.board[nr][nc] == color:
                        cnt += 1
                        i += 1
                    else:
                        break
            if cnt >= 5:
                return True
        return False

    #电脑
    def ai_turn(self):
        if self.game_over_flag:
            return
        if self.current != self.ai_color:
            return
        r, c = self.best_move()
        self.place(r, c)

    def best_move(self):
        candidates = []
        for r in range(N):
            for c in range(N):
                if self.board[r][c] == EMPTY and self.has_neighbor(r, c):
                    candidates.append((r, c))

        if not candidates:
            return (N // 2, N // 2)

        random.shuffle(candidates)
        best, best_score = candidates[0], -1
        for r, c in candidates:
            s = self.score_move(r, c)
            if s > best_score:
                best_score = s
                best = (r, c)
        return best

    def has_neighbor(self, r, c, dist=2):
        for dr in range(-dist, dist + 1):
            for dc in range(-dist, dist + 1):
                nr, nc = r + dr, c + dc
                if 0 <= nr < N and 0 <= nc < N and self.board[nr][nc] != EMPTY:
                    return True
        return False

    def score_move(self, r, c):
        attack = self.evaluate_point(r, c, self.ai_color)
        defend = self.evaluate_point(r, c, self.player_color)

        if attack >= 1000000:     
            return 10 ** 9
        if defend >= 1000000:      
            return 10 ** 8
        return attack * 1.2 + defend

    def evaluate_point(self, r, c, color):
        score = 0
        for dr, dc in DIRS:
            count = 1
            blocks = 0

            i = 1
            while True:
                nr, nc = r + dr * i, c + dc * i
                if not (0 <= nr < N and 0 <= nc < N):
                    blocks += 1
                    break
                v = self.board[nr][nc]
                if v == color:
                    count += 1
                    i += 1
                elif v == EMPTY:
                    break
                else:
                    blocks += 1
                    break

            i = 1
            while True:
                nr, nc = r - dr * i, c - dc * i
                if not (0 <= nr < N and 0 <= nc < N):
                    blocks += 1
                    break
                v = self.board[nr][nc]
                if v == color:
                    count += 1
                    i += 1
                elif v == EMPTY:
                    break
                else:
                    blocks += 1
                    break

            score += self.pattern_score(count, blocks)
        return score

    @staticmethod
    def pattern_score(count, blocks):
        if count >= 5:
            return 1000000
        if blocks >= 2:
            return 0
        if count == 4:
            return 100000 if blocks == 0 else 10000
        if count == 3:
            return 8000 if blocks == 0 else 1000
        if count == 2:
            return 500 if blocks == 0 else 100
        if count == 1:
            return 50 if blocks == 0 else 10
        return 0

    #结算界面
    def show_result(self, winner):
        self.clear()

        if self.mode == "ai":
            if winner == 0:
                text = "平局"
            elif winner == self.player_color:
                text = "你赢了"
            else:
                text = "你输了"
        else:
            if winner == 0:
                text = "平局"
            elif winner == BLACK:
                text = "黑棋赢"
            else:
                text = "白棋赢"

        box = tk.Frame(self.main_frame)
        box.pack(expand=True)

        tk.Label(box, text=text, font=(FONT, 34, "bold")).pack(pady=(0, 45))

        tk.Button(box, text="返回主界面", font=(FONT, 15), width=14, height=2,
                  cursor="hand2",
                  command=self.show_menu).pack(pady=12)

        tk.Button(box, text="再来一局", font=(FONT, 15), width=14, height=2,
                  cursor="hand2",
                  command=lambda: self.start_game(self.mode)).pack(pady=12)


def main():
    root = tk.Tk()
    Gomoku(root)
    root.mainloop()


if __name__ == "__main__":
    main()
