"use client";

import { signIn } from "next-auth/react";
import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";

const C = {
  bg: "#0f0a1e",
  card: "#1a1230",
  cardBorder: "#2e2050",
  accent: "#7c3aed",
  accentLight: "#a78bfa",
  danger: "#ef4444",
  text: "#e2d9f3",
  muted: "#7c6fa0",
};

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    const result = await signIn("credentials", {
      username,
      password,
      redirect: false,
    });

    if (result?.error) {
      setError("שם משתמש או סיסמה שגויים");
      setLoading(false);
    } else {
      router.push("/dashboard");
    }
  };

  const inputStyle: React.CSSProperties = {
    width: "100%",
    backgroundColor: C.bg,
    border: `1px solid ${C.cardBorder}`,
    borderRadius: 8,
    color: C.text,
    padding: "11px 14px",
    fontSize: 14,
    outline: "none",
    fontFamily: "inherit",
    direction: "ltr",
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        backgroundColor: C.bg,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: 20,
      }}
    >
      <div
        style={{
          backgroundColor: C.card,
          border: `1px solid ${C.cardBorder}`,
          borderRadius: 12,
          padding: "40px 48px",
          width: "100%",
          maxWidth: 380,
        }}
      >
        <h1
          style={{
            color: C.accentLight,
            fontSize: 22,
            fontWeight: 700,
            marginBottom: 6,
            textAlign: "center",
          }}
        >
          זיו שיפר ושות׳
        </h1>
        <p
          style={{
            color: C.muted,
            fontSize: 13,
            textAlign: "center",
            marginBottom: 32,
          }}
        >
          מערכת ניתוח שיחות לקוח
        </p>

        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: 16 }}>
            <label
              style={{
                color: C.muted,
                fontSize: 13,
                display: "block",
                marginBottom: 8,
              }}
            >
              שם משתמש
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              style={inputStyle}
              autoComplete="username"
              required
            />
          </div>

          <div style={{ marginBottom: 24 }}>
            <label
              style={{
                color: C.muted,
                fontSize: 13,
                display: "block",
                marginBottom: 8,
              }}
            >
              סיסמה
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              style={inputStyle}
              autoComplete="current-password"
              required
            />
          </div>

          {error && (
            <div
              style={{
                color: C.danger,
                backgroundColor: C.danger + "15",
                border: `1px solid ${C.danger}33`,
                borderRadius: 6,
                padding: "10px 14px",
                fontSize: 13,
                marginBottom: 16,
                textAlign: "center",
              }}
            >
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            style={{
              width: "100%",
              backgroundColor: loading ? C.accent + "80" : C.accent,
              color: "white",
              border: "none",
              borderRadius: 8,
              padding: "12px",
              fontSize: 15,
              fontWeight: 600,
              cursor: loading ? "not-allowed" : "pointer",
            }}
          >
            {loading ? "מתחבר..." : "התחבר"}
          </button>
        </form>
      </div>
    </div>
  );
}
