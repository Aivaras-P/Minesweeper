import tkinter as tk
import random
from collections import deque

class Minesweeper:
    def __init__(self, root, width, height, mines, menu_callback):
        self.root = root
        self.width = width
        self.height = height
        self.mines_count = mines
        self.menu_callback = menu_callback

        self.board = [[0 for _ in range(width)] for _ in range(height)]
        self.buttons = [[None for _ in range(width)] for _ in range(height)]
        self.mine_positions = set()
        self.flag_positions = set()
        self.revealed_positions = set()

        self.game_over = False
        self.first_click = True

        self.frame = tk.Frame(root)
        self.frame.pack()
        self.create_ui()

    #UI
    def create_ui(self):
        for x in range(self.height):
            for y in range(self.width):
                btn = tk.Button(self.frame, width=3, height=1)
                btn.grid(row=x, column=y)
                self.buttons[x][y] = btn

                def left_click(event, x=x, y=y):
                    self.click(x, y)
                def right_click(event, x=x, y=y):
                    self.toggle_flag(x, y)

                btn.bind("<Button-1>", left_click)
                btn.bind("<Button-3>", right_click)

    # Pati žaidimo logika
    def generate_board(self, safe_x, safe_y):
        self.mine_positions.clear()
        while len(self.mine_positions) < self.mines_count:
            x = random.randint(0, self.height - 1)
            y = random.randint(0, self.width - 1)
            if (x, y) != (safe_x, safe_y) and (x, y) not in self.mine_positions:
                self.mine_positions.add((x, y))
        self.calculate_numbers()

    def calculate_numbers(self):
        directions = [(-1,-1), (-1,0), (-1,1),
                      (0,-1),         (0,1),
                      (1,-1), (1,0), (1,1)]
        for x in range(self.height):
            for y in range(self.width):
                if (x, y) in self.mine_positions:
                    self.board[x][y] = -1
                    continue
                count = 0
                for dx, dy in directions:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.height and 0 <= ny < self.width:
                        if (nx, ny) in self.mine_positions:
                            count += 1
                self.board[x][y] = count

    # Paspaudimai
    def click(self, x, y):
        if self.game_over or (x, y) in self.flag_positions:
            return

        if self.first_click:
            self.generate_board(x, y)
            self.first_click = False

        if self.board[x][y] == -1:
            self.game_over = True
            self.reveal_all_mines()
            self.end_game()
            print("💥 Pralaimėjai!")
            return

        self.reveal_cell(x, y)

        if self.check_win():
            self.game_over = True
            self.end_game()
            print("🎉 Laimėjai!")

    # Langelių parodymas
    def reveal_cell(self, x, y):
        queue = deque()
        visited = set()
        queue.append((x, y))
        visited.add((x, y))

        while queue:
            cx, cy = queue.popleft()
            if (cx, cy) in self.revealed_positions or (cx, cy) in self.flag_positions:
                continue

            value = self.board[cx][cy]
            color = "black"
            if value == 1: color = "blue"
            elif value == 2: color = "green"
            elif value == 3: color = "red"
            elif value == 4: color = "cyan"
            elif value == 5: color = "magenta"
            elif value == 6: color = "red"
            elif value == 7: color = "brown"
            elif value == 8: color = "gray"

            self.buttons[cx][cy].config(
                text=str(value) if value > 0 else "",
                bg="lightgray",
                fg=color
            )

            self.revealed_positions.add((cx, cy))

            if value == 0:
                directions = [(-1,-1), (-1,0), (-1,1),
                              (0,-1),         (0,1),
                              (1,-1), (1,0), (1,1)]
                for dx, dy in directions:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < self.height and 0 <= ny < self.width and (nx, ny) not in visited:
                        queue.append((nx, ny))
                        visited.add((nx, ny))

    # Velėvėlių dėliojimas
    def toggle_flag(self, x, y):
        if self.game_over:
            return

        if (x, y) in self.revealed_positions:
            print("🔔 Negalima dėti vėliavėlės ant atversto laukelio!")
            return

        if (x, y) in self.flag_positions:
            self.flag_positions.remove((x, y))
            self.buttons[x][y].config(text="")
        else:
            if len(self.flag_positions) < self.mines_count:
                self.flag_positions.add((x, y))
                self.buttons[x][y].config(text="🚩")
            else:
                print("🔔 Negalima daugiau vėliavėlių nei minu!")

    # Jei pralaimim
    def reveal_all_mines(self):
        for x, y in self.mine_positions:
            self.buttons[x][y].config(text="💣", bg="red")

    def disable_all_buttons(self):
        for row in self.buttons:
            for btn in row:
                btn.config(state="disabled")

    def end_game(self):
        # Kad rodytu mygtuku pasirinkimus (du)
        self.disable_all_buttons()
        self.show_post_game_buttons()

    def show_post_game_buttons(self):
        self.post_game_frame = tk.Frame(self.root)
        self.post_game_frame.pack(pady=10)

        retry_btn = tk.Button(self.post_game_frame, text="Bandyti iš naujo",
                              command=lambda: self.restart_same_level())
        retry_btn.pack(side="left", padx=10)

        change_level_btn = tk.Button(self.post_game_frame, text="Pasirinkti kitą lygį",
                                     command=self.back_to_menu)
        change_level_btn.pack(side="right", padx=10)

    def restart_same_level(self):
        if hasattr(self, 'post_game_frame'):
            self.post_game_frame.destroy()
        self.frame.destroy()
        self.menu_callback(restart_level=(self.width, self.height, self.mines_count))

    def back_to_menu(self):
        if hasattr(self, 'post_game_frame'):
            self.post_game_frame.destroy()
        self.frame.destroy()
        self.menu_callback()

    # Tikrinam ar laimėjom
    def check_win(self):
        for x in range(self.height):
            for y in range(self.width):
                if self.board[x][y] != -1 and (x, y) not in self.revealed_positions:
                    return False
        return True

# Pagr. Langas
def show_menu(restart_level=None):
    global menu_frame
    if menu_frame:
        menu_frame.destroy()

    if restart_level:
        rows, cols, mines = restart_level
        start_game_with_params(cols, rows, mines)
        return

    menu_frame = tk.Frame(root)
    menu_frame.place(relx=0.5, rely=0.5, anchor="center")
    tk.Label(menu_frame, text="Pasirink lygį", font=("Arial", 14)).pack(pady=10)
    tk.Button(menu_frame, text="Easy", width=10, command=lambda: start_game("easy")).pack(pady=5)
    tk.Button(menu_frame, text="Medium", width=10, command=lambda: start_game("medium")).pack(pady=5)
    tk.Button(menu_frame, text="Hard", width=10, command=lambda: start_game("hard")).pack(pady=5)

def start_game(level):
    if level == "easy":
        rows, cols, mines = 8, 8, 10
    elif level == "medium":
        rows, cols, mines = 12, 12, 20
    else:
        rows, cols, mines = 16, 16, 40

    start_game_with_params(cols, rows, mines)

def start_game_with_params(cols, rows, mines):
    global menu_frame
    if menu_frame:
        menu_frame.destroy()
    window_width = cols * cell_size
    window_height = rows * cell_size + 100
    root.geometry(f"{window_width}x{window_height}")
    Minesweeper(root, cols, rows, mines, menu_callback=menu_callback_for_restart)

def menu_callback_for_restart(restart_level=None):
    show_menu(restart_level=restart_level)

# Rootinimas
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Minesweeper")
    cell_size = 35
    root.resizable(False, False)
    menu_frame = None
    show_menu()
    root.mainloop()