import React, { useState, useEffect } from 'react';
import { apiService, Tool } from '../services/api';

interface ToolDetailsProps {
  toolId: string;
  onToolUpdated?: (tool: Tool) => void;
  onToolDeleted?: () => void;
  onClose?: () => void;
}

export default function ToolDetails({ toolId, onToolUpdated, onToolDeleted, onClose }: ToolDetailsProps) {
  const [tool, setTool] = useState<Tool | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [editData, setEditData] = useState({
    name: '',
    description: '',
    category: '',
    manufacturer: '',
    model: '',
    serial_number: '',
    location_code: '',
    status: '',
    quality_control_status: '',
    requires_calibration: false,
    calibration_interval_days: 365,
    condition: '',
    value: 0,
  });

  useEffect(() => {
    loadTool();
  }, [toolId]);

  const loadTool = async () => {
    setLoading(true);
    setError(null);
    
    const response = await apiService.getTool(toolId);
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setTool(response.data);
      setEditData({
        name: response.data.name,
        description: response.data.description || '',
        category: response.data.category,
        manufacturer: response.data.manufacturer || '',
        model: response.data.model || '',
        serial_number: response.data.serial_number || '',
        location_code: response.data.location_code,
        status: response.data.status,
        quality_control_status: response.data.quality_control_status,
        requires_calibration: response.data.requires_calibration,
        calibration_interval_days: response.data.calibration_interval_days || 365,
        condition: response.data.condition,
        value: response.data.value || 0,
      });
    }
    
    setLoading(false);
  };

  const handleUpdateTool = async () => {
    if (!tool) return;

    setError(null);
    setSuccess(null);

    const response = await apiService.updateTool(tool.tool_id, editData);
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setTool(response.data);
      setIsEditing(false);
      setSuccess('Tool updated successfully!');
      onToolUpdated?.(response.data);
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(null), 3000);
    }
  };

  const handleDeleteTool = async () => {
    if (!tool) return;

    setError(null);
    setLoading(true);
    
    try {
      const response = await apiService.deleteTool(tool.tool_id);
      if (response.error) {
        setError(`Failed to delete tool: ${response.error}`);
        setShowDeleteModal(false);
      } else {
        setShowDeleteModal(false);
        onToolDeleted?.(); // Trigger refresh of the parent list
        onClose?.();
      }
    } catch (err) {
      setError(`Network error: ${err instanceof Error ? err.message : 'Unknown error occurred'}`);
      setShowDeleteModal(false);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'available': return '#10b981';
      case 'checked_out': return '#f59e0b';
      case 'maintenance': return '#ef4444';
      case 'expired': return '#dc2626';
      case 'retired': return '#6b7280';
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

  const getConditionColor = (condition: string) => {
    switch (condition) {
      case 'excellent': return '#10b981';
      case 'good': return '#3b82f6';
      case 'fair': return '#f59e0b';
      case 'poor': return '#ef4444';
      default: return '#6b7280';
    }
  };

  if (loading) {
    return (
      <div style={styles.container}>
        <div style={styles.loading}>
          Loading tool details...
        </div>
      </div>
    );
  }

  if (error || !tool) {
    return (
      <div style={styles.container}>
        <div style={styles.error}>
          {error || 'Tool not found'}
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
          <h2 style={styles.title}>Tool Details</h2>
          <div style={styles.headerActions}>
            {getStatusBadge(tool.status)}
            <button 
              onClick={() => setShowDeleteModal(true)} 
              style={styles.deleteButton}
              title="Delete Tool"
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

        {/* Tool Information */}
        <div style={styles.section}>
          <div style={styles.sectionHeader}>
            <h3 style={styles.sectionTitle}>Tool Information</h3>
            <button
              onClick={() => setIsEditing(!isEditing)}
              style={styles.editButton}
            >
              {isEditing ? 'Cancel' : 'Edit'}
            </button>
          </div>

          {!isEditing ? (
            <div style={styles.infoGrid}>
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Tool ID</label>
                <div style={styles.infoValue}>{tool.tool_id}</div>
              </div>
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Name</label>
                <div style={styles.infoValue}>{tool.name}</div>
              </div>
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Category</label>
                <div style={styles.infoValue}>{tool.category}</div>
              </div>
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Location Code</label>
                <div style={styles.infoValue}>{tool.location_code}</div>
              </div>
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Status</label>
                <div style={styles.infoValue}>{getStatusBadge(tool.status)}</div>
              </div>
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Condition</label>
                <div style={styles.infoValue}>
                  <span style={{
                    ...styles.conditionBadge,
                    backgroundColor: getConditionColor(tool.condition),
                  }}>
                    {tool.condition.toUpperCase()}
                  </span>
                </div>
              </div>
              {tool.description && (
                <div style={styles.infoItemFull}>
                  <label style={styles.infoLabel}>Description</label>
                  <div style={styles.infoValue}>{tool.description}</div>
                </div>
              )}
              {tool.manufacturer && (
                <div style={styles.infoItem}>
                  <label style={styles.infoLabel}>Manufacturer</label>
                  <div style={styles.infoValue}>{tool.manufacturer}</div>
                </div>
              )}
              {tool.model && (
                <div style={styles.infoItem}>
                  <label style={styles.infoLabel}>Model</label>
                  <div style={styles.infoValue}>{tool.model}</div>
                </div>
              )}
              {tool.serial_number && (
                <div style={styles.infoItem}>
                  <label style={styles.infoLabel}>Serial Number</label>
                  <div style={styles.infoValue}>{tool.serial_number}</div>
                </div>
              )}
              {tool.value && (
                <div style={styles.infoItem}>
                  <label style={styles.infoLabel}>Value</label>
                  <div style={styles.infoValue}>${tool.value}</div>
                </div>
              )}
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Quality Control</label>
                <div style={styles.infoValue}>{tool.quality_control_status.replace('_', ' ')}</div>
              </div>
              <div style={styles.infoItem}>
                <label style={styles.infoLabel}>Requires Calibration</label>
                <div style={styles.infoValue}>{tool.requires_calibration ? 'Yes' : 'No'}</div>
              </div>
              {tool.requires_calibration && tool.calibration_interval_days && (
                <div style={styles.infoItem}>
                  <label style={styles.infoLabel}>Calibration Interval</label>
                  <div style={styles.infoValue}>{tool.calibration_interval_days} days</div>
                </div>
              )}
            </div>
          ) : (
            <div style={styles.editForm}>
              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Name</label>
                  <input
                    type="text"
                    value={editData.name}
                    onChange={(e) => setEditData(prev => ({ ...prev, name: e.target.value }))}
                    style={styles.input}
                  />
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Category</label>
                  <select
                    value={editData.category}
                    onChange={(e) => setEditData(prev => ({ ...prev, category: e.target.value }))}
                    style={styles.select}
                  >
                    <option value="Electrical">Electrical</option>
                    <option value="Mechanical">Mechanical</option>
                    <option value="Hydraulic">Hydraulic</option>
                    <option value="Precision">Precision</option>
                    <option value="Safety">Safety</option>
                    <option value="General">General</option>
                  </select>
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
                  <label style={styles.label}>Status</label>
                  <select
                    value={editData.status}
                    onChange={(e) => setEditData(prev => ({ ...prev, status: e.target.value }))}
                    style={styles.select}
                  >
                    <option value="available">Available</option>
                    <option value="checked_out">Checked Out</option>
                    <option value="maintenance">Maintenance</option>
                    <option value="expired">Expired</option>
                    <option value="retired">Retired</option>
                  </select>
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Condition</label>
                  <select
                    value={editData.condition}
                    onChange={(e) => setEditData(prev => ({ ...prev, condition: e.target.value }))}
                    style={styles.select}
                  >
                    <option value="excellent">Excellent</option>
                    <option value="good">Good</option>
                    <option value="fair">Fair</option>
                    <option value="poor">Poor</option>
                  </select>
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Manufacturer</label>
                  <input
                    type="text"
                    value={editData.manufacturer}
                    onChange={(e) => setEditData(prev => ({ ...prev, manufacturer: e.target.value }))}
                    style={styles.input}
                  />
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Model</label>
                  <input
                    type="text"
                    value={editData.model}
                    onChange={(e) => setEditData(prev => ({ ...prev, model: e.target.value }))}
                    style={styles.input}
                  />
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Serial Number</label>
                  <input
                    type="text"
                    value={editData.serial_number}
                    onChange={(e) => setEditData(prev => ({ ...prev, serial_number: e.target.value }))}
                    style={styles.input}
                  />
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Value ($)</label>
                  <input
                    type="number"
                    value={editData.value}
                    onChange={(e) => setEditData(prev => ({ ...prev, value: parseFloat(e.target.value) || 0 }))}
                    style={styles.input}
                    step="0.01"
                  />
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
                <div style={styles.formGroup}>
                  <label style={styles.label}>Quality Control Status</label>
                  <select
                    value={editData.quality_control_status}
                    onChange={(e) => setEditData(prev => ({ ...prev, quality_control_status: e.target.value }))}
                    style={styles.select}
                  >
                    <option value="serviceable">Serviceable</option>
                    <option value="unserviceable">Unserviceable</option>
                    <option value="limited_use">Limited Use</option>
                  </select>
                </div>
              </div>

              <div style={styles.checkboxGroup}>
                <label style={styles.checkboxLabel}>
                  <input
                    type="checkbox"
                    checked={editData.requires_calibration}
                    onChange={(e) => setEditData(prev => ({ ...prev, requires_calibration: e.target.checked }))}
                    style={styles.checkbox}
                  />
                  Requires Calibration
                </label>
              </div>

              {editData.requires_calibration && (
                <div style={styles.formGroup}>
                  <label style={styles.label}>Calibration Interval (Days)</label>
                  <input
                    type="number"
                    value={editData.calibration_interval_days}
                    onChange={(e) => setEditData(prev => ({ ...prev, calibration_interval_days: parseInt(e.target.value) || 365 }))}
                    style={styles.input}
                    min="1"
                  />
                </div>
              )}

              <div style={styles.editActions}>
                <button
                  onClick={() => setIsEditing(false)}
                  style={styles.cancelButton}
                >
                  Cancel
                </button>
                <button
                  onClick={handleUpdateTool}
                  style={styles.saveButton}
                >
                  Save Changes
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Calibration Status */}
        {tool.requires_calibration && (
          <div style={styles.section}>
            <h3 style={styles.sectionTitle}>Calibration Status</h3>
            <div style={styles.calibrationInfo}>
              <div style={styles.calibrationItem}>
                <label style={styles.infoLabel}>Calibration Required</label>
                <div style={styles.infoValue}>Yes</div>
              </div>
              <div style={styles.calibrationItem}>
                <label style={styles.infoLabel}>Interval</label>
                <div style={styles.infoValue}>{tool.calibration_interval_days} days</div>
              </div>
              <div style={styles.calibrationItem}>
                <label style={styles.infoLabel}>Status</label>
                <div style={styles.infoValue}>
                  <span style={{
                    ...styles.statusBadge,
                    backgroundColor: tool.is_calibration_expired ? '#ef4444' : '#10b981',
                  }}>
                    {tool.is_calibration_expired ? 'EXPIRED' : 'CURRENT'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Availability Status */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Availability</h3>
          <div style={styles.availabilityInfo}>
            <div style={styles.availabilityItem}>
              <label style={styles.infoLabel}>Available for Checkout</label>
              <div style={styles.infoValue}>
                <span style={{
                  ...styles.statusBadge,
                  backgroundColor: tool.is_available_for_checkout ? '#10b981' : '#ef4444',
                }}>
                  {tool.is_available_for_checkout ? 'YES' : 'NO'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Delete Confirmation Modal */}
      {showDeleteModal && (
        <div style={styles.modalOverlay}>
          <div style={styles.modal}>
            <h3 style={styles.modalTitle}>Delete Tool</h3>
            <p style={styles.modalMessage}>
              Are you sure you want to delete tool "{tool.description}" ({tool.tool_id})?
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
                onClick={handleDeleteTool} 
                style={styles.modalDeleteButton}
                disabled={loading}
              >
                {loading ? 'Deleting...' : 'Delete Tool'}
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
    overflowY: 'auto',
    boxSizing: 'border-box',
  },
  header: {
    borderBottom: '1px solid #e5e7eb',
    paddingBottom: 16,
    marginBottom: 24,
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
  closeButton: {
    padding: '8px 12px',
    backgroundColor: '#f3f4f6',
    border: '1px solid #d1d5db',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 16,
    color: '#6b7280',
  },
  loading: {
    textAlign: 'center',
    padding: 40,
    color: '#6b7280',
    fontSize: 16,
  },
  error: {
    padding: 20,
    backgroundColor: '#fef2f2',
    border: '1px solid #fecaca',
    borderRadius: 8,
    color: '#dc2626',
    marginBottom: 20,
  },
  content: {
    // No specific styles needed
  },
  section: {
    marginBottom: 32,
    padding: 20,
    border: '1px solid #e5e7eb',
    borderRadius: 8,
    backgroundColor: '#fafafa',
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 600,
    margin: 0,
    color: '#374151',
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
  infoGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
    gap: 16,
  },
  infoItem: {
    // Grid item styles handled by grid
  },
  infoItemFull: {
    gridColumn: '1 / -1',
  },
  infoLabel: {
    display: 'block',
    fontSize: 12,
    fontWeight: 600,
    color: '#6b7280',
    marginBottom: 4,
    textTransform: 'uppercase',
    letterSpacing: '0.05em',
  },
  infoValue: {
    fontSize: 14,
    color: '#111827',
    fontWeight: 500,
  },
  statusBadge: {
    padding: '4px 8px',
    borderRadius: 12,
    color: 'white',
    fontSize: 11,
    fontWeight: 600,
  },
  conditionBadge: {
    padding: '4px 8px',
    borderRadius: 12,
    color: 'white',
    fontSize: 11,
    fontWeight: 600,
  },
  editForm: {
    // No specific styles needed
  },
  formRow: {
    display: 'flex',
    gap: 16,
    marginBottom: 16,
  },
  formGroup: {
    flex: 1,
    marginBottom: 16,
  },
  label: {
    display: 'block',
    fontSize: 14,
    fontWeight: 500,
    marginBottom: 6,
    color: '#374151',
  },
  input: {
    width: '100%',
    padding: '10px 12px',
    border: '1px solid #d1d5db',
    borderRadius: 6,
    fontSize: 14,
    boxSizing: 'border-box',
  },
  textarea: {
    width: '100%',
    padding: '10px 12px',
    border: '1px solid #d1d5db',
    borderRadius: 6,
    fontSize: 14,
    boxSizing: 'border-box',
    resize: 'vertical',
  },
  select: {
    width: '100%',
    padding: '10px 12px',
    border: '1px solid #d1d5db',
    borderRadius: 6,
    fontSize: 14,
    boxSizing: 'border-box',
    backgroundColor: 'white',
  },
  checkboxGroup: {
    marginBottom: 16,
  },
  checkboxLabel: {
    display: 'flex',
    alignItems: 'center',
    fontSize: 14,
    color: '#374151',
    cursor: 'pointer',
  },
  checkbox: {
    marginRight: 8,
    width: 16,
    height: 16,
  },
  editActions: {
    display: 'flex',
    justifyContent: 'flex-end',
    cursor: 'pointer',
    fontSize: 14,
    fontWeight: 500,
  },
  calibrationInfo: {
    display: 'flex',
    gap: 24,
    flexWrap: 'wrap',
  },
  calibrationItem: {
    minWidth: 150,
  },
  availabilityInfo: {
    // No specific styles needed
  },
  availabilityItem: {
    // No specific styles needed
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
