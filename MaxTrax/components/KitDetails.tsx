import React, { useState, useEffect } from 'react';
import { apiService, Kit, Tool, KitTool } from '../services/api';

interface KitDetailsProps {
  kitNumber: string;
  onKitUpdated?: (kit: Kit) => void;
  onKitDeleted?: () => void;
  onClose?: () => void;
}

export default function KitDetails({ kitNumber, onKitUpdated, onKitDeleted, onClose }: KitDetailsProps) {
  const [kit, setKit] = useState<Kit | null>(null);
  const [availableTools, setAvailableTools] = useState<Tool[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editData, setEditData] = useState({
    name: '',
    description: '',
    kit_type: '',
    status: '',
    location_code: '',
    storage_location: '',
    notes: ''
  });
  const [showDeleteModal, setShowDeleteModal] = useState(false);

  useEffect(() => {
    loadKit();
    loadAvailableTools();
  }, [kitNumber]);

  const loadKit = async () => {
    setLoading(true);
    setError(null);
    
    const response = await apiService.getKit(kitNumber);
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setKit(response.data);
      setEditData({
        name: response.data.name,
        description: response.data.description || '',
        kit_type: response.data.kit_type,
        status: response.data.status,
        location_code: response.data.location_code || '',
        storage_location: response.data.storage_location || '',
        notes: response.data.notes || ''
      });
    }
    
    setLoading(false);
  };

  const loadAvailableTools = async () => {
    const response = await apiService.getAvailableToolsForKits();
    if (response.data) {
      setAvailableTools(response.data);
    }
  };

  const handleUpdateKit = async () => {
    if (!kit) return;

    setError(null);
    setSuccess(null);

    const response = await apiService.updateKit(kit.kit_number, editData);
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setKit(response.data);
      setIsEditing(false);
      setSuccess('Kit updated successfully!');
      onKitUpdated?.(response.data);
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(null), 3000);
    }
  };

  const handleAddTool = async (tool: Tool) => {
    if (!kit) return;

    const response = await apiService.addToolToKit(kit.kit_number, {
      tool_id: tool.tool_id,
      quantity_required: 1,
      is_critical: false
    });

    if (response.error) {
      setError(response.error);
    } else {
      // Reload kit to get updated tool list
      loadKit();
      setSearchQuery('');
    }
  };

  const handleRemoveTool = async (toolId: string) => {
    if (!kit) return;

    const response = await apiService.removeToolFromKit(kit.kit_number, toolId);
    if (response.error) {
      setError(response.error);
    } else {
      // Reload kit to get updated tool list
      loadKit();
    }
  };

  const handlePrepareKit = async () => {
    if (!kit) return;

    const response = await apiService.prepareKit(kit.kit_number);
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setKit(response.data.kit);
      onKitUpdated?.(response.data.kit);
    }
  };

  const handleDeleteKit = async () => {
    if (!kit) return;

    setError(null);
    setLoading(true);
    
    try {
      const response = await apiService.deleteKit(kit.kit_number);
      if (response.error) {
        setError(`Failed to delete kit: ${response.error}`);
        setShowDeleteModal(false);
      } else {
        setShowDeleteModal(false);
        onKitDeleted?.(); // Trigger refresh of the parent list
        onClose?.();
      }
    } catch (err) {
      setError(`Network error: ${err instanceof Error ? err.message : 'Unknown error occurred'}`);
      setShowDeleteModal(false);
    } finally {
      setLoading(false);
    }
  };

  const filteredTools = availableTools.filter(tool =>
    !kit?.tools?.some(kt => kt.tool?.id === tool.id) &&
    (tool.tool_id.toLowerCase().includes(searchQuery.toLowerCase()) ||
     tool.description?.toLowerCase().includes(searchQuery.toLowerCase()) ||
     tool.category?.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'draft': return '#6b7280';
      case 'ready': return '#10b981';
      case 'checked_out': return '#f59e0b';
      case 'returned': return '#3b82f6';
      case 'archived': return '#6b7280';
      default: return '#6b7280';
    }
  };

  const getStatusBadge = (status: string) => (
    <span style={{
      ...styles.statusBadge,
      backgroundColor: getStatusColor(status),
    }}>
      {status.replace('_', ' ').toUpperCase()}
    </span>
  );

  if (loading) {
    return (
      <div style={styles.container}>
        <div style={styles.loading}>Loading kit details...</div>
      </div>
    );
  }

  if (error || !kit) {
    return (
      <div style={styles.container}>
        <div style={styles.error}>
          {error || 'Kit not found'}
        </div>
        <button onClick={onClose} style={styles.closeButton}>
          Close
        </button>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div style={styles.titleRow}>
          <h2 style={styles.title}>Kit Details</h2>
          <div style={styles.headerActions}>
            {getStatusBadge(kit.status)}
            <button 
              onClick={() => setShowDeleteModal(true)} 
              style={styles.deleteButton}
              title="Delete Kit"
            >
              🗑️
            </button>
            <button onClick={onClose} style={styles.closeButton}>
              ✕
            </button>
          </div>
        </div>
      </div>

      <div style={styles.content}>
        {/* Success/Error Messages */}
        {success && (
          <div style={styles.successMessage}>
            {success}
          </div>
        )}
        {error && (
          <div style={styles.errorMessage}>
            {error}
          </div>
        )}

        {/* Kit Information */}
        <div style={styles.section}>
          <div style={styles.sectionHeader}>
            <h3 style={styles.sectionTitle}>Kit Information</h3>
            <button
              onClick={() => setIsEditing(!isEditing)}
              style={styles.editButton}
            >
              {isEditing ? 'Cancel' : 'Edit'}
            </button>
          </div>

          {isEditing ? (
            <div style={styles.editForm}>
              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Kit Number</label>
                  <input
                    type="text"
                    value={kit.kit_number}
                    disabled
                    style={{...styles.input, backgroundColor: '#f3f4f6'}}
                  />
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Name</label>
                  <input
                    type="text"
                    value={editData.name}
                    onChange={(e) => setEditData(prev => ({ ...prev, name: e.target.value }))}
                    style={styles.input}
                  />
                </div>
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>Description</label>
                <textarea
                  value={editData.description}
                  onChange={(e) => setEditData(prev => ({ ...prev, description: e.target.value }))}
                  style={styles.textarea}
                  rows={3}
                />
              </div>

              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Kit Type</label>
                  <select
                    value={editData.kit_type}
                    onChange={(e) => setEditData(prev => ({ ...prev, kit_type: e.target.value }))}
                    style={styles.select}
                  >
                    <option value="work_order">Work Order</option>
                    <option value="maintenance">Maintenance</option>
                    <option value="inspection">Inspection</option>
                    <option value="custom">Custom</option>
                  </select>
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Status</label>
                  <select
                    value={editData.status}
                    onChange={(e) => setEditData(prev => ({ ...prev, status: e.target.value }))}
                    style={styles.select}
                  >
                    <option value="draft">Draft</option>
                    <option value="ready">Ready</option>
                    <option value="checked_out">Checked Out</option>
                    <option value="returned">Returned</option>
                    <option value="archived">Archived</option>
                  </select>
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Location Code</label>
                  <input
                    type="text"
                    value={editData.location_code}
                    onChange={(e) => setEditData(prev => ({ ...prev, location_code: e.target.value }))}
                    style={styles.input}
                  />
                </div>
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>Storage Location</label>
                <input
                  type="text"
                  value={editData.storage_location}
                  onChange={(e) => setEditData(prev => ({ ...prev, storage_location: e.target.value }))}
                  style={styles.input}
                />
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>Notes</label>
                <textarea
                  value={editData.notes}
                  onChange={(e) => setEditData(prev => ({ ...prev, notes: e.target.value }))}
                  style={styles.textarea}
                  rows={3}
                />
              </div>

              <div style={styles.editActions}>
                <button onClick={handleUpdateKit} style={styles.saveButton}>
                  Save Changes
                </button>
              </div>
            </div>
          ) : (
            <div style={styles.infoGrid}>
              <div><strong>Kit Number:</strong> {kit.kit_number}</div>
              <div><strong>Name:</strong> {kit.name}</div>
              <div><strong>Type:</strong> {kit.kit_type}</div>
              <div><strong>Status:</strong> {kit.status}</div>
              <div><strong>Location:</strong> {kit.storage_location || 'Not specified'}</div>
              <div><strong>Total Tools:</strong> {kit.total_tools}</div>
              <div><strong>Available Tools:</strong> {kit.available_tools_count}</div>
              <div><strong>Complete:</strong> {kit.is_complete ? 'Yes' : 'No'}</div>
              {kit.description && (
                <div style={styles.fullWidth}>
                  <strong>Description:</strong> {kit.description}
                </div>
              )}
              {kit.notes && (
                <div style={styles.fullWidth}>
                  <strong>Notes:</strong> {kit.notes}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Kit Actions */}
        {kit.status === 'draft' && (
          <div style={styles.section}>
            <div style={styles.actionButtons}>
              <button
                onClick={handlePrepareKit}
                style={styles.prepareButton}
                disabled={!kit.is_complete}
                title={kit.is_complete ? 'Mark kit as ready for checkout' : 'Kit must have all tools available'}
              >
                Prepare Kit
              </button>
              {!kit.is_complete && (
                <div style={styles.warningText}>
                  Kit cannot be prepared: {kit.total_tools - kit.available_tools_count} tools unavailable
                </div>
              )}
            </div>
          </div>
        )}

        {/* Tools in Kit */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Tools in Kit ({kit.tools?.length || 0})</h3>
          
          {kit.tools && kit.tools.length > 0 ? (
            <div style={styles.toolsList}>
              {kit.tools.map((kitTool) => (
                <div key={kitTool.id} style={styles.toolItem}>
                  <div style={styles.toolInfo}>
                    <div style={styles.toolId}>
                      {kitTool.tool?.tool_id || `Tool ID: ${kitTool.tool_id}`}
                    </div>
                    <div style={styles.toolDescription}>
                      {kitTool.tool?.description || 'Tool details not available'}
                    </div>
                    <div style={styles.toolMeta}>
                      Qty: {kitTool.quantity_required}
                      {kitTool.is_critical && (
                        <span style={styles.criticalBadge}>Critical</span>
                      )}
                      {kitTool.notes && <span> • {kitTool.notes}</span>}
                    </div>
                  </div>
                    <button
                      onClick={() => handleRemoveTool(kitTool.tool?.tool_id || String(kitTool.tool_id))}
                      style={styles.removeButton}
                    >
                      Remove
                    </button>
                </div>
              ))}
            </div>
          ) : (
            <div style={styles.emptyMessage}>
              No tools in this kit yet.
            </div>
          )}
        </div>
          <div style={styles.section}>
            <h3 style={styles.sectionTitle}>Add Tools</h3>
            
            <div style={styles.toolSearch}>
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                style={styles.searchInput}
                placeholder="Search available tools..."
              />
            </div>

            {searchQuery && (
              <div style={styles.searchResults}>
                <div style={styles.availableToolsList}>
                  {filteredTools.slice(0, 10).map(tool => (
                    <div key={tool.id} style={styles.availableToolItem}>
                      <div style={styles.toolInfo}>
                        <div style={styles.toolId}>{tool.tool_id}</div>
                        <div style={styles.toolDescription}>{tool.description}</div>
                        <div style={styles.toolMeta}>
                          {tool.category} • {tool.status}
                          {tool.is_calibration_expired && (
                            <span style={styles.expiredBadge}>Calibration Expired</span>
                          )}
                        </div>
                      </div>
                      <button
                        onClick={() => handleAddTool(tool)}
                        style={styles.addButton}
                        disabled={!tool.is_available_for_checkout}
                      >
                        Add
                      </button>
                    </div>
                  ))}
                  
                  {filteredTools.length === 0 && (
                    <div style={styles.noResults}>
                      No available tools found matching "{searchQuery}"
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
      </div>

      {/* Delete Confirmation Modal */}
      {showDeleteModal && (
        <div style={styles.modalOverlay}>
          <div style={styles.modal}>
            <h3 style={styles.modalTitle}>Delete Kit</h3>
            <p style={styles.modalMessage}>
              Are you sure you want to delete kit "{kit.name}" ({kit.kit_number})?
              <br />
              <strong>This action cannot be undone.</strong>
            </p>
            <div style={styles.modalActions}>
              <button 
                onClick={() => setShowDeleteModal(false)} 
                style={styles.modalCancelButton}
              >
                Cancel
              </button>
              <button 
                onClick={handleDeleteKit} 
                style={styles.modalDeleteButton}
                disabled={loading}
              >
                {loading ? 'Deleting...' : 'Delete Kit'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

const styles: { [key: string]: React.CSSProperties } = {
  container: {
    backgroundColor: 'white',
    minHeight: 'calc(100vh - 48px)',
    maxHeight: 'calc(100vh - 48px)',
    maxWidth: 1200,
    margin: '0 auto',
    padding: 20,
    paddingBottom: 48,
    overflowY: 'auto' as const,
    boxSizing: 'border-box',
  },
  loading: {
    textAlign: 'center',
    padding: 40,
    color: '#6b7280',
  },
  error: {
    padding: 16,
    backgroundColor: '#fef2f2',
    border: '1px solid #fecaca',
    borderRadius: 6,
    color: '#dc2626',
    marginBottom: 20,
  },
  header: {
    marginBottom: 30,
  },
  titleRow: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    margin: 0,
    color: '#111827',
  },
  headerActions: {
    display: 'flex',
    alignItems: 'center',
    gap: 12,
  },
  statusBadge: {
    padding: '4px 12px',
    borderRadius: 12,
    color: 'white',
    fontSize: 12,
    fontWeight: 600,
  },
  closeButton: {
    padding: '6px 12px',
    backgroundColor: '#f3f4f6',
    color: '#374151',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 14,
  },
  deleteButton: {
    padding: '6px 12px',
    backgroundColor: '#dc2626',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 14,
  },
  content: {
    display: 'flex',
    flexDirection: 'column',
    gap: 20,
  },
  section: {
    padding: 20,
    border: '1px solid #e5e7eb',
    borderRadius: 8,
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 600,
    margin: 0,
    color: '#111827',
  },
  editButton: {
    padding: '6px 12px',
    backgroundColor: '#3b82f6',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 14,
  },
  infoGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
    gap: 12,
  },
  fullWidth: {
    gridColumn: '1 / -1',
  },
  editForm: {
    display: 'flex',
    flexDirection: 'column',
    gap: 16,
  },
  formRow: {
    display: 'flex',
    gap: 16,
  },
  formGroup: {
    flex: 1,
  },
  label: {
    display: 'block',
    marginBottom: 6,
    fontSize: 14,
    fontWeight: 500,
    color: '#374151',
  },
  input: {
    width: '100%',
    padding: '8px 12px',
    border: '1px solid #d1d5db',
    borderRadius: 4,
    fontSize: 14,
    boxSizing: 'border-box',
  },
  textarea: {
    width: '100%',
    padding: '8px 12px',
    border: '1px solid #d1d5db',
    borderRadius: 4,
    fontSize: 14,
    resize: 'vertical',
    boxSizing: 'border-box',
  },
  select: {
    width: '100%',
    padding: '8px 12px',
    border: '1px solid #d1d5db',
    borderRadius: 4,
    fontSize: 14,
    backgroundColor: 'white',
    boxSizing: 'border-box',
  },
  editActions: {
    display: 'flex',
    justifyContent: 'flex-end',
  },
  saveButton: {
    padding: '8px 16px',
    backgroundColor: '#10b981',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 14,
  },
  actionButtons: {
    display: 'flex',
    alignItems: 'center',
    gap: 16,
  },
  prepareButton: {
    padding: '10px 20px',
    backgroundColor: '#10b981',
    color: 'white',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 14,
    fontWeight: 500,
  },
  warningText: {
    color: '#dc2626',
    fontSize: 14,
  },
  toolsList: {
    border: '1px solid #e5e7eb',
    borderRadius: 6,
    overflow: 'hidden',
  },
  toolItem: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottom: '1px solid #f3f4f6',
  },
  toolInfo: {
    flex: 1,
  },
  toolId: {
    fontWeight: 600,
    color: '#111827',
  },
  toolDescription: {
    color: '#6b7280',
    fontSize: 14,
    marginTop: 2,
  },
  toolMeta: {
    fontSize: 12,
    color: '#9ca3af',
    marginTop: 4,
  },
  criticalBadge: {
    backgroundColor: '#fef3c7',
    color: '#d97706',
    padding: '2px 6px',
    borderRadius: 4,
    fontSize: 11,
    fontWeight: 500,
    marginLeft: 8,
  },
  expiredBadge: {
    backgroundColor: '#fef2f2',
    color: '#dc2626',
    padding: '2px 6px',
    borderRadius: 4,
    fontSize: 11,
    marginLeft: 8,
  },
  removeButton: {
    padding: '6px 12px',
    backgroundColor: '#dc2626',
    color: 'white',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 14,
    boxSizing: 'border-box',
  },
  searchResults: {
    border: '1px solid #e5e7eb',
    borderRadius: 6,
    maxHeight: 300,
    overflowY: 'auto',
  },
  availableToolsList: {
    // No additional styles needed
  },
  availableToolItem: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 12,
    borderBottom: '1px solid #f3f4f6',
  },
  addButton: {
    padding: '6px 12px',
    backgroundColor: '#3b82f6',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 12,
  },
  noResults: {
    textAlign: 'center',
    color: '#6b7280',
    padding: 20,
    fontStyle: 'italic',
  },
  successMessage: {
    padding: 12,
    backgroundColor: '#d1fae5',
    border: '1px solid #a7f3d0',
    borderRadius: 6,
    color: '#065f46',
    marginBottom: 16,
    fontSize: 14,
  },
  errorMessage: {
    padding: 12,
    backgroundColor: '#fef2f2',
    border: '1px solid #fecaca',
    borderRadius: 6,
    color: '#dc2626',
    marginBottom: 16,
    fontSize: 14,
  },
  modalOverlay: {
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 1000,
  },
  modal: {
    backgroundColor: 'white',
    borderRadius: 8,
    padding: 24,
    maxWidth: 400,
    width: '90%',
    boxShadow: '0 10px 25px rgba(0, 0, 0, 0.2)',
  },
  modalTitle: {
    fontSize: 18,
    fontWeight: 600,
    marginBottom: 12,
    color: '#111827',
  },
  modalMessage: {
    fontSize: 14,
    color: '#6b7280',
    marginBottom: 20,
    lineHeight: 1.5,
  },
  modalActions: {
    display: 'flex',
    justifyContent: 'flex-end',
    gap: 12,
  },
  modalCancelButton: {
    padding: '8px 16px',
    backgroundColor: '#f3f4f6',
    color: '#374151',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 14,
  },
  modalDeleteButton: {
    padding: '8px 16px',
    backgroundColor: '#dc2626',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 14,
    fontWeight: 500,
  },
};
