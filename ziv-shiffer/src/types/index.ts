export interface ServiceQuality {
  responseTime: string;
  tone: string;
  issues: string[];
}

export interface ChurnRisk {
  level: "נמוך" | "בינוני" | "גבוה";
  announced: boolean;
  reasoning: string;
}

export interface NextMeeting {
  openTopics: string[];
  expectedQuestions: string[];
  recommendation: string;
}

export interface AnalysisData {
  clientName: string;
  summary: string;
  pains: string[];
  serviceQuality: ServiceQuality;
  churnRisk: ChurnRisk;
  nextMeeting: NextMeeting;
  keyInsight: string;
}

export interface RetentionEmail {
  subject: string;
  body: string;
}

export interface ChurnDeepDiveData {
  rootCause: string;
  surfaceCause: string;
  warningSignals: string[];
  timelineEstimate: string;
  whatCouldHaveBeenDone: string[];
  revenueImpact: string;
  similarityToPatterns: string;
  retentionChance: string;
  retentionScript: string;
  managerAlert: string;
  retentionEmail: RetentionEmail;
  lessonLearned: string;
}

export interface Analysis {
  id: string;
  created_at: string;
  updated_at: string;
  client_name: string;
  airtable_record_id: string | null;
  transcript_hash: string;
  churn_risk: string | null;
  churn_announced: boolean;
  analysis: AnalysisData;
  churn_deep_dive: ChurnDeepDiveData | null;
  version: number;
}

export interface PatternsResult {
  commonPatterns: string[];
  rootCauses: string[];
  recommendations: string[];
  riskIndicators: string[];
  summary: string;
}
