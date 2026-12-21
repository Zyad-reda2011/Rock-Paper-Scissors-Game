import random
import time
from collections import Counter, deque

import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector

# ---------------- Config ----------------
BG_PATH = "assets/background_image.png"
CAM_W, CAM_H = 640, 480
COUNTDOWN = 3

X1, Y1, X2, Y2 = 783, 225, 1215, 644
BOX_W, BOX_H = X2 - X1, Y2 - Y1
CPU_POS = (100, 260)
MOVE_IMAGE_SIZE = (360, 360)

PAPER, ROCK, SCISSORS, LIZARD, SPOCK = range(1, 6)
MOVES = (ROCK, PAPER, SCISSORS, LIZARD, SPOCK)
MOVE_NAMES = {
    ROCK: "Rock",
    PAPER: "Paper",
    SCISSORS: "Scissors",
    LIZARD: "Lizard",
    SPOCK: "Spock",
}
BEATS = {
    ROCK: {SCISSORS, LIZARD},
    PAPER: {ROCK, SPOCK},
    SCISSORS: {PAPER, LIZARD},
    LIZARD: {PAPER, SPOCK},
    SPOCK: {ROCK, SCISSORS},
}

# Keys use cvzone's (thumb, index, middle, ring, pinky) finger order.
GESTURES = {
    (0, 0, 0, 0, 0): ROCK,
    (1, 0, 0, 0, 0): ROCK,
    (0, 1, 1, 0, 0): SCISSORS,
    (1, 1, 1, 0, 0): SCISSORS,
    (1, 1, 1, 1, 1): PAPER,
    (0, 1, 0, 0, 1): LIZARD,
    (1, 1, 0, 0, 1): LIZARD,
    (0, 1, 1, 1, 1): SPOCK,
}

IDLE, COUNTING, RESULT = "idle", "counting", "result"
CLASSIC, HARD, TWO_PLAYER = "classic", "hard", "two-player"
MODE_NAMES = {CLASSIC: "Classic CPU", HARD: "Hard CPU", TWO_PLAYER: "2 Players"}


def crop_to_ratio(frame, ratio):
    """Center-crop a frame to the requested width/height ratio."""
    height, width = frame.shape[:2]
    if width / height > ratio:
        new_width = int(height * ratio)
        left = (width - new_width) // 2
        return frame[:, left:left + new_width]
    new_height = int(width / ratio)
    top = (height - new_height) // 2
    return frame[top:top + new_height, :]


def read_gesture(detector, hand):
    """Return a move number, or None for an unrecognized hand pose."""
    fingers = tuple(detector.fingersUp(hand))  # thumb, index, middle, ring, pinky
    return GESTURES.get(fingers)


def read_hands(detector, hands):
    """Map camera-left and camera-right hands to moves for two-player rounds."""
    moves = {}
    for hand in hands:
        side = "left" if hand["center"][0] < BOX_W // 2 else "right"
        moves[side] = read_gesture(detector, hand)
    return moves


def decide(player_move, opponent_move):
    if player_move == opponent_move:
        return "Draw"
    if opponent_move in BEATS[player_move]:
        return "Player 1 wins!"
    return "Player 2 wins!"


def majority_move(votes):
    valid_votes = [move for move in votes if move is not None]
    return Counter(valid_votes).most_common(1)[0][0] if valid_votes else None


def hard_cpu_move(player_history):
    if not player_history:
        return random.choice(MOVES)
    predicted_move = Counter(player_history).most_common(1)[0][0]
    counters = [move for move in MOVES if predicted_move in BEATS[move]]
    return random.choice(counters)


def put(img, text, pos, scale=3, color=(0, 0, 0)):
    cv2.putText(img, text, pos, cv2.FONT_HERSHEY_PLAIN, scale, color, 3)


