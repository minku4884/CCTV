import cv2
import os
import sys

video_path = sys.argv[1]
output_dir = sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 5  # 몇 프레임마다 저장할지

os.makedirs(output_dir, exist_ok=True)

cap = cv2.VideoCapture(video_path)
count = 0
saved = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    if count % step == 0:
        cv2.imwrite(f"{output_dir}/frame_{count}.jpg", frame)
        saved += 1

    count += 1

print(f"총 {saved}장 저장 완료")
cap.release()
