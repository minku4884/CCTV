# backend/fall_model.py
import numpy as np
import cv2
from typing import Tuple

def simple_fall_heuristic(img: np.ndarray) -> Tuple[bool, float]:
    """
    진짜 모델 대신 대충 '사람이 눕는 것 같은 모양'을 흉내내는 더미 함수.
    지금은 그냥 전체 프레임 비율로만 판단 (실전용 아님).
    return: (is_fall, score)
    """
    h, w, _ = img.shape

    # 가로/세로 비율 기반 대충 판단 (그냥 예시)
    ratio = w / h

    # ratio가 크면(가로로 긴) '넘어진 것 같다'고 가정
    score = min(max((ratio - 1.0) / 1.0, 0.0), 1.0)  # 0~1 사이
    is_fall = score > 0.6

    return is_fall, float(score)
