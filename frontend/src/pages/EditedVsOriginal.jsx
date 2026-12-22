
import React from "react";
import ImageUpload from "../components/ImageUpload";

export default function EditDetection() {
  return (
    <div style={{ marginTop: 18 }}>
      <div className="card-glass p-3 fade-in">
        <h3>Edit Detection</h3>
        <p className="small-muted">
          Upload an image and the model will detect whether it has been edited or manipulated.
        </p>

        {/* Only Edit Detection button will show */}
        <ImageUpload 
          title="Drop image here — Edit Detection"
          mode="edit"
        />
      </div>
    </div>
  );
}
