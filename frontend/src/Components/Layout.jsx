import {
  LayoutDashboard,
  BookOpen,
  MessageSquare,
  Settings,
} from "lucide-react";

import { NavLink, Outlet } from "react-router-dom";

function Layout() {
  return (
    <div className="app">
      <aside className="sidebar">
        <div className="logo">
          <div className="logo-icon">AI</div>

          <div>
            <h2>TeachAI</h2>
            <span>Teaching Assistant</span>
          </div>
        </div>

        <nav className="navigation">
          <NavLink
            to="/"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <LayoutDashboard size={20} />
            <span>Dashboard</span>
          </NavLink>

          <NavLink
            to="/knowledge-base"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <BookOpen size={20} />
            <span>Knowledge Base</span>
          </NavLink>

          <NavLink
            to="/chat"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <MessageSquare size={20} />
            <span>Chat</span>
          </NavLink>

          <NavLink
            to="/settings"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <Settings size={20} />
            <span>Settings</span>
          </NavLink>
        </nav>

        <div className="sidebar-bottom">
          <div className="course-card">
            <div className="course-icon">
              <BookOpen size={18} />
            </div>

            <div>
              <p>Learn Here With</p>
              <strong>AI</strong>
            </div>
          </div>
        </div>
      </aside>

      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}

export default Layout;
