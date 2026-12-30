import { useEffect, useMemo, useState } from "react";
import {
  BriefcaseBusiness,
  Plus,
  Search,
  RefreshCw,
  Pencil,
  X,
} from "lucide-react";

import { jobService } from "../api/jobService";

const emptyForm = {
  title: "",
  description: "",
  location: "",
  employment_type: "Full-time",
  experience_min_years: "",
  experience_max_years: "",
  required_skills: [],
  qualifications: "",
};

const getError = (error) =>
  error.response?.data?.detail ||
  error.message ||
  "Something went wrong.";

export default function Jobs() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("all");

  const [modal, setModal] = useState(false);
  const [editing, setEditing] = useState(null);

  const [form, setForm] = useState(emptyForm);
  const [skills, setSkills] = useState("");
  const [saving, setSaving] = useState(false);

  // Load jobs from backend
  const loadJobs = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await jobService.getAll();

      const records = Array.isArray(response)
        ? response
        : response.items || [];

      setJobs(records);
    } catch (err) {
      setError(getError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
  }, []);

  // Search and filter
  const filteredJobs = useMemo(() => {
    return jobs.filter((job) => {
      const matchesStatus =
        status === "all" ||
        String(job.status).toLowerCase() === status;

      const searchableText = `
        ${job.title || ""}
        ${job.location || ""}
        ${job.employment_type || ""}
      `.toLowerCase();

      const matchesSearch = searchableText.includes(
        query.toLowerCase()
      );

      return matchesStatus && matchesSearch;
    });
  }, [jobs, query, status]);

  // Open create modal
  const openCreate = () => {
    setEditing(null);
    setForm({ ...emptyForm });
    setSkills("");
    setError("");
    setModal(true);
  };

  // Open edit modal
  const openEdit = (job) => {
    setEditing(job);

    setForm({
      ...emptyForm,
      ...job,
      experience_min_years:
        job.experience_min_years ?? "",
      experience_max_years:
        job.experience_max_years ?? "",
    });

    setSkills(
      (job.required_skills || []).join(", ")
    );

    setError("");
    setModal(true);
  };

  // Handle form input
  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  // Create or update job
  const handleSubmit = async (event) => {
    event.preventDefault();

    setSaving(true);
    setError("");

    const minExperience =
      form.experience_min_years === ""
        ? null
        : Number(form.experience_min_years);

    const maxExperience =
      form.experience_max_years === ""
        ? null
        : Number(form.experience_max_years);

    if (
      minExperience !== null &&
      maxExperience !== null &&
      minExperience > maxExperience
    ) {
      setError(
        "Minimum experience cannot exceed maximum experience."
      );
      setSaving(false);
      return;
    }

    const payload = {
      ...form,

      experience_min_years: minExperience,
      experience_max_years: maxExperience,

      required_skills: skills
        .split(",")
        .map((skill) => skill.trim())
        .filter(Boolean),
    };

    try {
      if (editing) {
        await jobService.update(
          editing.job_id,
          payload
        );
      } else {
        await jobService.create(payload);
      }

      setModal(false);
      await loadJobs();
    } catch (err) {
      setError(getError(err));
    } finally {
      setSaving(false);
    }
  };

  // Close job
  const closeJob = async (job) => {
    const confirmed = window.confirm(
      `Are you sure you want to close "${job.title}"?`
    );

    if (!confirmed) return;

    setError("");

    try {
      await jobService.close(job.job_id);
      await loadJobs();
    } catch (err) {
      setError(getError(err));
    }
  };

  return (
    <section className="module-page">

      {/* Page heading */}
      <div className="page-heading">
        <div>
          <span className="eyebrow">
            RECRUITMENT WORKSPACE
          </span>

          <h1>Job Management</h1>

          <p>
            Create openings and manage your hiring requirements.
          </p>
        </div>

        <div className="heading-actions">
          <button
            className="secondary-button"
            onClick={loadJobs}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            className="primary-button"
            onClick={openCreate}
          >
            <Plus size={17} />
            Create Job
          </button>
        </div>
      </div>

      {/* Search and filters */}
      <div className="module-toolbar">

        <div className="search-box">
          <Search size={17} />

          <input
            placeholder="Search jobs by title or location..."
            value={query}
            onChange={(event) =>
              setQuery(event.target.value)
            }
          />
        </div>

        <select
          value={status}
          onChange={(event) =>
            setStatus(event.target.value)
          }
        >
          <option value="all">All statuses</option>
          <option value="open">Open</option>
          <option value="closed">Closed</option>
        </select>

        <span className="result-count">
          {filteredJobs.length} jobs
        </span>
      </div>

      {/* Error */}
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {/* Loading */}
      {loading ? (
        <div className="loading-panel">
          Loading jobs...
        </div>
      ) : filteredJobs.length === 0 ? (

        /* Empty state */
        <div className="empty-state">
          <BriefcaseBusiness size={30} />

          <h3>No jobs found</h3>

          <p>
            Create your first opening or adjust your search.
          </p>

          <button
            className="primary-button"
            onClick={openCreate}
          >
            <Plus size={16} />
            Create Job
          </button>
        </div>

      ) : (

        /* Job cards */
        <div className="jobs-grid">

          {filteredJobs.map((job) => (
            <article
              className="job-card"
              key={job.job_id}
            >

              <div className="job-card-top">
                <span
                  className={`status-pill ${String(
                    job.status
                  ).toLowerCase()}`}
                >
                  {job.status}
                </span>

                <button
                  className="icon-button"
                  title="Edit job"
                  onClick={() => openEdit(job)}
                >
                  <Pencil size={16} />
                </button>
              </div>

              <h3>{job.title}</h3>

              <p className="job-location">
                {job.location || "Location not specified"}
                {" · "}
                {job.employment_type ||
                  "Employment type not specified"}
              </p>

              <div className="job-meta">
                <span>
                  {job.experience_min_years ?? "—"}
                  {" – "}
                  {job.experience_max_years ?? "—"}
                  {" years"}
                </span>

                <span>
                  {(job.required_skills || []).length}
                  {" required skills"}
                </span>
              </div>

              <p className="job-description">
                {job.description}
              </p>

              <div className="skill-list">
                {(job.required_skills || [])
                  .slice(0, 4)
                  .map((skill) => (
                    <span key={skill}>
                      {skill}
                    </span>
                  ))}
              </div>

              <div className="job-card-footer">
                <small>
                  Created{" "}
                  {job.created_at
                    ? new Date(
                        job.created_at
                      ).toLocaleDateString()
                    : "—"}
                </small>

                {String(job.status).toLowerCase() ===
                  "open" && (
                  <button
                    className="text-danger"
                    onClick={() => closeJob(job)}
                  >
                    Close position
                  </button>
                )}
              </div>

            </article>
          ))}

        </div>
      )}

      {/* Create / Edit modal */}
      {modal && (
        <div
          className="modal-backdrop"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              setModal(false);
            }
          }}
        >

          <form
            className="modal-card"
            onSubmit={handleSubmit}
          >

            <div className="modal-header">
              <div>
                <span className="eyebrow">
                  JOB DETAILS
                </span>

                <h2>
                  {editing
                    ? "Edit Job"
                    : "Create a Job Opening"}
                </h2>
              </div>

              <button
                type="button"
                className="icon-button"
                onClick={() => setModal(false)}
              >
                <X />
              </button>
            </div>

            <div className="form-grid">

              <label className="span-2">
                Job Title *

                <input
                  name="title"
                  required
                  minLength={2}
                  value={form.title}
                  onChange={handleChange}
                />
              </label>

              <label>
                Location

                <input
                  name="location"
                  value={form.location || ""}
                  onChange={handleChange}
                />
              </label>

              <label>
                Employment Type

                <select
                  name="employment_type"
                  value={form.employment_type}
                  onChange={handleChange}
                >
                  <option>Full-time</option>
                  <option>Part-time</option>
                  <option>Contract</option>
                  <option>Internship</option>
                  <option>Temporary</option>
                </select>
              </label>

              <label>
                Minimum Experience (Years)

                <input
                  type="number"
                  name="experience_min_years"
                  min="0"
                  value={form.experience_min_years}
                  onChange={handleChange}
                />
              </label>

              <label>
                Maximum Experience (Years)

                <input
                  type="number"
                  name="experience_max_years"
                  min="0"
                  value={form.experience_max_years}
                  onChange={handleChange}
                />
              </label>

              <label className="span-2">
                Required Skills

                <input
                  placeholder="Python, FastAPI, PostgreSQL"
                  value={skills}
                  onChange={(event) =>
                    setSkills(event.target.value)
                  }
                />

                <small>
                  Separate skills with commas.
                </small>
              </label>

              <label className="span-2">
                Job Description *

                <textarea
                  name="description"
                  required
                  minLength={10}
                  rows={5}
                  value={form.description}
                  onChange={handleChange}
                />
              </label>

              <label className="span-2">
                Qualifications

                <textarea
                  name="qualifications"
                  rows={2}
                  value={form.qualifications || ""}
                  onChange={handleChange}
                />
              </label>

            </div>

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            <div className="modal-actions">

              <button
                type="button"
                className="secondary-button"
                onClick={() => setModal(false)}
              >
                Cancel
              </button>

              <button
                className="primary-button"
                disabled={saving}
              >
                {saving
                  ? "Saving..."
                  : editing
                    ? "Save Changes"
                    : "Create Job"}
              </button>

            </div>

          </form>
        </div>
      )}

    </section>
  );
}