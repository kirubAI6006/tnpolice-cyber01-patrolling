import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatusBadge } from "@/components/ui";

describe("StatusBadge", () => {
  it("renders readable text label, not colour alone", () => {
    render(<StatusBadge value="BLACKLISTED_CONFIRMED" />);
    expect(screen.getByText("Blacklisted confirmed")).toBeTruthy();
  });
});
