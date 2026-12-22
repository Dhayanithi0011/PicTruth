
// src/App.jsx
import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Navbar from "./components/Navbar";
import Login from "./pages/Login";
import Home from "./pages/Home";
import AiVsReal from "./pages/AiVsReal";
import EditedVsOriginal from "./pages/EditedVsOriginal";
import History from "./pages/History";

export default function App(){
  return (
    <BrowserRouter>
      <Navbar />
      <div className="container">
        <Routes>
          <Route path="/login" element={<Login/>} />
          <Route path="/home" element={<Home/>} />
          <Route path="/ai-vs-real" element={<AiVsReal/>} />
          <Route path="/edited-vs-original" element={<EditedVsOriginal/>} />
          <Route path="/history" element={<History/>} />
          <Route path="/" element={<Navigate to="/home" replace/>} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}