def draw_move_label(img, text, center_x, y):
    font = cv2.FONT_HERSHEY_DUPLEX
    scale, thickness, padding = 0.75, 2, 10
    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, scale, thickness
    )
    x1 = center_x - text_width // 2 - padding
    y1 = y - text_height - padding
    x2 = center_x + text_width // 2 + padding
    y2 = y + baseline + padding
    cv2.rectangle(img, (x1, y1), (x2, y2), (25, 55, 40), -1)
    cv2.putText(img, text, (center_x - text_width // 2, y), font, scale,
                (255, 255, 255), thickness, cv2.LINE_AA)


def overlay_move_image(background, image, position):
    """Fit and draw a move image, supporting alpha, grayscale, and RGB assets."""
    if image.ndim == 2:
        color_image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        alpha = cv2.subtract(255, image)
        image = cv2.merge((*cv2.split(color_image), alpha))

    image_height, image_width = image.shape[:2]
    scale = min(
        MOVE_IMAGE_SIZE[0] / image_width,
        MOVE_IMAGE_SIZE[1] / image_height,
    )
    fitted_size = (int(image_width * scale), int(image_height * scale))
    fitted_image = cv2.resize(image, fitted_size, interpolation=cv2.INTER_AREA)
    x, y = position

    if fitted_image.ndim == 3 and fitted_image.shape[2] == 4:
        return cvzone.overlayPNG(background, fitted_image, (x, y))

    image_height, image_width = fitted_image.shape[:2]
    background[y:y + image_height, x:x + image_width] = fitted_image
    return background


COLORS = {
    "Player 1 wins!": (60, 170, 60),
    "Player 2 wins!": (50, 50, 200),
    "You win!": (60, 170, 60),
    "CPU wins": (50, 50, 200),
    "Draw": (0, 140, 255),
    "No valid gesture - try again": (0, 140, 255),
    "info": (70, 70, 70),
}


def draw_message(img, text, center, color):
    font = cv2.FONT_HERSHEY_DUPLEX
    scale, thickness, padding = 1.2, 2, 18
    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, scale, thickness
    )
    center_x, center_y = center
    x1 = center_x - text_width // 2 - padding
    y1 = center_y - text_height - padding
    x2 = center_x + text_width // 2 + padding
    y2 = center_y + baseline + padding

    overlay = img.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
    cv2.addWeighted(overlay, 0.8, img, 0.2, 0, img)
    cv2.rectangle(img, (x1, y1), (x2, y2), (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, text, (center_x - text_width // 2, center_y), font, scale,
                (255, 255, 255), thickness, cv2.LINE_AA)


def main():
    bg_template = cv2.imread(BG_PATH)
    if bg_template is None:
        raise FileNotFoundError(f"Could not load {BG_PATH}")

    move_image_paths = {
        PAPER: "assets/1.png",
        ROCK: "assets/2.png",
        SCISSORS: "assets/3.png",
        LIZARD: "assets/5.png",
        SPOCK: "assets/6.png",
    }
    move_images = {}
    for move, image_path in move_image_paths.items():
        image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        if image is None:
            raise FileNotFoundError(f"Could not load {image_path}")
        move_images[move] = image

    capture = cv2.VideoCapture(0)
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
    if not capture.isOpened():
        raise SystemError("Couldn't open the camera.")

    detector = HandDetector(maxHands=2, detectionCon=0.8)
    ratio = BOX_W / BOX_H
    state = IDLE
    mode = CLASSIC
    start_time = 0.0
    recent = deque(maxlen=10)
    scores = [0, 0]
    player_history = []
    opponent_moves = None
    message = "Press 1/2/3 to choose mode"

    while True:
        ok, frame = capture.read()
        if not ok:
            raise SystemError("Couldn't take a capture.")

        frame = cv2.flip(frame, 1)
        frame = crop_to_ratio(frame, ratio)
        frame = cv2.resize(frame, (BOX_W, BOX_H))
        hands, frame = detector.findHands(frame, flipType=False)
        camera_moves = read_hands(detector, hands)
        background = bg_template.copy()

        if state == COUNTING:
            elapsed = time.time() - start_time
            recent.append(camera_moves.copy())
            remaining = COUNTDOWN - int(elapsed)
            put(background, str(max(remaining, 1)), (623, 410))

            if elapsed >= COUNTDOWN:
                if mode == TWO_PLAYER:
                    player_one = majority_move(
                        [sample.get("left") for sample in recent]
                    )
                    player_two = majority_move(
                        [sample.get("right") for sample in recent]
                    )
                    if player_one is None or player_two is None:
                        message = "No valid gesture - try again"
                        opponent_moves = None
                    else:
                        opponent_moves = (player_one, player_two)
                        message = decide(player_one, player_two)
                        if message == "Player 1 wins!":
                            scores[0] += 1
                        elif message == "Player 2 wins!":
                            scores[1] += 1
                else:
                    player_move = majority_move(
                        [sample.get("left") or sample.get("right")
                         for sample in recent]
                    )
                    if player_move is None:
                        message = "No valid gesture - try again"
                        opponent_moves = None
                    else:
                        cpu_move = (
                            hard_cpu_move(player_history)
                            if mode == HARD else random.choice(MOVES)
                        )
                        opponent_moves = (cpu_move, player_move)
                        if cpu_move == player_move:
                            message = "Draw"
                        elif cpu_move in BEATS[player_move]:
                            message = "You win!"
                            scores[1] += 1
                        else:
                            message = "CPU wins"
                            scores[0] += 1
                        player_history.append(player_move)
                state = RESULT

        if state == RESULT and opponent_moves is not None:
            left_move = opponent_moves[0]
            background = overlay_move_image(
                background, move_images[left_move], CPU_POS
            )

        put(background, str(scores[0]), (435, 202))
        put(background, str(scores[1]), (1166, 202))
        if mode == TWO_PLAYER:
            header_color = (25, 55, 40)
            cv2.rectangle(background, (220, 163), (345, 212), header_color, -1)
            cv2.rectangle(background, (850, 163), (1040, 212), header_color, -1)
            put(background, "PLAYER 1", (223, 202), 2, (255, 255, 255))
            put(background, "PLAYER 2", (870, 202), 2, (255, 255, 255))
        put(background, MODE_NAMES[mode], (40, 690), 2, (40, 50, 40))
        if state != COUNTING:
            draw_message(
                background,
                message,
                (background.shape[1] // 2, background.shape[0] - 70),
                COLORS.get(message, COLORS["info"]),
            )
        background[Y1:Y2, X1:X2] = frame
        if state == RESULT and opponent_moves:
            if mode == TWO_PLAYER:
                left_label = f"P1: {MOVE_NAMES[opponent_moves[0]]}"
                right_label = f"P2: {MOVE_NAMES[opponent_moves[1]]}"
            else:
                left_label = f"CPU: {MOVE_NAMES[opponent_moves[0]]}"
                right_label = f"YOU: {MOVE_NAMES[opponent_moves[1]]}"
            draw_move_label(background, left_label, 280, 620)
            draw_move_label(background, right_label, 995, 620)
        cv2.imshow("Rock Paper Scissors - Extended", background)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if state != COUNTING and key in (ord("1"), ord("2"), ord("3")):
            mode = {ord("1"): CLASSIC, ord("2"): HARD, ord("3"): TWO_PLAYER}[key]
            state = IDLE
            opponent_moves = None
            message = "Press S to start"
        if key == ord("s") and state != COUNTING:
            state = COUNTING
            start_time = time.time()
            recent.clear()
            opponent_moves = None

    capture.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()