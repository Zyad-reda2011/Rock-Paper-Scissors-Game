# Rock-Paper-Scissors Game

A computer vision game where you play Rock-Paper-Scissors against the computer
using only your hand in front of a webcam. No keyboard moves needed: your
gesture is detected in real time.

## Features
- Real-time hand tracking with OpenCV and cvzone (MediaPipe)
- Gesture recognition for rock, paper and scissors
- 3-second countdown, with the move decided by a majority vote over the last
  frames, so one blurry frame can't ruin a round
- Random computer move shown as an image on a custom background
- Live scoreboard and a colored result banner (win / lose / draw)

## How to play
1. Run `python main.py`
2. Press **S** to start a round
3. Show your gesture before the countdown ends:
   - ✊ Rock: closed fist
   - ✌️ Scissors: index and middle fingers up
   - ✋ Paper: open hand
4. See the result and score. Press **S** to play again, **Q** to quit.

## Installation
```bash
pip install opencv-python cvzone mediapipe
```

## Project structure

Rock_Paper_Scissors/
│
├── 📓 Rock_Paper_Scissors.ipynb       # Jupyter Notebook
├── 📄 Rock_Paper_Scissors_report.pdf  # Project Documentation
├── 📖 README.md                       # Project Overview
│
├── 📂 assets/                         # Images and Visual Resources
│   ├── background_image.png
│   ├── rock-paper-scissors-game.jpg
│   ├── 1.png                          # Paper
│   ├── 2.png                          # Rock
│   └── 3.png                          # Scissors
│
├── 📂 Drafts/                         # Development Versions
│   ├── main.py
│   ├── main_2.py
│   └── main_3.py
│
├── 📂 Team/                           # Team Information
│   └── team_members.txt
│
└── 📂 py/                             # Python Implementation
    └── Rock_Paper_Scissors.py
