import { useLocation } from "react-router-dom";

const descriptions = {
  "/jobs": "Create, manage, update and close recruitment jobs.",
  "/candidates": "Discover candidates and view job-specific AI matches.",
  "/pipeline": "Track shortlisted candidates and their recruitment stages.",
  "/assistant": "Chat with your AI recruiter to search and manage recruitment.",
};

export default function ModulePlaceholder() {
  const location = useLocation();

  const title = {
    "/jobs": "Job Management",
    "/candidates": "Candidate Discovery",
    "/pipeline": "Recruitment Pipeline",
    "/assistant": "AI Recruiter Assistant",
  }[location.pathname] || "Recruiter Workspace";

  return (
    <div className="content-card module-placeholder">
      <span className="eyebrow">RECRUITER WORKSPACE</span>
      <h1>{title}</h1>
      <p>{descriptions[location.pathname]}</p>
      <div className="loading-panel">
        This module will be connected to your live backend API.
      </div>
    </div>
  );
}