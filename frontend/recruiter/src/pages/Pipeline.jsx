
import { useEffect, useState } from "react";
import { RefreshCw, GitBranch, Clock, Save } from "lucide-react";
import { jobService } from "../api/jobService";
import { recruitmentService } from "../api/recruitmentService";

const stages = [
  "shortlisted",
  "interview",
  "selected",
  "rejected",
  "on_hold"
];

const getError = e =>
  e.response?.data?.detail || e.message || "Request failed.";

export default function Pipeline() {
  const [jobs, setJobs] = useState([]);
  const [jobId, setJobId] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [drafts, setDrafts] = useState({});
  const [busy, setBusy] = useState("");

  useEffect(() => {
    jobService.getAll()
      .then(result => {
        const list = Array.isArray(result) ? result : result.items || [];
        setJobs(list);
        if (list[0]) setJobId(list[0].job_id);
      })
      .catch(e => setError(getError(e)));
  }, []);

  const load = async id => {
    if (!id) return;
    setLoading(true);
    setError("");
    try {
      const result = await recruitmentService.getPipeline(id);
      setData(result);

      const initial = {};
      (result.candidates || []).forEach(c => {
        const last = c.stage_history?.at(-1);
        initial[c.candidate_id] = {
          stage: c.current_stage || "shortlisted",
          notes: last?.notes || ""
        };
      });
      setDrafts(initial);
    } catch (e) {
      setError(getError(e));
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (jobId) load(jobId);
    else setData(null);
  }, [jobId]);

  const update = async candidate => {
    const draft = drafts[candidate.candidate_id] || {};
    if (!draft.stage) {
      setError("Please select a recruitment stage.");
      return;
    }

    setBusy(candidate.candidate_id);
    setError("");
    try {
      await recruitmentService.updateStage({
        job_id: jobId,
        candidate_id: candidate.candidate_id,
        stage: draft.stage,
        notes: draft.notes || null
      });
      await load(jobId);
    } catch (e) {
      setError(getError(e));
    } finally {
      setBusy("");
    }
  };

  return (
    <section className="module-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">HIRING OPERATIONS</span>
          <h1>Recruitment Pipeline</h1>
          <p>Track shortlisted candidates and keep every stage up to date.</p>
        </div>
        <button className="secondary-button"
          onClick={() => load(jobId)} disabled={!jobId || loading}>
          <RefreshCw size={16}/> Refresh
        </button>
      </div>

      <div className="module-toolbar">
        <select value={jobId} onChange={e => setJobId(e.target.value)}>
          <option value="">Select a job</option>
          {jobs.map(j => (
            <option key={j.job_id} value={j.job_id}>{j.title}</option>
          ))}
        </select>
        <span className="result-count">
          {data?.total_shortlisted_candidates || 0} shortlisted
        </span>
      </div>

      {error && <div className="error-message">{error}</div>}

      {loading ? (
        <div className="loading-panel">Loading recruitment pipeline...</div>
      ) : !data ? (
        <div className="empty-state">
          <GitBranch size={30}/>
          <h3>Select a job</h3>
          <p>Choose a job to view its candidate pipeline.</p>
        </div>
      ) : (
        <>
          <div className="pipeline-summary">
            {stages.map(s => (
              <div key={s}>
                <span>{s.replaceAll("_", " ")}</span>
                <strong>{data.stage_counts?.[s] || 0}</strong>
              </div>
            ))}
          </div>

          <div className="pipeline-list">
            {(data.candidates || []).map(c => (
              <article className="pipeline-card" key={c.candidate_id}>
                <div className="pipeline-person">
                  <div className="candidate-avatar">
                    {(c.candidate_name || "?").slice(0, 1).toUpperCase()}
                  </div>
                  <div>
                    <h3>{c.candidate_name}</h3>
                    <small>{c.candidate_id}</small>
                  </div>
                </div>

                <div className="pipeline-edit">
                  <label>
                    Current Stage
                    <select
                      value={drafts[c.candidate_id]?.stage || c.current_stage}
                      onChange={e => setDrafts(previous => ({
                        ...previous,
                        [c.candidate_id]: {
                          ...previous[c.candidate_id],
                          stage: e.target.value
                        }
                      }))}
                    >
                      {stages.map(s => (
                        <option key={s} value={s}>
                          {s.replaceAll("_", " ")}
                        </option>
                      ))}
                    </select>
                  </label>

                  <label>
                    Recruiter Notes
                    <textarea rows="2"
                      value={drafts[c.candidate_id]?.notes || ""}
                      onChange={e => setDrafts(previous => ({
                        ...previous,
                        [c.candidate_id]: {
                          ...previous[c.candidate_id],
                          notes: e.target.value
                        }
                      }))}
                      placeholder="Add interview feedback or next steps..."
                    />
                  </label>

                  <button className="primary-button"
                    disabled={busy === c.candidate_id}
                    onClick={() => update(c)}>
                    <Save size={15}/>
                    {busy === c.candidate_id ? "Saving..." : "Save Update"}
                  </button>
                </div>

                <div className="stage-history">
                  <strong><Clock size={14}/> Stage History</strong>
                  {(c.stage_history || []).length ? (
                    c.stage_history.map((h, i) => (
                      <p key={i}>
                        <b>{h.stage}</b> · {
                          h.updated_at
                            ? new Date(h.updated_at).toLocaleString()
                            : "Date unavailable"
                        }
                        {h.notes && <span>{h.notes}</span>}
                      </p>
                    ))
                  ) : (
                    <p>No stage history available.</p>
                  )}
                </div>
              </article>
            ))}

            {!data.candidates?.length && (
              <div className="empty-state">
                No candidates have been shortlisted for this job yet.
              </div>
            )}
          </div>
        </>
      )}
    </section>
  );
}
