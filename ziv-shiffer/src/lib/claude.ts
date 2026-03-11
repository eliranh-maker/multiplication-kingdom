import Anthropic from "@anthropic-ai/sdk";
import type { AnalysisData, ChurnDeepDiveData, PatternsResult } from "@/types";

const client = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY });
const MODEL = "claude-sonnet-4-20250514";
const SYSTEM = "אתה מנתח שיחות לקוחות עבור משרד רואי חשבון ישראלי (זיו שיפר ושות'). ענה תמיד בעברית. היה תמציתי, ישיר ומעשי.";

function parseJson<T>(text: string): T {
  return JSON.parse(text.replace(/```json\n?|\n?```/g, "").trim()) as T;
}

export async function analyzeConversation(transcript: string): Promise<AnalysisData> {
  const response = await client.messages.create({
    model: MODEL,
    max_tokens: 2000,
    system: SYSTEM,
    messages: [
      {
        role: "user",
        content: `נתח את שיחת הוואטסאפ הבאה. ענה JSON בלבד (ללא markdown):
{
  "clientName": "שם הלקוח",
  "summary": "סיכום 3-4 משפטים",
  "pains": ["כאב 1", "כאב 2"],
  "serviceQuality": {
    "responseTime": "תיאור",
    "tone": "תיאור",
    "issues": ["בעיה 1"]
  },
  "churnRisk": {
    "level": "נמוך/בינוני/גבוה",
    "announced": false,
    "reasoning": "הסבר"
  },
  "nextMeeting": {
    "openTopics": ["נושא 1"],
    "expectedQuestions": ["שאלה 1"],
    "recommendation": "המלצה"
  },
  "keyInsight": "תובנה מרכזית"
}

השיחה:
${transcript}`,
      },
    ],
  });

  const text = response.content[0].type === "text" ? response.content[0].text : "{}";
  return parseJson<AnalysisData>(text);
}

export async function analyzeChurnDeepDive(transcript: string): Promise<ChurnDeepDiveData> {
  const response = await client.messages.create({
    model: MODEL,
    max_tokens: 3000,
    system: SYSTEM,
    messages: [
      {
        role: "user",
        content: `נתח את עזיבת הלקוח מהשיחה הבאה. ענה JSON בלבד (ללא markdown):
{
  "rootCause": "סיבת שורש",
  "surfaceCause": "סיבה גלויה",
  "warningSignals": ["אות 1", "אות 2", "אות 3"],
  "timelineEstimate": "הערכת ציר זמן",
  "whatCouldHaveBeenDone": ["פעולה 1", "פעולה 2", "פעולה 3"],
  "revenueImpact": "השפעה כספית משוערת",
  "similarityToPatterns": "דמיון לדפוסים קודמים",
  "retentionChance": "נמוך/בינוני/גבוה",
  "retentionScript": "תסריט שימור מוצע",
  "managerAlert": "התראה למנהל",
  "retentionEmail": {
    "subject": "נושא המייל",
    "body": "גוף המייל"
  },
  "lessonLearned": "לקח עיקרי"
}

השיחה:
${transcript}`,
      },
    ],
  });

  const text = response.content[0].type === "text" ? response.content[0].text : "{}";
  return parseJson<ChurnDeepDiveData>(text);
}

export async function analyzeChurnPatterns(analyses: unknown[]): Promise<PatternsResult> {
  const response = await client.messages.create({
    model: MODEL,
    max_tokens: 2000,
    system: SYSTEM,
    messages: [
      {
        role: "user",
        content: `נתח את מקרי העזיבה הבאים ומצא דפוסים משותפים. ענה JSON בלבד (ללא markdown):
{
  "commonPatterns": ["דפוס 1", "דפוס 2", "דפוס 3"],
  "rootCauses": ["סיבה 1", "סיבה 2"],
  "recommendations": ["המלצה 1", "המלצה 2", "המלצה 3"],
  "riskIndicators": ["מדד 1", "מדד 2"],
  "summary": "סיכום כולל"
}

נתוני הלקוחות שעזבו:
${JSON.stringify(analyses, null, 2)}`,
      },
    ],
  });

  const text = response.content[0].type === "text" ? response.content[0].text : "{}";
  return parseJson<PatternsResult>(text);
}
