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
}

export const apiService = new ApiService();
