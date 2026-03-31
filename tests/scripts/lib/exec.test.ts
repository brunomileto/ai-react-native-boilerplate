import { mkdtemp, readFile, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { runCommand, runCommandCapture } from "../../../scripts/lib/exec";
import { replaceTemplateTokens } from "../../../scripts/lib/fs-state";

function shellCommand(source: string): string[] {
  return ["-c", source];
}

describe("runCommand", () => {
  test("resolves when the child process exits successfully", async () => {
    await expect(runCommand("sh", shellCommand("exit 0"))).resolves.toBeUndefined();
  });

  test("supports pipe stdio for successful commands", async () => {
    await expect(
      runCommand("sh", shellCommand("printf quiet >/dev/null"), { stdio: "pipe" }),
    ).resolves.toBeUndefined();
  });

  test("rejects on non-zero child-process exit with command and exit status", async () => {
    await expect(
      runCommand("sh", shellCommand("printf 'boom\\n' >&2; exit 7"), { stdio: "pipe" }),
    ).rejects.toThrow("Command failed with exit code 7: sh -c printf 'boom\\n' >&2; exit 7");
  });
});

describe("runCommandCapture", () => {
  test("returns stdout text for successful commands", async () => {
    await expect(runCommandCapture("sh", shellCommand("printf captured"))).resolves.toBe(
      "captured",
    );
  });

  test("trims trailing newline-oriented command output", async () => {
    await expect(runCommandCapture("sh", shellCommand("printf 'value\\n'"))).resolves.toBe("value");
  });

  test("rejects on non-zero child-process exit with captured stderr", async () => {
    await expect(
      runCommandCapture("sh", shellCommand("printf 'capture failed\\n' >&2; exit 9")),
    ).rejects.toThrow("capture failed");
  });

  test("rejects immediately when capture mode is requested with inherited stdio", async () => {
    await expect(
      runCommandCapture("sh", shellCommand("printf unused"), { stdio: "inherit" }),
    ).rejects.toThrow("runCommandCapture requires stdio to be 'pipe'.");
  });
});

describe("workflow script helper integration", () => {
  test("supports command execution and template replacement without task-specific wrappers", async () => {
    const root = await mkdtemp(join(tmpdir(), "workflow-exec-integration-"));
    const templatePath = join(root, "CLAUDE.md.template");

    await writeFile(templatePath, "Project: __PROJECT_NAME__", "utf8");

    await expect(runCommandCapture("sh", shellCommand("pwd"), { cwd: root })).resolves.toBe(root);

    await replaceTemplateTokens(templatePath, {
      __PROJECT_NAME__: "AI React Native Boilerplate",
    });

    await expect(readFile(templatePath, "utf8")).resolves.toBe(
      "Project: AI React Native Boilerplate",
    );
  });
});
