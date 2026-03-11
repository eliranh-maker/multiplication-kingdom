"use client";

import { useSession, signOut } from "next-auth/react";
import { useEffect, useState, useCallback } from "react";
import type { Analysis, PatternsResult } from "@/types";

// ─── Color palette ───────────────────────────────────────────────────────────
const C = {
  bg: "#0f0a1e",
  card: "#1a1230",
  cardBorder: "#2e2050",
  accent: "#7c3aed",
  accentLight: "#a78bfa",
  danger: "#ef4444",
  warn: "#f59e0b",
  success: "#10b981",
  text: "#e2d9f3",
  muted: "#7c6fa0",
} as const;

// ─── Utilities ────────────────────────────────────────────────────────────────
function riskColor(level: string | null | undefined): string {
  if (level === "גבוה") return C.danger;
  if (level === "בינוני") return C.warn;
  return C.success;
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString("he-IL", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

// ─── Shared small components ──────────────────────────────────────────────────
function RiskBadge({ level }: { level: string | null | undefined }) {
  const color = riskColor(level);
  return (
    <span
      style={{
        backgroundColor: color + "22",
        color,
        border: `1px solid ${color}55`,
        borderRadius: 4,
        padding: "2px 10px",
        fontSize: 12,
        fontWeight: 600,
        whiteSpace: "nowrap",
      }}
    >
      {level ?? "לא ידוע"}
    </span>
  );
}

function TagList({ items }: { items: string[] }) {
  if (!items?.length) return null;
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
      {items.map((item, i) => (
        <span
          key={i}
          style={{
            backgroundColor: C.cardBorder,
            color: C.text,
            borderRadius: 4,
            padding: "3px 10px",
            fontSize: 13,
          }}
        >
          {item}
        </span>
      ))}
    </div>
  );
}

function NumberedList({ items, color = C.text }: { items: string[]; color?: string }) {
  if (!items?.length) return null;
  return (
    <div>
      {items.map((item, i) => (
        <div
          key={i}
          style={{
            display: "flex",
            gap: 10,
            padding: "6px 10px",
            backgroundColor: C.accent + "12",
            borderRadius: 4,
            marginBottom: 6,
            color,
            fontSize: 13,
            lineHeight: 1.6,
          }}
        >
          <span style={{ color: C.muted, flexShrink: 0 }}>{i + 1}.</span>
          <span>{item}</span>
        </div>
      ))}
    </div>
  );
}

function CopyButton({ text, label = "העתק" }: { text: string; label?: string }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // ignore
    }
  };
  return (
    <button
      onClick={copy}
      style={{
        backgroundColor: copied ? C.success + "22" : C.accent + "22",
        color: copied ? C.success : C.accentLight,
        border: `1px solid ${copied ? C.success : C.accent}55`,
        borderRadius: 4,
        padding: "4px 14px",
        fontSize: 12,
        cursor: "pointer",
        flexShrink: 0,
      }}
    >
      {copied ? "הועתק ✓" : label}
    </button>
  );
}

function SectionBox({
  title,
  color = C.accentLight,
  children,
}: {
  title: string;
  color?: string;
  children: React.ReactNode;
}) {
  return (
    <div
      style={{
        backgroundColor: C.card,
        border: `1px solid ${C.cardBorder}`,
        borderRadius: 8,
        padding: "16px 20px",
        marginBottom: 14,
      }}
    >
      <h3 style={{ color, fontSize: 13, fontWeight: 700, marginBottom: 12, textTransform: "uppercase", letterSpacing: "0.5px" }}>
        {title}
      </h3>
      {children}
    </div>
  );
}

