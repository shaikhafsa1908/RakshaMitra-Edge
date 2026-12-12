import { describe, expect, it, vi } from "vitest";
import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ResultCard } from "../components/ResultCard";
import { Modal, RiskBadge, ScoreGauge } from "../components/ui/ui";
import { formatDate, timeAgo } from "../lib/format";
import { analysis } from "./fixtures";
import { renderApp } from "./render";

vi.mock("../lib/api", () => ({ api: { reportUrl: (id: string, f: string) => `/api/analyses/${id}/report?format=${f}` } }));

describe("ResultCard", () => {
  it("shows score, level, category, evidence, actions and limitations", () => {
    renderApp(<ResultCard a={analysis()} />);
    expect(screen.getByRole("img", { name: /Risk score 82 out of 100, High risk/ })).toBeInTheDocument();
    expect(screen.getByText("OTP / verification code theft")).toBeInTheDocument();
    expect(screen.getByText("Request to share an OTP")).toBeInTheDocument();
    expect(screen.getByText("Do not share the code.")).toBeInTheDocument();
    expect(screen.getByText("Do not read out an OTP.")).toBeInTheDocument();
    expect(screen.getByText("This is a rule-based screening aid.")).toBeInTheDocument();
  });
  it("labels template explanations honestly and shows no 'AI note' when no model ran", () => {
    renderApp(<ResultCard a={analysis()} />);
    expect(screen.getByText("Template (no AI model)")).toBeInTheDocument();
    expect(screen.getByText(/no AI model was used/i)).toBeInTheDocument();
    expect(screen.queryByText(/AI note:/)).not.toBeInTheDocument();
  });
  it("shows AI notes and provider only when a model generated the explanation", () => {
    const a = analysis(); a.ai!.generated_by_model = true; a.ai!.provider_used = "transformers";
    renderApp(<ResultCard a={a} />);
    expect(screen.getByText("AI · transformers")).toBeInTheDocument();
    expect(screen.getByText(/AI note: Asks for an OTP/)).toBeInTheDocument();
  });
  it("explains a fallback and its reason", () => {
    const a = analysis(); a.ai!.fallback_used = true; a.ai!.fallback_reason = "GenieX local server is not reachable";
    renderApp(<ResultCard a={a} />);
    expect(screen.getByText(/Reason: GenieX local server is not reachable/)).toBeInTheDocument();
  });
  it("shows an empty-evidence message that never claims safety", () => {
    renderApp(<ResultCard a={analysis({ risk_score: 0, risk_level: "low", evidence: [], category: "none", category_label: "No strong warning signs" })} />);
    expect(screen.getByText(/does not guarantee the content is safe/i)).toBeInTheDocument();
  });
  it("marks demo records and links found in a message as not opened", () => {
    renderApp(<ResultCard a={analysis({ source: "demo", extra: { linked_urls: [{ url: "http://x.example/a", risk_level: "medium", risk_score: 40, signals: [] }] } })} />);
    expect(screen.getByText("Demo record (fictional)")).toBeInTheDocument();
    expect(screen.getByText(/not opened/)).toBeInTheDocument();
  });
  it("offers report downloads and calls onDelete with the id", async () => {
    const onDelete = vi.fn();
    renderApp(<ResultCard a={analysis()} onDelete={onDelete} />);
    expect(screen.getByRole("link", { name: /Report \(\.md\)/ })).toHaveAttribute("href", "/api/analyses/abc123def456/report?format=md");
    await userEvent.click(screen.getByRole("button", { name: /Delete/ }));
    expect(onDelete).toHaveBeenCalledWith("abc123def456");
  });
  it("collapses long evidence lists", async () => {
    const ev = Array.from({ length: 8 }, (_, i) => ({ rule_id: `r${i}`, category: "c", label: `Signal ${i}`, detail: "d", excerpt: "", weight: 0.1, source: "message" }));
    renderApp(<ResultCard a={analysis({ evidence: ev })} />);
    expect(screen.queryByText("Signal 7")).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Show all 8/ }));
    expect(screen.getByText("Signal 7")).toBeInTheDocument();
  });
});

describe("ui primitives", () => {
  it("RiskBadge uses text, not only colour", () => {
    renderApp(<RiskBadge level="medium" score={40} />);
    expect(screen.getByText(/Medium risk/)).toBeInTheDocument();
  });
  it("ScoreGauge exposes a text alternative", () => {
    renderApp(<ScoreGauge score={12} level="low" />);
    expect(screen.getByRole("img", { name: "Risk score 12 out of 100, Low risk" })).toBeInTheDocument();
  });
  it("Modal closes on Escape and traps the dialog role", async () => {
    const onClose = vi.fn();
    renderApp(<Modal open title="Delete all?" onClose={onClose}>Body</Modal>);
    expect(screen.getByRole("dialog", { name: "Delete all?" })).toBeInTheDocument();
    await userEvent.keyboard("{Escape}");
    expect(onClose).toHaveBeenCalled();
  });
  it("Modal renders nothing when closed", () => {
    renderApp(<Modal open={false} title="x" onClose={() => {}}>Body</Modal>);
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
});

describe("format helpers", () => {
  it("timeAgo", () => {
    const now = Date.parse("2026-12-01T12:00:00Z");
    expect(timeAgo("2026-12-01T11:59:50Z", now)).toBe("just now");
    expect(timeAgo("2026-12-01T11:30:00Z", now)).toBe("30 min ago");
    expect(timeAgo("2026-11-29T12:00:00Z", now)).toBe("2 d ago");
  });
  it("formatDate tolerates invalid input", () => { expect(formatDate("not-a-date")).toBe("not-a-date"); });
});
