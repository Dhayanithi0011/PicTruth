import React, { useEffect, useRef, useState } from "react";
import { detectAI, detectEdit, errorMessage } from "../utils/api";

const MAX_BYTES = 10 * 1024 * 1024;
const ACCEPTED = ["image/png", "image/jpeg", "image/webp"];

export default function ImageUpload({
  title = "Drop or click to upload",
  mode = "both",
}) {
  const inputRef = useRef();
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Free the object URL when the preview changes or the component unmounts.
  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview);
    };
  }, [preview]);

  function handleChange(f) {
    if (!f) return;

    if (!ACCEPTED.includes(f.type)) {
      setError("Unsupported file type. Use PNG, JPG or WebP.");
      return;
    }
    if (f.size > MAX_BYTES) {
      setError("That file is larger than 10 MB.");
      return;
    }

    setError("");
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setResult(null);
  }

  const handleScan = async (kind) => {
    if (!file) {
      setError("Please select an image first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const res = kind === "AI" ? await detectAI(file) : await detectEdit(file);
      setResult(res);
    } catch (err) {
      setError(errorMessage(err, "Scan failed. Please try again."));
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setFile(null);
    setPreview(null);
    setResult(null);
    setError("");
    if (inputRef.current) inputRef.current.value = "";
  };

  const getVerdict = (res) => {
    if (!res) return { verdict: "", probability: 0, color: "#888" };

    const ai = res.ai_probability ?? 0;
    const real = res.real_probability ?? 0;

    return real >= ai
      ? { verdict: "Real Image", probability: real, color: "#00C853" }
      : { verdict: "AI Generated", probability: ai, color: "#FF3D00" };
  };

  const verdict = getVerdict(result);
  const percent = (verdict.probability * 100).toFixed(2);

  const stripeAnimation = `
    @keyframes moveStripes {
      0% { background-position: 0 0; }
      100% { background-position: 40px 0; }
    }
  `;

  return (
    <div>
      <style>{stripeAnimation}</style>

      <div
        className="upload-big card-glass"
        onClick={() => inputRef.current?.click()}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") inputRef.current?.click();
        }}
        style={{
          cursor: "pointer",
          height: "260px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: "center",
          gap: "10px",
          padding: "20px",
          borderRadius: "14px",
          textAlign: "center",
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPTED.join(",")}
          style={{ display: "none" }}
          onChange={(e) => handleChange(e.target.files[0])}
        />

        <div style={{ fontWeight: 700 }}>{title}</div>
        <div className="small-muted">PNG, JPG or WebP, up to 10 MB</div>

        {preview && (
          <img
            src={preview}
            alt="Selected preview"
            style={{
              marginTop: 10,
              maxHeight: 160,
              borderRadius: 12,
              boxShadow: "0 0 10px rgba(0,0,0,0.25)",
            }}
          />
        )}
      </div>

      <div style={{ display: "flex", gap: 10, marginTop: 14, flexWrap: "wrap" }}>
        {(mode === "both" || mode === "ai") && (
          <button
            className="btn-primary"
            disabled={loading || !file}
            onClick={() => handleScan("AI")}
          >
            {loading ? "Scanning..." : "AI Detection"}
          </button>
        )}

        {(mode === "both" || mode === "edit") && (
          <button
            className="btn-primary"
            disabled={loading || !file}
            onClick={() => handleScan("Edit")}
          >
            {loading ? "Scanning..." : "Edit Detection"}
          </button>
        )}

        <button className="btn-ghost" onClick={handleClear} disabled={loading}>
          Clear
        </button>
      </div>

      {error && (
        <div role="alert" style={{ color: "crimson", marginTop: 12, fontWeight: 600 }}>
          {error}
        </div>
      )}

      {result && (
        <div
          className="result-card card-glass"
          style={{
            marginTop: 20,
            padding: 18,
            borderRadius: 14,
            border: `2px solid ${verdict.color}`,
            color: "#fff",
          }}
        >
          <h3 style={{ marginBottom: 8 }}>{result.label}</h3>

          <div
            style={{
              fontWeight: 800,
              fontSize: "1.5em",
              color: verdict.color,
            }}
          >
            {verdict.verdict}
          </div>

          <p style={{ marginTop: 6, fontWeight: 600 }}>Confidence: {percent}%</p>

          {result.saved === false && (
            <p className="small-muted" style={{ marginTop: 4 }}>
              Sign in to keep this scan in your history.
            </p>
          )}

          <div
            style={{
              marginTop: 10,
              height: "10px",
              width: "55%",
              borderRadius: "6px",
              overflow: "hidden",
              background: "#ddd",
            }}
          >
            <div
              style={{
                width: `${percent}%`,
                height: "100%",
                backgroundColor: verdict.color,
                backgroundImage: `repeating-linear-gradient(
                  45deg,
                  rgba(255,255,255,0.3) 0 10px,
                  rgba(255,255,255,0) 10px 20px
                )`,
                animation: "moveStripes 2s linear infinite",
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
