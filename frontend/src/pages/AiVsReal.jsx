
import React from "react";
import ImageUpload from "../components/ImageUpload";

export default function AiDetection() {
  return (
    <div style={{ marginTop: 18 }}>
      <div className="card-glass p-3 fade-in">
        <h3>AI Detector</h3>
        <p className="small-muted">
          Upload an image and the model will predict whether it is AI-generated or real.
        </p>

        {/* Only AI Detection button will show */}
        <ImageUpload 
          title="Drop image here — AI Detection"
          mode="ai"
        />
      </div>
    </div>
  );
}



