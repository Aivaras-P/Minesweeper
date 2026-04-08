import tkinter as tk
from AI import AIPlayer
from zaidimas import Minesweeper

root = tk.Tk()
root.title("Minesweeper AI")

cell_size = 35
root.resizable(False, False)

menu_frame = None
game_instance = None
ai_player = None
chosen_level = None
post_game_frame = None


# Kad nebūtų dubliuojamas restart mygtukas
Minesweeper.show_restart_button = lambda self: None

# Pagr. Langas
def show_menu():
    global menu_frame
    if menu_frame:
        menu_frame.destroy()

    menu_frame = tk.Frame(root)
    menu_frame.place(relx=0.5, rely=0.5, anchor="center")
    tk.Label(menu_frame, text="Pasirink lygį", font=("Arial", 14)).pack(pady=10)
    tk.Button(menu_frame, text="Easy", width=10, command=lambda: choose_level("easy")).pack(pady=5)
    tk.Button(menu_frame, text="Medium", width=10, command=lambda: choose_level("medium")).pack(pady=5)
    tk.Button(menu_frame, text="Hard", width=10, command=lambda: choose_level("hard")).pack(pady=5)

# Pasirenkame lygį
def choose_level(level):
    global chosen_level
    chosen_level = level
    if menu_frame:
        menu_frame.destroy()
    start_ai_game()

# Čia AI pradeda žaidimą
def start_ai_game():
    global game_instance, ai_player, chosen_level, post_game_frame

    # Jei liko post-game frame, ištrinam
    if post_game_frame:
        post_game_frame.destroy()
        post_game_frame = None

    # Nustatome parametrus pagal lygį
    if chosen_level == "easy":
        rows, cols, mines = 8, 8, 10
    elif chosen_level == "medium":
        rows, cols, mines = 12, 12, 20
    else:
        rows, cols, mines = 16, 16, 40

    # Pakeičiame lango dydį
    window_width = cols * cell_size
    window_height = rows * cell_size + 100
    root.geometry(f"{window_width}x{window_height}")

    # Sukuriam Minesweeper instanciją
    game_instance = Minesweeper(root, cols, rows, mines, menu_callback=lambda: None)

    # Išjungiam Minesweeper klasės post-game mygtukus
    game_instance.show_post_game_buttons = lambda: None

    # Sukuriam AI žaidėją ir paleidžiame
    ai_player = AIPlayer(game_instance)
    ai_player.start()

    # Kai AI baigs žaisti, rodome post-game mygtukus
    def check_game_over():
        if game_instance.game_over:
            add_post_game_buttons()
        else:
            root.after(100, check_game_over)
    root.after(100, check_game_over)

# Post-game mygtukai
def add_post_game_buttons():
    #Po žaidimo rodomi tik du mygtukai
    global post_game_frame
    if post_game_frame:
        return  # jei jau egzistuoja, nedarome naujų

    post_game_frame = tk.Frame(root)
    post_game_frame.pack(pady=10)

    # Bandymas iš naujo (tas pats lygis)
    retry_btn = tk.Button(post_game_frame, text="Bandyti iš naujo",
                          command=retry_same_level)
    retry_btn.pack(side=tk.LEFT, padx=10)

    # Pasirinkti kitą lygį
    choose_level_btn = tk.Button(post_game_frame, text="Pasirinkti kitą lygį",
                                 command=restart_choose_level)
    choose_level_btn.pack(side=tk.RIGHT, padx=10)

def retry_same_level():
    # Pradeda tą patį lygį iš naujo su AI
    global game_instance, ai_player, post_game_frame
    if post_game_frame:
        post_game_frame.destroy()
        post_game_frame = None
    if game_instance:
        game_instance.frame.destroy()
        game_instance = None
    if ai_player:
        ai_player.stop()
        ai_player = None
    start_ai_game()

def restart_choose_level():
    # Grąžina į meniu, galim pasirinkti kitą lygį
    global game_instance, ai_player, post_game_frame
    if post_game_frame:
        post_game_frame.destroy()
        post_game_frame = None
    if game_instance:
        game_instance.frame.destroy()
        game_instance = None
    if ai_player:
        ai_player.stop()
        ai_player = None
    show_menu()

# Main'as
show_menu()
root.mainloop()