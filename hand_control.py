
import cv2
import mediapipe as mp
import pyautogui
import time
q
# NOVA SETTINGS
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05

screen_w, screen_h = pyautogui.size()

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Webcam not detected!")
    exit()

# Gesture variables
last_gesture = None
scroll_previous_y = None
last_action_time = 0

CLICK_DELAY = 0.5
SCROLL_THRESHOLD = 0.025

print("NOVA GESTURE CONTROL STARTED")
print("Press Q to quit.")

while True:

    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    gesture = "NO HAND"

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            lm = hand_landmarks.landmark

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            # Detect extended fingers
            fingers = []

            # Index, middle, ring, pinky
            for tip, pip in [(8, 6), (12, 10),
                             (16, 14), (20, 18)]:
                fingers.append(lm[tip].y < lm[pip].y)

            # Detect thumb
            handedness = results.multi_handedness[0].classification[0].label

            if handedness == "Right":
                thumb_open = lm[4].x < lm[3].x
            else:
                thumb_open = lm[4].x > lm[3].x

            finger_count = sum(fingers)

            # Palm position for scrolling
            palm_y = lm[9].y

            # GESTURE DETECTION

            if finger_count == 0:
                gesture = "FIST"

            elif finger_count == 1:
                gesture = "MOVE"

                x = int(lm[8].x * screen_w)
                y = int(lm[8].y * screen_h)

                x = max(0, min(screen_w - 1, x))
                y = max(0, min(screen_h - 1, y))

                pyautogui.moveTo(x, y)

            elif finger_count == 2:
                gesture = "LEFT CLICK"

            elif finger_count == 3:
                gesture = "RIGHT CLICK"

            elif finger_count == 4 and not thumb_open:
                gesture = "DOUBLE CLICK"

            elif finger_count == 4 and thumb_open:
                gesture = "SCROLL"

            # CLICK ACTIONS - once per gesture
            now = time.time()

            if gesture in ["LEFT CLICK", "RIGHT CLICK",
                           "DOUBLE CLICK"]:

                if (gesture != last_gesture and
                        now - last_action_time > CLICK_DELAY):

                    if gesture == "LEFT CLICK":
                        pyautogui.click()

                    elif gesture == "RIGHT CLICK":
                        pyautogui.rightClick()

                    elif gesture == "DOUBLE CLICK":
                        pyautogui.doubleClick()

                    last_action_time = now

            # SCROLL ACTION
            if gesture == "SCROLL":

                if scroll_previous_y is not None:

                    movement = scroll_previous_y - palm_y

                    if abs(movement) > SCROLL_THRESHOLD:

                        if movement > 0:
                            pyautogui.scroll(2)
                        else:
                            pyautogui.scroll(-2)

                scroll_previous_y = palm_y

            else:
                scroll_previous_y = None

            last_gesture = gesture

    else:
        last_gesture = None
        scroll_previous_y = None

    # Display NOVA status
    cv2.putText(
        frame,
        "NOVA: " + gesture,
        (20, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("NOVA - Gesture Mouse Control", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
hands.close()
cv2.destroyAllWindows()

print("NOVA STOPPED")
