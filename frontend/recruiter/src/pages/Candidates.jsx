
import { useEffect, useMemo, useState } from "react";
import {
  Search, RefreshCw, Users, UserPlus,
  MapPin, Clock, BriefcaseBusiness
} from "lucide-react";
import { jobService } from "../api/jobService";
import { recruitmentService } from "../api/recruitmentService";

const getError = e =>
  e.response?.data?.detail || e.message || "Request failed.";

export default function Candidates() {
  const [jobs, setJobs] = useState([]);
  const [jobId, setJobId] = useState("");
  const [data, setData] = useState(null);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");

  useEffect(() => {
    jobService.getAll()
      .then(result => {
        const list = Array.isArray(result) ? result : result.items || [];
        setJobs(list);
        const first = list.find(j =>
          String(j.status).toLowerCase() === "open"
        );
        if (first) setJobId(first.job_id);
      })
      .catch(e => setError(getError(e)));
  }, []);

  const load = async id => {
    if (!id) return;
    setLoading(true);
    setError("");
    try {
      setData(await recruitmentService.getMatches(id));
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

  const candidates = useMemo(() =>
    (data?.candidates || []).filter(c =>
      `${c.name || ""} ${c.preferred_role || ""} ${c.location || ""}`
        .toLowerCase().includes(query.toLowerCase())
    ), [data, query]);

  const shortlist = async candidate => {
    setBusy(candidate.candidate_id);
    setError("");
    try {
      await recruitmentService.shortlist({
        job_id: jobId,
        candidate_id: candidate.candidate_id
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
          <span className="eyebrow">TALENT DISCOVERY</span>
          <h1>Candidate Discovery</h1>
          <p>Explore candidates against an open role and shortlist promising profiles.</p>
        </div>
        <button className="secondary-button"
          onClick={() => load(jobId)} disabled={!jobId || loading}>
          <RefreshCw size={16}/> Refresh
        </button>
      </div>

      <div className="module-toolbar">
        <select value={jobId} onChange={e => setJobId(e.target.value)}>
          <option value="">Select an open job</option>
          {jobs.filter(j => String(j.status).toLowerCase() === "open")
            .map(j => (
              <option key={j.job_id} value={j.job_id}>{j.title}</option>
            ))}
        </select>

        <div className="search-box">
          <Search size={17}/>
          <input placeholder="Search candidate, role or location..."
            value={query} onChange={e => setQuery(e.target.value)}/>
        </div>
        <span className="result-count">{candidates.length} candidates</span>
      </div>

      {error && <div className="error-message">{error}</div>}

      {loading ? (
        <div className="loading-panel">Evaluating candidate profiles...</div>
      ) : !jobId ? (
        <div className="empty-state">
          <BriefcaseBusiness size={30}/>
          <h3>Select an open job</h3>
          <p>Choose a job to discover matching candidates.</p>
        </div>
      ) : !data ? (
        <div className="empty-state">No candidate data available.</div>
      ) : (
        <>
          <div className="notice-panel">
            <strong>How matching works</strong>
            <p>{data.score_explanation}</p>
            <small>
              Only preferred role and location are currently evaluated.
              Skills, experience, education and employment history are
              not evaluated.
            </small>
          </div>

          <div className="candidate-list">
            {candidates.map(c => (
              <article className="candidate-card" key={c.candidate_id}>
                <div className="candidate-avatar">
                  {(c.name || "?").slice(0, 1).toUpperCase()}
                </div>

                <div className="candidate-main">
                  <div className="candidate-title">
                    <h3>{c.name}</h3>
                    <span className="candidate-id">{c.candidate_id}</span>
                  </div>

                  <p>{c.preferred_role || "Preferred role not provided"}</p>

                  <div className="candidate-facts">
                    <span><MapPin size={14}/>
                      {c.location || "Location not provided"}
                    </span>
                    <span><Clock size={14}/>
                      {c.notice_period || "Notice period not provided"}
                    </span>
                  </div>

                  <div className="criteria-tags">
                    {Object.entries(c.criteria_results || {}).map(([key, value]) => (
                      <span key={key} className={`criteria ${value}`}>
                        {key.replaceAll("_", " ")}: {String(value).replaceAll("_", " ")}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="candidate-score">
                  <strong>
                    {c.match_score == null ? "—" : `${c.match_score}%`}
                  </strong>
                  <small>Role/location score</small>

                  <button className="primary-button"
                    disabled={!!busy || !jobId}
                    onClick={() => shortlist(c)}>
                    {busy === c.candidate_id
                      ? "Adding..."
                      : <><UserPlus size={15}/> Shortlist</>}
                  </button>
                </div>
              </article>
            ))}

            {candidates.length === 0 && (
              <div className="empty-state">
                <Users size={28}/>
                <h3>No candidates match your search</h3>
              </div>
            )}
          </div>
        </>
      )}
    </section>
  );
}
