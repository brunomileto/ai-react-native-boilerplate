import { mkdir, mkdtemp, rm, writeFile } from "node:fs/promises";
import { join, relative } from "node:path";
import { execFile } from "node:child_process";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

const REPO_ROOT = join(__dirname, "..", "..");
const TEMP_ROOT = join(REPO_ROOT, ".tmp-test-writer");

jest.setTimeout(30000);

async function createTypecheckProject(source: string): Promise<string> {
  await mkdir(TEMP_ROOT, { recursive: true });

  const directory = await mkdtemp(join(TEMP_ROOT, "workflow-types-"));
  const fixturePath = join(directory, "fixture.ts");
  const tsconfigPath = join(directory, "tsconfig.json");
  const typesImportPath = relative(directory, join(REPO_ROOT, "scripts", "types")).replaceAll(
    "\\",
    "/",
  );

  await writeFile(fixturePath, source.replaceAll("__TYPES_PATH__", typesImportPath), "utf8");
  await writeFile(
    tsconfigPath,
    JSON.stringify(
      {
        compilerOptions: {
          target: "ES2022",
          module: "NodeNext",
          moduleResolution: "NodeNext",
          strict: true,
          noEmit: true,
          types: ["node"],
        },
        files: [fixturePath],
      },
      null,
      2,
    ),
    "utf8",
  );

  return directory;
}

async function expectTypecheckPasses(source: string): Promise<void> {
  const directory = await createTypecheckProject(source);

  try {
    await execFileAsync("pnpm", ["exec", "tsc", "--project", join(directory, "tsconfig.json")], {
      cwd: REPO_ROOT,
    });
  } finally {
    await rm(directory, { recursive: true, force: true });
  }
}

describe("shared workflow types", () => {
  test("accepts every supported workflow check name", async () => {
    await expectTypecheckPasses(`
      import type { CheckName } from "__TYPES_PATH__";

      const names: CheckName[] = [
        "format",
        "lint",
        "typecheck",
        "test",
        "doctor",
        "audit",
        "security",
        "structure",
        "sonar",
      ];

      void names;
    `);
  });

  test("accepts execution options used by repo-local workflow scripts", async () => {
    await expectTypecheckPasses(`
      import type { ExecOptions } from "__TYPES_PATH__";

      const options: ExecOptions = {
        cwd: "/tmp/workflow",
        env: { PATH: process.env.PATH, CI: "1" },
        stdio: "pipe",
      };

      const inherited: ExecOptions = { stdio: "inherit" };

      void options;
      void inherited;
    `);
  });

  test("accepts refactor-state data for an active review cycle", async () => {
    await expectTypecheckPasses(`
      import type { RefactorState } from "__TYPES_PATH__";

      const state: RefactorState = {
        baseCommit: "abc1234",
        latestCommit: "def5678",
        filesChanged: ["App.tsx", "scripts/refactor-check.ts"],
        linesAdded: 120,
        linesDeleted: 34,
        threshold: 250,
        reviewRequired: true,
        reviewedAt: "2026-03-31T12:00:00.000Z",
      };

      void state;
    `);
  });

  test("accepts blocking and advisory check results through the shared contract", async () => {
    await expectTypecheckPasses(`
      import type { CheckResult } from "__TYPES_PATH__";

      const blockingResult: CheckResult = {
        name: "lint",
        blocking: true,
        outcome: "failed",
      };

      const advisoryResult: CheckResult = {
        name: "sonar",
        blocking: false,
        outcome: "skipped",
      };

      void blockingResult;
      void advisoryResult;
    `);
  });
});
