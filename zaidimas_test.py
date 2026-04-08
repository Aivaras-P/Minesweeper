import random
from collections import deque

class TestMinesweeper:
    def __init__(self, width, height, mines):
        self.width = width
        self.height = height
        self.mines_count = mines

        self.board = [[0 for _ in range(width)] for _ in range(height)]
        self.mine_positions = set()
        self.flag_positions = set()
        self.revealed_positions = set()

        self.game_over = False
        self.first_click = True
        self.win = False

    def generate_board(self, safe_x, safe_y):
        while len(self.mine_positions) < self.mines_count:
            x = random.randint(0, self.height - 1)
            y = random.randint(0, self.width - 1)
            if (x, y) != (safe_x, safe_y):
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
                    if (nx, ny) in self.mine_positions:
                        count += 1

                self.board[x][y] = count

    def click(self, x, y):
        if self.game_over or (x, y) in self.flag_positions:
            return

        if self.first_click:
            self.generate_board(x, y)
            self.first_click = False

        if self.board[x][y] == -1:
            self.game_over = True
            self.win = False
            return

        self.reveal_cell(x, y)

        if self.check_win():
            self.game_over = True
            self.win = True

    def reveal_cell(self, x, y):
        queue = deque([(x, y)])

        while queue:
            cx, cy = queue.popleft()

            if (cx, cy) in self.revealed_positions:
                continue

            self.revealed_positions.add((cx, cy))

            if self.board[cx][cy] == 0:
                for dx in [-1,0,1]:
                    for dy in [-1,0,1]:
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < self.height and 0 <= ny < self.width:
                            queue.append((nx, ny))

    def toggle_flag(self, x, y):
        if self.game_over:
            return

        if (x, y) in self.revealed_positions:
            return

        if (x, y) in self.flag_positions:
            self.flag_positions.remove((x, y))
        else:
            self.flag_positions.add((x, y))

    def check_win(self):
        for x in range(self.height):
            for y in range(self.width):
                if self.board[x][y] != -1 and (x, y) not in self.revealed_positions:
                    return False
        return True