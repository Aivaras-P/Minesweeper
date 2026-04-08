import random
from collections import defaultdict

class AIPlayer:
    def __init__(self, game):
        self.game = game

        # statistika
        self.stats = {
            "guesses": 0,
            "safe_moves": 0,
            "flags": 0
        }

    def play_game(self):
        # pirmas click (centras)
        if self.game.first_click:
            self.game.click(self.game.height // 2, self.game.width // 2)

        max_moves = 10000  # 🔒 apsauga nuo užstrigimo
        moves_done = 0

        while not self.game.game_over:
            self.play_turn()
            moves_done += 1

            if moves_done > max_moves:
                print("⚠️ AI užstrigo")
                break

        return self.game.win

    def play_turn(self):
        moves = []

        # 1. LOGIKA (saugūs / flag)
        for x in range(self.game.height):
            for y in range(self.game.width):
                value = self.game.board[x][y]

                if value > 0 and (x, y) in self.game.revealed_positions:
                    unknown_neighbors = []
                    flagged_neighbors = 0

                    for dx in [-1, 0, 1]:
                        for dy in [-1, 0, 1]:
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.game.height and 0 <= ny < self.game.width:
                                if (nx, ny) in self.game.flag_positions:
                                    flagged_neighbors += 1
                                elif (nx, ny) not in self.game.revealed_positions:
                                    unknown_neighbors.append((nx, ny))

                    # FLAG
                    if value - flagged_neighbors == len(unknown_neighbors) and unknown_neighbors:
                        for cell in unknown_neighbors:
                            if cell not in self.game.flag_positions:
                                moves.append(("flag", *cell))

                    # SAFE CLICK
                    elif flagged_neighbors == value and unknown_neighbors:
                        for cell in unknown_neighbors:
                            if cell not in self.game.revealed_positions:
                                moves.append(("click", *cell))

        # 2. SPĖJIMAS (jei nėra loginių ėjimų)
        if not moves:
            probabilities = defaultdict(lambda: 1.0)

            for x in range(self.game.height):
                for y in range(self.game.width):
                    value = self.game.board[x][y]

                    if value > 0 and (x, y) in self.game.revealed_positions:
                        unknown_neighbors = []
                        flagged_neighbors = 0

                        for dx in [-1, 0, 1]:
                            for dy in [-1, 0, 1]:
                                nx, ny = x + dx, y + dy
                                if 0 <= nx < self.game.height and 0 <= ny < self.game.width:
                                    if (nx, ny) in self.game.flag_positions:
                                        flagged_neighbors += 1
                                    elif (nx, ny) not in self.game.revealed_positions:
                                        unknown_neighbors.append((nx, ny))

                        remaining = value - flagged_neighbors

                        if unknown_neighbors and remaining > 0:
                            prob = remaining / len(unknown_neighbors)
                            for cell in unknown_neighbors:
                                probabilities[cell] = max(probabilities[cell], prob)

            if probabilities:
                cell = min(probabilities, key=probabilities.get)
                moves.append(("click", *cell))
                self.stats["guesses"] += 1
            else:
                # fix'as, random fallback
                unknown_cells = [
                    (x, y)
                    for x in range(self.game.height)
                    for y in range(self.game.width)
                    if (x, y) not in self.game.revealed_positions
                       and (x, y) not in self.game.flag_positions
                ]

                if unknown_cells:
                    cell = random.choice(unknown_cells)
                    moves.append(("click", *cell))
                    self.stats["guesses"] += 1

        # 3. Vykdom vieną ėjimą
        if moves:
            action, x, y = moves[0]

            if action == "flag":
                if (x, y) not in self.game.flag_positions:
                    self.game.toggle_flag(x, y)
                    self.stats["flags"] += 1
            else:
                if (x, y) not in self.game.revealed_positions:
                    self.game.click(x, y)
                    self.stats["safe_moves"] += 1