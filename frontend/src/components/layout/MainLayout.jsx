import { NavLink, Outlet } from 'react-router-dom';
import { FileText, Tag, PlusSquare, BarChart3 } from 'lucide-react';

const MainLayout = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Top Navigation Bar - Crypto Style */}
      <nav className="bg-slate-900 border-b border-slate-700 sticky top-0 z-50 shadow-sm">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex items-center justify-between h-14">
            {/* Logo/Brand */}
            <div className="flex items-center space-x-2.5">
              <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center shadow-sm">
                <FileText className="w-5 h-5 text-white" strokeWidth={2.5} />
              </div>
              <div>
                <h1 className="text-base font-bold text-white">Tool Tạo Phiếu Thanh Toán - SEO 1</h1>
                <p className="text-[10px] text-slate-400">Tạo phiếu thanh toán nhanh hơn, để thời gian đẩy top kiếm $ thưởng nhé anh em!</p>
              </div>
            </div>

            {/* Navigation Tabs */}
            <div className="flex items-center space-x-1.5">
              <NavLink
                to="/"
                end
                className={({ isActive }) =>
                  `px-3 py-1.5 text-xs rounded-md font-medium transition-all flex items-center space-x-1.5 ${
                    isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                  }`
                }
              >
                <PlusSquare className="w-3.5 h-3.5" />
                <span>Tạo phiếu mới</span>
              </NavLink>

              <NavLink
                to="/upload-csv"
                className={({ isActive }) =>
                  `px-3 py-1.5 text-xs rounded-md font-medium transition-all flex items-center space-x-1.5 ${
                    isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                  }`
                }
              >
                <FileText className="w-3.5 h-3.5" />
                <span>Upload CSV</span>
              </NavLink>

              <NavLink
                to="/brand-codes"
                className={({ isActive }) =>
                  `px-3 py-1.5 text-xs rounded-md font-medium transition-all flex items-center space-x-1.5 ${
                    isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                  }`
                }
              >
                <Tag className="w-3.5 h-3.5" />
                <span>Brandcode</span>
              </NavLink>

              <NavLink
                to="/reports"
                className={({ isActive }) =>
                  `px-3 py-1.5 text-xs rounded-md font-medium transition-all flex items-center space-x-1.5 ${
                    isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                  }`
                }
              >
                <BarChart3 className="w-3.5 h-3.5" />
                <span>Báo cáo</span>
              </NavLink>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content Area */}
      <main className="min-h-[calc(100vh-3.5rem)]">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="bg-slate-900 border-t border-slate-700 py-3">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <p className="text-xs text-slate-400">
          Hello World © 2025. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default MainLayout;
