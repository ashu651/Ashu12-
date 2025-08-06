import React, { createContext, useContext, useEffect, useState } from 'react';
import Cookies from 'js-cookie';
import toast from 'react-hot-toast';
import { authAPI } from '../utils/api';
import { AuthContextType, AuthUser } from '../types';

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: React.ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing token on mount
  useEffect(() => {
    const checkAuth = async () => {
      const savedToken = Cookies.get('token');
      if (savedToken) {
        setToken(savedToken);
        try {
          const response = await authAPI.getMe();
          if (response.data.success) {
            setUser(response.data.data.user);
          }
        } catch (error) {
          // Token is invalid, remove it
          Cookies.remove('token');
          setToken(null);
        }
      }
      setIsLoading(false);
    };

    checkAuth();
  }, []);

  const login = async (email: string, password: string) => {
    try {
      setIsLoading(true);
      const response = await authAPI.login(email, password);
      
      if (response.data.success) {
        const { user: userData, token: userToken } = response.data.data;
        
        // Save token to cookies
        Cookies.set('token', userToken, { expires: 7 }); // 7 days
        
        setUser(userData);
        setToken(userToken);
        
        toast.success('Welcome back!');
      }
    } catch (error: any) {
      console.error('Login error:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  const register = async (username: string, email: string, password: string, fullName: string) => {
    try {
      setIsLoading(true);
      const response = await authAPI.register(username, email, password, fullName);
      
      if (response.data.success) {
        const { user: userData, token: userToken } = response.data.data;
        
        // Save token to cookies
        Cookies.set('token', userToken, { expires: 7 });
        
        setUser(userData);
        setToken(userToken);
        
        toast.success('Account created successfully!');
      }
    } catch (error: any) {
      console.error('Register error:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = () => {
    Cookies.remove('token');
    setUser(null);
    setToken(null);
    toast.success('Logged out successfully');
  };

  const updateUser = (userData: Partial<AuthUser>) => {
    setUser(prevUser => prevUser ? { ...prevUser, ...userData } : null);
  };

  const value: AuthContextType = {
    user,
    token,
    login,
    register,
    logout,
    isLoading,
    updateUser,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};