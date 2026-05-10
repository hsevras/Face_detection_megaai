export default function StatusBar({ sessionId, connectionStatus, frameCount, latestRoi }) {
  const statusColor = {
    open: "#00ff00",
    connecting: "#ffcc00",
    closed: "#666",
    error: "#ff4444",
  }[connectionStatus] ?? "#666";

  return (
    <div className="status-bar">
      <div className="status-item">
        <span className="status-label">SESSION</span>
        <span className="status-value mono">{sessionId.slice(0, 8)}…</span>
      </div>
      <div className="status-item">
        <span className="status-label">WS</span>
        <span className="status-dot" style={{ background: statusColor }} />
        <span className="status-value" style={{ color: statusColor }}>
          {connectionStatus.toUpperCase()}
        </span>
      </div>
      <div className="status-item">
        <span className="status-label">FRAMES</span>
        <span className="status-value mono">{frameCount}</span>
      </div>
      <div className="status-item">
        <span className="status-label">FACE</span>
        <span className="status-value" style={{ color: latestRoi ? "#00ff00" : "#555" }}>
          {latestRoi ? `DETECTED (${(latestRoi.confidence * 100).toFixed(1)}%)` : "NONE"}
        </span>
      </div>
    </div>
  );
}
