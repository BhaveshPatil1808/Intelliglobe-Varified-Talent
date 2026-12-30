import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  LayoutDashboard,
  BriefcaseBusiness,
  Users,
  GitBranch,
  Bot,
  LogOut,
} from "lucide-react";

import { useAuth } from "../context/AuthContext";

const navigation = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/jobs", label: "Jobs", icon: BriefcaseBusiness },
  { to: "/candidates", label: "Candidates", icon: Users },
  { to: "/pipeline", label: "Recruitment Pipeline", icon: GitBranch },
  { to: "/assistant", label: "AI Recruiter", icon: Bot },
];

export default function RecruiterLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon"><BriefcaseBusiness size={21} /></div>
          <div>
            <strong>IntelliGlobe</strong>
            <span>Recruiter AI</span>
          </div>
        </div>

        <div className="nav-heading">WORKSPACE</div>

        <nav className="side-nav">
          {navigation.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/dashboard"}
              className={({ isActive }) =>
                `nav-link ${isActive ? "active" : ""}`
              }
            >
              <Icon size={19} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="user-card">
            <div className="avatar">
              {(user?.name || "R").charAt(0).toUpperCase()}
            </div>
            <div className="user-info">
              <strong>{user?.name || "Recruiter"}</strong>
              <span>{user?.email || "Signed in"}</span>
            </div>
          </div>

          <button className="logout-button" onClick={handleLogout}>
            <LogOut size={18} /> Sign out
          </button>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div>
            <span className="topbar-label">INTELLIGLOBE / RECRUITER</span>
          </div>
          <div className="topbar-user">
            {user?.name || "Recruiter"}
          </div>
        </header>

        <div className="page-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}