// ─── Analysis Modal ───────────────────────────────────────────────────────────
function AnalysisModal({
  analysis,
  onClose,
  onDelete,
}: {
  analysis: Analysis;
  onClose: () => void;
  onDelete: (id: string) => void;
}) {
  const data = analysis.analysis;
  const dd = analysis.churn_deep_dive;

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        backgroundColor: "rgba(0,0,0,0.85)",
        zIndex: 1000,
        overflowY: "auto",
        padding: "20px 16px 40px",
      }}
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      <div
        style={{
          backgroundColor: C.bg,
          border: `1px solid ${C.cardBorder}`,
          borderRadius: 12,
          width: "100%",
          maxWidth: 780,
          margin: "0 auto",
          padding: "28px 32px",
        }}
      >
        {/* Header */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-start",
            marginBottom: 24,
            flexWrap: "wrap",
            gap: 12,
          }}
        >
          <div>
            <h2 style={{ color: C.accentLight, fontSize: 22, fontWeight: 700 }}>
              {analysis.client_name}
            </h2>
            <div style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>
              עודכן {formatDate(analysis.updated_at)} · גרסה {analysis.version}
            </div>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <RiskBadge level={analysis.churn_risk} />
            {analysis.churn_announced && (
              <span style={{ color: C.danger, fontSize: 13, fontWeight: 600, padding: "2px 8px" }}>
                ⚠ עזיבה מוכרזת
              </span>
            )}
            <button
              onClick={() => {
                if (confirm(`למחוק את הניתוח של ${analysis.client_name}?`)) {
                  onDelete(analysis.id);
                  onClose();
                }
              }}
              style={{
                backgroundColor: C.danger + "22",
                color: C.danger,
                border: `1px solid ${C.danger}44`,
                borderRadius: 4,
                padding: "4px 12px",
                fontSize: 13,
                cursor: "pointer",
              }}
            >
              מחק
            </button>
            <button
              onClick={onClose}
              style={{
                backgroundColor: C.cardBorder,
                color: C.text,
                border: "none",
                borderRadius: 4,
                padding: "4px 16px",
                fontSize: 13,
                cursor: "pointer",
              }}
            >
              סגור ✕
            </button>
          </div>
        </div>

        {/* Summary */}
        <div
          style={{
            backgroundColor: C.accent + "18",
            border: `1px solid ${C.accent}55`,
            borderRadius: 8,
            padding: "18px 22px",
            marginBottom: 14,
          }}
        >
          <h3
            style={{
              color: C.accentLight,
              fontSize: 13,
              fontWeight: 700,
              marginBottom: 10,
              textTransform: "uppercase",
              letterSpacing: "0.5px",
            }}
          >
            סיכום
          </h3>
          <p style={{ color: C.text, lineHeight: 1.9, fontSize: 15 }}>{data.summary}</p>
        </div>

        {/* Pains */}
        {data.pains?.length > 0 && (
          <SectionBox title="כאבים ובעיות">
            <TagList items={data.pains} />
          </SectionBox>
        )}

        {/* Service Quality */}
        <SectionBox title="איכות שירות">
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: data.serviceQuality?.issues?.length ? 12 : 0 }}>
            <div>
              <div style={{ color: C.muted, fontSize: 11, marginBottom: 4 }}>זמן תגובה</div>
              <div style={{ color: C.text, fontSize: 14 }}>{data.serviceQuality?.responseTime}</div>
            </div>
            <div>
              <div style={{ color: C.muted, fontSize: 11, marginBottom: 4 }}>טון</div>
              <div style={{ color: C.text, fontSize: 14 }}>{data.serviceQuality?.tone}</div>
            </div>
          </div>
          {data.serviceQuality?.issues?.length > 0 && (
            <>
              <div style={{ color: C.muted, fontSize: 11, marginBottom: 8 }}>בעיות שזוהו</div>
              <TagList items={data.serviceQuality.issues} />
            </>
          )}
        </SectionBox>

        {/* Churn Risk */}
        <SectionBox title="סיכון עזיבה" color={riskColor(data.churnRisk?.level)}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 10 }}>
            <RiskBadge level={data.churnRisk?.level} />
            {data.churnRisk?.announced && (
              <span style={{ color: C.danger, fontSize: 13 }}>הוכרז על עזיבה</span>
            )}
          </div>
          <p style={{ color: C.text, fontSize: 14, lineHeight: 1.8 }}>{data.churnRisk?.reasoning}</p>
        </SectionBox>

        {/* Next Meeting */}
        <SectionBox title="הכנה לשיחה הבאה">
          {data.nextMeeting?.openTopics?.length > 0 && (
            <div style={{ marginBottom: 12 }}>
              <div style={{ color: C.muted, fontSize: 11, marginBottom: 8 }}>נושאים פתוחים</div>
              <TagList items={data.nextMeeting.openTopics} />
            </div>
          )}
          {data.nextMeeting?.expectedQuestions?.length > 0 && (
            <div style={{ marginBottom: 12 }}>
              <div style={{ color: C.muted, fontSize: 11, marginBottom: 8 }}>שאלות צפויות</div>
              <TagList items={data.nextMeeting.expectedQuestions} />
            </div>
          )}
          {data.nextMeeting?.recommendation && (
            <div
              style={{
                padding: "10px 14px",
                backgroundColor: C.accent + "18",
                borderRadius: 6,
                borderRight: `3px solid ${C.accent}`,
              }}
            >
              <div style={{ color: C.muted, fontSize: 11, marginBottom: 4 }}>המלצה</div>
              <div style={{ color: C.text, fontSize: 14 }}>{data.nextMeeting.recommendation}</div>
            </div>
          )}
        </SectionBox>

        {/* Key Insight */}
        {data.keyInsight && (
          <div
            style={{
              backgroundColor: C.success + "15",
              border: `1px solid ${C.success}44`,
              borderRadius: 8,
              padding: "14px 18px",
              marginBottom: 14,
              borderRight: `3px solid ${C.success}`,
            }}
          >
            <div style={{ color: C.success, fontSize: 11, fontWeight: 700, marginBottom: 6 }}>
              💡 תובנה מרכזית
            </div>
            <p style={{ color: C.text, fontSize: 14, lineHeight: 1.8 }}>{data.keyInsight}</p>
          </div>
        )}

        {/* ── Churn Deep Dive ── */}
        {dd && (
          <div
            style={{
              backgroundColor: C.danger + "0d",
              border: `2px solid ${C.danger}55`,
              borderRadius: 10,
              padding: "24px",
              marginTop: 8,
            }}
          >
            <h3
              style={{
                color: C.danger,
                fontSize: 16,
                fontWeight: 700,
                marginBottom: 22,
                borderBottom: `1px solid ${C.danger}33`,
                paddingBottom: 12,
              }}
            >
              🔴 ניתוח עזיבה מעמיק
            </h3>

            {/* Root Cause */}
            <div style={{ marginBottom: 18 }}>
              <div style={{ color: C.danger, fontSize: 11, fontWeight: 700, marginBottom: 6, textTransform: "uppercase" }}>
                סיבת שורש
              </div>
              <p style={{ color: C.text, fontSize: 14, lineHeight: 1.8 }}>{dd.rootCause}</p>
              <div style={{ color: C.muted, fontSize: 11, marginTop: 10, marginBottom: 4 }}>סיבה גלויה</div>
              <p style={{ color: C.text, fontSize: 13 }}>{dd.surfaceCause}</p>
            </div>

            {/* Warning Signals */}
            {dd.warningSignals?.length > 0 && (
              <div style={{ marginBottom: 18 }}>
                <div style={{ color: C.warn, fontSize: 11, fontWeight: 700, marginBottom: 8, textTransform: "uppercase" }}>
                  אותות אזהרה
                </div>
                {dd.warningSignals.map((s, i) => (
                  <div
                    key={i}
                    style={{
                      padding: "7px 12px",
                      backgroundColor: C.warn + "15",
                      borderRadius: 4,
                      color: C.text,
                      fontSize: 13,
                      marginBottom: 6,
                      borderRight: `3px solid ${C.warn}`,
                    }}
                  >
                    ⚠ {s}
                  </div>
                ))}
              </div>
            )}

            {/* Timeline + Revenue */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 18 }}>
              {dd.timelineEstimate && (
                <div>
                  <div style={{ color: C.muted, fontSize: 11, marginBottom: 4 }}>ציר זמן משוער</div>
                  <p style={{ color: C.text, fontSize: 14 }}>{dd.timelineEstimate}</p>
                </div>
              )}
              {dd.revenueImpact && (
                <div>
                  <div style={{ color: C.muted, fontSize: 11, marginBottom: 4 }}>השפעה כספית</div>
                  <p style={{ color: C.text, fontSize: 14 }}>{dd.revenueImpact}</p>
                </div>
              )}
            </div>

            {/* What Could Have Been Done */}
            {dd.whatCouldHaveBeenDone?.length > 0 && (
              <div style={{ marginBottom: 18 }}>
                <div style={{ color: C.accentLight, fontSize: 11, fontWeight: 700, marginBottom: 8, textTransform: "uppercase" }}>
                  מה ניתן היה לעשות
                </div>
                <NumberedList items={dd.whatCouldHaveBeenDone} />
              </div>
            )}

            {/* Retention Chance + Script */}
            <div style={{ marginBottom: 18 }}>
              {dd.retentionChance && (
                <div style={{ marginBottom: 10 }}>
                  <div style={{ color: C.muted, fontSize: 11, marginBottom: 4 }}>סיכוי שימור</div>
                  <span
                    style={{
                      color: C.text,
                      fontSize: 14,
                      backgroundColor: C.cardBorder,
                      padding: "2px 10px",
                      borderRadius: 4,
                    }}
                  >
                    {dd.retentionChance}
                  </span>
                </div>
              )}
              {dd.retentionScript && (
                <div>
                  <div style={{ color: C.muted, fontSize: 11, marginBottom: 6 }}>תסריט שימור מוצע</div>
                  <p
                    style={{
                      color: C.text,
                      fontSize: 13,
                      lineHeight: 1.8,
                      backgroundColor: C.card,
                      padding: "12px",
                      borderRadius: 6,
                      borderRight: `3px solid ${C.accentLight}`,
                    }}
                  >
                    {dd.retentionScript}
                  </p>
                </div>
              )}
            </div>

            {/* Manager Alert */}
            {dd.managerAlert && (
              <div
                style={{
                  padding: "14px 18px",
                  backgroundColor: C.danger + "20",
                  borderRadius: 6,
                  marginBottom: 18,
                  border: `1px solid ${C.danger}44`,
                }}
              >
                <div style={{ color: C.danger, fontSize: 12, fontWeight: 700, marginBottom: 6 }}>
                  🚨 התראה למנהל
                </div>
                <p style={{ color: C.text, fontSize: 14, lineHeight: 1.8 }}>{dd.managerAlert}</p>
              </div>
            )}

            {/* Retention Email */}
            {dd.retentionEmail && (
              <div
                style={{
                  backgroundColor: C.card,
                  borderRadius: 8,
                  padding: "18px 20px",
                  marginBottom: 18,
                  border: `1px solid ${C.cardBorder}`,
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    marginBottom: 14,
                  }}
                >
                  <div style={{ color: C.accentLight, fontSize: 13, fontWeight: 700 }}>
                    ✉ טיוטת מייל שימור
                  </div>
                  <CopyButton
                    text={`נושא: ${dd.retentionEmail.subject}\n\n${dd.retentionEmail.body}`}
                    label="העתק מייל"
                  />
                </div>
                <div
                  style={{
                    color: C.muted,
                    fontSize: 12,
                    marginBottom: 10,
                    padding: "6px 10px",
                    backgroundColor: C.bg,
                    borderRadius: 4,
                  }}
                >
                  נושא: <span style={{ color: C.text }}>{dd.retentionEmail.subject}</span>
                </div>
                <pre
                  style={{
                    color: C.text,
                    fontSize: 13,
                    lineHeight: 1.9,
                    padding: "14px",
                    backgroundColor: C.bg,
                    borderRadius: 6,
                    whiteSpace: "pre-wrap",
                    fontFamily: "inherit",
                    direction: "rtl",
                  }}
                >
                  {dd.retentionEmail.body}
                </pre>
              </div>
            )}

            {/* Lesson Learned */}
            {dd.lessonLearned && (
              <div
                style={{
                  borderTop: `1px solid ${C.cardBorder}`,
                  paddingTop: 14,
                }}
              >
                <div style={{ color: C.muted, fontSize: 11, marginBottom: 6 }}>לקח עיקרי</div>
                <p
                  style={{
                    color: C.text,
                    fontSize: 14,
                    fontStyle: "italic",
                    lineHeight: 1.8,
                  }}
                >
                  &ldquo;{dd.lessonLearned}&rdquo;
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

// ─── Analysis Card ────────────────────────────────────────────────────────────
function AnalysisCard({
  analysis,
  onClick,
}: {
  analysis: Analysis;
  onClick: () => void;
}) {
  const [hovered, setHovered] = useState(false);
  const data = analysis.analysis;

  return (
    <div
      onClick={onClick}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      style={{
        backgroundColor: C.card,
        border: `1px solid ${hovered ? C.accent : C.cardBorder}`,
        borderRadius: 8,
        padding: "16px 20px",
        marginBottom: 10,
        cursor: "pointer",
        transition: "border-color 0.15s",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12 }}>
        <div style={{ minWidth: 0 }}>
          <div style={{ color: C.text, fontSize: 16, fontWeight: 600 }}>
            {analysis.client_name}
          </div>
          <div style={{ color: C.muted, fontSize: 12, marginTop: 3 }}>
            {formatDate(analysis.updated_at)} · גרסה {analysis.version}
          </div>
        </div>
        <div style={{ display: "flex", gap: 6, flexShrink: 0 }}>
          <RiskBadge level={analysis.churn_risk} />
          {analysis.churn_announced && (
            <span style={{ color: C.danger, fontSize: 11, padding: "2px 6px" }}>⚠ הוכרז</span>
          )}
        </div>
      </div>
      {data.summary && (
        <p
          style={{
            color: C.muted,
            fontSize: 13,
            marginTop: 10,
            lineHeight: 1.6,
            overflow: "hidden",
            display: "-webkit-box",
            WebkitLineClamp: 2,
            WebkitBoxOrient: "vertical" as const,
          }}
        >
          {data.summary}
        </p>
      )}
    </div>
  );
}

// ─── New Analysis Tab ─────────────────────────────────────────────────────────
function NewAnalysisTab({ onSuccess }: { onSuccess: () => void }) {
  const [clientName, setClientName] = useState("");
  const [transcript, setTranscript] = useState("");
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async () => {
    if (!clientName.trim() || !transcript.trim()) {
      setError("יש למלא שם לקוח ושיחה");
      return;
    }
    setLoading(true);
    setError(null);
    setStatus(null);
    try {
      const res = await fetch("/api/analyses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ clientName: clientName.trim(), transcript: transcript.trim() }),
      });
      const data = await res.json() as { status?: string; error?: string };
      if (!res.ok) throw new Error(data.error ?? "שגיאה בניתוח");
      setStatus(data.status ?? "created");
      setClientName("");
      setTranscript("");
      onSuccess();
    } catch (err) {
      setError(err instanceof Error ? err.message : "שגיאה לא ידועה");
    } finally {
      setLoading(false);
    }
  };

  const inputStyle: React.CSSProperties = {
    width: "100%",
    backgroundColor: C.card,
    border: `1px solid ${C.cardBorder}`,
    borderRadius: 8,
    color: C.text,
    padding: "11px 14px",
    fontSize: 14,
    outline: "none",
    fontFamily: "inherit",
  };

  const statusMsg: Record<string, string> = {
    duplicate: "⚠ שיחה זו כבר קיימת במערכת",
    updated: "✓ ניתוח עודכן בהצלחה",
    created: "✓ ניתוח חדש נוצר בהצלחה",
  };

  return (
    <div style={{ maxWidth: 640 }}>
      <div style={{ marginBottom: 16 }}>
        <label style={{ color: C.muted, fontSize: 13, display: "block", marginBottom: 8 }}>
          שם לקוח
        </label>
        <input
          type="text"
          value={clientName}
          onChange={(e) => setClientName(e.target.value)}
          placeholder="הכנס שם לקוח..."
          style={inputStyle}
        />
      </div>
      <div style={{ marginBottom: 20 }}>
        <label style={{ color: C.muted, fontSize: 13, display: "block", marginBottom: 8 }}>
          שיחת וואטסאפ
        </label>
        <textarea
          value={transcript}
          onChange={(e) => setTranscript(e.target.value)}
          placeholder="הדבק את השיחה כאן..."
          rows={14}
          style={{ ...inputStyle, resize: "vertical", lineHeight: 1.7 }}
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
          }}
        >
          {error}
        </div>
      )}
      {status && (
        <div
          style={{
            color: status === "duplicate" ? C.warn : C.success,
            backgroundColor: (status === "duplicate" ? C.warn : C.success) + "15",
            border: `1px solid ${(status === "duplicate" ? C.warn : C.success)}33`,
            borderRadius: 6,
            padding: "10px 14px",
            fontSize: 13,
            marginBottom: 16,
          }}
        >
          {statusMsg[status] ?? status}
        </div>
      )}

      <button
        onClick={handleSubmit}
        disabled={loading}
        style={{
          backgroundColor: loading ? C.accent + "80" : C.accent,
          color: "white",
          border: "none",
          borderRadius: 8,
          padding: "12px 32px",
          fontSize: 15,
          fontWeight: 600,
          cursor: loading ? "not-allowed" : "pointer",
        }}
      >
        {loading ? "מנתח... ⏳" : "נתח שיחה"}
      </button>
    </div>
  );
}

