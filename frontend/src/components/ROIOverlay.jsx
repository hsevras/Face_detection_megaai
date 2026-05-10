export default function ROIOverlay({ roi, width, height }) {
  return (
    <svg
      width={width}
      height={height}
      style={{
        position: "absolute",
        top: 0,
        left: 0,
        pointerEvents: "none",
      }}
    >
      {roi && (
        <>
          <rect
            x={roi.x_min * width}
            y={roi.y_min * height}
            width={(roi.x_max - roi.x_min) * width}
            height={(roi.y_max - roi.y_min) * height}
            fill="none"
            stroke="#00ff00"
            strokeWidth="2"
          />
          <text
            x={roi.x_min * width + 4}
            y={roi.y_min * height - 6}
            fill="#00ff00"
            fontSize="11"
            fontFamily="monospace"
          >
            {`FACE ${(roi.confidence * 100).toFixed(1)}%`}
          </text>
        </>
      )}
    </svg>
  );
}
