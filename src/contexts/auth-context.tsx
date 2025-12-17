'use client';

import { createContext, useContext, ReactNode, useEffect, useState } from 'react';
import { useAppStore } from '@/store';
import { apiService } from '@/services/api';

interface AuthContextType {
  user: {
    id: string | null;
    email: string | null;
    name: string | null;
    softwareBackground: string | null;
    hardwareBackground: string | null;
    isAuthenticated: boolean;
  } | null;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
  register: (email: string, password: string, name: string, softwareBackground?: string, hardwareBackground?: string) => Promise<boolean>;
  loading: boolean;
  error: string | null;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const {
    user,
    login: storeLogin,
    logout: storeLogout,
    updateUserProfile,
    setLoading: storeSetLoading,
    setError: storeSetError
  } = useAppStore();

  // Check authentication status on mount
  useEffect(() => {
    const checkAuthStatus = async () => {
      try {
        const response = await apiService.getProfile();
        if (response.success && response.data) {
          storeLogin(
            response.data.email,
            response.data.name,
            response.data.softwareBackground,
            response.data.hardwareBackground
          );
        }
      } catch (err) {
        console.error('Auth status check failed:', err);
        // User is not authenticated, which is fine
      } finally {
        setLoading(false);
      }
    };

    checkAuthStatus();
  }, []);

  const login = async (email: string, password: string): Promise<boolean> => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiService.login({ email, password });

      if (response.success && response.data) {
        storeLogin(
          response.data.email,
          response.data.name,
          response.data.softwareBackground,
          response.data.hardwareBackground
        );
        return true;
      } else {
        setError(response.error || 'Login failed');
        return false;
      }
    } catch (err: any) {
      setError(err.message || 'Login failed');
      return false;
    } finally {
      setLoading(false);
    }
  };

  const register = async (
    email: string,
    password: string,
    name: string,
    softwareBackground?: string,
    hardwareBackground?: string
  ): Promise<boolean> => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiService.register({
        email,
        password,
        name,
        softwareBackground,
        hardwareBackground
      });

      if (response.success && response.data) {
        storeLogin(
          response.data.email,
          response.data.name,
          response.data.softwareBackground,
          response.data.hardwareBackground
        );
        return true;
      } else {
        setError(response.error || 'Registration failed');
        return false;
      }
    } catch (err: any) {
      setError(err.message || 'Registration failed');
      return false;
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    apiService.logout();
    storeLogout();
  };

  const value = {
    user: {
      id: user.id,
      email: user.email,
      name: user.name,
      softwareBackground: user.softwareBackground,
      hardwareBackground: user.hardwareBackground,
      isAuthenticated: user.isAuthenticated,
    },
    login,
    logout,
    register,
    loading,
    error,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}