import random
import os
import time

# --- GAME DATA ---

# A list of dictionaries, where each dictionary represents a suspect.
SUSPECTS = [
    {
        'name': 'Lady Beatrice',
        'clue': "Overheard arguing with Lord Harrington about a 'broken promise'. Was seen near the conservatory.",
        'is_guilty': False
    },
    {
        'name': 'Mr. Blackwood',
        'clue': "The Lord's business rival. A cufflink matching his was found in the ballroom. Denies being there.",
        'is_guilty': False
    },
    {
        'name': 'The Butler, Jeeves',
        'clue': "Served the Lord for 20 years. Found a note in his quarters detailing a secret inheritance. It was a 'gift' from the Lord.",
        'is_guilty': True
    },
    {
        'name': 'Dr. Alistair',
        'clue': "The family doctor. Recently prescribed a potent medicine for the Lord's heart, but the bottle is missing.",
        'is_guilty': False
    }
]

# A dictionary of crime scenes. The key is the scene name.
# 'jumbled' is the puzzle, 'unscrambled' is the solution.
# 'is_key' marks evidence required to win.
CRIME_SCENES = {
    "The Study": {'jumbled': 'TIFG', 'unscrambled': 'GIFT', 'solved': False, 'is_key': True},
    "The Conservatory": {'jumbled': 'MOPRIES', 'unscrambled': 'PROMISE', 'solved': False, 'is_key': False},
    "The Ballroom": {'jumbled': 'KNULFFIC', 'unscrambled': 'CUFFLINK', 'solved': False, 'is_key': False},
    "The Library": {'jumbled': 'CENIRHATEIN', 'unscrambled': 'INHERITANCE', 'solved': False, 'is_key': True}
}

# This list comprehension filters the crime scenes to find the key evidence words.
KEY_EVIDENCE_TO_WIN = [
    details['unscrambled'] for scene, details in CRIME_SCENES.items() if details['is_key']
]


# --- HELPER FUNCTIONS ---

def clear_screen():
    """Clears the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title):
    """Prints a formatted header."""
    print("=" * 50)
    print(f"| {title.center(46)} |")
    print("=" * 50)
    print()

def print_slow(text, delay=0.03):
    """Prints text with a typewriter effect."""
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

# --- GAME LOGIC FUNCTIONS ---

def display_briefing():
    """Shows the initial story and instructions."""
    clear_screen()
    print_header("Detective Word Hunt: The Murder of Lord Harrington")
    story = "You are Detective Miles Corbin. The esteemed Lord Harrington has been found murdered in his study. The scene is cold, but the air is thick with secrets. Your mission is to visit the crime scenes, decode the jumbled words left as clues, and uncover the truth. Collect the evidence, review the suspects, and make your accusation. Be careful, a wrong move could let a killer walk free."
    print_slow(story)
    input("\nPress Enter to begin your investigation...")

def display_status(collected_evidence):
    """Displays the current game status: scenes, evidence, and suspects."""
    clear_screen()
    print_header("Case File: Status")

    # 1. Show Crime Scenes
    print("--- Crime Scenes ---")
    for i, (scene, details) in enumerate(CRIME_SCENES.items()):
        status = "SOLVED" if details['solved'] else "UNSOLVED"
        print(f"{i + 1}. {scene} ({status})")
    print()

    # 2. Show Collected Evidence
    print("--- Evidence Locker ---")
    if not collected_evidence:
        print("No evidence collected yet...")
    else:
        for item in collected_evidence:
            marker = "[KEY]" if item in KEY_EVIDENCE_TO_WIN else ""
            print(f"- {item} {marker}")
    print()

    # 3. Show Suspects
    print("--- Suspects ---")
    for i, suspect in enumerate(SUSPECTS):
        print(f"{i + 1}. {suspect['name']}: {suspect['clue']}")
    print("-" * 50)
    print()


def visit_scene(collected_evidence):
    """Handles the logic for visiting a crime scene and solving the puzzle."""
    unsolved_scenes = {
        str(i+1): name for i, (name, details) in enumerate(CRIME_SCENES.items()) if not details['solved']
    }

    if not unsolved_scenes:
        print("You have already investigated all crime scenes.")
        time.sleep(2)
        return

    choice = input("Enter the number of the scene to visit (or 'back'): ").strip().lower()

    if choice == 'back':
        return
        
    if choice in unsolved_scenes:
        scene_name = unsolved_scenes[choice]
        scene_data = CRIME_SCENES[scene_name]
        
        print_header(f"Investigating: {scene_name}")
        print(f"You've found a jumbled note. It reads: {scene_data['jumbled']}")
        
        guess = input("Unscramble the word: ").strip().upper()

        if guess == scene_data['unscrambled']:
            print("\nCorrect! You've found a new piece of evidence.")
            collected_evidence.append(scene_data['unscrambled'])
            CRIME_SCENES[scene_name]['solved'] = True
        else:
            print("\nThat doesn't seem right. The clue remains a mystery for now.")
        
        time.sleep(2)
    else:
        print("Invalid choice. Please select a valid, unsolved scene.")
        time.sleep(2)


def make_accusation(collected_evidence):
    """Handles the logic for accusing a suspect."""
    # Check if the player has all key evidence
    has_all_key_evidence = all(key in collected_evidence for key in KEY_EVIDENCE_TO_WIN)

    if not has_all_key_evidence:
        print("You don't have enough key evidence to make a solid accusation yet.")
        print("Return to the crime scenes and keep investigating.")
        time.sleep(3)
        return False # Game is not over

    print_header("Make Your Accusation")
    print("You have enough evidence to point the finger. Who is the killer?")
    for i, suspect in enumerate(SUSPECTS):
        print(f"{i+1}. {suspect['name']}")

    choice = input("Enter the number of the suspect you accuse: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(SUSPECTS):
        accused_suspect = SUSPECTS[int(choice) - 1]
        
        if accused_suspect['is_guilty']:
            print_header("Case Closed!")
            print_slow(f"You correctly accused {accused_suspect['name']}! The 'gift' was a rare poison, and the 'inheritance' was the motive. Excellent work, Detective!")
        else:
            print_header("Case Cold!")
            print_slow(f"You accused {accused_suspect['name']}, but they were innocent! The real killer slipped away, never to be found. The case goes cold...")
        
        return True # Game is over
    else:
        print("Invalid choice. The suspect list remains unchanged.")
        time.sleep(2)
        return False # Game is not over


# --- MAIN GAME LOOP ---

def game():
    """The main function to run the game."""
    display_briefing()
    
    collected_evidence = []
    game_over = False

    while not game_over:
        display_status(collected_evidence)
        
        print("What will you do next, Detective?")
        print("1. Visit a Crime Scene")
        print("2. Make an Accusation")
        print("3. Quit")
        
        choice = input("Enter your choice (1-3): ").strip()

        if choice == '1':
            visit_scene(collected_evidence)
        elif choice == '2':
            game_over = make_accusation(collected_evidence)
        elif choice == '3':
            print("\nQuitting the investigation. The mystery remains unsolved...")
            game_over = True
        else:
            print("Invalid command, Detective. Please choose a valid action.")
            time.sleep(2)

    # Reset solved status for a new game
    for scene in CRIME_SCENES.values():
        scene['solved'] = False


if __name__ == "__main__":
    while True:
        game()
        play_again = input("\nPlay again? (yes/no): ").strip().lower()
        if play_again != 'yes':
            break
    print("Thanks for playing!")