import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { BriefcaseBusiness } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    company_name: "",
    name: "",
    email: "",
    password: "",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (field, value) => {
    setForm((previous) => ({ ...previous, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");

    if (form.password.length < 12) {
      setError("Password must contain at least 12 characters.");
      return;
    }

    setLoading(true);

    try {
      await register({
        company_name: form.company_name.trim(),
        name: form.name.trim(),
        email: form.email.trim(),
        password: form.password,
      });

      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Registration failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="auth-page">
      <section className="auth-card">
        <div className="brand">
          <div className="brand-icon"><BriefcaseBusiness size={23} /></div>
          <div>
            <h1>IntelliGlobe</h1>
            <p>Recruiter Intelligence Platform</p>
          </div>
        </div>

        <h2>Create your recruiter account</h2>
        <p className="muted">
          Register your organization and start recruiting.
        </p>

        <form onSubmit={handleSubmit}>
          <label>Company name</label>
          <input
            className="form-input"
            required
            minLength={2}
            maxLength={200}
            value={form.company_name}
            onChange={(e) => update("company_name", e.target.value)}
            placeholder="Your company"
          />

          <label>Your name</label>
          <input
            className="form-input"
            required
            minLength={2}
            maxLength={150}
            autoComplete="name"
            value={form.name}
            onChange={(e) => update("name", e.target.value)}
            placeholder="Full name"
          />

          <label>Work email</label>
          <input
            className="form-input"
            type="email"
            required
            autoComplete="email"
            value={form.email}
            onChange={(e) => update("email", e.target.value)}
            placeholder="name@company.com"
          />

          <label>Password</label>
          <input
            className="form-input"
            type="password"
            required
            minLength={12}
            maxLength={128}
            autoComplete="new-password"
            value={form.password}
            onChange={(e) => update("password", e.target.value)}
            placeholder="At least 12 characters"
          />

          {error && <div className="error-message">{error}</div>}

          <button className="primary-button full-width" disabled={loading}>
            {loading ? "Creating account..." : "Create account"}
          </button>
        </form>

        <p className="auth-footer">
          Already registered? <Link to="/login">Sign in</Link>
        </p>
      </section>
    </main>
  );
}