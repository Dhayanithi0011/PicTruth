
import React from "react";
import { Link } from "react-router-dom";

export default function Home(){
  return (
    <div style={{marginTop:18}}>
      <div className="card-glass p-3">
        <h2 style={{margin:0}}>Welcome to PicTruth</h2>
        <p className="small-muted">Scan images for AI generation and editing detection.</p>
      </div>

      <div className="grid" style={{marginTop:18}}>
        <div className="card-glass action-card p-3 fade-in">
          <h3>AI vs Real</h3>
          <p className="small-muted">Detect if an image is AI-generated (stable diffusion, dalle, midjourney) or real.</p>
          <div className="row" style={{marginTop:12}}>
            <Link to="/ai-vs-real" className="btn-primary">Start Scan</Link>
          </div>
        </div>

        <div className="card-glass action-card p-3 fade-in">
          <h3>Edited vs Original</h3>
          <p className="small-muted">Detect if an image was edited with Photoshop or other tools.</p>
          <div className="row" style={{marginTop:12}}>
            <Link to="/edited-vs-original" className="btn-primary">Start Scan</Link>
          </div>
        </div>

        <div className="card-glass action-card p-3 fade-in">
          <h3>History</h3>
          <p className="small-muted">View your previous scans and confidence scores.</p>
          <div className="row" style={{marginTop:12}}>
            <Link to="/history" className="btn-ghost">Open History</Link>
            <div className="right small-muted">Persistent via Supabase</div>
          </div>
        </div>

        <div className="card-glass action-card p-3 fade-in">
          <h3>Model Status</h3>
          <p className="small-muted">Backend & model health. Replace default placeholders when ready.</p>
          <div className="row" style={{marginTop:12}}>
            <Link to="/home" className="btn-ghost">Status</Link>
            <div className="right small-muted">CPU / GPU options</div>
          </div>
        </div>
      </div>
    </div>
  );
}
