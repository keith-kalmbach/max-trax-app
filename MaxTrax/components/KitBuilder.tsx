import React, { useState, useEffect } from 'react';
import { apiService, Kit, Tool, KitTool } from '../services/api';

interface KitBuilderProps {
  onKitCreated?: (kit: Kit) => void;
  onCancel?: () => void;
}

export default function KitBuilder({ onKitCreated, onCancel }: KitBuilderProps) {
  const [kitData, setKitData] = useState({
    kit_number: '',
    name: '',
    description: '',
    kit_type: 'work_order',
    location_code: '',
    storage_location: '',
    notes: '',
    created_by_edipi: '1234567890' // TODO: Get from user context
  });

  const [availableTools, setAvailableTools] = useState<Tool[]>([]);
  const [selectedTools, setSelectedTools] = useState<Array<{
    tool: Tool;
    quantity_required: number;
    is_critical: boolean;
    notes: string;
  }>>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [step, setStep] = useState<'basic' | 'tools' | 'review'>('basic');

  useEffect(() => {
    loadAvailableTools();
  }, []);

  const loadAvailableTools = async () => {
    const response = await apiService.getAvailableToolsForKits();
    if (response.error) {
      setError(response.error);
    } else if (response.data) {
      setAvailableTools(response.data);
    }
  };

  const filteredTools = availableTools.filter(tool =>
    !selectedTools.some(st => st.tool.id === tool.id) &&
    (tool.tool_id.toLowerCase().includes(searchQuery.toLowerCase()) ||
     tool.description?.toLowerCase().includes(searchQuery.toLowerCase()) ||
     tool.category?.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  const handleAddTool = (tool: Tool) => {
    setSelectedTools(prev => [...prev, {
      tool,
      quantity_required: 1,
      is_critical: false,
      notes: ''
    }]);
    setSearchQuery('');
  };

  const handleRemoveTool = (toolId: number) => {
    setSelectedTools(prev => prev.filter(st => st.tool.id !== toolId));
  };

  const handleUpdateToolSettings = (toolId: number, updates: Partial<{
    quantity_required: number;
    is_critical: boolean;
    notes: string;
  }>) => {
    setSelectedTools(prev => prev.map(st => 
      st.tool.id === toolId ? { ...st, ...updates } : st
    ));
  };

  const handleCreateKit = async () => {
    if (!kitData.kit_number || !kitData.name) {
      setError('Kit number and name are required');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Create the kit first
      const kitResponse = await apiService.createKit(kitData);
      if (kitResponse.error) {
        setError(kitResponse.error);
        setLoading(false);
        return;
      }

      const createdKit = kitResponse.data!;

      // Add tools to the kit
      for (const selectedTool of selectedTools) {
        const toolResponse = await apiService.addToolToKit(createdKit.kit_number, {
          tool_id: selectedTool.tool.tool_id,
          quantity_required: selectedTool.quantity_required,
          is_critical: selectedTool.is_critical,
          notes: selectedTool.notes
        });

        if (toolResponse.error) {
          console.error(`Failed to add tool ${selectedTool.tool.tool_id}:`, toolResponse.error);
        }
      }

      // Fetch the complete kit with tools
      const finalKitResponse = await apiService.getKit(createdKit.kit_number);
      if (finalKitResponse.data) {
        onKitCreated?.(finalKitResponse.data);
      } else {
        onKitCreated?.(createdKit);
      }

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create kit');
    } finally {
      setLoading(false);
    }
  };

  const renderBasicInfo = () => (
    <div style={styles.stepContent}>
      <h3 style={styles.stepTitle}>Basic Kit Information</h3>
      
      <div style={styles.formGroup}>
        <label style={styles.label}>Kit Number *</label>
        <input
          type="text"
          value={kitData.kit_number}
          onChange={(e) => setKitData(prev => ({ ...prev, kit_number: e.target.value }))}
          style={styles.input}
          placeholder="e.g., KIT-001"
        />
      </div>

      <div style={styles.formGroup}>
        <label style={styles.label}>Kit Name *</label>
        <input
          type="text"
          value={kitData.name}
          onChange={(e) => setKitData(prev => ({ ...prev, name: e.target.value }))}
          style={styles.input}
          placeholder="e.g., Engine Maintenance Kit"
        />
      </div>

      <div style={styles.formGroup}>
        <label style={styles.label}>Description</label>
        <textarea
          value={kitData.description}
          onChange={(e) => setKitData(prev => ({ ...prev, description: e.target.value }))}
          style={styles.textarea}
          placeholder="Brief description of the kit's purpose"
          rows={3}
        />
      </div>

      <div style={styles.formRow}>
        <div style={styles.formGroup}>
          <label style={styles.label}>Kit Type</label>
          <select
            value={kitData.kit_type}
            onChange={(e) => setKitData(prev => ({ ...prev, kit_type: e.target.value }))}
            style={styles.select}
          >
            <option value="work_order">Work Order</option>
            <option value="maintenance">Maintenance</option>
            <option value="inspection">Inspection</option>
            <option value="custom">Custom</option>
          </select>
        </div>

        <div style={styles.formGroup}>
          <label style={styles.label}>Location Code</label>
          <input
            type="text"
            value={kitData.location_code}
            onChange={(e) => setKitData(prev => ({ ...prev, location_code: e.target.value }))}
            style={styles.input}
            placeholder="e.g., A1B2"
          />
        </div>
      </div>

      <div style={styles.formGroup}>
        <label style={styles.label}>Storage Location</label>
        <input
          type="text"
          value={kitData.storage_location}
          onChange={(e) => setKitData(prev => ({ ...prev, storage_location: e.target.value }))}
          style={styles.input}
          placeholder="e.g., Shelf 3, Cabinet A"
        />
      </div>

      <div style={styles.formGroup}>
        <label style={styles.label}>Notes</label>
        <textarea
          value={kitData.notes}
          onChange={(e) => setKitData(prev => ({ ...prev, notes: e.target.value }))}
          style={styles.textarea}
          placeholder="Additional notes or instructions"
          rows={3}
        />
      </div>
    </div>
  );

  const renderToolSelection = () => (
    <div style={styles.stepContent}>
      <h3 style={styles.stepTitle}>Add Tools to Kit</h3>
      
      <div style={styles.toolSearch}>
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          style={styles.searchInput}
          placeholder="Search tools by ID, description, or category..."
        />
      </div>

      {searchQuery && (
        <div style={styles.searchResults}>
          <h4 style={styles.sectionTitle}>Available Tools</h4>
          <div style={styles.toolList}>
            {filteredTools.slice(0, 10).map(tool => (
              <div key={tool.id} style={styles.toolItem}>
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
          </div>
        </div>
      )}

      <div style={styles.selectedTools}>
        <h4 style={styles.sectionTitle}>Selected Tools ({selectedTools.length})</h4>
        {selectedTools.length === 0 ? (
          <div style={styles.emptyMessage}>No tools selected yet. Search and add tools above.</div>
        ) : (
          <div style={styles.selectedToolsList}>
            {selectedTools.map(({ tool, quantity_required, is_critical, notes }) => (
              <div key={tool.id} style={styles.selectedToolItem}>
                <div style={styles.selectedToolInfo}>
                  <div style={styles.toolId}>{tool.tool_id}</div>
                  <div style={styles.toolDescription}>{tool.description}</div>
                </div>
                
                <div style={styles.toolSettings}>
                  <div style={styles.settingGroup}>
                    <label style={styles.settingLabel}>Qty:</label>
                    <input
                      type="number"
                      min="1"
                      value={quantity_required}
                      onChange={(e) => handleUpdateToolSettings(tool.id, { 
                        quantity_required: parseInt(e.target.value) || 1 
                      })}
                      style={styles.quantityInput}
                    />
                  </div>
                  
                  <div style={styles.settingGroup}>
                    <label style={styles.checkboxLabel}>
                      <input
                        type="checkbox"
                        checked={is_critical}
                        onChange={(e) => handleUpdateToolSettings(tool.id, { 
                          is_critical: e.target.checked 
                        })}
                        style={styles.checkbox}
                      />
                      Critical
                    </label>
                  </div>
                  
                  <input
                    type="text"
                    value={notes}
                    onChange={(e) => handleUpdateToolSettings(tool.id, { notes: e.target.value })}
                    style={styles.notesInput}
                    placeholder="Notes..."
                  />
                  
                  <button
                    onClick={() => handleRemoveTool(tool.id)}
                    style={styles.removeButton}
                  >
                    Remove
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );

  const renderReview = () => (
    <div style={styles.stepContent}>
      <h3 style={styles.stepTitle}>Review Kit</h3>
      
      <div style={styles.reviewSection}>
        <h4 style={styles.sectionTitle}>Kit Information</h4>
        <div style={styles.reviewGrid}>
          <div><strong>Kit Number:</strong> {kitData.kit_number}</div>
          <div><strong>Name:</strong> {kitData.name}</div>
          <div><strong>Type:</strong> {kitData.kit_type}</div>
          <div><strong>Location:</strong> {kitData.storage_location || 'Not specified'}</div>
        </div>
        {kitData.description && (
          <div style={styles.reviewItem}>
            <strong>Description:</strong> {kitData.description}
          </div>
        )}
      </div>

      <div style={styles.reviewSection}>
        <h4 style={styles.sectionTitle}>Tools ({selectedTools.length})</h4>
        {selectedTools.map(({ tool, quantity_required, is_critical, notes }) => (
          <div key={tool.id} style={styles.reviewToolItem}>
            <div style={styles.reviewToolInfo}>
              <span style={styles.toolId}>{tool.tool_id}</span>
              <span style={styles.toolDescription}>{tool.description}</span>
              {is_critical && <span style={styles.criticalBadge}>Critical</span>}
            </div>
            <div style={styles.reviewToolMeta}>
              Qty: {quantity_required}
              {notes && <span> • Notes: {notes}</span>}
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h2 style={styles.title}>Create New Kit</h2>
        <div style={styles.steps}>
          <div style={{...styles.step, ...(step === 'basic' ? styles.activeStep : {})}}>
            1. Basic Info
          </div>
          <div style={{...styles.step, ...(step === 'tools' ? styles.activeStep : {})}}>
            2. Add Tools
          </div>
          <div style={{...styles.step, ...(step === 'review' ? styles.activeStep : {})}}>
            3. Review
          </div>
        </div>
      </div>

      {error && (
        <div style={styles.error}>
          {error}
        </div>
      )}

      {step === 'basic' && renderBasicInfo()}
      {step === 'tools' && renderToolSelection()}
      {step === 'review' && renderReview()}

      <div style={styles.actions}>
        <button
          onClick={onCancel}
          style={styles.cancelButton}
          disabled={loading}
        >
          Cancel
        </button>
        
        {step === 'basic' && (
          <button
            onClick={() => setStep('tools')}
            style={styles.nextButton}
            disabled={!kitData.kit_number || !kitData.name}
          >
            Next: Add Tools
          </button>
        )}
        
        {step === 'tools' && (
          <>
            <button
              onClick={() => setStep('basic')}
              style={styles.backButton}
            >
              Back
            </button>
            <button
              onClick={() => setStep('review')}
              style={styles.nextButton}
            >
              Next: Review
            </button>
          </>
        )}
        
        {step === 'review' && (
          <>
            <button
              onClick={() => setStep('tools')}
              style={styles.backButton}
            >
              Back
            </button>
            <button
              onClick={handleCreateKit}
              style={styles.createButton}
              disabled={loading || selectedTools.length === 0}
            >
              {loading ? 'Creating Kit...' : 'Create Kit'}
            </button>
          </>
        )}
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
    marginBottom: 30,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 20,
    color: '#111827',
  },
  steps: {
    display: 'flex',
    gap: 20,
  },
  step: {
    padding: '8px 16px',
    borderRadius: 20,
    backgroundColor: '#f3f4f6',
    color: '#6b7280',
    fontSize: 14,
    fontWeight: 500,
  },
  activeStep: {
    backgroundColor: '#3b82f6',
    color: 'white',
  },
  stepContent: {
    marginBottom: 30,
  },
  stepTitle: {
    fontSize: 18,
    fontWeight: 600,
    marginBottom: 20,
    color: '#111827',
  },
  formGroup: {
    marginBottom: 16,
  },
  formRow: {
    display: 'flex',
    gap: 16,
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
    resize: 'vertical',
    boxSizing: 'border-box',
  },
  select: {
    width: '100%',
    padding: '10px 12px',
    border: '1px solid #d1d5db',
    borderRadius: 6,
    fontSize: 14,
    backgroundColor: 'white',
    boxSizing: 'border-box',
  },
  toolSearch: {
    marginBottom: 20,
  },
  searchInput: {
    width: '100%',
    padding: '12px 16px',
    border: '1px solid #d1d5db',
    borderRadius: 8,
    fontSize: 16,
    boxSizing: 'border-box',
  },
  searchResults: {
    marginBottom: 30,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 600,
    marginBottom: 12,
    color: '#111827',
  },
  toolList: {
    maxHeight: 300,
    overflowY: 'auto',
    border: '1px solid #e5e7eb',
    borderRadius: 6,
  },
  toolItem: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 12,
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
  expiredBadge: {
    backgroundColor: '#fef2f2',
    color: '#dc2626',
    padding: '2px 6px',
    borderRadius: 4,
    fontSize: 11,
    marginLeft: 8,
  },
  addButton: {
    padding: '6px 12px',
    backgroundColor: '#3b82f6',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 14,
  },
  selectedTools: {
    marginTop: 20,
  },
  emptyMessage: {
    textAlign: 'center',
    color: '#6b7280',
    padding: 40,
    fontStyle: 'italic',
  },
  selectedToolsList: {
    border: '1px solid #e5e7eb',
    borderRadius: 6,
  },
  selectedToolItem: {
    padding: 16,
    borderBottom: '1px solid #f3f4f6',
  },
  selectedToolInfo: {
    marginBottom: 12,
  },
  toolSettings: {
    display: 'flex',
    alignItems: 'center',
    gap: 12,
    flexWrap: 'wrap',
  },
  settingGroup: {
    display: 'flex',
    alignItems: 'center',
    gap: 6,
  },
  settingLabel: {
    fontSize: 14,
    color: '#374151',
  },
  quantityInput: {
    width: 60,
    padding: '4px 8px',
    border: '1px solid #d1d5db',
    borderRadius: 4,
    fontSize: 14,
  },
  checkboxLabel: {
    display: 'flex',
    alignItems: 'center',
    gap: 6,
    fontSize: 14,
    color: '#374151',
    cursor: 'pointer',
  },
  checkbox: {
    margin: 0,
  },
  notesInput: {
    flex: 1,
    minWidth: 150,
    padding: '4px 8px',
    border: '1px solid #d1d5db',
    borderRadius: 4,
    fontSize: 14,
  },
  removeButton: {
    padding: '4px 8px',
    backgroundColor: '#dc2626',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 12,
  },
  reviewSection: {
    marginBottom: 24,
    padding: 16,
    backgroundColor: '#f9fafb',
    borderRadius: 6,
  },
  reviewGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: 12,
    marginBottom: 12,
  },
  reviewItem: {
    marginBottom: 8,
  },
  reviewToolItem: {
    padding: 12,
    backgroundColor: 'white',
    borderRadius: 4,
    marginBottom: 8,
  },
  reviewToolInfo: {
    display: 'flex',
    alignItems: 'center',
    gap: 12,
    marginBottom: 4,
  },
  criticalBadge: {
    backgroundColor: '#fef3c7',
    color: '#d97706',
    padding: '2px 6px',
    borderRadius: 4,
    fontSize: 11,
    fontWeight: 500,
  },
  reviewToolMeta: {
    fontSize: 12,
    color: '#6b7280',
  },
  error: {
    padding: 12,
    backgroundColor: '#fef2f2',
    border: '1px solid #fecaca',
    borderRadius: 6,
    color: '#dc2626',
    marginBottom: 20,
  },
  actions: {
    display: 'flex',
    justifyContent: 'flex-end',
    gap: 12,
    paddingTop: 20,
    paddingBottom: 20,
    marginTop: 20,
    borderTop: '1px solid #e5e7eb',
  },
  cancelButton: {
    padding: '10px 20px',
    backgroundColor: '#f3f4f6',
    color: '#374151',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 14,
  },
  backButton: {
    padding: '10px 20px',
    backgroundColor: '#f3f4f6',
    color: '#374151',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 14,
  },
  nextButton: {
    padding: '10px 20px',
    backgroundColor: '#3b82f6',
    color: 'white',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 14,
  },
  createButton: {
    padding: '10px 20px',
    backgroundColor: '#10b981',
    color: 'white',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    fontSize: 14,
    fontWeight: 500,
  },
};
