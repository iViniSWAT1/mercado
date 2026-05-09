import { Routes, Route, Link, useLocation, Outlet } from 'react-router-dom';

function Layout() {
  const location = useLocation();
  const toggleMenu = () => {
    document.getElementById('sidebar').classList.toggle('-translate-x-full');
    document.getElementById('overlay').classList.toggle('hidden');
  };

  const closeMenu = () => {
    document.getElementById('sidebar').classList.add('-translate-x-full');
    document.getElementById('overlay').classList.add('hidden');
  };

  const getNavLinkClass = (path) => {
    const isActive = location.pathname === path;
    return `sidebar-item flex items-center px-3 py-2.5 rounded-lg ${
      isActive ? 'active bg-blue-900/15 border-l-3 border-blue-600' : 'text-zinc-300'
    }`;
  };

  return (
    <div className="h-screen bg-[#09090B] text-white">
      {/* Mobile Header */}
      <header className="lg:hidden fixed top-0 left-0 right-0 bg-[#18181B] border-b border-[#3F3F46] z-50 px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-[#2563EB] rounded-lg flex items-center justify-center">
            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.336 2.8.888M12 8V3m0 0L9 6m3-3l3 3M6 21v-3m0 0a3 3 0 100-6 3 3 0 000 6zm12 0a3 3 0 100-6 3 3 0 000 6z" />
            </svg>
          </div>
          <span className="text-lg font-semibold">Finance Tracker</span>
        </div>
        <button onClick={toggleMenu} className="p-2 text-zinc-400 hover:text-white">
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>
      </header>

      {/* Sidebar */}
      <aside
        id="sidebar"
        className="fixed inset-y-0 left-0 w-64 bg-[#18181B] border-r border-[#3F3F46] transform -translate-x-full lg:translate-x-0 transition-transform duration-300 z-50 pt-20 lg:pt-0"
      >
        <div className="lg:hidden h-16" />
        <button onClick={closeMenu} className="lg:hidden absolute top-4 right-4 p-2 text-zinc-500 hover:text-zinc-300">
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
        <div className="px-4 py-6">
          <p className="text-xs font-medium text-zinc-500 uppercase tracking-wider mb-3">Menu</p>
          <nav>
            <ul className="space-y-1">
              <li>
                <Link to="/" className={getNavLinkClass('/')} onClick={closeMenu}>
                  <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 5a1 1 0 011-1h4a1 1 0 011 1v5a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM14 5a1 1 0 011-1h4a1 1 0 011 1v2a1 1 0 01-1 1h-4a1 1 0 01-1-1V5zM4 15a1 1 0 011-1h4a1 1 0 011 1v4a1 1 0 01-1 1H5a1 1 0 01-1-1v-4zM14 13a1 1 0 011-1h4a1 1 0 011 1v6a1 1 0 01-1 1h-4a1 1 0 01-1-1v-6z" />
                  </svg>
                  Dashboard
                </Link>
              </li>
              <li>
                <Link to="/transaction" className={getNavLinkClass('/transaction')} onClick={closeMenu}>
                  <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 4v16m8-8H4" />
                  </svg>
                  Nova TransaÃ§Ã£o
                </Link>
              </li>
              <li>
                <Link to="/history" className={getNavLinkClass('/history')} onClick={closeMenu}>
                  <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                  HistÃ³rico
                </Link>
              </li>
              <li>
                <Link to="/calendar" className={getNavLinkClass('/calendar')} onClick={closeMenu}>
                  <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  CalendÃ¡rio
                </Link>
              </li>
              <li>
                <Link to="/summary" className={getNavLinkClass('/summary')} onClick={closeMenu}>
                  <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  Resumo
                </Link>
              </li>
              <li>
                <Link to="/categories" className={getNavLinkClass('/categories')} onClick={closeMenu}>
                  <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
                  </svg>
                  Categorias
                </Link>
              </li>
            </ul>
          </nav>
        </div>
      </aside>

      {/* Overlay */}
      <div id="overlay" className="fixed inset-0 bg-black/70 hidden z-40 lg:hidden" onClick={closeMenu} />

      {/* Main Content */}
      <main className="lg:ml-64 min-h-screen pt-16 lg:pt-0">
        <div className="p-4 lg:p-8 fade-in">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<div className="text-white text-2xl">Dashboard</div>} />
        <Route path="transaction" element={<div className="text-white text-2xl">Nova TransaÃ§Ã£o</div>} />
        <Route path="history" element={<div className="text-white text-2xl">HistÃ³rico</div>} />
        <Route path="calendar" element={<div className="text-white text-2xl">CalendÃ¡rio</div>} />
        <Route path="summary" element={<div className="text-white text-2xl">Resumo</div>} />
        <Route path="categories" element={<div className="text-white text-2xl">Categorias</div>} />
      </Route>
    </Routes>
  );
}

export default App;
