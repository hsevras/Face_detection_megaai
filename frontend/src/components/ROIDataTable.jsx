import { useState, useEffect } from "react";
import { getRoi } from "../services/api";

export default function ROIDataTable({ sessionId }) {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    if (!sessionId) return;

    const poll = async () => {
      try {
        const data = await getRoi(sessionId, 20, 0);
        if (data && Array.isArray(data.items)) {
          setItems(data.items);
          setTotal(data.total ?? data.items.length);
        }
      } catch {
        // backend not yet ready — silently skip
      }
    };

    poll();
    const id = setInterval(poll, 2000);
    return () => clearInterval(id);
  }, [sessionId]);

  return (
    <div className="roi-table-section">
      <div className="table-header">
        <span className="table-title">DETECTION LOG</span>
        <span className="table-count">{total} total</span>
      </div>

      {items.length === 0 ? (
        <div className="table-empty">No detections yet</div>
      ) : (
        <div className="table-scroll">
          <table className="roi-table">
            <thead>
              <tr>
                <th>Frame #</th>
                <th>Timestamp</th>
                <th>X min</th>
                <th>Y min</th>
                <th>X max</th>
                <th>Y max</th>
                <th>Confidence</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td>{item.frame_number}</td>
                  <td>{new Date(item.timestamp).toLocaleTimeString()}</td>
                  <td>{item.x_min.toFixed(4)}</td>
                  <td>{item.y_min.toFixed(4)}</td>
                  <td>{item.x_max.toFixed(4)}</td>
                  <td>{item.y_max.toFixed(4)}</td>
                  <td className="confidence">
                    <span
                      className="conf-bar"
                      style={{ width: `${(item.confidence * 100).toFixed(0)}%` }}
                    />
                    {(item.confidence * 100).toFixed(1)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
