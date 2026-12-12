import { beforeEach, describe, expect, it, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ApiError } from "../lib/api";
import { analysis, emptyStats, privacy } from "./fixtures";
import { renderApp } from "./render";

const api = vi.hoisted(() => ({
  analyzeMessage: vi.fn(), analyzeUrl: vi.fn(), deleteOne: vi.fn(), privacyStatus: vi.fn(), stats: vi.fn(), systemStatus: vi.fn(),
  history: vi.fn(), clear: vi.fn(), loadDemo: vi.fn(), extractScreenshot: vi.fn(), analyzeExtracted: vi.fn(), analysis: vi.fn(),
  reportUrl: (id: string, f: string) => `/r/${id}.${f}`, csvUrl: () => "/csv",
}));
vi.mock("../lib/api", async (orig) => ({ ...(await orig<typeof import("../lib/api")>()), api }));

import { AppRoutes } from "../App";
import Learn from "../pages/Learn";
import Message from "../pages/Message";
import LinkScanner from "../pages/Link";
import Overview from "../pages/Overview";
import Privacy from "../pages/Privacy";
import History from "../pages/History";
import Screenshot from "../pages/Screenshot";

beforeEach(() => {
  vi.clearAllMocks();
  api.privacyStatus.mockResolvedValue(privacy);
  api.stats.mockResolvedValue(emptyStats);
  api.history.mockResolvedValue({ items: [], total: 0, limit: 20, offset: 0 });
});

describe("Message Guardian", () => {
  it("disables analyze until text is entered, then shows the result", async () => {
    api.analyzeMessage.mockResolvedValue(analysis());
    renderApp(<Message />);
    const btn = screen.getByRole("button", { name: /Analyze message/ });
    expect(btn).toBeDisabled();
    await userEvent.type(screen.getByLabelText("Message text"), "Share your OTP now");
    expect(btn).toBeEnabled();
    await userEvent.click(btn);
    expect(await screen.findByTestId("result-card")).toBeInTheDocument();
    expect(api.analyzeMessage).toHaveBeenCalledWith("Share your OTP now", "en");
  });
  it("shows a readable error when the backend is unreachable", async () => {
    api.analyzeMessage.mockRejectedValue(new ApiError("network", "Cannot reach the local RakshaMitra backend.", 0));
    renderApp(<Message />);
    await userEvent.type(screen.getByLabelText("Message text"), "hello there");
    await userEvent.click(screen.getByRole("button", { name: /Analyze message/ }));
    expect(await screen.findByRole("alert")).toHaveTextContent(/Cannot reach the local RakshaMitra backend/);
  });
  it("fills a fictional example and clears", async () => {
    renderApp(<Message />);
    await userEvent.click(screen.getByRole("button", { name: "Prize scam" }));
    expect((screen.getByLabelText("Message text") as HTMLTextAreaElement).value).toMatch(/lottery/);
    await userEvent.click(screen.getByRole("button", { name: /Clear/ }));
    expect((screen.getByLabelText("Message text") as HTMLTextAreaElement).value).toBe("");
  });
});

describe("Link Scanner", () => {
  it("states the link is never opened and surfaces server validation errors", async () => {
    api.analyzeUrl.mockRejectedValue(new ApiError("invalid_url", "Unsupported or unsafe URL scheme 'javascript:'.", 422));
    renderApp(<LinkScanner />);
    expect(screen.getByText("The link is never opened")).toBeInTheDocument();
    await userEvent.type(screen.getByLabelText("Link to check"), "javascript:alert(1)");
    await userEvent.click(screen.getByRole("button", { name: /Scan link/ }));
    expect(await screen.findByRole("alert")).toHaveTextContent(/unsafe URL scheme/);
  });
  it("warns not to open a medium or high-risk link", async () => {
    api.analyzeUrl.mockResolvedValue(analysis({ input_type: "url", extra: {} }));
    renderApp(<LinkScanner />);
    await userEvent.type(screen.getByLabelText("Link to check"), "http://paypa1.com/login");
    await userEvent.click(screen.getByRole("button", { name: /Scan link/ }));
    expect(await screen.findByText("Do not open this link")).toBeInTheDocument();
  });
});

describe("Overview dashboard", () => {
  it("shows an empty state, never invented numbers, and a labeled demo option", async () => {
    renderApp(<Overview />);
    expect(await screen.findByText("No analyses yet")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Load demo records/ })).toBeInTheDocument();
    expect(screen.getByText("Appears after your first analysis")).toBeInTheDocument();
  });
  it("renders real totals and recent activity from the API", async () => {
    api.stats.mockResolvedValue({ ...emptyStats, total: 3, high_risk: 2, low_risk: 1, average_score: 55.5, recent: [analysis()], recent_high_risk: [analysis()],
      risk_distribution: [{ level: "low", count: 1 }, { level: "medium", count: 0 }, { level: "high", count: 2 }] });
    api.systemStatus.mockResolvedValue({ active_provider: "mock", providers: [{ name: "mock", state: "Active", ai_model_in_use: false, available: true }] });
    renderApp(<Overview />);
    expect(await screen.findByText("Total analyses")).toBeInTheDocument();
    expect(screen.getByText("55.5")).toBeInTheDocument();
    expect(screen.getAllByText("Share your OTP now").length).toBeGreaterThan(0);
    expect(screen.queryByText("No analyses yet")).not.toBeInTheDocument();
  });
  it("shows an error with retry when stats fail", async () => {
    api.stats.mockRejectedValue(new Error("boom"));
    renderApp(<Overview />);
    expect(await screen.findByText("Could not load statistics")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Retry" })).toBeInTheDocument();
  });
});

