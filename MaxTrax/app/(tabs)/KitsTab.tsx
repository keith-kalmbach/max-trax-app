import React, { useMemo, useState, useEffect } from "react";
import { apiService, Kit } from "../../services/api";

export type KitItem = Kit;

export type Column = {
  key: string;
  label: string;
};

export type KitsTabProps = {
  // Data to show in the table. The user can supply this later.
  items?: KitItem[];
  // Optional columns to render. If omitted, defaults will be used.
  columns?: Column[];
  // Callback when a row is clicked
  onRowClick?: (item: KitItem) => void;
  // Optional placeholder when there is no data
  emptyMessage?: string;
};

const defaultColumns: Column[] = [
  { key: "kit_id", label: "Kit ID" },
  { key: "name", label: "Name" },
  { key: "description", label: "Description" },
  { key: "status", label: "Status" },
  { key: "tool_count", label: "Tool Count" },
  { key: "created_at", label: "Created" },
];


function KitListComponent({
  items = [],
  columns = defaultColumns,
  onRowClick,
  emptyMessage = "No kits available.",
}: KitsTabProps) {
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
          aria-label="Search kits"
          placeholder="Search kits..."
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
                  style={{
                    ...styles.row,
                    backgroundColor: item.status === 'active' ? 'transparent' : 
                                   item.status === 'in_use' ? '#fef3c7' :
                                   item.status === 'archived' ? '#f3f4f6' : 'transparent'
                  }}
                  onClick={() => onRowClick?.(item)}
                >
                  {columns.map((col) => (
                    <td key={col.key} style={styles.td}>
                      {col.key === 'created_at' && (item as any)[col.key] 
                        ? new Date((item as any)[col.key]).toLocaleDateString()
                        : String((item as any)[col.key] ?? "")}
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

// Main page component that fetches and displays kits from the backend
export default function KitsTab() {
  const [kits, setKits] = useState<KitItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchKits = async () => {
      setLoading(true);
      setError(null);
      
      const response = await apiService.getKits();
      
      if (response.error) {
        setError(response.error);
      } else if (response.data) {
        setKits(response.data);
      }
      
      setLoading(false);
    };

    fetchKits();
  }, []);

  const handleRowClick = (item: KitItem) => {
    console.log('Kit clicked:', item);
    // TODO: Navigate to kit details or perform action
  };

  const handleRefresh = async () => {
    const response = await apiService.getKits();
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setKits(response.data);
      setError(null);
    }
  };

  if (loading) {
    return (
      <div style={{ padding: 20, maxWidth: 1200, margin: '0 auto' }}>
        <h1 style={{ marginBottom: 20, fontSize: 24, fontWeight: 'bold' }}>Kit Management</h1>
        <div style={{ textAlign: 'center', padding: 40, color: '#6b7280' }}>
          Loading kits...
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ padding: 20, maxWidth: 1200, margin: '0 auto' }}>
        <h1 style={{ marginBottom: 20, fontSize: 24, fontWeight: 'bold' }}>Kit Management</h1>
        <div style={{ 
          padding: 20, 
          backgroundColor: '#fef2f2', 
          border: '1px solid #fecaca', 
          borderRadius: 8, 
          color: '#dc2626',
          marginBottom: 20
        }}>
          <strong>Error loading kits:</strong> {error}
          <button 
            onClick={handleRefresh}
            style={{
              marginLeft: 10,
              padding: '4px 8px',
              backgroundColor: '#dc2626',
              color: 'white',
              border: 'none',
              borderRadius: 4,
              cursor: 'pointer'
            }}
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{ padding: 20, maxWidth: 1200, margin: '0 auto', backgroundColor: 'white', minHeight: '100vh' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <h1 style={{ fontSize: 24, fontWeight: 'bold', margin: 0 }}>Kit Management</h1>
        <button 
          onClick={handleRefresh}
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
      <KitListComponent 
        items={kits}
        onRowClick={handleRowClick}
        emptyMessage="No kits found in inventory."
      />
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
