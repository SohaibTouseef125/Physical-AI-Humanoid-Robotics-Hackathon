import { ApiResponse, AuthCredentials, RegistrationData, RAGQuery, RAGResponse, TranslationRequest, TranslationResponse } from '@/types';

// Configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const DEFAULT_HEADERS = {
  'Content-Type': 'application/json',
};

// Base API service class
class ApiService {
  private baseUrl: string;
  private defaultHeaders: Record<string, string>;

  constructor() {
    this.baseUrl = API_BASE_URL;
    this.defaultHeaders = DEFAULT_HEADERS;
  }

  // Helper method to create request options
  private createRequestOptions(
    method: string,
    body?: any,
    additionalHeaders: Record<string, string> = {}
  ): RequestInit {
    const options: RequestInit = {
      method,
      headers: {
        ...this.defaultHeaders,
        ...additionalHeaders,
      },
    };

    if (body) {
      options.body = JSON.stringify(body);
    }

    // Add auth token if available
    const token = this.getAuthToken();
    if (token) {
      (options.headers as Record<string, string>)['Authorization'] = `Bearer ${token}`;
    }

    return options;
  }

  // Get auth token from storage
  private getAuthToken(): string | null {
    if (typeof window !== 'undefined') {
      // In browser environment
      return localStorage.getItem('authToken');
    }
    return null;
  }

  // Set auth token in storage
  private setAuthToken(token: string): void {
    if (typeof window !== 'undefined') {
      // In browser environment
      localStorage.setItem('authToken', token);
    }
  }

  // Remove auth token from storage
  private removeAuthToken(): void {
    if (typeof window !== 'undefined') {
      // In browser environment
      localStorage.removeItem('authToken');
    }
  }

  // Generic request method
  async request<T>(endpoint: string, options: RequestInit): Promise<ApiResponse<T>> {
    try {
      const response = await fetch(`${this.baseUrl}${endpoint}`, options);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || `HTTP error! status: ${response.status}`);
      }

      return {
        success: true,
        data,
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || 'An unexpected error occurred',
      };
    }
  }

  // Authentication methods
  async register(userData: RegistrationData): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('POST', userData);
    const result = await this.request('/api/auth/register', options);

    if (result.success && result.data?.token) {
      this.setAuthToken(result.data.token);
    }

    return result;
  }

  async login(credentials: AuthCredentials): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('POST', credentials);
    const result = await this.request('/api/auth/login', options);

    if (result.success && result.data?.token) {
      this.setAuthToken(result.data.token);
    }

    return result;
  }

  async logout(): Promise<ApiResponse<void>> {
    // Remove token from storage
    this.removeAuthToken();

    // Optionally notify backend
    const options = this.createRequestOptions('POST');
    return await this.request('/api/auth/logout', options);
  }

  async getProfile(): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('GET');
    return await this.request('/api/auth/profile', options);
  }

  async updateProfile(profileData: Partial<RegistrationData>): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('PUT', profileData);
    return await this.request('/api/auth/profile', options);
  }

  // RAG Chatbot methods
  async queryRag(queryData: RAGQuery): Promise<ApiResponse<RAGResponse>> {
    const options = this.createRequestOptions('POST', queryData);
    return await this.request('/api/rag/query', options);
  }

  async getChatHistory(sessionId: string): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('GET');
    return await this.request(`/api/rag/chat/${sessionId}`, options);
  }

  async createChatSession(): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('POST');
    return await this.request('/api/rag/chat', options);
  }

  // Personalization methods
  async getPersonalizationPreferences(): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('GET');
    return await this.request('/api/personalization/preferences', options);
  }

  async updatePersonalizationPreferences(preferences: any): Promise<ApiResponse<any>> {
    const options = this.createRequestOptions('PUT', preferences);
    return await this.request('/api/personalization/preferences', options);
  }

  // Translation methods
  async translateContent(translationData: TranslationRequest): Promise<ApiResponse<TranslationResponse>> {
    const options = this.createRequestOptions('POST', translationData);
    return await this.request('/api/translation/translate', options);
  }

  // Health check
  async healthCheck(): Promise<ApiResponse<{ status: string }>> {
    const options = this.createRequestOptions('GET');
    return await this.request('/health', options);
  }
}

// Create and export a single instance
export const apiService = new ApiService();

// Export the class for potential extension
export default ApiService;