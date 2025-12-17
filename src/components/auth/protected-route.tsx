import { ReactNode } from 'react';
import { useAuth } from '@/hooks/use-auth';
import { useRouter } from 'next/navigation';
import LoadingIndicator from '@/components/ui/loading-indicator';

interface ProtectedRouteProps {
  children: ReactNode;
  fallback?: ReactNode;
}

const ProtectedRoute = ({ children, fallback }: ProtectedRouteProps) => {
  const { isAuthenticated, loading } = useAuth();
  const router = useRouter();

  if (loading) {
    return <LoadingIndicator message="Checking authentication..." />;
  }

  if (!isAuthenticated) {
    // Redirect to login if not authenticated
    router.push('/signin');
    return fallback || null;
  }

  return <>{children}</>;
};

export default ProtectedRoute;