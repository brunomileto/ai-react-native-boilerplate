import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import { dirname } from "node:path";

export async function ensureDirectory(path: string): Promise<void> {
  await mkdir(path, { recursive: true });
}

export async function readJsonFile<T>(path: string): Promise<T | null> {
  try {
    const contents = await readFile(path, "utf8");
    return JSON.parse(contents) as T;
  } catch (error: unknown) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") {
      return null;
    }

    throw error;
  }
}

export async function writeJsonFile(path: string, value: unknown): Promise<void> {
  const directory = dirname(path);
  const tempPath = `${path}.${process.pid}.${Date.now()}.tmp`;
  const contents = `${JSON.stringify(value, null, 2)}\n`;

  await ensureDirectory(directory);
  await writeFile(tempPath, contents, "utf8");
  await rename(tempPath, path);
}

export async function replaceTemplateTokens(
  path: string,
  replacements: Record<string, string>,
): Promise<void> {
  let contents = await readFile(path, "utf8");

  for (const [token, replacement] of Object.entries(replacements)) {
    contents = contents.replaceAll(token, replacement);
  }

  await writeFile(path, contents, "utf8");
}
