import React, { useEffect, useMemo, useState } from "react";
import { ToastProvider, useToast } from "../../hooks/ToastProvider";
import { apiService, Tool } from "../../services/api";
import ToolBuilder from "../../components/ToolBuilder";
import ToolDetails from "../../components/ToolDetails";

export type ToolItem = Tool;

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
  { key: "tool_id", label: "Tool ID" },
  { key: "name", label: "Name" },
  { key: "description", label: "Description" },
  { key: "category", label: "Category" },
  { key: "status", label: "Status" },
  { key: "location_code", label: "Location" },
];

function ToolListComponent({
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
        const v = (it as any)[col.key];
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
              filtered.map((item, idx) => (
                <tr
                  key={(item as any).id ?? (item as any).tool_id ?? idx}
                  role="button"
                  tabIndex={0}
                  onClick={() => onRowClick?.(item)}
                  onKeyDown={(e: React.KeyboardEvent<HTMLTableRowElement>) => {
                    if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
                      // Prevent page scroll when using Space to activate
                      if (e.key === " " || e.key === "Spacebar") {
                        e.preventDefault();
                      }
                      onRowClick?.(item);
                    }
                  }}
                  style={{
                    ...styles.row,
                    backgroundColor:
                      (item as any).status === "available"
                        ? "transparent"
                        : (item as any).status === "checked_out"
                        ? "#fef3c7"
                        : (item as any).status === "maintenance"
                        ? "#fecaca"
                        : "transparent",
                  }}
                >
                  {columns.map((col) => (
                    <td key={col.key} style={styles.td}>
                      {String((item as any)[col.key] ?? "")}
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

// Main page component that fetches and holds data
export default function ToolListTab() {
  const [tools, setTools] = useState<ToolItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [view, setView] = useState<'list' | 'create' | 'details'>('list');
  const [selectedToolId, setSelectedToolId] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    const fetchToolsInternal = async () => {
      setLoading(true);
      setError(null);
      
      const response = await apiService.getTools();
      if (!mounted) return;
      
      if (response.error) {
        setError(response.error);
      } else if (response.data) {
        setTools(response.data);
      }
      
      setLoading(false);
    };

    fetchToolsInternal();
    return () => {
      mounted = false;
    };
  }, []);

  const fetchTools = async () => {
    setLoading(true);
    setError(null);
    
    const response = await apiService.getTools();
    
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setTools(response.data);
    }
    
    setLoading(false);
  };

  const handleRowClick = (item: ToolItem) => {
    setSelectedToolId(item.tool_id);
    setView('details');
  };

  const handleCreateTool = () => {
    setView('create');
  };

  const handleToolCreated = (tool: Tool) => {
    setTools(prev => [tool, ...prev]);
    setView('list');
  };

  const handleToolUpdated = (tool: Tool) => {
    setTools(prev => prev.map(t => t.id === tool.id ? tool : t));
  };

  const handleBackToList = () => {
    setView('list');
    setSelectedToolId(null);
  };

  const handleRefresh = async () => {
    await fetchTools();
  };

  // Handle different views
  if (view === 'create') {
    return (
      <ToolBuilder
        onToolCreated={handleToolCreated}
        onCancel={handleBackToList}
      />
    );
  }

  if (view === 'details' && selectedToolId) {
    return (
      <ToolDetails
        toolId={selectedToolId}
        onToolUpdated={handleToolUpdated}
        onToolDeleted={handleRefresh}
        onClose={handleBackToList}
      />
    );
  }

  // Default list view with toast functionality
  return (
    <ToastProvider>
      <ToolListWithToastControls
        tools={tools}
        loading={loading}
        error={error}
        onRefresh={handleRefresh}
        onRowClick={handleRowClick}
        onCreateTool={handleCreateTool}
      />
    </ToastProvider>
  );
}

// New child component (runs inside ToastProvider so useToast is valid)
function ToolListWithToastControls({
  tools,
  loading,
  error,
  onRefresh,
  onRowClick,
  onCreateTool,
}: {
  tools: ToolItem[];
  loading: boolean;
  error: string | null;
  onRefresh: () => Promise<void> | void;
  onRowClick?: (item: ToolItem) => void;
  onCreateTool?: () => void;
}) {
  const { show } = useToast();

  const handleShowSuccess = () => {
    show("Saved successfully", "success");
  };

  const handleShowFailure = () => {
    show("Failed to save", "error", {
      actionLabel: "Undo",
      onAction: () => {
        console.log("Undo clicked");
      },
    });
  };

  if (loading) {
    return (
      <div style={{ padding: 20, maxWidth: 1200, margin: "0 auto" }}>
        <h1 style={{ marginBottom: 20, fontSize: 24, fontWeight: "bold" }}>
          Tool Inventory
        </h1>
        <div style={{ textAlign: "center", padding: 40, color: "#6b7280" }}>
          Loading tools...
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ padding: 20, maxWidth: 1200, margin: "0 auto" }}>
        <h1 style={{ marginBottom: 20, fontSize: 24, fontWeight: "bold" }}>
          Tool Inventory
        </h1>
        <div
          style={{
            padding: 20,
            backgroundColor: "#fef2f2",
            border: "1px solid #fecaca",
            borderRadius: 8,
            color: "#dc2626",
            marginBottom: 20,
          }}
        >
          <strong>Error loading tools:</strong> {error}
          <button
            onClick={onRefresh}
            style={{
              marginLeft: 10,
              padding: "4px 8px",
              backgroundColor: "#dc2626",
              color: "white",
              border: "none",
              borderRadius: 4,
              cursor: "pointer",
            }}
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{ padding: 20, paddingBottom: 48, maxWidth: 1200, margin: '0 auto', backgroundColor: 'white', minHeight: 'calc(100vh - 48px)', maxHeight: 'calc(100vh - 48px)', overflowY: 'auto', boxSizing: 'border-box' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <h1 style={{ fontSize: 24, fontWeight: 'bold', margin: 0 }}>Tool Inventory</h1>
        <div style={{ display: 'flex', gap: 12 }}>
          <button 
            onClick={onCreateTool}
            style={{
              padding: '8px 16px',
              backgroundColor: '#10b981',
              color: 'white',
              border: 'none',
              borderRadius: 6,
              cursor: 'pointer',
              fontSize: 14,
              fontWeight: 500
            }}
          >
            Add Tool
          </button>
          <button
            onClick={() => handleShowSuccess()}
            style={{
              padding: "8px 16px",
              backgroundColor: "#10b981",
              color: "white",
              border: "none",
              borderRadius: 6,
              cursor: "pointer",
              fontSize: 14,
            }}
          >
            Show Success
          </button>
          <button
            onClick={() => handleShowFailure()}
            style={{
              padding: "8px 16px",
              backgroundColor: "#ef4444",
              color: "white",
              border: "none",
              borderRadius: 6,
              cursor: "pointer",
              fontSize: 14,
            }}
          >
            Show Failure
          </button>
          <button 
            onClick={onRefresh}
            style={{
              padding: '8px 16px',
              backgroundColor: '#3b82f6',
              color: 'white',
              border: 'none',
              borderRadius: 6,
              cursor: 'pointer',
              fontSize: 14
            }}
          >
            Refresh
          </button>
        </div>
      </div>
      <ToolListComponent items={tools} onRowClick={onRowClick} emptyMessage="No tools found in inventory." />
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

