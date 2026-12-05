"use client";

import { useAuth } from "../auth/AuthProvider";
import { useEffect, useState } from "react";
import Link from "next/link";
import { ApiRequestError, fetchJson, userSafeErrorMessage } from "../../src/utils/api-errors";
import { track } from "../../src/telemetry/TelemetryService";
import { WebsiteBrand } from "../../uis/website/WebsiteIcon";
import styles from "./Login.module.css";

export default function LoginPage() {
  const { login, isLoading } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [passwordReset, setPasswordReset] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const websiteHref = `${process.env.NEXT_PUBLIC_WEBSITE_URL?.replace(/\/+$/, "") ?? ""}/uis/website`;

  useEffect(() => {
    document.title = "Sign in | TrackFlow";
    setPasswordReset(new URLSearchParams(window.location.search).get("passwordReset") === "success");
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);

    try {
      const { access_token } = await fetchJson<{ access_token: string }>("/api/backend/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      await login(access_token);
      track("auth_login_succeeded", { method: "password" });
    } catch (e) {
      let reason = "invalid_credentials";
      if (e instanceof ApiRequestError) {
        if (e.status === 422) reason = "invalid_format";
        else if (e.status === 403) reason = "account_disabled";
      }
      track("auth_login_failed", { reason, method: "password" });
      setError(userSafeErrorMessage(e, "Could not sign in. Check your connection and try again."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <Link href={websiteHref} className={styles.brand} aria-label="TrackFlow home"><WebsiteBrand /></Link>
        <Link href={websiteHref} className={styles.backLink}><span aria-hidden="true">←</span> Back to website</Link>
      </header>
      <div className={styles.layout}>
        <section className={styles.story} aria-labelledby="workspace-intro">
          <span className={styles.eyebrow}>THE TRACKFLOW WORKSPACE</span>
          <h2 id="workspace-intro">Good logistics.<br /><span>Great coordination.</span></h2>
          <p>Your people, proposals and daily operations. One place to keep things moving.</p>
          <div className={styles.journey} aria-hidden="true"><span>Request</span><i /><span>Review</span><i /><span>Move forward</span></div>
          <div className={styles.locations}><span className={styles.dot} />Los Angeles <span aria-hidden="true">↔</span> Zaragoza</div>
        </section>
        <section className={styles.card} aria-labelledby="login-heading">
          <span className={styles.cardEyebrow}>STAFF ACCESS</span>
          <h1 id="login-heading">Welcome back.</h1>
          <p className={styles.subtitle}>Sign in to your TrackFlow workspace.</p>
          <form onSubmit={handleSubmit} className={styles.form} aria-busy={submitting}>

        {passwordReset && (
          <div className={styles.success} role="status">
            Your password has been reset. Sign in with your new password.
          </div>
        )}

        {error && (
          <div id="login-error" className={styles.error} role="alert">{error}</div>
        )}

        <div>
          <label htmlFor="email">
            Email
          </label>
          <input
            id="email"
            type="email"
            required
            autoComplete="username"
            autoCapitalize="none"
            spellCheck={false}
            placeholder="you@company.com"
            aria-describedby={error ? "login-error" : undefined}
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={styles.input}
          />
        </div>

        <div>
          <label htmlFor="password">
            Password
          </label>
          <div className={styles.passwordField}><input
            id="password"
            type={showPassword ? "text" : "password"}
            required
            autoComplete="current-password"
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={styles.input}
          /><button type="button" className={styles.reveal} onClick={() => setShowPassword(value => !value)} aria-label={showPassword ? "Hide password" : "Show password"} aria-pressed={showPassword}>{showPassword ? "Hide" : "Show"}</button></div>
        </div>

        <div className={styles.forgot}>
          <Link href="/forgot-password">
            Forgot your password?
          </Link>
        </div>

        <button
          type="submit"
          disabled={submitting || isLoading}
          className={styles.submit}
        >
          {submitting ? "Signing in…" : <>Sign in <span aria-hidden="true">→</span></>}
        </button>

        <p className={styles.register}>
          New to the team?{" "}
          <Link href="/register">
            Request access
          </Link>
        </p>
      </form>
      <p className={styles.note}>For authorized TrackFlow staff. New accounts require approval.</p>
      </section>
      </div>
      <footer className={styles.footer}>Warehousing. Delivery. Returns. All connected.</footer>
    </div>
  );
}
