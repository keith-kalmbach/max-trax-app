const API_BASE_URL = 'http://localhost:5001/api';

export interface Tool {
  id: number;
  tool_id: string;
  name: string;
  description?: string;
  category: string;
  manufacturer?: string;
  model?: string;
  serial_number?: string;
  location_code: string;
  status: string;
  quality_control_status: string;
  requires_calibration: boolean;
  calibration_interval_days?: number;
  condition: string;
  value?: number;
  is_calibration_expired: boolean;
  is_available_for_checkout: boolean;
  created_at?: string;
  updated_at?: string;
  last_inventory_date?: string;
}

export interface Kit {
  id: number;
  kit_number: string;
  name: string;
  description?: string;
  status: string; // draft, ready, checked_out, returned, archived
  kit_type: string; // work_order, maintenance, inspection, custom
  work_order_id?: number;
  created_by_id: number;
  assigned_to_edipi?: string;
  prepared_date?: string;
  checkout_date?: string;
  expected_return_date?: string;
  location_code?: string;
  storage_location?: string;
  notes?: string;
  total_tools: number;
  available_tools_count: number;
  is_complete: boolean;
  is_checked_out: boolean;
  created_at?: string;
  updated_at?: string;
  tools?: KitTool[];
}

export interface KitTool {
  id: number;
  kit_id: number;
  tool_id: number;
  quantity_required: number;
  is_critical: boolean;
  notes?: string;
  status: string; // pending, available, unavailable, substituted
  date_added?: string;
  tool?: Tool;
}

export interface ApiResponse<T> {
  data?: T;
  error?: string;
}

