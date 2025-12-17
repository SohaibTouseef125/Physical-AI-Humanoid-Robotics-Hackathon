import { create } from 'zustand';
import { persist, subscribeWithSelector } from 'zustand/middleware';

// Define the main application state interface
interface AppState {
  // Authentication state
  user: {
    id: string | null;
    email: string | null;
    name: string | null;
    softwareBackground: string | null;
    hardwareBackground: string | null;
    isAuthenticated: boolean;
  };

  // Chat session state
  chat: {
    messages: Array<{
      id: string;
      content: string;
      role: 'user' | 'assistant';
      timestamp: Date;
    }>;
    isLoading: boolean;
    selectedText: string | null;
    sessionId: string | null;
  };

  // Personalization state
  personalization: {
    expertiseLevel: 'beginner' | 'intermediate' | 'advanced' | null;
    contentPreferences: {
      includeExamples: boolean;
      includeDiagrams: boolean;
      explanationDepth: 'shallow' | 'moderate' | 'deep';
    };
  };

  // Translation state
  translation: {
    isUrduActive: boolean;
    originalContent: string | null;
    translatedContent: string | null;
  };

  // UI state
  ui: {
    loading: boolean;
    error: string | null;
    theme: 'light' | 'dark';
  };

  // Authentication actions
  login: (email: string, name: string, softwareBackground?: string, hardwareBackground?: string) => void;
  logout: () => void;
  updateUserProfile: (profile: Partial<AppState['user']>) => void;

  // Chat actions
  addMessage: (content: string, role: 'user' | 'assistant') => void;
  clearChat: () => void;
  updateSelectedText: (text: string | null) => void;
  updateChatLoading: (loading: boolean) => void;

  // Personalization actions
  updateExpertiseLevel: (level: 'beginner' | 'intermediate' | 'advanced') => void;
  updateContentPreferences: (preferences: Partial<AppState['personalization']['contentPreferences']>) => void;

  // Translation actions
  toggleUrduTranslation: () => void;
  updateTranslatedContent: (original: string, translated: string) => void;

  // UI actions
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  toggleTheme: () => void;
}

// Create the store with persistence
export const useAppStore = create<AppState>()(
  persist(
    subscribeWithSelector((set, get) => ({
      // Initial state
      user: {
        id: null,
        email: null,
        name: null,
        softwareBackground: null,
        hardwareBackground: null,
        isAuthenticated: false,
      },

      chat: {
        messages: [],
        isLoading: false,
        selectedText: null,
        sessionId: null,
      },

      personalization: {
        expertiseLevel: null,
        contentPreferences: {
          includeExamples: true,
          includeDiagrams: true,
          explanationDepth: 'moderate',
        },
      },

      translation: {
        isUrduActive: false,
        originalContent: null,
        translatedContent: null,
      },

      ui: {
        loading: false,
        error: null,
        theme: 'light',
      },

      // Authentication actions
      login: (email, name, softwareBackground, hardwareBackground) =>
        set((state) => ({
          user: {
            ...state.user,
            email,
            name,
            softwareBackground: softwareBackground || state.user.softwareBackground,
            hardwareBackground: hardwareBackground || state.user.hardwareBackground,
            isAuthenticated: true,
          },
          ui: { ...state.ui, error: null }
        })),

      logout: () =>
        set((state) => ({
          user: {
            id: null,
            email: null,
            name: null,
            softwareBackground: null,
            hardwareBackground: null,
            isAuthenticated: false,
          },
          chat: state.chat, // Keep chat history for now
          ui: { ...state.ui, error: null }
        })),

      updateUserProfile: (profile) =>
        set((state) => ({
          user: { ...state.user, ...profile }
        })),

      // Chat actions
      addMessage: (content, role) =>
        set((state) => ({
          chat: {
            ...state.chat,
            messages: [
              ...state.chat.messages,
              {
                id: Date.now().toString(),
                content,
                role,
                timestamp: new Date(),
              }
            ]
          }
        })),

      clearChat: () =>
        set((state) => ({
          chat: {
            ...state.chat,
            messages: [],
            selectedText: null,
            sessionId: Date.now().toString()
          }
        })),

      updateSelectedText: (text) =>
        set((state) => ({
          chat: { ...state.chat, selectedText: text }
        })),

      updateChatLoading: (loading) =>
        set((state) => ({
          chat: { ...state.chat, isLoading: loading }
        })),

      // Personalization actions
      updateExpertiseLevel: (level) =>
        set((state) => ({
          personalization: {
            ...state.personalization,
            expertiseLevel: level
          }
        })),

      updateContentPreferences: (preferences) =>
        set((state) => ({
          personalization: {
            ...state.personalization,
            contentPreferences: {
              ...state.personalization.contentPreferences,
              ...preferences
            }
          }
        })),

      // Translation actions
      toggleUrduTranslation: () =>
        set((state) => ({
          translation: {
            ...state.translation,
            isUrduActive: !state.translation.isUrduActive
          }
        })),

      updateTranslatedContent: (original, translated) =>
        set((state) => ({
          translation: {
            ...state.translation,
            originalContent: original,
            translatedContent: translated
          }
        })),

      // UI actions
      setLoading: (loading) =>
        set((state) => ({
          ui: { ...state.ui, loading }
        })),

      setError: (error) =>
        set((state) => ({
          ui: { ...state.ui, error }
        })),

      toggleTheme: () =>
        set((state) => ({
          ui: { ...state.ui, theme: state.ui.theme === 'light' ? 'dark' : 'light' }
        })),
    })),
    {
      name: 'app-storage', // unique name for localStorage key
      partialize: (state) => ({
        user: state.user,
        personalization: state.personalization,
        translation: state.translation
      }), // only persist these parts of the state
    }
  )
);