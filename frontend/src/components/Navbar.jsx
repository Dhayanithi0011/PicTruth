import React, { useEffect, useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import logo from "../assets/logo.png";
import { signOut, getUser } from "../utils/api";

export default function Navbar() {
  const [theme, setTheme] = useState(localStorage.getItem("theme") || "dark");
  const [user, setUser] = useState(null);
  const [open, setOpen] = useState(false); 
  const navigate = useNavigate();

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
  }, [theme]);

  useEffect(() => {
    (async () => {
      const u = await getUser();
      setUser(u);
    })();
  }, []);

  async function handleLogout() {
    await signOut();
    setUser(null);
    navigate("/login");
  }

  return (
    <header className="app-header card-glass" style={{ position: "relative" }}>
      <div className="brand">
        <div className="logo-box">
          <img src={logo} alt="logo" style={{ width: 36 }} />
        </div>
        <div>
          <div className="app-title">PicTruth</div>
          <div className="app-sub">AI Image Detector</div>
        </div>
      </div>

      {/* 🔥 Hamburger Button (Mobile) */}
      <button
        className="hamburger-btn"
        onClick={() => setOpen(!open)}
      >
        ☰
      </button>

      {/* Desktop Nav */}
      <div className="nav-desktop">
        <nav style={{ display: "flex", gap: 12 }}>
          <NavLink to="/home" className={({ isActive }) => isActive ? "nav-active" : "small-muted"}>
            Home
          </NavLink>

          <NavLink to="/ai-vs-real" className={({ isActive }) => isActive ? "nav-active" : "small-muted"}>
            AI vs Real
          </NavLink>

          <NavLink to="/edited-vs-original" className={({ isActive }) => isActive ? "nav-active" : "small-muted"}>
            Edited vs Original
          </NavLink>

          <NavLink to="/history" className={({ isActive }) => isActive ? "nav-active" : "small-muted"}>
            History
          </NavLink>
        </nav>

        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <button className="btn-ghost" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            {theme === "dark" ? "Light" : "Dark"}
          </button>

          {user ? (
            <>
              <div style={{ fontSize: 13, color: "var(--muted)" }}>{user.email}</div>
              <button className="btn-ghost" onClick={handleLogout}>Logout</button>
            </>
          ) : (
            <button className="btn-ghost" onClick={() => navigate("/login")}>Login</button>
          )}
        </div>
      </div>

      {/* 🔥 COLLAPSIBLE MOBILE MENU */}
      <div className={`nav-mobile ${open ? "open" : ""}`}>
        <nav className="mobile-links">
          <NavLink to="/home" onClick={() => setOpen(false)} className={({ isActive }) => isActive ? "nav-active" : ""}>
            Home
          </NavLink>

          <NavLink to="/ai-vs-real" onClick={() => setOpen(false)} className={({ isActive }) => isActive ? "nav-active" : ""}>
            AI vs Real
          </NavLink>

          <NavLink to="/edited-vs-original" onClick={() => setOpen(false)} className={({ isActive }) => isActive ? "nav-active" : ""}>
            Edited vs Original
          </NavLink>

          <NavLink to="/history" onClick={() => setOpen(false)} className={({ isActive }) => isActive ? "nav-active" : ""}>
            History
          </NavLink>
        </nav>

        <div className="mobile-actions">
          <button className="btn-ghost" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            {theme === "dark" ? "Light Mode" : "Dark Mode"}
          </button>

          {user ? (
            <button className="btn-ghost" onClick={() => { handleLogout(); setOpen(false); }}>
              Logout
            </button>
          ) : (
            <button className="btn-ghost" onClick={() => { navigate("/login"); setOpen(false); }}>
              Login
            </button>
          )}
        </div>
      </div>

      {/* STYLES */}
      <style>{`
        .app-header {
          z-index: 9999;
          position: relative;
        }

        /* Active Link */
        .nav-active {
          color: var(--primary);
          font-weight: 700;
          border-bottom: 2px solid var(--primary);
          padding-bottom: 4px;
        }

        /* Desktop Nav */
        .nav-desktop {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        /* Hamburger (Mobile only) */
        .hamburger-btn {
          font-size: 24px;
          background: none;
          border: none;
          color: white;
          cursor: pointer;
          display: none;
        }

        /* Mobile Nav Container */
        .nav-mobile {
          display: none;
          flex-direction: column;
          background: rgba(0,0,0,0.5);
          backdrop-filter: blur(8px);
          padding: 16px;
          border-radius: 12px;
          position: absolute;
          right: 10px;
          top: 70px;
          width: 200px;
          opacity: 0;
          pointer-events: none;
          transform: translateY(-10px);
          transition: all 0.25s ease;
          z-index: 99999;       /* 🔥 Bring menu above everything */
        }

        .nav-mobile.open {
          display: flex;
          opacity: 1;
          pointer-events: auto;
          transform: translateY(0);
        }

        .mobile-links {
          display: flex;
          flex-direction: column;
          gap: 10px;
          font-size: 15px;
        }

        .mobile-actions {
          margin-top: 12px;
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        /* RESPONSIVE */
        @media(max-width: 768px) {
          .nav-desktop {
            display: none;
          }

          .hamburger-btn {
            display: block;
          }
        }
      `}</style>
    </header>
  );
}
