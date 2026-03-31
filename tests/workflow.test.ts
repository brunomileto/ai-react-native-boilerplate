import { readFileSync } from "node:fs";
import { join } from "node:path";

import config from "../jest.config";

const REPO_ROOT = join(__dirname, "..");
const PACKAGE_JSON_PATH = join(REPO_ROOT, "package.json");
const MAKEFILE_PATH = join(REPO_ROOT, "Makefile");
const JEST_SETUP_PATH = join(REPO_ROOT, "jest.setup.ts");

type PackageScripts = {
  check: string;
  doctor: string;
  test: string;
};

function readPackageScripts(): PackageScripts {
  const packageJson = JSON.parse(readFileSync(PACKAGE_JSON_PATH, "utf8")) as {
    scripts: PackageScripts;
  };

  return packageJson.scripts;
}

describe("workflow command surface", () => {
  test("exposes Jest and Expo doctor as separate first-class scripts", () => {
    const scripts = readPackageScripts();

    expect(scripts.test).toBe("jest");
    expect(scripts.doctor).toBe("expo-doctor");
  });

  test("check composes the full local Task 5 quality gate", () => {
    const scripts = readPackageScripts();

    expect(scripts.check).toBe(
      "pnpm run fmt:check && pnpm run lint && pnpm run typecheck && " +
        "pnpm run test && pnpm run doctor",
    );
  });

  test("make check delegates to the package-level check script", () => {
    const makefile = readFileSync(MAKEFILE_PATH, "utf8");

    expect(makefile).toContain("check:\n\tpnpm run check");
  });

  test("keeps behavioral tests and Expo health validation as separate layers", () => {
    const scripts = readPackageScripts();

    expect(scripts.test).toBe("jest");
    expect(scripts.doctor).toBe("expo-doctor");
    expect(scripts.check).toContain("pnpm run test");
    expect(scripts.check).toContain("pnpm run doctor");
  });
});

describe("Jest configuration", () => {
  test("uses the Expo-aware preset", () => {
    expect(config.preset).toBe("jest-expo");
  });

  test("registers the shared Jest setup module", () => {
    expect(config.setupFilesAfterEnv).toContain("<rootDir>/jest.setup.ts");
  });

  test("ignores workflow scripts during app-shell test discovery", () => {
    expect(config.testPathIgnorePatterns).toContain("<rootDir>/scripts/");
  });

  test("allows bootstrap with no matching tests", () => {
    expect(config.passWithNoTests).toBe(true);
  });
});

describe("shared test setup", () => {
  test("registers React Native Testing Library cleanup after each test", () => {
    const setupSource = readFileSync(JEST_SETUP_PATH, "utf8");

    expect(setupSource).toContain('import { cleanup } from "@testing-library/react-native";');
    expect(setupSource).toContain("afterEach((): void => {");
    expect(setupSource).toContain("cleanup();");
  });
});
