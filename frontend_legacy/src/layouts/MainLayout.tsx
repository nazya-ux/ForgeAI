
import { NavLink, Outlet } from "react-router-dom";
import {
  Cpu,
  ScanEye,
  FlaskConical,
  Activity,
  Settings,
  Layers3,
  Radio,
} from "lucide-react";
import "./MainLayout.css";

const navigation = [
  { name: "Machine Room", path: "/", icon: Cpu },
  { name: "Vision Lab", path: "/vision", icon: ScanEye },
  { name: "Experiments", path: "/experiments", icon: FlaskConical },
  { name: "Event Monitor", path: "/events", icon: Activity },
];

function MainLayout() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Layers3 size={23} />
          </div>
          <div>
            <h1>FORGEAI</h1>
            <span>ENGINEERING STUDIO</span>
          </div>
        </div>

        <div className="sidebar-section">
          <p className="section-label">WORKSPACE</p>

          <nav className="navigation">
            {navigation.map(({ name, path, icon: Icon }) => (
              <NavLink
                key={path}
                to={path}
                end={path === "/"}
                className={({ isActive }) =>
                  `nav-item ${isActive ? "active" : ""}`
                }
              >
                <Icon size={19} strokeWidth={1.8} />
                <span>{name}</span>
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="sidebar-bottom">
          <div className="connection-card">
            <div className="connection-heading">
              <Radio size={16} />
              <span>BACKEND</span>
            </div>
            <div className="connection-status">
              <span className="status-dot" />
              <span>Connection pending</span>
            </div>
            <p>127.0.0.1:8000</p>
          </div>

          <button className="settings-button">
            <Settings size={18} />
            <span>Settings</span>
          </button>

          <div className="version-label">
            FORGEAI · DEVELOPMENT BUILD
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-label">
            <span className="topbar-indicator" />
            LOCAL ENVIRONMENT
          </div>
          <div className="topbar-right">
            <span>CPU ENGINE</span>
            <Cpu size={17} />
          </div>
        </header>

        <section className="workspace-content">
          <Outlet />
        </section>
      </main>
    </div>
  );
}

export default MainLayout;
