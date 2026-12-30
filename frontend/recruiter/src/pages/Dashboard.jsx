import { useEffect, useState } from "react";
import {
  BriefcaseBusiness,
  Users,
  UserCheck,
  CalendarCheck,
  RefreshCw,
} from "lucide-react";

import { dashboardService } from "../api/dashboardService";

const cards = [
  {
    key: "total_jobs",
    label: "Total jobs",
    icon: BriefcaseBusiness,
    color: "blue",
  },
  {
    key: "open_jobs",
    label: "Open positions",
    icon: Users,
    color: "green",
  },
  {
    key: "total_candidates",
    label: "Candidate pool",
    icon: UserCheck,
    color: "purple",
  },
  {
    key: "total_shortlisted",
    label: "Shortlisted",
    icon: CalendarCheck,
    color: "orange",
  },
];

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadSummary = async () => {
    setLoading(true);
    setError("");

    try {
      const data = await dashboardService.getSummary();
      setSummary(data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load dashboard statistics."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSummary();
  }, []);

  return (
    <section>
      <div className="page-heading">
        <div>
          <span className="eyebrow">OVERVIEW</span>
          <h1>Recruiter Dashboard</h1>
          <p>Monitor your hiring activity and recruitment performance.</p>
        </div>

        <button
          className="secondary-button"
          onClick={loadSummary}
          disabled={loading}
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      {loading ? (
        <div className="loading-panel">Loading live dashboard data...</div>
      ) : summary ? (
        <>
          <div className="stats-grid">
            {cards.map(({ key, label, icon: Icon, color }) => (
              <div className="stat-card" key={key}>
                <div className={`stat-icon ${color}`}>
                  <Icon size={21} />
                </div>
                <div className="stat-label">{label}</div>
                <div className="stat-value">
                  {summary[key] ?? 0}
                </div>
              </div>
            ))}
          </div>

          <div className="dashboard-grid">
            <div className="content-card">
              <div className="card-heading">
                <div>
                  <h2>Job overview</h2>
                  <p>Your organization's job status</p>
                </div>
              </div>

              <div className="metric-row">
                <span>Open jobs</span>
                <strong>{summary.open_jobs ?? 0}</strong>
              </div>
              <div className="metric-row">
                <span>Closed jobs</span>
                <strong>{summary.closed_jobs ?? 0}</strong>
              </div>
              <div className="metric-row">
                <span>Total jobs</span>
                <strong>{summary.total_jobs ?? 0}</strong>
              </div>
            </div>

            <div className="content-card">
              <div className="card-heading">
                <div>
                  <h2>Recruitment stages</h2>
                  <p>Current shortlist statuses</p>
                </div>
              </div>

              {Object.entries(summary.stage_counts || {}).map(
                ([stage, count]) => (
                  <div className="metric-row" key={stage}>
                    <span className="stage-name">
                      {stage.replaceAll("_", " ")}
                    </span>
                    <strong>{count}</strong>
                  </div>
                )
              )}
            </div>
          </div>
        </>
      ) : (
        <div className="loading-panel">
          No dashboard data available.
        </div>
      )}
    </section>
  );
}