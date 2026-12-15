import random
import time
import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector


capture = cv2.VideoCapture(0)

capture.set(3,640)
capture.set(4,480)
detector = HandDetector(maxHands=1)
timer = 0
stateResult = False
startState = False
scores = [0,0]

rock_gesture = [0,0,0,0,0]
scissors_gesture = [0,1,1,0,0]
paper_gesture = [1,1,1,1,1]


y1,y2 = 225,644
x1,x2 = 783,1215
target_box_h = y2-y1
target_box_w = x2-x1

while True:
    imgBackGround = cv2.imread('assets/background_image.png')
    ok , frame = capture.read()
    if not ok:
        raise SystemError("Couldn't take a capture.")
    frame = cv2.flip(frame,1)
    # Resizing and Cropping The Frameq
    
    h,w = frame.shape[:2]
    target_box_ratio = target_box_w / target_box_h
    new_w = int(h * target_box_ratio)
    if new_w <= w:
        x_start = (w - new_w) // 2
        frame = frame[:,x_start:x_start+new_w]
    else:
        new_h = int(w * target_box_ratio)
        y_start = (h - new_h ) // 2
        frame = frame[y_start:y_start+new_h,:]

    frameScaled = cv2.resize(frame,(target_box_w,target_box_h))

    # Find and Tracking the Hand
    hands , img = detector.findHands(frameScaled)
    
    if startState:
        if stateResult is False:
            timer = time.time() - initialTime
            cv2.putText(imgBackGround,str(int(timer)),(623,410),cv2.FONT_HERSHEY_PLAIN,3,(0,0,0),3)

            if timer > 3:
                stateResult = True
                timer = 0
                randomNumber = random.randint(1,3)
                imgCPU = cv2.imread(f'assets/{randomNumber}.png',cv2.IMREAD_UNCHANGED)
                if hands:
                    hand = hands[0]
                    fingers = detector.fingersUp(hand)
                    print(fingers)
                    if fingers == rock_gesture:
                        player_move = rock_gesture
                    elif fingers == scissors_gesture:
                        player_move = scissors_gesture
                    elif fingers == paper_gesture:
                        player_move = paper_gesture
                    else:
                        player_move = "INVALID"
                    # Player Wins
                    if (player_move == rock_gesture and randomNumber == 3) or (player_move == scissors_gesture and randomNumber == 1) or (player_move == paper_gesture and randomNumber == 2):
                        scores[0] += 1
                    # AI Wins
                    elif (player_move == scissors_gesture and randomNumber == 2) or (player_move == paper_gesture and randomNumber == 3) or (player_move == rock_gesture and randomNumber == 1):
                        scores[1] += 1
        if stateResult:
            imgBackGround = cvzone.overlayPNG(imgBackGround,imgCPU,(100,226))
        cv2.putText(imgBackGround,str(scores[0]),(1166, 202),cv2.FONT_HERSHEY_PLAIN,3,(0,0,0),3)
        cv2.putText(imgBackGround,str(scores[1]),(435, 202),cv2.FONT_HERSHEY_PLAIN,3,(0,0,0),3)
    imgBackGround[y1:y2,x1:x2] = frameScaled
    cv2.imshow("Background ",imgBackGround)

    key = cv2.waitKey(1) & 0xFF
    
    if key == ord('q'):
        break
    if key == ord('s'):
        startState = True
        initialTime = time.time()
        stateResult = False

capture.release()
cv2.destroyAllWindows()