// ─── Patterns Panel ───────────────────────────────────────────────────────────
function PatternsPanel({ patterns }: { patterns: PatternsResult }) {
  return (
    <div
      style={{
        backgroundColor: C.warn + "0d",
        border: `1px solid ${C.warn}44`,
        borderRadius: 10,
        padding: "22px",
        marginBottom: 24,
      }}
    >
      <h3 style={{ color: C.warn, fontSize: 15, fontWeight: 700, marginBottom: 16 }}>
        📊 ניתוח דפוסי עזיבה
      </h3>
      {patterns.summary && (
        <p style={{ color: C.text, fontSize: 14, lineHeight: 1.8, marginBottom: 16 }}>
          {patterns.summary}
        </p>
      )}
      {patterns.commonPatterns?.length > 0 && (
        <div style={{ marginBottom: 14 }}>
          <div style={{ color: C.muted, fontSize: 11, marginBottom: 8, textTransform: "uppercase" }}>
            דפוסים נפוצים
          </div>
          <TagList items={patterns.commonPatterns} />
        </div>
      )}
      {patterns.rootCauses?.length > 0 && (
        <div style={{ marginBottom: 14 }}>
          <div style={{ color: C.muted, fontSize: 11, marginBottom: 8, textTransform: "uppercase" }}>
            סיבות שורש
          </div>
          <TagList items={patterns.rootCauses} />
        </div>
      )}
      {patterns.recommendations?.length > 0 && (
        <div style={{ marginBottom: 14 }}>
          <div style={{ color: C.muted, fontSize: 11, marginBottom: 8, textTransform: "uppercase" }}>
            המלצות
          </div>
          <NumberedList items={patterns.recommendations} />
        </div>
      )}
      {patterns.riskIndicators?.length > 0 && (
        <div>
          <div style={{ color: C.muted, fontSize: 11, marginBottom: 8, textTransform: "uppercase" }}>
            מדדי סיכון לעתיד
          </div>
          <TagList items={patterns.riskIndicators} />
        </div>
      )}
    </div>
  );
}

