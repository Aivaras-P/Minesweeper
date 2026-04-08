from zaidimas_test import TestMinesweeper
from ai_test import AIPlayer

def run_tests():
    levels = {
        "easy": (8, 8, 10),
        "medium": (12, 12, 20),
        "hard": (16, 16, 40)
    }

    for level, (w, h, m) in levels.items():
        wins = 0
        total_guesses = 0
        total_safe = 0

        for _ in range(100):
            game = TestMinesweeper(w, h, m)
            ai = AIPlayer(game)

            result = ai.play_game()

            if result:
                wins += 1

            total_guesses += ai.stats["guesses"]
            total_safe += ai.stats["safe_moves"]

        print(f"\n=== {level.upper()} ===")
        print(f"Winrate: {wins}/100 ({wins}%)")
        print(f"Avg guesses: {total_guesses/100:.2f}")
        print(f"Avg safe moves: {total_safe/100:.2f}")


if __name__ == "__main__":
    run_tests()