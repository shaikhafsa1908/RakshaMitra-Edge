import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import type { ReactElement } from "react";
import { AppProvider } from "../lib/store";

export function renderApp(ui: ReactElement, route = "/") {
  return render(<AppProvider><MemoryRouter initialEntries={[route]}>{ui}</MemoryRouter></AppProvider>);
}
