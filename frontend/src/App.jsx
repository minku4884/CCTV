// App.jsx
import React from "react";
import styled from "styled-components";
import CameraPanel from "./CameraPanel";

function App() {
  return (
    <Page>
      <Title>낙상 감지 대시보드</Title>
      <Layout>
        <CameraPanel />

        <RightBox>
          <h2 style={{ marginTop: 0 }}>상태 요약</h2>
          <p>여기에 상세 알람 / 그래프 / 로그 등을 넣으면 됨</p>
        </RightBox>
      </Layout>
    </Page>
  );
}

export default App;

const Page = styled.div`
  min-height: 100vh;
  background: #0f172a;
  padding: 24px;
  color: #e5e7eb;
  font-family: system-ui, sans-serif;
`;

const Title = styled.h1`
  margin-bottom: 16px;
`;

const Layout = styled.div`
  display: flex;
  gap: 24px;
`;

const RightBox = styled.div`
  flex: 1;
  border-radius: 16px;
  padding: 16px;
  background: #020617;
  border: 1px solid #1f2933;
`;
