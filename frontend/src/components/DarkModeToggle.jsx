
import { useState, useEffect } from "react";

export default function DarkModeToggle() {
  const [darkMode, setDarkMode] = useState(
    localStorage.getItem("darkMode") === "true"
  );

  useEffect(() => {
    if (darkMode) document.body.classList.add("bg-dark", "text-light");
    else document.body.classList.remove("bg-dark", "text-light");
    localStorage.setItem("darkMode", darkMode);
  }, [darkMode]);

  return (
    <button
      className="btn btn-sm btn-secondary"
      onClick={() => setDarkMode(!darkMode)}
    >
      {darkMode ? "Light Mode" : "Dark Mode"}
    </button>
  );
}
