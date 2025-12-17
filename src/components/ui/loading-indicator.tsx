import { useAppStore } from '@/store';

interface LoadingIndicatorProps {
  size?: 'sm' | 'md' | 'lg';
  message?: string;
}

const LoadingIndicator = ({ size = 'md', message }: LoadingIndicatorProps) => {
  const { ui } = useAppStore();

  if (!ui.loading) return null;

  const sizeClasses = {
    sm: 'w-6 h-6',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 flex flex-col items-center justify-center space-y-4">
        <div className="relative">
          <div className={`${sizeClasses[size]} rounded-full border-4 border-gray-200`}></div>
          <div
            className={`${sizeClasses[size]} rounded-full border-4 border-t-blue-600 border-r-blue-600 border-b-blue-600 border-l-transparent animate-spin absolute top-0 left-0`}
          ></div>
        </div>
        {message && <p className="text-gray-700 dark:text-gray-300">{message}</p>}
      </div>
    </div>
  );
};

export default LoadingIndicator;