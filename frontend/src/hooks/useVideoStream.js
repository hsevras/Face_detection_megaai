import { useEffect, useRef, useState } from "react";

export function useVideoStream() {
  const videoRef = useRef(null);

  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId] = useState(`session-${Date.now()}`);
  const [connectionStatus, setConnectionStatus] = useState("DISCONNECTED");
  const [frameCount, setFrameCount] = useState(0);
  const [latestRoi, setLatestRoi] = useState(null);
  const [processedFrame, setProcessedFrame] = useState(null);

  const wsRef = useRef(null);

  async function startStream() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: false,
      });

      videoRef.current.srcObject = stream;
      await new Promise((resolve) => {
        videoRef.current.onloadedmetadata = () => {
          videoRef.current.play();
          resolve();
        };
      });

      const ws = new WebSocket(
        `ws://localhost:8000/ws/stream/${sessionId}`
      );

      wsRef.current = ws;

      ws.onopen = () => {
        setConnectionStatus("CONNECTED");
        setIsStreaming(true);

        setTimeout(() => {
          requestAnimationFrame(sendFrame);
        }, 1000);        
      };

      ws.onmessage = async (event) => {
        const data = JSON.parse(event.data);

        setFrameCount((prev) => prev + 1);

        if (data.roi) {
          setLatestRoi(data.roi);
        }

        if (data.processed_frame) {
            setProcessedFrame(
              `data:image/jpeg;base64,${data.processed_frame}`
            );
        }

      };

      ws.onclose = () => {
        setConnectionStatus("DISCONNECTED");
      };
    } catch (err) {
      console.error(err);
    }
  }

  function stopStream() {
    setIsStreaming(false);

    if (wsRef.current) {
      wsRef.current.close();
    }

    const stream = videoRef.current?.srcObject;

    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
    }
  }

  function sendFrame() {
    if (!videoRef.current || !wsRef.current) {
      requestAnimationFrame(sendFrame);
      return;
    }

    if (wsRef.current.readyState !== WebSocket.OPEN) {
      requestAnimationFrame(sendFrame);
      return;
    }

    // VERY IMPORTANT
    if (
      videoRef.current.videoWidth === 0 ||
      videoRef.current.videoHeight === 0
    ) {
      requestAnimationFrame(sendFrame);
      return;
    }

    const canvas = document.createElement("canvas");

    canvas.width = videoRef.current.videoWidth;
    canvas.height = videoRef.current.videoHeight;

    const ctx = canvas.getContext("2d");

    if (!ctx) {
      requestAnimationFrame(sendFrame);
      return;
    }

    ctx.drawImage(videoRef.current, 0, 0);

    try {
      let base64 = canvas
        .toDataURL("image/jpeg", 0.7)
        .split(",")[1];

      while (base64.length % 4 !== 0) {
        base64 += "=";
      }

      wsRef.current.send(base64);

    } catch (err) {
      console.error("Frame send error:", err);
    }

    setTimeout(() => {
      requestAnimationFrame(sendFrame);
    }, 100);
  }
  useEffect(() => {
    return () => {
      stopStream();
    };
  }, []);

  return {
    isStreaming,
    sessionId,
    connectionStatus,
    frameCount,
    latestRoi,
    processedFrame,
    startStream,
    stopStream,
    videoRef,
  };
}