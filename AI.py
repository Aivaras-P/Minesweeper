import random
from collections import defaultdict

class AIPlayer:
    def __init__(self, game):
        self.game = game
        self.running = False

    def start(self):
        self.running = True
        if self.game.first_click:
            center_cell = (self.game.height // 2, self.game.width // 2)
            self.game.click(*center_cell)
        self.play_turn()

    def stop(self):
        self.running = False

    def play_turn(self):
        if not self.running or self.game.game_over:
            return

        moves = []

        # Surenkam aiškius flag žingsnius arba saugius click
        for x in range(self.game.height):
            for y in range(self.game.width):
                value = self.game.board[x][y]
                if value > 0 and (x, y) in self.game.revealed_positions:
                    unknown_neighbors = []
                    flagged_neighbors = 0
                    for dx in [-1,0,1]:
                        for dy in [-1,0,1]:
                            nx, ny = x+dx, y+dy
                            if 0 <= nx < self.game.height and 0 <= ny < self.game.width:
                                if (nx, ny) in self.game.flag_positions:
                                    flagged_neighbors += 1
                                elif (nx, ny) not in self.game.revealed_positions:
                                    unknown_neighbors.append((nx, ny))
                    # Aiškūs flag žingsniai
                    if value - flagged_neighbors == len(unknown_neighbors) and len(unknown_neighbors) > 0:
                        for nx, ny in unknown_neighbors:
                            if (nx, ny) not in self.game.flag_positions:  # tik jei dar nėra flag
                                moves.append(("flag", nx, ny))
                    # Saugūs click žingsniai
                    elif flagged_neighbors == value and unknown_neighbors:
                        for nx, ny in unknown_neighbors:
                            if (nx, ny) not in self.game.revealed_positions:
                                moves.append(("click", nx, ny))

        # Jei nėra aiškių žingsnių, daro protingą spėjimą
        if not moves:
            probabilities = defaultdict(lambda: 1.0)
            for x in range(self.game.height):
                for y in range(self.game.width):
                    value = self.game.board[x][y]
                    if value > 0 and (x, y) in self.game.revealed_positions:
                        unknown_neighbors = []
                        flagged_neighbors = 0
                        for dx in [-1,0,1]:
                            for dy in [-1,0,1]:
                                nx, ny = x+dx, y+dy
                                if 0 <= nx < self.game.height and 0 <= ny < self.game.width:
                                    if (nx, ny) in self.game.flag_positions:
                                        flagged_neighbors += 1
                                    elif (nx, ny) not in self.game.revealed_positions:
                                        unknown_neighbors.append((nx, ny))
                        remaining_mines = value - flagged_neighbors
                        if unknown_neighbors and remaining_mines > 0:
                            prob = remaining_mines / len(unknown_neighbors)
                            for cell in unknown_neighbors:
                                probabilities[cell] = max(probabilities[cell], prob)
            if probabilities:
                cell = min(probabilities, key=probabilities.get)
                moves.append(("click", *cell))

        # Atlieka veiksmus po vieną su pauze
        if moves:
            action, x, y = moves.pop(0)
            if action == "flag":
                if (x, y) not in self.game.flag_positions:
                    self.game.toggle_flag(x, y)
            else:
                if (x, y) not in self.game.revealed_positions:
                    self.game.click(x, y)
            if self.running and not self.game.game_over:
                self.game.root.after(300, lambda: self._continue_moves(moves))
        else:
            if self.running and not self.game.game_over:
                self.game.root.after(500, self.play_turn)

    def _continue_moves(self, moves):
        if not moves or not self.running or self.game.game_over:
            if self.running and not self.game.game_over:
                self.game.root.after(500, self.play_turn)
            return
        action, x, y = moves.pop(0)
        if action == "flag":
            if (x, y) not in self.game.flag_positions:
                self.game.toggle_flag(x, y)
        else:
            if (x, y) not in self.game.revealed_positions:
                self.game.click(x, y)
        self.game.root.after(300, lambda: self._continue_moves(moves))