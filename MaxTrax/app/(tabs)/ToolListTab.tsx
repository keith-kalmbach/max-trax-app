import React, { useMemo, useState } from "react";

export type ToolItem = {
  id: string;
  name: string;
  description?: string;
  category?: string;
  [key: string]: any;
};

export type Column = {
  key: string;
  label: string;
};

export type ToolListTabProps = {
  // Data to show in the table. The user can supply this later.
  items?: ToolItem[];
  // Optional columns to render. If omitted, defaults will be used.
  columns?: Column[];
  // Callback when a row is clicked
  onRowClick?: (item: ToolItem) => void;
  // Optional placeholder when there is no data
  emptyMessage?: string;
};

const defaultColumns: Column[] = [
  { key: "name", label: "Name" },
  { key: "description", label: "Description" },
  { key: "category", label: "Category" },
];

export default function ToolListTab({
  items = [],
  columns = defaultColumns,
  onRowClick,
  emptyMessage = "No tools available.",
}: ToolListTabProps) {
  const [query, setQuery] = useState("");

  // Simple filter: looks for query in any of the visible columns (string fields).
  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items;
    return items.filter((it) =>
      columns.some((col) => {
        const v = it[col.key];
        if (v == null) return false;
        return String(v).toLowerCase().includes(q);
      })
    );
  }, [items, query, columns]);

  return (
    <div style={styles.container}>
      <div style={styles.searchRow}>
        <input
          aria-label="Search tools"
          placeholder="Search tools..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          style={styles.searchInput}
        />
        <div style={styles.count}>
          {filtered.length} {filtered.length === 1 ? "item" : "items"}
        </div>
      </div>

      <div style={styles.tableWrapper}>
        <table style={styles.table}>
          <thead>
            <tr>
              {columns.map((col) => (
                <th key={col.key} style={styles.th}>
                  {col.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={columns.length} style={styles.emptyCell}>
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              filtered.map((item) => (
                <tr
                  key={item.id}
                  style={styles.row}
                  onClick={() => onRowClick?.(item)}
                >
                  {columns.map((col) => (
                    <td key={col.key} style={styles.td}>
                      {String(item[col.key] ?? "")}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

const styles: { [k: string]: React.CSSProperties } = {
  container: {
    display: "flex",
    flexDirection: "column",
    gap: 12,
    padding: 12,
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial",
    color: "#111827",
  },
  searchRow: {
    display: "flex",
    alignItems: "center",
    gap: 8,
  },
  searchInput: {
    flex: 1,
    padding: "8px 12px",
    borderRadius: 8,
    border: "1px solid #e5e7eb",
    fontSize: 14,
  },
  count: {
    minWidth: 64,
    textAlign: "right",
    color: "#6b7280",
    fontSize: 13,
  },
  tableWrapper: {
    overflowX: "auto",
    borderRadius: 8,
    border: "1px solid #e5e7eb",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
  },
  th: {
    textAlign: "left",
    padding: "10px 12px",
    background: "#f9fafb",
    fontSize: 13,
    color: "#374151",
    borderBottom: "1px solid #e5e7eb",
  },
  td: {
    padding: "10px 12px",
    fontSize: 14,
    borderBottom: "1px solid #f3f4f6",
  },
  row: {
    cursor: "pointer",
    transition: "background 0.12s",
  },
  emptyCell: {
    padding: 24,
    textAlign: "center",
    color: "#6b7280",
  },
};