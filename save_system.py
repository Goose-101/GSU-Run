import json
import os

# The name of the file where our high score will be saved locally.
# It acts mostly like a small text file storing a Python dictionary.
SAVE_FILE = "highscore.json"

def get_high_score():
    """Reads the highscore.json file and returns the highest score saved. Returns 0 if no file exists."""
    # Check if the file exists before trying to read it
    if not os.path.exists(SAVE_FILE):
        return 0
    
    # Try to open and read the score
    try:
        with open(SAVE_FILE, 'r') as f:
            data = json.load(f)
            # Retrieve 'highscore' from the dictionary, default to 0 if not found
            return data.get("highscore", 0)
    except:
        # If an error occurs (e.g. empty or corrupted file), return 0
        return 0

def save_high_score(score):
    """Saves the current score to the highscore.json file ONLY if it beats the existing high score."""
    # First, fetch whatever the current highest score is
    high_score = get_high_score()
    
    # Compare the current run to the all-time high score
    if score > high_score:
        try:
            # Open the file in 'write' ('w') mode to overwrite the old score
            with open(SAVE_FILE, 'w') as f:
                # Save it as a JSON format dictionary
                json.dump({"highscore": score}, f)
        except:
            # If saving fails for any reason, ignore it
            pass