// ─── Main Dashboard ───────────────────────────────────────────────────────────
export default function DashboardPage() {
  const { status: authStatus } = useSession();
  const [tab, setTab] = useState<"new" | "history" | "churned">("history");
  const [analyses, setAnalyses] = useState<Analysis[]>([]);
  const [selected, setSelected] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [patterns, setPatterns] = useState<PatternsResult | null>(null);
  const [patternsLoading, setPatternsLoading] = useState(false);

  const fetchAnalyses = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/analyses");
      const data = (await res.json()) as Analysis[];
      if (Array.isArray(data)) setAnalyses(data);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAnalyses();
  }, [fetchAnalyses]);

  const deleteAnalysis = async (id: string) => {
    await fetch(`/api/analyses?id=${id}`, { method: "DELETE" });
    setAnalyses((prev) => prev.filter((a) => a.id !== id));
  };

  const analyzePatterns = async () => {
    const churned = analyses.filter((a) => a.churn_announced || a.churn_risk === "גבוה");
    setPatternsLoading(true);
    try {
      const res = await fetch("/api/patterns", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ analyses: churned }),
      });
      const data = (await res.json()) as PatternsResult;
      setPatterns(data);
    } finally {
      setPatternsLoading(false);
    }
  };

  const churned = analyses.filter((a) => a.churn_announced || a.churn_risk === "גבוה");

  if (authStatus === "loading") {
    return (
      <div
        style={{
          minHeight: "100vh",
          backgroundColor: C.bg,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          color: C.muted,
          fontSize: 16,
        }}
      >
        טוען...
      </div>
    );
  }

  const tabBtn = (id: typeof tab, label: string, count?: number, countColor: string = C.accent) => (
    <button
      onClick={() => setTab(id)}
      style={{
        backgroundColor: tab === id ? C.accent : "transparent",
        color: tab === id ? "white" : C.muted,
        border: `1px solid ${tab === id ? C.accent : C.cardBorder}`,
        borderRadius: 8,
        padding: "8px 20px",
        fontSize: 14,
        fontWeight: tab === id ? 600 : 400,
        cursor: "pointer",
        display: "flex",
        alignItems: "center",
        gap: 6,
      }}
    >
      {label}
      {count !== undefined && count > 0 && (
        <span
          style={{
            backgroundColor: countColor + "44",
            color: countColor,
            borderRadius: 10,
            padding: "0px 7px",
            fontSize: 11,
            fontWeight: 700,
          }}
        >
          {count}
        </span>
      )}
    </button>
  );

  return (
    <div style={{ minHeight: "100vh", backgroundColor: C.bg, color: C.text }}>
      {/* Header */}
      <div
        style={{
          borderBottom: `1px solid ${C.cardBorder}`,
          padding: "14px 32px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          position: "sticky",
          top: 0,
          backgroundColor: C.bg,
          zIndex: 100,
        }}
      >
        <div>
          <span style={{ color: C.accentLight, fontSize: 18, fontWeight: 700 }}>
            זיו שיפר ושות׳
          </span>
          <span style={{ color: C.muted, fontSize: 13, marginRight: 12 }}>
            ניתוח שיחות לקוח
          </span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <span style={{ color: C.muted, fontSize: 13 }}>{analyses.length} ניתוחים</span>
          <button
            onClick={() => signOut({ callbackUrl: "/login" })}
            style={{
              backgroundColor: "transparent",
              color: C.muted,
              border: `1px solid ${C.cardBorder}`,
              borderRadius: 6,
              padding: "6px 14px",
              fontSize: 13,
              cursor: "pointer",
            }}
          >
            התנתק
          </button>
        </div>
      </div>

      {/* Content */}
      <div style={{ maxWidth: 920, margin: "0 auto", padding: "28px 24px" }}>
        {/* Tabs */}
        <div style={{ display: "flex", gap: 8, marginBottom: 28 }}>
          {tabBtn("new", "ניתוח חדש +")}
          {tabBtn("history", "היסטוריה", analyses.length, C.accentLight)}
          {tabBtn("churned", "עזבו", churned.length, C.danger)}
        </div>

        {/* ── Tab: New Analysis ── */}
        {tab === "new" && <NewAnalysisTab onSuccess={fetchAnalyses} />}

        {/* ── Tab: History ── */}
        {tab === "history" && (
          <div>
            {loading ? (
              <div style={{ color: C.muted, textAlign: "center", padding: 60, fontSize: 15 }}>
                טוען ניתוחים...
              </div>
            ) : analyses.length === 0 ? (
              <div
                style={{
                  color: C.muted,
                  textAlign: "center",
                  padding: 60,
                  border: `1px dashed ${C.cardBorder}`,
                  borderRadius: 8,
                }}
              >
                אין ניתוחים עדיין. הדבק שיחה בלשונית &ldquo;ניתוח חדש&rdquo;.
              </div>
            ) : (
              analyses.map((a) => (
                <AnalysisCard key={a.id} analysis={a} onClick={() => setSelected(a)} />
              ))
            )}
          </div>
        )}

        {/* ── Tab: Churned ── */}
        {tab === "churned" && (
          <div>
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: 20,
              }}
            >
              <div style={{ color: C.muted, fontSize: 14 }}>
                {churned.length} לקוחות בסיכון גבוה / עזיבה מוכרזת
              </div>
              <button
                onClick={analyzePatterns}
                disabled={patternsLoading || churned.length === 0}
                style={{
                  backgroundColor: patternsLoading ? C.warn + "22" : C.warn + "15",
                  color: C.warn,
                  border: `1px solid ${C.warn}44`,
                  borderRadius: 8,
                  padding: "8px 20px",
                  fontSize: 14,
                  fontWeight: 600,
                  cursor: patternsLoading || churned.length === 0 ? "not-allowed" : "pointer",
                }}
              >
                {patternsLoading ? "מנתח דפוסים..." : "נתח דפוסים 📊"}
              </button>
            </div>

            {patterns && <PatternsPanel patterns={patterns} />}

            {churned.length === 0 ? (
              <div
                style={{
                  color: C.muted,
                  textAlign: "center",
                  padding: 60,
                  border: `1px dashed ${C.cardBorder}`,
                  borderRadius: 8,
                }}
              >
                אין לקוחות בסיכון גבוה כרגע 🎉
              </div>
            ) : (
              churned.map((a) => (
                <AnalysisCard key={a.id} analysis={a} onClick={() => setSelected(a)} />
              ))
            )}
          </div>
        )}
      </div>

      {/* Modal */}
      {selected && (
        <AnalysisModal
          analysis={selected}
          onClose={() => setSelected(null)}
          onDelete={deleteAnalysis}
        />
      )}
    </div>
  );
}
