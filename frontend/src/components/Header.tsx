import { NavLink } from "react-router-dom";

export function Header() {
  return (
    <header className="app-header">
      <div>
        <p className="eyebrow">TOEFL iBT 2026 Writing</p>
        <h1>Build a Sentence Trainer</h1>
      </div>
      <nav className="nav-links" aria-label="Primary">
        <NavLink to="/" end>
          Practice
        </NavLink>
        <NavLink to="/history">History</NavLink>
        <NavLink to="/stats">Stats</NavLink>
      </nav>
    </header>
  );
}
