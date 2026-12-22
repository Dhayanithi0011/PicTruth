import React, { useEffect, useState } from "react";
import { getHistory, getUser, deleteHistoryItem, errorMessage } from "../utils/api";
import jsPDF from "jspdf";

const pct = (value) => `${((value ?? 0) * 100).toFixed(2)}%`;

export default function History() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [signedIn, setSignedIn] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const user = await getUser();
        if (!user) {
          setLoading(false);
          return;
        }
        setSignedIn(true);
        setItems(await getHistory());
      } catch (err) {
        setError(errorMessage(err, "Could not load history."));
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const downloadPDF = (item) => {
    const doc = new jsPDF();

    doc.setFontSize(18);
    doc.text("PicTruth - Scan Report", 10, 15);

    doc.setFontSize(12);
    doc.text(`File: ${item.file_name}`, 10, 30);
    doc.text(`Scan Type: ${item.scan_type}`, 10, 40);
    doc.text(`Date: ${new Date(item.created_at).toLocaleString()}`, 10, 50);
    doc.text(`Result: ${item.result}`, 10, 65);
    doc.text(`AI Probability: ${pct(item.ai_probability)}`, 10, 80);
    doc.text(`Real Probability: ${pct(item.real_probability)}`, 10, 90);

    doc.save(`${item.file_name}_report.pdf`);
  };

  const deleteItem = async (id) => {
    if (!window.confirm("Delete this history item?")) return;

    try {
      await deleteHistoryItem(id);
      setItems((prev) => prev.filter((x) => x.id !== id));
    } catch (err) {
      setError(errorMessage(err, "Could not delete the item."));
    }
  };

  return (
    <div className="history-page">
      <h2 className="history-title">History</h2>

      {error && <p role="alert" style={{ color: "crimson", textAlign: "center" }}>{error}</p>}

      {loading && <p className="loading">Loading...</p>}

      {!loading && !signedIn && (
        <p className="no-data">Sign in to see your scan history.</p>
      )}

      {!loading && signedIn && items.length === 0 && (
        <p className="no-data">No history found</p>
      )}

      <div className="history-list">
        {items.map((item) => {
          const ai = item.ai_probability ?? 0;
          const real = item.real_probability ?? 0;

          const highest =
            ai > real
              ? { label: "AI Generated", value: ai, color: "#FF3D00" }
              : { label: "Real Image", value: real, color: "#00C853" };

          return (
            <div key={item.id} className="history-row">
              <div className="thumb-placeholder" aria-hidden="true">
                {item.scan_type === "ai" ? "AI" : "ED"}
              </div>

              <div className="info">
                <div className="file">{item.file_name}</div>

                <div className="result">
                  <span className="result-badge" style={{ background: highest.color }}>
                    {highest.label}
                  </span>
                  <span className="prob">{pct(highest.value)}</span>
                </div>

                <div className="time">{new Date(item.created_at).toLocaleString()}</div>
              </div>

              <div className="actions">
                <button className="btn pdf" onClick={() => downloadPDF(item)}>
                  Download
                </button>
                <button className="btn delete" onClick={() => deleteItem(item.id)}>
                  Delete
                </button>
              </div>
            </div>
          );
        })}
      </div>

      <style>{`
        .history-page {
          padding: 20px;
          color: #fff;
        }

        .history-title {
          font-size: 26px;
          margin-bottom: 20px;
          text-align: center;
        }

        .history-list {
          display: flex;
          flex-direction: column;
          gap: 14px;
        }

        .history-row {
          display: flex;
          align-items: center;
          background: rgba(255,255,255,0.08);
          padding: 12px;
          border-radius: 14px;
          backdrop-filter: blur(10px);
          border: 1px solid rgba(255,255,255,0.2);
        }

        .thumb-placeholder {
          width: 70px;
          height: 70px;
          border-radius: 10px;
          margin-right: 16px;
          background: #222;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: 700;
          letter-spacing: 0.05em;
        }

        .info {
          flex: 1;
          min-width: 0;
        }

        .file {
          font-size: 15px;
          font-weight: bold;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .result {
          display: flex;
          gap: 10px;
          margin-top: 5px;
          align-items: center;
        }

        .result-badge {
          padding: 4px 10px;
          border-radius: 12px;
          font-size: 12px;
          color: #fff;
        }

        .prob {
          font-size: 14px;
          opacity: 0.9;
        }

        .time {
          margin-top: 5px;
          font-size: 12px;
          opacity: 0.7;
        }

        .actions {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        .btn {
          padding: 6px 12px;
          border: none;
          cursor: pointer;
          border-radius: 8px;
          font-size: 12px;
        }

        .btn.pdf {
          background: #2ecc71;
          color: #000;
        }

        .btn.delete {
          background: #e74c3c;
          color: #fff;
        }
      `}</style>
    </div>
  );
}
