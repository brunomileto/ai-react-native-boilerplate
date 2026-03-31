import { render, screen } from "@testing-library/react-native";

import App from "../App";

describe("App shell", () => {
  test("renders the minimal Expo root UI copy", () => {
    render(<App />);

    expect(screen.getByText("AI React Native Boilerplate")).toBeTruthy();
    expect(screen.getByText("Minimal Expo root shell ready for workflow checks.")).toBeTruthy();
  });

  test("cleans up rendered trees between tests", () => {
    render(<App />);

    expect(screen.getAllByText("AI React Native Boilerplate")).toHaveLength(1);
    expect(screen.getAllByText("Minimal Expo root shell ready for workflow checks.")).toHaveLength(
      1,
    );
  });
});
