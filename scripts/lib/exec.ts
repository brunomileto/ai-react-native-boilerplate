import { spawn } from "node:child_process";

import type { ExecOptions } from "../types";

function buildCommandDescription(command: string, args: readonly string[]): string {
  return [command, ...args].join(" ");
}

function createExitError(
  command: string,
  args: readonly string[],
  code: number | null,
  stderr: string,
): Error {
  const commandDescription = buildCommandDescription(command, args);
  const stderrSuffix = stderr.trim() === "" ? "" : `\n${stderr.trim()}`;

  return new Error(
    `Command failed with exit code ${code ?? "unknown"}: ${commandDescription}${stderrSuffix}`,
  );
}

export async function runCommand(
  command: string,
  args: string[],
  options: ExecOptions = {},
): Promise<void> {
  const stdio = options.stdio ?? "inherit";

  await new Promise<void>((resolve, reject) => {
    const child = spawn(command, args, {
      cwd: options.cwd,
      env: options.env,
      stdio,
    });

    let stderr = "";

    if (stdio === "pipe") {
      child.stderr?.on("data", (chunk: Buffer | string) => {
        stderr += chunk.toString();
      });
    }

    child.on("error", (error: Error) => {
      reject(error);
    });

    child.on("close", (code: number | null) => {
      if (code === 0) {
        resolve();
        return;
      }

      reject(createExitError(command, args, code, stderr));
    });
  });
}

export async function runCommandCapture(
  command: string,
  args: string[],
  options: ExecOptions = {},
): Promise<string> {
  if ((options.stdio ?? "pipe") === "inherit") {
    throw new Error("runCommandCapture requires stdio to be 'pipe'.");
  }

  return await new Promise<string>((resolve, reject) => {
    const child = spawn(command, args, {
      cwd: options.cwd,
      env: options.env,
      stdio: "pipe",
    });

    let stdout = "";
    let stderr = "";

    child.stdout?.on("data", (chunk: Buffer | string) => {
      stdout += chunk.toString();
    });

    child.stderr?.on("data", (chunk: Buffer | string) => {
      stderr += chunk.toString();
    });

    child.on("error", (error: Error) => {
      reject(error);
    });

    child.on("close", (code: number | null) => {
      if (code === 0) {
        resolve(stdout.trim());
        return;
      }

      reject(createExitError(command, args, code, stderr));
    });
  });
}
