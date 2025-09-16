// ToolListTab.test.tsx
import "@testing-library/jest-dom";
import { fireEvent, render, screen } from "@testing-library/react";
import React from "react";

import ToolListTab, { Column, ToolItem } from "../app/(tabs)/ToolListTab";

describe("ToolListTab", () => {
  const tools: ToolItem[] = [
    { id: "1", name: "Hammer", description: "For nails", category: "Hand Tools" },
    { id: "2", name: "Screwdriver", description: "For screws", category: "Hand Tools" },
    { id: "3", name: "Drill", description: "Electric drill", category: "Power Tools" },
  ];

  test("renders with default empty state showing 'No tools available.'", () => {
    render(<ToolListTab />);
    expect(screen.getByText("No tools available.")).toBeInTheDocument();
  });

  test("renders a list of tools with default columns", () => {
    render(<ToolListTab items={tools} />);
    expect(screen.getByText("Hammer")).toBeInTheDocument();
    expect(screen.getByText("For nails")).toBeInTheDocument();
    expect(screen.getByText("Hand Tools")).toBeInTheDocument();
    expect(screen.getByText("Screwdriver")).toBeInTheDocument();
    expect(screen.getByText("Electric drill")).toBeInTheDocument();
  });

  test("filters tools based on search query (case-insensitive)", () => {
    render(<ToolListTab items={tools} />);
    const input = screen.getByPlaceholderText("Search tools...");
    fireEvent.change(input, { target: { value: "drill" } });
    expect(screen.getByText("Drill")).toBeInTheDocument();
    expect(screen.queryByText("Hammer")).not.toBeInTheDocument();
    expect(screen.queryByText("Screwdriver")).not.toBeInTheDocument();
  });

  test("calls onRowClick when a row is clicked", () => {
    const onRowClick = jest.fn();
    render(<ToolListTab items={tools} onRowClick={onRowClick} />);
    const row = screen.getByText("Hammer").closest("tr");
    if (row) {
      fireEvent.click(row);
    }
    expect(onRowClick).toHaveBeenCalledTimes(1);
    expect(onRowClick).toHaveBeenCalledWith(tools[0]);
  });

  test("renders with custom columns and emptyMessage", () => {
    const customColumns: Column[] = [
      { key: "id", label: "ID" },
      { key: "name", label: "Tool Name" },
    ];
    render(<ToolListTab items={[]} columns={customColumns} emptyMessage="Nothing here" />);
    expect(screen.getByText("Nothing here")).toBeInTheDocument();

    // Re-render with items
    render(<ToolListTab items={tools} columns={customColumns} emptyMessage="Nothing here" />);
    expect(screen.getByText("1")).toBeInTheDocument();
    expect(screen.getByText("Hammer")).toBeInTheDocument();
    expect(screen.queryByText("For nails")).not.toBeInTheDocument();
  });
});