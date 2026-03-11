/**
 * Airtable Automation Script
 * זיו שיפר ושות׳ — שליחת שיחות לניתוח
 *
 * הגדרה בסקריפט של Airtable Automation:
 *  1. צור Automation עם טריגר "Record updated" או "Record created"
 *  2. הוסף Action → "Run script"
 *  3. הדבק את הסקריפט הזה
 *  4. הגדר את הקבועים למטה
 */

// ─── הגדרות ────────────────────────────────────────────────────────────────────
const WEBHOOK_URL = "https://your-domain.vercel.app/api/webhook"; // ← שנה לדומיין שלך
const WEBHOOK_SECRET = "your-webhook-secret-here"; // ← חייב להתאים ל-WEBHOOK_SECRET ב-.env

// שמות העמודות בטבלת Airtable (שנה בהתאם):
const FIELD_CLIENT_NAME = "Client Name";   // שם הלקוח
const FIELD_TRANSCRIPT  = "Transcript";    // שיחת הוואטסאפ
// ──────────────────────────────────────────────────────────────────────────────

const inputConfig = input.config();
const recordId = inputConfig.recordId;

// קבל את הרשומה מ-Airtable
const table = base.getTable("Table 1"); // ← שנה לשם הטבלה שלך
const record = await table.selectRecordAsync(recordId);

if (!record) {
  output.set("result", "Error: record not found");
  throw new Error("Record not found: " + recordId);
}

const clientName = record.getCellValueAsString(FIELD_CLIENT_NAME);
const transcript  = record.getCellValueAsString(FIELD_TRANSCRIPT);

if (!clientName || !transcript) {
  output.set("result", "Skipped: missing clientName or transcript");
  console.log("Skipping – missing fields");
  return;
}

console.log("Sending analysis request for:", clientName);

// שלח ל-webhook
let response;
try {
  response = await fetch(WEBHOOK_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-webhook-secret": WEBHOOK_SECRET,
    },
    body: JSON.stringify({
      recordId,
      clientName,
      transcript,
    }),
  });
} catch (err) {
  output.set("result", "Error: network failure – " + String(err));
  throw err;
}

const data = await response.json();

if (!response.ok) {
  console.error("Webhook error:", response.status, data);
  output.set("result", "Error: " + (data.error ?? response.status));
  throw new Error("Webhook returned " + response.status);
}

const statusMessages = {
  created:   "✓ ניתוח חדש נוצר",
  updated:   "✓ ניתוח עודכן (לקוח קיים)",
  duplicate: "⚠ שיחה כפולה — לא עודכן",
};

const msg = statusMessages[data.status] ?? "סטטוס לא ידוע: " + data.status;
console.log(msg, "| recordId:", recordId);
output.set("result", msg);
