import React, { useState } from "react";

const fields = [
  { name: "userName", label: "Username", type: "text", autoComplete: "username" },
  { name: "firstName", label: "First Name", type: "text", autoComplete: "given-name" },
  { name: "lastName", label: "Last Name", type: "text", autoComplete: "family-name" },
  { name: "email", label: "Email", type: "email", autoComplete: "email" },
  { name: "password", label: "Password", type: "password", autoComplete: "new-password" },
];

export default function Register() {
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = Object.fromEntries(new FormData(form));

    setSubmitting(true);
    setMessage("");

    try {
      const response = await fetch("/djangoapp/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const result = await response.json();

      if (!response.ok) {
        setMessage(result.error || "Registration failed.");
        return;
      }

      form.reset();
      setMessage("Registration successful. You can now log in.");
    } catch {
      setMessage("Could not reach the registration service.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="container py-4">
      <h1>Sign Up</h1>
      <form onSubmit={handleSubmit}>
        {fields.map(({ name, label, type, autoComplete }) => (
          <div className="mb-3" key={name}>
            <label className="form-label" htmlFor={name}>{label}</label>
            <input
              className="form-control"
              id={name}
              name={name}
              type={type}
              autoComplete={autoComplete}
              required
            />
          </div>
        ))}
        <button className="btn btn-primary" type="submit" disabled={submitting}>
          Register
        </button>
        <p role="status">{message}</p>
      </form>
    </main>
  );
}