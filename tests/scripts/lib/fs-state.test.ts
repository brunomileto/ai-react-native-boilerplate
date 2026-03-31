import { mkdtemp, mkdir, readFile, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

import {
  ensureDirectory,
  readJsonFile,
  replaceTemplateTokens,
  writeJsonFile,
} from "../../../scripts/lib/fs-state";
import type { RefactorState } from "../../../scripts/types";

describe("ensureDirectory", () => {
  test("creates nested directories idempotently", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-fs-"));
    const target = join(root, "nested", "state");

    await ensureDirectory(target);
    await expect(ensureDirectory(target)).resolves.toBeUndefined();
  });
});

describe("readJsonFile and writeJsonFile", () => {
  test("writes formatted JSON that reads back correctly", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-json-"));
    const filePath = join(root, "state.json");
    const value = {
      checks: ["lint", "test"],
      blocking: true,
      linesAdded: 12,
    };

    await writeJsonFile(filePath, value);

    await expect(readJsonFile<typeof value>(filePath)).resolves.toEqual(value);
    await expect(readFile(filePath, "utf8")).resolves.toContain('\n  "checks": [\n');
  });

  test("returns null for a missing state file", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-missing-"));
    const filePath = join(root, "missing.json");

    await expect(readJsonFile(filePath)).resolves.toBeNull();
  });

  test("creates parent directories before persisting state", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-write-"));
    const filePath = join(root, "deep", "state", "result.json");

    await writeJsonFile(filePath, { ok: true });

    await expect(readJsonFile<{ ok: boolean }>(filePath)).resolves.toEqual({ ok: true });
  });

  test("surfaces malformed JSON instead of treating it as missing state", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-invalid-"));
    const filePath = join(root, "invalid.json");

    await writeFile(filePath, "{not-valid-json", "utf8");

    await expect(readJsonFile(filePath)).rejects.toThrow(SyntaxError);
  });

  test("surfaces non-ENOENT filesystem errors instead of swallowing them", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-eisdir-"));
    const directoryPath = join(root, "directory");

    await mkdir(directoryPath);

    await expect(readJsonFile(directoryPath)).rejects.toMatchObject({
      code: expect.not.stringMatching(/^ENOENT$/),
    });
  });

  test("persists and restores refactor detector state for later review logic", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-refactor-"));
    const filePath = join(root, "state", "refactor.json");
    const state: RefactorState = {
      baseCommit: "abc1234",
      latestCommit: "def5678",
      filesChanged: ["App.tsx", "scripts/refactor_check.py"],
      linesAdded: 140,
      linesDeleted: 32,
      threshold: 250,
      reviewRequired: true,
      reviewedAt: "2026-03-31T15:45:00.000Z",
    };

    await writeJsonFile(filePath, state);

    await expect(readJsonFile<RefactorState>(filePath)).resolves.toEqual(state);
  });
});

describe("replaceTemplateTokens", () => {
  test("replaces placeholders in a template file", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-template-"));
    const filePath = join(root, "template.md");

    await writeFile(filePath, "Hello __NAME__, welcome to __PROJECT__.", "utf8");

    await replaceTemplateTokens(filePath, {
      __NAME__: "Taylor",
      __PROJECT__: "AI React Native Boilerplate",
    });

    await expect(readFile(filePath, "utf8")).resolves.toBe(
      "Hello Taylor, welcome to AI React Native Boilerplate.",
    );
  });

  test("replaces repeated occurrences of the same token", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-repeat-"));
    const filePath = join(root, "template.md");

    await writeFile(filePath, "__TOKEN__ and __TOKEN__ again", "utf8");

    await replaceTemplateTokens(filePath, {
      __TOKEN__: "value",
    });

    await expect(readFile(filePath, "utf8")).resolves.toBe("value and value again");
  });

  test("leaves unrelated text unchanged while replacing specified tokens", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-mixed-"));
    const filePath = join(root, "template.md");
    const original = "Keep this line.\nReplace __TOKEN__ here.\nKeep this too.\n";

    await writeFile(filePath, original, "utf8");

    await replaceTemplateTokens(filePath, {
      __TOKEN__: "only-once",
    });

    await expect(readFile(filePath, "utf8")).resolves.toBe(
      "Keep this line.\nReplace only-once here.\nKeep this too.\n",
    );
  });

  test("surfaces filesystem failures for missing template files", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-missing-template-"));
    const filePath = join(root, "missing", "template.md");

    await expect(replaceTemplateTokens(filePath, { __TOKEN__: "value" })).rejects.toThrow();
  });

  test("supports project-memory style template initialization paths", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-memory-template-"));
    const filePath = join(root, "CLAUDE.md.template");
    const template = [
      "# __PROJECT_NAME__",
      "",
      "Owner: __OWNER__",
      "",
      "Welcome to __PROJECT_NAME__.",
    ].join("\n");

    await writeFile(filePath, template, "utf8");

    await replaceTemplateTokens(filePath, {
      __PROJECT_NAME__: "AI React Native Boilerplate",
      __OWNER__: "Workflow Team",
    });

    await expect(readFile(filePath, "utf8")).resolves.toBe(
      [
        "# AI React Native Boilerplate",
        "",
        "Owner: Workflow Team",
        "",
        "Welcome to AI React Native Boilerplate.",
      ].join("\n"),
    );
  });
});