class ApiService {
  private async fetchWithErrorHandling<T>(url: string, options?: RequestInit): Promise<ApiResponse<T>> {
    try {
      const response = await fetch(url, {
        headers: {
          'Content-Type': 'application/json',
          ...options?.headers,
        },
        ...options,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
        return { error: errorData.error || `HTTP ${response.status}: ${response.statusText}` };
      }

      const data = await response.json();
      return { data };
    } catch (error) {
      return { error: error instanceof Error ? error.message : 'Network error' };
    }
  }

  async getTools(filters?: {
    location_code?: string;
    status?: string;
    category?: string;
    requires_calibration?: boolean;
  }): Promise<ApiResponse<Tool[]>> {
    const params = new URLSearchParams();
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined) {
          params.append(key, String(value));
        }
      });
    }

    const url = `${API_BASE_URL}/tools/${params.toString() ? `?${params.toString()}` : ''}`;
    return this.fetchWithErrorHandling<Tool[]>(url);
  }

  async getTool(toolId: string): Promise<ApiResponse<Tool>> {
    return this.fetchWithErrorHandling<Tool>(`${API_BASE_URL}/tools/${toolId}`);
  }

  async searchTools(query: string): Promise<ApiResponse<Tool[]>> {
    const params = new URLSearchParams({ q: query });
    return this.fetchWithErrorHandling<Tool[]>(`${API_BASE_URL}/tools/search?${params.toString()}`);
  }

  async getAvailableTools(): Promise<ApiResponse<Tool[]>> {
    return this.fetchWithErrorHandling<Tool[]>(`${API_BASE_URL}/tools/available`);
  }

  async getAvailableToolsForKits(): Promise<ApiResponse<Tool[]>> {
    return this.fetchWithErrorHandling<Tool[]>(`${API_BASE_URL}/tools/available-for-kits`);
  }

  async getExpiredCalibrationTools(): Promise<ApiResponse<Tool[]>> {
    return this.fetchWithErrorHandling<Tool[]>(`${API_BASE_URL}/tools/expired-calibration`);
  }

  async createTool(toolData: Partial<Tool>): Promise<ApiResponse<Tool>> {
    return this.fetchWithErrorHandling<Tool>(`${API_BASE_URL}/tools/`, {
      method: 'POST',
      body: JSON.stringify(toolData),
    });
  }

  async updateTool(toolId: string, toolData: Partial<Tool>): Promise<ApiResponse<Tool>> {
    return this.fetchWithErrorHandling<Tool>(`${API_BASE_URL}/tools/${toolId}`, {
      method: 'PUT',
      body: JSON.stringify(toolData),
    });
  }

  async deleteTool(toolId: string): Promise<ApiResponse<{ message: string }>> {
    return this.fetchWithErrorHandling<{ message: string }>(`${API_BASE_URL}/tools/${toolId}`, {
      method: 'DELETE',
    });
  }

  async getToolQR(toolId: string): Promise<ApiResponse<{ tool_id: string; qr_code: string; qr_data: any }>> {
    return this.fetchWithErrorHandling(`${API_BASE_URL}/tools/${toolId}/qr`);
  }

  // Kit-related methods
  async getKits(filters?: {
    status?: string;
    kit_type?: string;
    assigned_to_edipi?: string;
    work_order_id?: number;
  }): Promise<ApiResponse<Kit[]>> {
    const params = new URLSearchParams();
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined) {
          params.append(key, String(value));
        }
      });
    }

    const url = `${API_BASE_URL}/kits/${params.toString() ? `?${params.toString()}` : ''}`;
    return this.fetchWithErrorHandling<Kit[]>(url);
  }

  async getKit(kitNumber: string): Promise<ApiResponse<Kit>> {
    return this.fetchWithErrorHandling<Kit>(`${API_BASE_URL}/kits/${kitNumber}`);
  }

  async createKit(kitData: {
    kit_number: string;
    name: string;
    description?: string;
    status?: string;
    kit_type?: string;
    work_order_id?: number;
    created_by_edipi: string;
    location_code?: string;
    storage_location?: string;
    notes?: string;
  }): Promise<ApiResponse<Kit>> {
    return this.fetchWithErrorHandling<Kit>(`${API_BASE_URL}/kits/`, {
      method: 'POST',
      body: JSON.stringify(kitData),
    });
  }

  async updateKit(kitNumber: string, kitData: Partial<Kit>): Promise<ApiResponse<Kit>> {
    return this.fetchWithErrorHandling<Kit>(`${API_BASE_URL}/kits/${kitNumber}`, {
      method: 'PUT',
      body: JSON.stringify(kitData),
    });
  }

  async deleteKit(kitNumber: string): Promise<ApiResponse<{ message: string }>> {
    return this.fetchWithErrorHandling<{ message: string }>(`${API_BASE_URL}/kits/${kitNumber}`, {
      method: 'DELETE',
    });
  }

  async addToolToKit(kitNumber: string, toolData: {
    tool_id: string;
    quantity_required?: number;
    is_critical?: boolean;
    notes?: string;
  }): Promise<ApiResponse<KitTool>> {
    return this.fetchWithErrorHandling<KitTool>(`${API_BASE_URL}/kits/${kitNumber}/tools`, {
      method: 'POST',
      body: JSON.stringify(toolData),
    });
  }

  async removeToolFromKit(kitNumber: string, toolId: string): Promise<ApiResponse<{ message: string }>> {
    return this.fetchWithErrorHandling<{ message: string }>(`${API_BASE_URL}/kits/${kitNumber}/tools/${toolId}`, {
      method: 'DELETE',
    });
  }

  async prepareKit(kitNumber: string): Promise<ApiResponse<{ message: string; kit: Kit }>> {
    return this.fetchWithErrorHandling<{ message: string; kit: Kit }>(`${API_BASE_URL}/kits/${kitNumber}/prepare`, {
      method: 'POST',
    });
  }

  async getReadyKits(): Promise<ApiResponse<Kit[]>> {
    return this.fetchWithErrorHandling<Kit[]>(`${API_BASE_URL}/kits/ready`);
  }
}

export const apiService = new ApiService();
