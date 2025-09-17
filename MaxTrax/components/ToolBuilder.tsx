import React, { useState } from 'react';
import { apiService, Tool } from '../services/api';

interface ToolBuilderProps {
  onToolCreated?: (tool: Tool) => void;
  onCancel?: () => void;
}

export default function ToolBuilder({ onToolCreated, onCancel }: ToolBuilderProps) {
  const [toolData, setToolData] = useState({
    tool_id: '',
    name: '',
    description: '',
    category: '',
    manufacturer: '',
    model: '',
    serial_number: '',
    location_code: '',
    status: 'available',
    quality_control_status: 'serviceable',
    requires_calibration: false,
    calibration_interval_days: 365,
    condition: 'good',
    value: ''
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleInputChange = (field: string, value: string | boolean | number) => {
    setToolData(prev => ({ ...prev, [field]: value }));
  };

  const validateForm = () => {
    if (!toolData.tool_id.trim()) {
      setError('Tool ID is required');
      return false;
    }
    if (!toolData.name.trim()) {
      setError('Tool name is required');
      return false;
    }
    if (!toolData.category.trim()) {
      setError('Category is required');
      return false;
    }
    if (!toolData.location_code.trim()) {
      setError('Location code is required');
      return false;
    }
    return true;
  };

  const handleSubmit = async () => {
    setError(null);
    setSuccess(null);

    if (!validateForm()) {
      return;
    }

    setLoading(true);

    try {
      const submitData = {
        ...toolData,
        value: toolData.value ? parseFloat(toolData.value) : undefined,
        calibration_interval_days: toolData.requires_calibration ? toolData.calibration_interval_days : undefined
      };

      const response = await apiService.createTool(submitData);
      
      if (response.error) {
        setError(response.error);
      } else if (response.data) {
        setSuccess('Tool created successfully!');
        onToolCreated?.(response.data);
        
        // Reset form
        setToolData({
          tool_id: '',
          name: '',
          description: '',
          category: '',
          manufacturer: '',
          model: '',
          serial_number: '',
          location_code: '',
          status: 'available',
          quality_control_status: 'serviceable',
          requires_calibration: false,
          calibration_interval_days: 365,
          condition: 'good',
          value: ''
        });

        // Clear success message after 3 seconds
        setTimeout(() => setSuccess(null), 3000);
      }
    } catch (err) {
      setError('An unexpected error occurred');
    }

    setLoading(false);
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div style={styles.titleRow}>
          <h2 style={styles.title}>Add New Tool</h2>
          <button onClick={onCancel} style={styles.closeButton}>
            ✕
          </button>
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

        {/* Basic Information */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Basic Information</h3>
          
          <div style={styles.formRow}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Tool ID *</label>
              <input
                type="text"
                value={toolData.tool_id}
                onChange={(e) => handleInputChange('tool_id', e.target.value)}
                style={styles.input}
                placeholder="e.g., 100100001"
              />
            </div>
            <div style={styles.formGroup}>
              <label style={styles.label}>Name *</label>
              <input
                type="text"
                value={toolData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
                style={styles.input}
                placeholder="e.g., Digital Multimeter"
              />
            </div>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Description</label>
            <textarea
              value={toolData.description}
              onChange={(e) => handleInputChange('description', e.target.value)}
              style={styles.textarea}
              rows={3}
              placeholder="Detailed description of the tool..."
            />
          </div>

          <div style={styles.formRow}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Category *</label>
              <select
                value={toolData.category}
                onChange={(e) => handleInputChange('category', e.target.value)}
                style={styles.select}
              >
                <option value="">Select Category</option>
                <option value="Electrical">Electrical</option>
                <option value="Mechanical">Mechanical</option>
                <option value="Hydraulic">Hydraulic</option>
                <option value="Precision">Precision</option>
                <option value="Safety">Safety</option>
                <option value="General">General</option>
              </select>
            </div>
            <div style={styles.formGroup}>
              <label style={styles.label}>Location Code *</label>
              <input
                type="text"
                value={toolData.location_code}
                onChange={(e) => handleInputChange('location_code', e.target.value)}
                style={styles.input}
                placeholder="e.g., 1001"
              />
            </div>
          </div>
        </div>

        {/* Manufacturer Information */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Manufacturer Information</h3>
          
          <div style={styles.formRow}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Manufacturer</label>
              <input
                type="text"
                value={toolData.manufacturer}
                onChange={(e) => handleInputChange('manufacturer', e.target.value)}
                style={styles.input}
                placeholder="e.g., Fluke"
              />
            </div>
            <div style={styles.formGroup}>
              <label style={styles.label}>Model</label>
              <input
                type="text"
                value={toolData.model}
                onChange={(e) => handleInputChange('model', e.target.value)}
                style={styles.input}
                placeholder="e.g., 87V"
              />
            </div>
          </div>

          <div style={styles.formRow}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Serial Number</label>
              <input
                type="text"
                value={toolData.serial_number}
                onChange={(e) => handleInputChange('serial_number', e.target.value)}
                style={styles.input}
                placeholder="e.g., FL12345678"
              />
            </div>
            <div style={styles.formGroup}>
              <label style={styles.label}>Value ($)</label>
              <input
                type="number"
                value={toolData.value}
                onChange={(e) => handleInputChange('value', e.target.value)}
                style={styles.input}
                placeholder="e.g., 450.00"
                step="0.01"
              />
            </div>
          </div>
        </div>

        {/* Status and Condition */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Status and Condition</h3>
          
          <div style={styles.formRow}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Status</label>
              <select
                value={toolData.status}
                onChange={(e) => handleInputChange('status', e.target.value)}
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
              <label style={styles.label}>Quality Control Status</label>
              <select
                value={toolData.quality_control_status}
                onChange={(e) => handleInputChange('quality_control_status', e.target.value)}
                style={styles.select}
              >
                <option value="serviceable">Serviceable</option>
                <option value="unserviceable">Unserviceable</option>
                <option value="limited_use">Limited Use</option>
              </select>
            </div>
          </div>

          <div style={styles.formRow}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Condition</label>
              <select
                value={toolData.condition}
                onChange={(e) => handleInputChange('condition', e.target.value)}
                style={styles.select}
              >
                <option value="excellent">Excellent</option>
                <option value="good">Good</option>
                <option value="fair">Fair</option>
                <option value="poor">Poor</option>
              </select>
            </div>
          </div>
        </div>

        {/* Calibration */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Calibration Requirements</h3>
          
          <div style={styles.checkboxGroup}>
            <label style={styles.checkboxLabel}>
              <input
                type="checkbox"
                checked={toolData.requires_calibration}
                onChange={(e) => handleInputChange('requires_calibration', e.target.checked)}
                style={styles.checkbox}
              />
              Requires Calibration
            </label>
          </div>

          {toolData.requires_calibration && (
            <div style={styles.formGroup}>
              <label style={styles.label}>Calibration Interval (Days)</label>
              <input
                type="number"
                value={toolData.calibration_interval_days}
                onChange={(e) => handleInputChange('calibration_interval_days', parseInt(e.target.value) || 365)}
                style={styles.input}
                placeholder="365"
                min="1"
              />
            </div>
          )}
        </div>

        {/* Actions */}
        <div style={styles.actions}>
          <button
            onClick={onCancel}
            style={styles.cancelButton}
            disabled={loading}
          >
            Cancel
          </button>
          <button
            onClick={handleSubmit}
            style={styles.submitButton}
            disabled={loading}
          >
            {loading ? 'Creating...' : 'Create Tool'}
          </button>
        </div>
      </div>
    </div>
  );
}

const styles: { [key: string]: React.CSSProperties } = {
  container: {
    maxWidth: 800,
    margin: '0 auto',
    padding: 20,
    paddingBottom: 48,
    backgroundColor: 'white',
    borderRadius: 8,
    boxShadow: '0 2px 10px rgba(0,0,0,0.1)',
    minHeight: 'calc(100vh - 48px)',
    maxHeight: 'calc(100vh - 48px)',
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
  closeButton: {
    padding: '8px 12px',
    backgroundColor: '#f3f4f6',
    border: '1px solid #d1d5db',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 16,
    color: '#6b7280',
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
  sectionTitle: {
    fontSize: 18,
    fontWeight: 600,
    marginBottom: 16,
    color: '#374151',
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
  actions: {
    display: 'flex',
    justifyContent: 'flex-end',
    gap: 12,
    paddingTop: 24,
    paddingBottom: 20,
    marginTop: 20,
    borderTop: '1px solid #e5e7eb',
  },
  cancelButton: {
    padding: '10px 20px',
    backgroundColor: '#f3f4f6',
    border: '1px solid #d1d5db',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 14,
    color: '#374151',
  },
  submitButton: {
    padding: '12px 24px',
    backgroundColor: '#3b82f6',
    color: 'white',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 16,
    fontWeight: 600,
    minWidth: 120,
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
};
