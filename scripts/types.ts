export type CheckName =
  | "format"
  | "lint"
  | "typecheck"
  | "test"
  | "doctor"
  | "audit"
  | "security"
  | "structure"
  | "sonar";

export interface ExecOptions {
  cwd?: string;
  env?: NodeJS.ProcessEnv;
  stdio?: "inherit" | "pipe";
}

export interface RefactorState {
  baseCommit: string | null;
  latestCommit: string | null;
  filesChanged: string[];
  linesAdded: number;
  linesDeleted: number;
  threshold: number;
  reviewRequired: boolean;
  reviewedAt: string | null;
}

export interface CheckResult {
  name: CheckName;
  blocking: boolean;
  outcome: string;
}
