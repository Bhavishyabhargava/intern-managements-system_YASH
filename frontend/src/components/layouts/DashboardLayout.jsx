import React, { useState } from 'react';
import { TopNavbar } from '../organisms/TopNavbar';
import { Sidebar } from '../organisms/Sidebar';

export const DashboardLayout = ({ children, activePageTitle = 'Dashboard', fullWidth = false }) => {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  return (
    <div className="h-screen w-screen overflow-hidden bg-gray-50 flex flex-col font-sans">
      <TopNavbar
        onToggleSidebar={() => setSidebarCollapsed(!sidebarCollapsed)}
        activePageTitle={activePageTitle}
      />
      <div className="flex flex-1 overflow-hidden min-h-0">
        <Sidebar isCollapsed={sidebarCollapsed} />
        <main
          className={
            fullWidth
              ? 'flex-1 p-3 md:p-4 w-full h-[calc(100vh-64px)] overflow-hidden flex flex-col min-h-0'
              : 'flex-1 p-6 md:p-8 max-w-desktop mx-auto w-full h-[calc(100vh-64px)] overflow-y-auto'
          }
        >
          {children}
        </main>
      </div>
    </div>
  );
};
