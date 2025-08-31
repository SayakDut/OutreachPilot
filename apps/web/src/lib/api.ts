import axios, { AxiosInstance, AxiosResponse } from 'axios'
import { API_BASE } from '@/lib/config'
import type {
  Campaign,
  CampaignCreate,
  CampaignMetrics,
  Lead,
  LeadCreate,
  LeadUploadResponse,
  Variant,
  VariantGenerateRequest,
  SendCampaignRequest,
  SendCampaignResponse,
  ApiError
} from '@/types'

class ApiClient {
  private client: AxiosInstance
  private adminPass: string = 'dev-admin-pass' // Default admin password

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor to add admin password
    this.client.interceptors.request.use((config) => {
      if (this.adminPass) {
        config.headers['x-admin-pass'] = this.adminPass
      }
      return config
    })

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.data) {
          throw error.response.data as ApiError
        }
        throw {
          code: error.response?.status || 500,
          message: error.message || 'Network error',
          details: undefined
        } as ApiError
      }
    )
  }

  setAdminPass(password: string) {
    this.adminPass = password
  }

  clearAdminPass() {
    this.adminPass = null
  }

  // Health check
  async health(): Promise<{ status: string; service: string; version: string }> {
    const response = await this.client.get('/api/health')
    return response.data
  }

  // Campaign endpoints
  async createCampaign(data: CampaignCreate): Promise<Campaign> {
    const response = await this.client.post('/api/campaigns', data)
    return response.data
  }

  async getCampaigns(): Promise<Campaign[]> {
    const response = await this.client.get('/api/campaigns')
    return response.data
  }

  async getCampaign(id: string): Promise<Campaign> {
    const response = await this.client.get(`/api/campaigns/${id}`)
    return response.data
  }

  async updateCampaign(id: string, data: Partial<CampaignCreate>): Promise<Campaign> {
    const response = await this.client.put(`/api/campaigns/${id}`, data)
    return response.data
  }

  async generateVariants(
    campaignId: string,
    data: VariantGenerateRequest
  ): Promise<Variant[]> {
    const response = await this.client.post(
      `/api/campaigns/${campaignId}/generate`,
      data
    )
    return response.data
  }

  async getCampaignVariants(campaignId: string): Promise<Variant[]> {
    const response = await this.client.get(`/api/campaigns/${campaignId}/variants`)
    return response.data
  }

  async sendCampaign(
    campaignId: string,
    data: SendCampaignRequest
  ): Promise<SendCampaignResponse> {
    const response = await this.client.post(
      `/api/campaigns/${campaignId}/send`,
      data
    )
    return response.data
  }

  async getCampaignMetrics(campaignId: string): Promise<CampaignMetrics> {
    const response = await this.client.get(`/api/campaigns/${campaignId}/metrics`)
    return response.data
  }

  // Lead endpoints
  async uploadLeads(file: File): Promise<LeadUploadResponse> {
    const formData = new FormData()
    formData.append('file', file)

    const response = await this.client.post('/api/leads/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  }

  async getLeads(params?: {
    limit?: number
    offset?: number
  }): Promise<Lead[]> {
    const response = await this.client.get('/api/leads', { params })
    return response.data
  }

  async getLead(id: string): Promise<Lead> {
    const response = await this.client.get(`/api/leads/${id}`)
    return response.data
  }

  async createLead(data: LeadCreate): Promise<Lead> {
    const response = await this.client.post('/api/leads', data)
    return response.data
  }

  async deleteLead(id: string): Promise<void> {
    await this.client.delete(`/api/leads/${id}`)
  }

  async getLeadsSummary(): Promise<{
    total_leads: number
    by_industry: Array<{ industry: string; count: number }>
    by_size: Array<{ size_category: string; count: number }>
  }> {
    const response = await this.client.get('/api/leads/stats/summary')
    return response.data
  }
}

// Create singleton instance
export const apiClient = new ApiClient()

// Export individual methods for easier use with React Query
export const api = {
  // Health
  health: () => apiClient.health(),

  // Auth
  setAdminPass: (password: string) => apiClient.setAdminPass(password),
  clearAdminPass: () => apiClient.clearAdminPass(),

  // Campaigns
  campaigns: {
    list: () => apiClient.getCampaigns(),
    get: (id: string) => apiClient.getCampaign(id),
    create: (data: CampaignCreate) => apiClient.createCampaign(data),
    update: (id: string, data: Partial<CampaignCreate>) => apiClient.updateCampaign(id, data),
    generateVariants: (id: string, data: VariantGenerateRequest) =>
      apiClient.generateVariants(id, data),
    getVariants: (id: string) => apiClient.getCampaignVariants(id),
    send: (id: string, data: SendCampaignRequest) =>
      apiClient.sendCampaign(id, data),
    getMetrics: (id: string) => apiClient.getCampaignMetrics(id),
  },

  // Leads
  leads: {
    list: (params?: { limit?: number; offset?: number }) =>
      apiClient.getLeads(params),
    get: (id: string) => apiClient.getLead(id),
    create: (data: LeadCreate) => apiClient.createLead(data),
    delete: (id: string) => apiClient.deleteLead(id),
    upload: (file: File) => apiClient.uploadLeads(file),
    getSummary: () => apiClient.getLeadsSummary(),
  },
}
