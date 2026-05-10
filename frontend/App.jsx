import { useVideoStream } from "./hooks/useVideoStream";
import VideoDisplay from "./components/VideoDisplay";
import ROIDataTable from "./components/ROIDataTable";
import StatusBar from "./components/StatusBar";

export default function App() {
  const {
    isStreaming,
    sessionId,
    connectionStatus,
    frameCount,
    latestRoi,
    processedFrame,
    camError,
    startStream,
    stopStream,
    videoRef,
  } = useVideoStream();

  return (
    <div className="app">
      {/* Header */}
      <header className="app-header">
        <div className="header-left">
          <div className="logo-mark">▣</div>
          <div>
            <div className="app-title">FACE DETECTION SYSTEM</div>
            <div className="app-subtitle">MediaPipe · WebSocket · PostgreSQL</div>
          </div>
        </div>
        <div className="header-controls">
          {!isStreaming ? (
            <button className="btn btn-start" onClick={startStream}>
              ▶ START STREAM
            </button>
          ) : (
            <button className="btn btn-stop" onClick={stopStream}>
              ■ STOP STREAM
            </button>
          )}
        </div>
      </header>

      {/* Status bar */}
      <StatusBar
        sessionId={sessionId}
        connectionStatus={connectionStatus}
        frameCount={frameCount}
        latestRoi={latestRoi}
      />

      {/* Main content */}
      <main className="app-main">
        <VideoDisplay
          videoRef={videoRef}
          processedFrame={processedFrame}
          latestRoi={latestRoi}
          isStreaming={isStreaming}
          camError={camError}
        />

        <ROIDataTable sessionId={sessionId} />
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <span>Session: <span className="mono">{sessionId}</span></span>
        <span>·</span>
        <a href="/health" target="_blank" rel="noreferrer">/health</a>
        <span>·</span>
        <a href={`http://${window.location.hostname}:8000/docs`} target="_blank" rel="noreferrer">API Docs</a>
      </footer>
    </div>
  );
}
