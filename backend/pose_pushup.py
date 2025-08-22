import cv2
import mediapipe as mp
import numpy as np
import PoseModule as pm

def pushup():
    cap = cv2.VideoCapture(0)
    detector = pm.poseDetector()
    count = 0
    direction = 0
    form = 0
    feedback = "LOWER YOUR WAIST"

    try:
        with detector.pose:
            while True:
                ret, img = cap.read()  # 640 x 480
                if not ret or img is None:
                    break

                img = detector.findPose(img, False)
                lmList = detector.findPosition(img, False)
                if len(lmList) != 0:
                    elbow = detector.findAngle(img, 11, 13, 15)
                    shoulder = detector.findAngle(img, 13, 11, 23)
                    hip = detector.findAngle(img, 11, 23, 25)

                    per = np.interp(elbow, (90, 160), (0, 100))
                    bar = np.interp(elbow, (90, 160), (380, 50))

                    if elbow > 160 and shoulder > 40 and hip > 160:
                        form = 1

                    if form == 1:
                        if per == 0:
                            if elbow <= 90 and hip > 160:
                                feedback = "UP"
                                if direction == 0:
                                    count += 0.5
                                    direction = 1
                            else:
                                feedback = "LOWER YOUR WAIST"

                        if per == 100:
                            if elbow > 160 and shoulder > 40 and hip > 160:
                                feedback = "DOWN"
                                if direction == 1:
                                    count += 0.5
                                    direction = 0
                            else:
                                feedback = "LOWER YOUR WAIST"
                else:
                    feedback = "NO PERSON DETECTED"

                h, w = img.shape[:2]
                bar_x1, bar_x2 = max(w - 60, 0), max(w - 40, 20)
                bar_bottom = min(380, h - 10)
                bar_top = int(np.clip(bar, 0, bar_bottom)) if 'bar' in locals() else 50

                if form == 1:
                    cv2.rectangle(img, (bar_x1, 50), (bar_x2, bar_bottom), (0, 255, 0), 3)
                    cv2.rectangle(img, (bar_x1, bar_top), (bar_x2, bar_bottom), (0, 255, 0), cv2.FILLED)
                    cv2.putText(img, f'{int(per)}%', (max(w - 200, 10), min(230, h - 30)),
                                cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 0), 2)

                counter_top = max(h - 100, 0)
                cv2.rectangle(img, (0, counter_top), (100, h), (0, 255, 0), cv2.FILLED)
                cv2.putText(img, str(int(count)), (25, min(h - 25, counter_top + 75)),
                            cv2.FONT_HERSHEY_PLAIN, 5, (255, 0, 0), 5)

                cv2.putText(img, feedback, (500, 40), cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 0), 2)

                ok, jpeg = cv2.imencode('.jpg', img)
                if not ok:
                    continue
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n\r\n')
    finally:
        cap.release()
        cv2.destroyAllWindows()

def pushup_video(video_path, target_count=10):
    cap = cv2.VideoCapture(video_path)
    detector = pm.poseDetector()
    count = 0
    direction = 0
    form = 0
    feedback = "GO DOWN"
    countdown = target_count

    try:
        with detector.pose:
            while True:
                ret, img = cap.read()
                if not ret or img is None:
                    break

                # Resize frame to 640x480 for consistent processing
                img = cv2.resize(img, (640, 480))

                img = detector.findPose(img, False)
                lmList = detector.findPosition(img, False)

                if len(lmList) != 0:
                    elbow = detector.findAngle(img, 11, 13, 15)
                    shoulder = detector.findAngle(img, 13, 11, 23)
                    hip = detector.findAngle(img, 11, 23, 25)

                    per = np.interp(elbow, (90, 160), (100, 0))
                    bar = np.interp(elbow, (90, 160), (50, 380))

                    if shoulder < 40 and hip < 40:
                        form = 1

                    if form == 1:
                        if per == 0:
                            if elbow > 160 and shoulder < 40 and hip < 40:
                                feedback = "UP"
                                if direction == 0:
                                    count += 0.5
                                    direction = 1
                                    # Update countdown when exercise is performed correctly
                                    countdown = max(0, target_count - int(count))
                            else:
                                feedback = "GO DOWN"

                        if per == 100:
                            if elbow < 90 and shoulder < 40 and hip < 40:
                                feedback = "DOWN"
                                if direction == 1:
                                    count += 0.5
                                    direction = 0
                                    # Update countdown when exercise is performed correctly
                                    countdown = max(0, target_count - int(count))
                            else:
                                feedback = "GO DOWN"
                else:
                    feedback = "NO PERSON DETECTED"

                # Draw progress bar
                h, w = img.shape[:2]
                bar_x1, bar_x2 = max(w - 60, 0), max(w - 40, 20)
                bar_bottom = min(380, h - 10)
                bar_top = int(np.clip(bar, 0, bar_bottom)) if 'bar' in locals() else 50

                if form == 1:
                    cv2.rectangle(img, (bar_x1, 50), (bar_x2, bar_bottom), (0, 255, 0), 3)
                    cv2.rectangle(img, (bar_x1, bar_top), (bar_x2, bar_bottom), (0, 255, 0), cv2.FILLED)
                    cv2.putText(img, f'{int(per)}%', (max(w - 200, 10), min(230, h - 30)),
                                cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 0), 2)

                # Draw exercise count
                counter_top = max(h - 100, 0)
                cv2.rectangle(img, (0, counter_top), (150, h), (0, 255, 0), cv2.FILLED)
                cv2.putText(img, f"Pushup: {int(count)}",
                            (10, min(h - 25, counter_top + 75)),
                            cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)

                # Draw countdown timer
                countdown_top = max(h - 150, 0)
                cv2.rectangle(img, (w - 200, countdown_top), (w, countdown_top + 50), (0, 0, 255), cv2.FILLED)
                cv2.putText(img, f"Remaining: {countdown}",
                            (w - 190, countdown_top + 35),
                            cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255), 2)

                # Draw target count
                cv2.putText(img, f"Target: {target_count}",
                            (w - 190, countdown_top + 15),
                            cv2.FONT_HERSHEY_PLAIN, 1, (255, 255, 255), 1)

                # Draw feedback
                cv2.putText(img, feedback, (500, 40),
                            cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 0), 2)

                # Check if target reached
                if countdown <= 0:
                    cv2.putText(img, "EXERCISE COMPLETE!", (w//2 - 150, h//2),
                                cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)

                ok, jpeg = cv2.imencode('.jpg', img)
                if not ok:
                    continue
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n\r\n')
    finally:
        cap.release()
        cv2.destroyAllWindows()