describe("Screenshot Analyzer", () => {
  it("rejects unsupported file types before upload", async () => {
    renderApp(<Screenshot />);
    const input = screen.getByLabelText("Choose screenshot file") as HTMLInputElement;
    const file = new File(["x"], "doc.pdf", { type: "application/pdf" });
    await userEvent.upload(input, file, { applyAccept: false });
    expect(await screen.findByText(/Only PNG, JPEG or WebP/)).toBeInTheDocument();
    expect(api.extractScreenshot).not.toHaveBeenCalled();
  });
  it("falls back to manual entry when OCR is unavailable", async () => {
    URL.createObjectURL = vi.fn(() => "blob:x"); URL.revokeObjectURL = vi.fn();
    api.extractScreenshot.mockRejectedValue(new ApiError("ocr_unavailable", "Tesseract OCR is not installed.", 503));
    renderApp(<Screenshot />);
    await userEvent.upload(screen.getByLabelText("Choose screenshot file"), new File(["x"], "a.png", { type: "image/png" }));
    await userEvent.click(await screen.findByRole("button", { name: /Extract text/ }));
    expect(await screen.findByText(/OCR unavailable - manual entry enabled/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Text from the screenshot/)).toBeEnabled();
  });
});

describe("History and Privacy deletion", () => {
  it("History: clear-all requires confirmation, then calls the API", async () => {
    api.history.mockResolvedValue({ items: [analysis()], total: 1, limit: 20, offset: 0 });
    api.clear.mockResolvedValue({ deleted: 1 });
    renderApp(<History />);
    await userEvent.click(await screen.findByRole("button", { name: /Clear all/ }));
    expect(api.clear).not.toHaveBeenCalled();
    await userEvent.click(within_dialog("Delete everything"));
    await waitFor(() => expect(api.clear).toHaveBeenCalledWith("all"));
  });
  it("History: deletes a single analysis", async () => {
    api.history.mockResolvedValue({ items: [analysis()], total: 1, limit: 20, offset: 0 });
    api.deleteOne.mockResolvedValue({ deleted: 1 });
    renderApp(<History />);
    await userEvent.click(await screen.findByRole("button", { name: "Delete analysis" }));
    await waitFor(() => expect(api.deleteOne).toHaveBeenCalledWith("abc123def456"));
  });
  it("History: shows an empty state offering labeled demo records", async () => {
    renderApp(<History />);
    expect(await screen.findByText("No history yet")).toBeInTheDocument();
  });
  it("Privacy Center: reports local processing, no cloud, and counts", async () => {
    renderApp(<Privacy />);
    expect(await screen.findByText("On this device")).toBeInTheDocument();
    expect(screen.getByText("None")).toBeInTheDocument(); // cloud processing
    expect(screen.getByText(/No AI model is running/)).toBeInTheDocument();
    expect(screen.getByText("2")).toBeInTheDocument();
  });
});

describe("Learn & Protect", () => {
  it("quiz gives feedback and a final score", async () => {
    renderApp(<Learn />);
    await userEvent.click(screen.getByRole("button", { name: /Never share it; hang up/ }));
    expect(screen.getByText("Correct")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Next question" }));
    expect(screen.getByText(/Question 2 of 6/)).toBeInTheDocument();
  });
});

describe("Navigation", () => {
  it("exposes all eleven required sections", async () => {
    renderApp(<AppRoutes />);
    const nav = await screen.findByRole("navigation", { name: "Main" });
    const names = ["Overview", "Message Guardian", "Link Scanner", "Screenshot Analyzer", "Voice Analyzer", "AI Safety Assistant", "Threat Intelligence", "Analysis History", "Learn & Protect", "Privacy Center", "Settings"];
    for (const n of names) expect(nav).toHaveTextContent(n);
    expect(nav.querySelectorAll("a")).toHaveLength(11);
  });
  it("navigates between pages", async () => {
    renderApp(<AppRoutes />);
    await userEvent.click(await screen.findByRole("link", { name: "Learn & Protect" }));
    expect(await screen.findByRole("heading", { level: 1, name: "Learn & Protect" })).toBeInTheDocument();
  });
  it("unknown routes fall back to Overview", async () => {
    renderApp(<AppRoutes />, "/does-not-exist");
    expect(await screen.findByText(/Powered by Private AI/, { selector: "h1 *" })).toBeInTheDocument();
  });
});

function within_dialog(name: string) {
  return screen.getByRole("dialog").querySelector(`button:last-of-type`) as HTMLElement && (Array.from(screen.getByRole("dialog").querySelectorAll("button")).find((b) => b.textContent === name) as HTMLElement);
}
