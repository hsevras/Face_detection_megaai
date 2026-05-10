export default function VideoDisplay({
  videoRef,
  processedFrame,
  isStreaming,
}) {
  return (
    <div style={{ position: "relative" }}>
      {!processedFrame ? (
        <video
          ref={videoRef}
          autoPlay
          playsInline
          width="640"
          height="480"
          style={{
            border: "3px solid #22c55e",
            borderRadius: "12px",
          }}
        />
      ) : (
        <img
          src={processedFrame}
          alt="Processed"
          width="640"
          height="480"
          style={{
            border: "3px solid #22c55e",
            borderRadius: "12px",
          }}
        />
      )}

      {!isStreaming && (
        <div style={{ color: "white", marginTop: "10px" }}>
          Stream not started
        </div>
      )}
    </div>
  );
}