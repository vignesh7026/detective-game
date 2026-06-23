from flask import Flask, render_template, request, session, redirect, url_for
import random
import copy

# --- GAME DATA ---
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

CRIME_SCENES = {
    "The Study": {'jumbled': 'TIFG', 'unscrambled': 'GIFT', 'solved': False, 'is_key': True},
    "The Conservatory": {'jumbled': 'MOPRIES', 'unscrambled': 'PROMISE', 'solved': False, 'is_key': False},
    "The Ballroom": {'jumbled': 'KNULFFIC', 'unscrambled': 'CUFFLINK', 'solved': False, 'is_key': False},
    "The Library": {'jumbled': 'CENIRHATEIN', 'unscrambled': 'INHERITANCE', 'solved': False, 'is_key': True}
}

KEY_EVIDENCE_TO_WIN = [
    details['unscrambled'] for scene, details in CRIME_SCENES.items() if details['is_key']
]

# --- FLASK APPLICATION ---
app = Flask(__name__)
app.secret_key = 'a-very-secret-key-that-should-be-randomly-generated' # Required for session management

@app.route('/')
def home():
    """Initializes the game state and displays the briefing."""
    # Reset game state in the session for a new game
    session.clear()
    session['collected_evidence'] = []
    session['crime_scenes'] = copy.deepcopy(CRIME_SCENES)
    session['game_message'] = "You are Detective Miles Corbin. The esteemed Lord Harrington has been found murdered in his study. The scene is cold, but the air is thick with secrets. Your mission is to visit the crime scenes, decode the jumbled words left as clues, and uncover the truth. Collect the evidence, review the suspects, and make your accusation. Be careful, a wrong move could let a killer walk free."
    session['game_over'] = False
    return render_template('index.html', page='briefing')

@app.route('/game', methods=['GET', 'POST'])
def game():
    """Main game loop and status page."""
    # Don't redirect if game is over - show the final status instead

    # Handle form submissions (user actions)
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'start':  # Added handling for 'start' action from briefing
            # Clear any previous game message when starting
            if 'game_message' in session:
                del session['game_message']
        elif action == 'visit_scene':
            return redirect(url_for('visit_scene_page'))
        elif action == 'make_accusation':
            return redirect(url_for('make_accusation_page'))
        elif action == 'quit':
            session['game_message'] = "Quitting the investigation. The mystery remains unsolved..."
            session['game_over'] = True
            return render_template('index.html', 
                page='status', 
                game_message=session['game_message'], 
                game_over=True,
                crime_scenes=session['crime_scenes'], 
                collected_evidence=session['collected_evidence'],
                suspects=SUSPECTS
            )
            
    # Display the current status
    return render_template('index.html', 
        page='status', 
        crime_scenes=session['crime_scenes'], 
        collected_evidence=session['collected_evidence'],
        suspects=SUSPECTS
    )

@app.route('/visit', methods=['GET', 'POST'])
def visit_scene_page():
    """Page for selecting and solving a puzzle."""
    if session.get('game_over'):
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        # Handle multiple scenes in one form - find which one was submitted
        submitted_scene = None
        user_guess = None
        
        for scene_name in session['crime_scenes'].keys():
            if request.form.get(f'guess_{scene_name}'):
                submitted_scene = scene_name
                user_guess = request.form.get(f'guess_{scene_name}').strip().upper()
                break
        
        if submitted_scene and user_guess:
            scene_data = session['crime_scenes'].get(submitted_scene)
            if scene_data and user_guess == scene_data['unscrambled']:
                session['collected_evidence'].append(scene_data['unscrambled'])
                session['crime_scenes'][submitted_scene]['solved'] = True
                session['game_message'] = f"Correct! You've found evidence: {scene_data['unscrambled']}"
            else:
                session['game_message'] = "That doesn't seem right. The clue remains a mystery for now."
        else:
            session['game_message'] = "Please enter a guess for one of the scenes."
            
        return redirect(url_for('game'))

    # Display list of unsolved scenes
    unsolved_scenes = {name: details for name, details in session['crime_scenes'].items() if not details['solved']}
    if not unsolved_scenes:
        session['game_message'] = "You have already investigated all crime scenes."
        return redirect(url_for('game'))

    return render_template('index.html', page='visit', unsolved_scenes=unsolved_scenes)

@app.route('/accuse', methods=['GET', 'POST'])
def make_accusation_page():
    """Page for making an accusation."""
    if session.get('game_over'):
        return redirect(url_for('home'))

    has_all_key_evidence = all(key in session['collected_evidence'] for key in KEY_EVIDENCE_TO_WIN)

    if not has_all_key_evidence:
        session['game_message'] = "You don't have enough key evidence to make a solid accusation yet. Keep investigating."
        return redirect(url_for('game'))
        
    if request.method == 'POST':
        accused_index = int(request.form.get('suspect_index'))
        accused_suspect = SUSPECTS[accused_index]
        
        if accused_suspect['is_guilty']:
            session['game_message'] = f"Case Closed! You correctly accused {accused_suspect['name']}! The 'gift' was a rare poison, and the 'inheritance' was the motive. Excellent work, Detective!"
        else:
            session['game_message'] = f"Case Cold! You accused {accused_suspect['name']}, but they were innocent! The real killer slipped away, never to be found. The case goes cold..."
            
        session['game_over'] = True
        return redirect(url_for('game'))

    return render_template('index.html', page='accuse', suspects=SUSPECTS)

if __name__ == '__main__':
    app.run(debug=True)