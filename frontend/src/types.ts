export type CaseStatus = "pending" | "running" | "completed" | "failed" | "cancelled";

export interface Citation {
  source: string;
  page: number | null;
  excerpt: string;
}

export interface LegalArgument {
  summary: string;
  argument: string;
  key_claims: string[];
  citations: Citation[];
}

export interface CrossExamination {
  summary: string;
  prosecution_weaknesses: string[];
  defence_weaknesses: string[];
  questions_for_the_record: string[];
  citations: Citation[];
}

export interface Verdict {
  issue: string;
  summary_of_arguments: string;
  legal_analysis: string;
  holding: "PERMISSIBLE" | "IMPERMISSIBLE" | "CONDITIONALLY PERMISSIBLE";
  conclusion: string;
  citations: Citation[];
}

export interface DebateRound {
  number: number;
  prosecutor: LegalArgument | null;
  defence: LegalArgument | null;
  cross_examination: CrossExamination | null;
}

export interface CourtCase {
  id: string;
  question: string;
  max_rounds: number;
  status: CaseStatus;
  current_round: number;
  rounds: DebateRound[];
  verdict: Verdict | null;
  error: string | null;
  created_at: string;
  updated_at: string;
}
