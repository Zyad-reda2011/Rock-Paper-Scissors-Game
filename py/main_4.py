import random
import time
from collections import Counter, deque

import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector

# ---------------- Config ----------------
BG_PATH = "assets/background_image.png"
CAM_W, CAM_H = 640, 480
COUNTDOWN = 3  # seconds

# Camera box on the background image
X1, Y1, X2, Y2 = 783, 225, 1215, 644
BOX_W, BOX_H = X2 - X1, Y2 - Y1
CPU_POS = (100, 226)

PAPER, ROCK, SCISSORS = 1, 2, 3  # matches assets/1.png = paper, 2.png = rock, 3.png = scissors
BEATS = {ROCK: SCISSORS, PAPER: ROCK, SCISSORS: PAPER}  # key beats value

# Thumb is ignored (fingers[1:]) because thumb detection is the least reliable
GESTURES = {
    (0, 0, 0, 0): ROCK,
    (1, 1, 0, 0): SCISSORS,
    (1, 1, 1, 1): PAPER,
}

IDLE, COUNTING, RESULT = "idle", "counting", "result"


def crop_to_ratio(frame, ratio):
    """Center-crop a frame to the given width/height ratio."""
    h, w = frame.shape[:2]
    if w / h > ratio:  # too wide -> crop width
        new_w = int(h * ratio)
        x = (w - new_w) // 2
        return frame[:, x:x + new_w]
    new_h = int(w / ratio)  # too tall -> crop height (original used * instead of /)
    y = (h - new_h) // 2
    return frame[y:y + new_h, :]


def read_gesture(detector, hands):
    """Return ROCK / PAPER / SCISSORS, or None if no hand / unknown gesture."""
    if not hands:
        return None
    fingers = tuple(detector.fingersUp(hands[0])[1:])
    return GESTURES.get(fingers)


def decide(player, cpu):
    if player == cpu:
        return "Draw"
    return "You win!" if BEATS[player] == cpu else "CPU wins"


def put(img, text, pos, scale=3, color=(0, 0, 0)):
    cv2.putText(img, text, pos, cv2.FONT_HERSHEY_PLAIN, scale, color, 3)


# Banner colors (BGR)
COLORS = {
    "You win!": (60, 170, 60),
    "CPU wins": (50, 50, 200),
    "Draw": (0, 140, 255),
    "No valid gesture - try again": (0, 140, 255),
    "info": (70, 70, 70),
}


def draw_message(img, text, center, color):
    """Draw centered text on a semi-transparent rounded-look box with a white border."""
    font = cv2.FONT_HERSHEY_DUPLEX
    scale, thick, pad = 1.2, 2, 18
    (tw, th), base = cv2.getTextSize(text, font, scale, thick)
    cx, cy = center
    x1, y1 = cx - tw // 2 - pad, cy - th - pad
    x2, y2 = cx + tw // 2 + pad, cy + base + pad

    overlay = img.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
    cv2.addWeighted(overlay, 0.8, img, 0.2, 0, img)
    cv2.rectangle(img, (x1, y1), (x2, y2), (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, text, (cx - tw // 2, cy), font, scale,
                (255, 255, 255), thick, cv2.LINE_AA)


def main():
    bg_template = cv2.imread(BG_PATH)
    if bg_template is None:
        raise FileNotFoundError(f"Could not load {BG_PATH}")

    cpu_images = {}
    for move in (ROCK, PAPER, SCISSORS):
        img = cv2.imread(f"assets/{move}.png", cv2.IMREAD_UNCHANGED)
        if img is None:
            raise FileNotFoundError(f"Could not load assets/{move}.png")
        cpu_images[move] = img

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
    if not cap.isOpened():
        raise SystemError("Couldn't open the camera.")

    detector = HandDetector(maxHands=1, detectionCon=0.8)
    ratio = BOX_W / BOX_H

    state = IDLE
    start_time = 0.0
    recent = deque(maxlen=10)  # last gestures seen -> majority vote, not a single frame
    scores = [0, 0]  # [player, cpu]
    cpu_move = None
    message = "Press S to start"

    while True:
        ok, frame = cap.read()
        if not ok:
            raise SystemError("Couldn't take a capture.")

        frame = cv2.flip(frame, 1)
        frame = crop_to_ratio(frame, ratio)
        frame = cv2.resize(frame, (BOX_W, BOX_H))

        # We already mirrored the frame, so tell cvzone not to flip handedness again
        hands, frame = detector.findHands(frame, flipType=False)

        bg = bg_template.copy()  # no disk read every frame

        if state == COUNTING:
            elapsed = time.time() - start_time
            recent.append(read_gesture(detector, hands))
            remaining = COUNTDOWN - int(elapsed)
            put(bg, str(max(remaining, 1)), (623, 410))

            if elapsed >= COUNTDOWN:
                votes = Counter(g for g in recent if g is not None)
                player = votes.most_common(1)[0][0] if votes else None
                cpu_move = random.choice((ROCK, PAPER, SCISSORS))

                if player is None:
                    message = "No valid gesture - try again"
                else:
                    message = decide(player, cpu_move)
                    if message == "You win!":
                        scores[0] += 1
                    elif message == "CPU wins":
                        scores[1] += 1
                state = RESULT

        if state == RESULT and cpu_move is not None:
            bg = cvzone.overlayPNG(bg, cpu_images[cpu_move], CPU_POS)

        put(bg, str(scores[0]), (1166, 202))
        put(bg, str(scores[1]), (435, 202))
        if state != COUNTING:
            draw_message(bg, message,
                         (bg.shape[1] // 2, bg.shape[0] - 70),
                         COLORS.get(message, COLORS["info"]))

        bg[Y1:Y2, X1:X2] = frame
        cv2.imshow("Rock Paper Scissors", bg)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("s") and state != COUNTING:
            state = COUNTING
            start_time = time.time()
            recent.clear()
            cpu_move = None

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
