// User-related types
export interface User {
  id: string;
  email: string;
  name: string;
  softwareBackground: string | null;
  hardwareBackground: string | null;
  createdAt: Date;
  updatedAt: Date;
}

export interface UserProfileUpdate {
  name?: string;
  softwareBackground?: string;
  hardwareBackground?: string;
}

// Authentication-related types
export interface AuthCredentials {
  email: string;
  password: string;
}

export interface AuthResponse {
  user: User;
  token: string;
  refreshToken?: string;
}

export interface RegistrationData extends AuthCredentials {
  name: string;
  softwareBackground?: string;
  hardwareBackground?: string;
}

// Chat-related types
export interface ChatMessage {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
  sources?: string[]; // For RAG sources
}

export interface ChatSession {
  id: string;
  userId: string;
  messages: ChatMessage[];
  createdAt: Date;
  updatedAt: Date;
}

export interface RAGQuery {
  query: string;
  selectedText?: string;
  context?: string;
}

export interface RAGResponse {
  answer: string;
  sources: string[];
  contextUsed: string;
}

// Personalization-related types
export interface PersonalizationPreferences {
  expertiseLevel: 'beginner' | 'intermediate' | 'advanced';
  contentPreferences: {
    includeExamples: boolean;
    includeDiagrams: boolean;
    explanationDepth: 'shallow' | 'moderate' | 'deep';
  };
}

// Translation-related types
export interface TranslationRequest {
  text: string;
  sourceLang: string;
  targetLang: string;
}

export interface TranslationResponse {
  originalText: string;
  translatedText: string;
  sourceLang: string;
  targetLang: string;
}

// API service types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

// Component props types
export interface ChatProps {
  sessionId?: string;
  onMessageSend?: (message: string) => void;
  selectedText?: string;
}

export interface PersonalizationPanelProps {
  preferences: PersonalizationPreferences;
  onUpdate: (preferences: PersonalizationPreferences) => void;
}

export interface TranslationToggleProps {
  isActive: boolean;
  onToggle: () => void;
}

// Form-related types
export interface FormField {
  name: string;
  label: string;
  type: string;
  required: boolean;
  placeholder?: string;
}

// UI state types
export interface LoadingState {
  isLoading: boolean;
  error: string | null;
}

// Theme types
export type Theme = 'light' | 'dark';