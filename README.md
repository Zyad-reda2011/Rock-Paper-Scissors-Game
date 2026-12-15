# Rock-Paper-Scissors Game

A computer vision game where you play Rock-Paper-Scissors against the computer using only your hand in front of a webcam. No keyboard moves are needed—your gesture is detected in real time.

## Features

- Real-time hand tracking with **OpenCV** and **cvzone (MediaPipe)**.
- Gesture recognition for rock, paper, and scissors.
- A 3-second countdown, with the final move selected by a majority vote across recent frames so that one blurry frame does not ruin a round.
- A random computer move displayed using an image on a custom background.
- A live scoreboard and a colored result banner showing win, lose, or draw.

## 🎮 How to Play

1. Run the Python game:

   ```bash
   python py/Rock_Paper_Scissors.py
   ```

2. Press **S** to start a round.
3. Show your gesture before the countdown ends:
   - ✊ **Rock:** Closed fist.
   - ✌️ **Scissors:** Index and middle fingers up.
   - ✋ **Paper:** Open hand.
4. See the result and updated score.
5. Press **S** to play another round or **Q** to quit.

## ⚙️ Installation

Make sure Python is installed, then install the required packages:

```bash
pip install opencv-python cvzone mediapipe
```

## 📁 Project Structure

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
│   ├── 1.png                         # Paper
│   ├── 2.png                         # Rock
│   └── 3.png                         # Scissors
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
    └── Rock_Paper_Scissors.py
```
