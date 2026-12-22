import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { signIn, signUp } from "../utils/api";
import logo from "../assets/logo.png";

export default function Login() {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPass, setShowPass] = useState(false);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const navigate = useNavigate();

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setErr("");

    try {
      const { error } =
        mode === "login" ? await signIn(email, password) : await signUp(email, password);

      if (error) {
        setErr(error.message || "Sign-in failed.");
      } else {
        navigate("/home");
      }
    } catch {
      setErr("Could not reach the server. Check your connection and try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="center-vert">
      <div style={{ maxWidth: 420, width: "94%" }} className="card-glass fade-in">
        <div style={{ display: "flex", gap: 12, alignItems: "center", marginBottom: 10 }}>
          <div className="logo-box"><img src={logo} alt="logo" style={{ width: 36 }} /></div>
          <div>
            <div style={{ fontWeight: 800 }}>PicTruth-CH</div>
            <div className="small-muted">
              {mode === "login" ? "Sign in to continue" : "Create your account"}
            </div>
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <input
            className="input-large"
            type="email"
            autoComplete="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />

          <div style={{ position: "relative", marginTop: 10 }}>
            <input
              type={showPass ? "text" : "password"}
              className="input-large"
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              style={{ width: "100%", paddingRight: "40px" }}
              required
              minLength={6}
            />

            <button
              type="button"
              onClick={() => setShowPass(!showPass)}
              aria-label={showPass ? "Hide password" : "Show password"}
              style={{
                position: "absolute",
                right: 10,
                top: "50%",
                transform: "translateY(-50%)",
                cursor: "pointer",
                fontSize: 20,
                userSelect: "none",
                background: "none",
                border: "none",
              }}
            >
              {showPass ? "🙈" : "👁"}
            </button>
          </div>

          {err && <div role="alert" style={{ color: "crimson", marginTop: 8 }}>{err}</div>}

          <button type="submit" className="btn-primary" disabled={loading} style={{ marginTop: 12 }}>
            {loading
              ? mode === "login" ? "Signing in..." : "Creating..."
              : mode === "login" ? "Sign In" : "Sign Up"}
          </button>
        </form>

        <div className="footer" style={{ marginTop: 12 }}>
          {mode === "login" ? (
            <span onClick={() => setMode("signup")} style={{ cursor: "pointer", color: "#0af" }}>
              Don't have an account? Sign up
            </span>
          ) : (
            <span onClick={() => setMode("login")} style={{ cursor: "pointer", color: "#0af" }}>
              Already have an account? Login
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
