# Rock-Paper-Scissors-Lizard-Spock Game
 
A computer vision game played with your hands in front of a webcam. Play against the computer or against a friend. Gestures are detected in real time, and the keyboard is only used to choose a mode, start a round and quit.
 
## Features
 
- Real-time tracking of up to two hands with **OpenCV** and **cvzone (MediaPipe)**.
- Five moves: Rock, Paper, Scissors, Lizard and Spock.
- Three game modes: Classic CPU, Hard CPU and 2 Players.
- A 3-second countdown, with each move chosen by a majority vote over the last 10 frames so that one blurry frame does not ruin a round.
- The opponent's move shown as an image on a custom background, with a text label for both sides.
- A live scoreboard and a colored result banner.
 
## Installation
 
Make sure Python 3 is installed, then install the required packages:
 
```bash
pip install opencv-python cvzone mediapipe
```
 
## How to Play
 
1. Run the game from the project root, so that the `assets/` folder can be found:
 
   ```bash
   python py/main.py
   ```
 
2. Choose a mode (Classic CPU is the default).
3. Press **S** to start a round.
4. Show your gesture and hold it until the countdown ends.
5. See the result, then press **S** to play again or **Q** to quit.
 
## Controls
 
| Key | Action |
| --- | --- |
| **1** | Classic CPU: the computer picks a random move |
| **2** | Hard CPU: the computer counters your most frequent move so far |
| **3** | 2 Players |
| **S** | Start a round |
| **Q** | Quit |
 
Mode keys and **S** are ignored during the countdown. Scores are kept when you switch modes.
 
## Gestures
 
Show your palm to the camera.
 
| Move | Gesture |
| --- | --- |
| **Rock** | Closed fist |
| **Paper** | Open hand, all five fingers raised |
| **Scissors** | Index and middle fingers raised |
| **Lizard** | Index and pinky fingers raised |
| **Spock** | Four fingers raised, thumb tucked in |
 
For Rock, Scissors and Lizard, the thumb may be up or down.
 
## Rules
 
| Move | Beats |
| --- | --- |
| Rock | Scissors, Lizard |
| Paper | Rock, Spock |
| Scissors | Paper, Lizard |
| Lizard | Paper, Spock |
| Spock | Rock, Scissors |
 
The same move on both sides is a draw.
 
## 2-Player Mode
 
Both players use the same camera. **Player 1** keeps one hand in the left half of the camera view and **Player 2** keeps one hand in the right half.
 
## Project Structure
 
```text
Rock_Paper_Scissors/
│
├── Rock_Paper_Scissors.ipynb        # Jupyter Notebook
├── Rock_Paper_Scissors_report.pdf   # Project documentation
├── README.md                        # Project overview and instructions
│
├── assets/                          # Images and visual resources
│   ├── background_image.png
│   ├── rock-paper-scissors-game.jpg
│   ├── 1.png                        # Paper
│   ├── 2.png                        # Rock
│   ├── 3.png                        # Scissors
│   ├── 5.png                        # Lizard
│   └── 6.png                        # Spock
│
├── Drafts/                          # Development versions
│   ├── main.py
│   ├── main_2.py
│   └── main_3.py
│
├── Team/                            # Team information
│   └── team_members.txt
│
└── py/                              # Python game implementation
    └── main.py
```
 
