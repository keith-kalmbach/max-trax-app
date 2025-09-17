const API_BASE_URL = 'http://localhost:5000/api';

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
  kit_id: string;
  name: string;
  description?: string;
  status: string;
  created_by: number;
  created_at?: string;
  updated_at?: string;
  tools?: Tool[];
  tool_count?: number;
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
    created_by?: number;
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

  async getKit(kitId: string): Promise<ApiResponse<Kit>> {
    return this.fetchWithErrorHandling<Kit>(`${API_BASE_URL}/kits/${kitId}`);
  }

  async createKit(kitData: Partial<Kit>): Promise<ApiResponse<Kit>> {
    return this.fetchWithErrorHandling<Kit>(`${API_BASE_URL}/kits/`, {
      method: 'POST',
      body: JSON.stringify(kitData),
    });
  }

  async updateKit(kitId: string, kitData: Partial<Kit>): Promise<ApiResponse<Kit>> {
    return this.fetchWithErrorHandling<Kit>(`${API_BASE_URL}/kits/${kitId}`, {
      method: 'PUT',
      body: JSON.stringify(kitData),
    });
  }

  async deleteKit(kitId: string): Promise<ApiResponse<{ message: string }>> {
    return this.fetchWithErrorHandling<{ message: string }>(`${API_BASE_URL}/kits/${kitId}`, {
      method: 'DELETE',
    });
  }

  async getKitTools(kitId: string): Promise<ApiResponse<Tool[]>> {
    return this.fetchWithErrorHandling<Tool[]>(`${API_BASE_URL}/kits/${kitId}/tools`);
  }

  async addToolToKit(kitId: string, toolId: string): Promise<ApiResponse<{ message: string }>> {
    return this.fetchWithErrorHandling<{ message: string }>(`${API_BASE_URL}/kits/${kitId}/tools`, {
      method: 'POST',
      body: JSON.stringify({ tool_id: toolId }),
    });
  }

  async removeToolFromKit(kitId: string, toolId: string): Promise<ApiResponse<{ message: string }>> {
    return this.fetchWithErrorHandling<{ message: string }>(`${API_BASE_URL}/kits/${kitId}/tools/${toolId}`, {
      method: 'DELETE',
    });
  }
}

export const apiService = new ApiService();
