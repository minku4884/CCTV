// CameraPanel.jsx
import React, { useEffect, useRef, useState } from "react";
import styled from "styled-components";     
// ========================= 컴포넌트 =========================
const FALL_LEVEL = {
  NORMAL: "NORMAL",
  WARNING: "WARNING",
};

function CameraPanel() {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const intervalRef = useRef(null);

  const [isOn, setIsOn] = useState(false);
  const [error, setError] = useState("");
  const [fallState, setFallState] = useState(FALL_LEVEL.NORMAL);
  const [score, setScore] = useState(0);

  const startCamera = async () => {
    setError("");
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: false,
      });

      streamRef.current = mediaStream;

      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
        await videoRef.current.play();
      }

      setIsOn(true);
      startSendingFrames();
    } catch {
      setError("카메라 접근 실패. 브라우저 권한을 확인해주세요.");
      setIsOn(false);
    }
  };

  const stopCamera = () => {
    if (intervalRef.current) clearInterval(intervalRef.current);

    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }

    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }

    setIsOn(false);
    setFallState(FALL_LEVEL.NORMAL);
  };

  const startSendingFrames = () => {
    intervalRef.current = setInterval(() => {
      if (!videoRef.current) return;

      const canvas = document.createElement("canvas");
      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;

      const ctx = canvas.getContext("2d");
      ctx.drawImage(videoRef.current, 0, 0);

      canvas.toBlob(async (blob) => {
        if (!blob) return;

        const formData = new FormData();
        formData.append("file", blob, "frame.jpg");
        console.log(formData)
        try {
          const res = await fetch("http://localhost:8000/api/fall-detect", {
            method: "POST",
            body: formData,
          });
          const data = await res.json();

          setScore(data.score ?? 0);

          setFallState(data.fall ? FALL_LEVEL.WARNING : FALL_LEVEL.NORMAL);
        } catch (e) {
          console.error(e);
        }
      }, "image/jpeg");
    }, 500);
  };

  useEffect(() => {
    return () => stopCamera();
  }, []);

  const statusColor =
    fallState === FALL_LEVEL.WARNING ? "#f97373" : "#22c55e";

  return (
    <Panel>
      <HeaderRow>
        <TitleGroup>
          <h2>실시간 카메라</h2>
          <p>웹캠으로 낙상 여부 분석</p>
        </TitleGroup>
        <ToggleButton onClick={isOn ? stopCamera : startCamera} $on={isOn}>
          {isOn ? "카메라 끄기" : "카메라 연결"}
        </ToggleButton>
      </HeaderRow>

      <StatusBox>
        <span>낙상 상태</span>
        <StatusBadge $color={statusColor}>
          {fallState === FALL_LEVEL.WARNING ? "낙상 의심" : "정상"} (score:{" "}
          {score.toFixed(2)})
        </StatusBadge>
      </StatusBox>

      <VideoContainer>
        <VideoElement ref={videoRef} autoPlay playsInline muted />
        {!isOn && <OverlayText>"카메라 연결"을 눌러주세요</OverlayText>}
      </VideoContainer>

      {error && <ErrorText>{error}</ErrorText>}
    </Panel>
  );
}

export default CameraPanel;
const Panel = styled.div`
  width: 520px;
  border-radius: 16px;
  padding: 16px;
  background: #020617;
  border: 1px solid #1f2933;
  display: flex;
  flex-direction: column;
  gap: 12px;
`;

const HeaderRow = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
`;

const TitleGroup = styled.div`
  h2 {
    margin: 0;
    font-size: 18px;
  }
  p {
    margin: 0;
    font-size: 12px;
    color: #9ca3af;
  }
`;

const ToggleButton = styled.button`
  padding: 8px 16px;
  border-radius: 999px;
  border: none;
  cursor: pointer;
  font-weight: 600;
  font-size: 13px;
  background-color: ${({ $on }) => ($on ? "#ef4444" : "#4f46e5")};
  color: #fff;
`;

const StatusBox = styled.div`
  border-radius: 999px;
  padding: 6px 12px;
  background: #020617;
  border: 1px solid #1f2937;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
`;

const StatusBadge = styled.span`
  padding: 4px 10px;
  border-radius: 999px;
  background: #020617;
  border: 1px solid ${({ $color }) => $color};
  color: ${({ $color }) => $color};
  font-weight: 600;
`;

const VideoContainer = styled.div`
  position: relative;
  width: 100%;
  aspect-ratio: 16 / 9;
  background-color: #000;
  border-radius: 12px;
  overflow: hidden;
`;

const VideoElement = styled.video`
  width: 100%;
  height: 100%;
  object-fit: cover;
`;

const OverlayText = styled.span`
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  font-size: 13px;
`;

const ErrorText = styled.p`
  margin-top: 4px;
  font-size: 12px;
  color: #f97373;
`;