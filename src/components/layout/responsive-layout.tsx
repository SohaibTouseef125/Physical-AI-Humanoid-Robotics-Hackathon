import { ReactNode, useState } from 'react';
import { useAppStore } from '@/store';

interface ResponsiveLayoutProps {
  children: ReactNode;
  sidebar?: ReactNode;
  header?: ReactNode;
  footer?: ReactNode;
}

const ResponsiveLayout = ({ children, sidebar, header, footer }: ResponsiveLayoutProps) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { ui } = useAppStore();

  return (
    <div className={`min-h-screen flex flex-col ${ui.theme === 'dark' ? 'dark' : ''}`}>
      {/* Header */}
      {header && (
        <header className="bg-white dark:bg-gray-800 shadow-sm">
          {header}
        </header>
      )}

      {/* Main content area */}
      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar for desktop */}
        {sidebar && (
          <aside className="hidden md:block w-64 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700">
            {sidebar}
          </aside>
        )}

        {/* Mobile sidebar overlay */}
        {sidebar && sidebarOpen && (
          <div
            className="fixed inset-0 z-40 bg-black bg-opacity-50 md:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        {/* Mobile sidebar */}
        {sidebar && (
          <aside
            className={`fixed top-0 left-0 h-full w-64 bg-white dark:bg-gray-800 z-50 transform transition-transform duration-300 ease-in-out md:hidden ${
              sidebarOpen ? 'translate-x-0' : '-translate-x-full'
            }`}
          >
            {sidebar}
          </aside>
        )}

        {/* Main content */}
        <main className="flex-1 overflow-auto p-4 md:p-6">
          {children}
        </main>
      </div>

      {/* Footer */}
      {footer && (
        <footer className="bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 py-4">
          {footer}
        </footer>
      )}

      {/* Mobile menu button */}
      {sidebar && (
        <button
          className="fixed bottom-6 right-6 md:hidden z-50 bg-blue-600 text-white p-3 rounded-full shadow-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
          onClick={() => setSidebarOpen(!sidebarOpen)}
          aria-label="Toggle sidebar"
        >
          <svg
            className="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d={sidebarOpen ? "M6 18L18 6M6 6l12 12" : "M4 6h16M4 12h16M4 18h16"}
            />
          </svg>
        </button>
      )}
    </div>
  );
};

export default ResponsiveLayout;