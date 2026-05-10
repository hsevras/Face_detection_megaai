export default function StatusBar({
  sessionId,
  connectionStatus,
  frameCount,
  latestRoi,
}) {
  return (
    <div
      style={{
        display: "flex",
        gap: "20px",
        padding: "12px 20px",
        background: "#111827",
        color: "white",
        borderBottom: "1px solid #374151",
        fontSize: "14px",
      }}
    >
      <div>
        <strong>Status:</strong> {connectionStatus}
      </div>

      <div>
        <strong>Frames:</strong> {frameCount}
      </div>

      <div>
        <strong>Session:</strong> {sessionId || "N/A"}
      </div>

      <div>
        <strong>ROI:</strong>{" "}
        {latestRoi
          ? `${latestRoi.x}, ${latestRoi.y}`
          : "No face detected"}
      </div>
    </div>
  );
}