import React, { useState, useEffect, useRef } from 'react';
import { api } from '../api';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { 
  LayoutDashboard, HeartHandshake, History, User, Bell, 
  PlusCircle, CheckSquare, DollarSign, FileBarChart, 
  Users, LogOut, Menu, X, ChevronRight, Sun, Moon
} from 'lucide-react';
import { BrandMark } from '../components/BrandMark';
import { LogoutButton } from '../components/LogoutButton';

export const DashboardLayout = ({ children }) => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const [unread, setUnread] = useState(0);
  useEffect(() => {
    let active = true;
    setUnread(0);
    if (!user) return;
    const sync = () => api.get('/notifications').then(rows => {
      if (active) setUnread(rows.filter(row => !row.is_read).length);
    }).catch(() => {});
    sync();
    const timer = setInterval(sync, 30000);
    window.addEventListener('campusaid-notifications-changed', sync);
    window.addEventListener('focus', sync);
    return () => { active = false; clearInterval(timer); window.removeEventListener('campusaid-notifications-changed', sync); window.removeEventListener('focus', sync); };
  }, [user?.user_id, location.pathname]);
  const unreadBadge = link => link.path === '/notifications' && unread > 0 ? <span aria-label={`${unread} unread notifications`} className="ml-2 shrink-0 rounded-full bg-teal-700 text-white px-2 py-0.5 text-xs tabular-nums">{unread}</span> : null;
  const drawer = useRef(null);
  useEffect(() => {
    if (!mobileMenuOpen) return;
    const previous = document.activeElement;
    const panel = drawer.current;
    const controls = () => [...panel.querySelectorAll('a, button, input, select, textarea, [tabindex="0"]')].filter(el => !el.disabled);
    controls()[0]?.focus();
    const keyboard = event => {
      if (event.key === 'Escape') { event.preventDefault(); setMobileMenuOpen(false); }
      if (event.key === 'Tab') {
        const items = controls(), first = items[0], last = items.at(-1);
        if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last?.focus(); }
        else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
      }
    };
    panel.addEventListener('keydown', keyboard);
    return () => { panel.removeEventListener('keydown', keyboard); previous?.focus(); };
  }, [mobileMenuOpen]);

  if (!user) {
    navigate('/login');
    return null;
  }

  const roleLabel = user.role === 'admin' && user.is_super_admin
    ? 'Platform Administrator'
    : user.role;

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getNavigationLinks = () => {
    switch (user.role) {
      case 'student':
        return [
          { name: 'Dashboard', path: '/student/dashboard', icon: LayoutDashboard },
          { name: 'New Support Request', path: '/student/requests/new', icon: PlusCircle },
          { name: 'Profile Settings', path: '/profile', icon: User },
          { name: 'Private Enquiries', path: '/enquiries', icon: Bell },
          { name: 'Notifications', path: '/notifications', icon: Bell },
        ];
      case 'donor':
        return [
          { name: 'Dashboard', path: '/donor/dashboard', icon: LayoutDashboard },
          { name: 'Browse Campaigns', path: '/campaigns', icon: HeartHandshake },
          { name: 'Donation History', path: '/donor/history', icon: History },
          { name: 'Profile Settings', path: '/profile', icon: User },
          { name: 'Private Enquiries', path: '/enquiries', icon: Bell },
          { name: 'Notifications', path: '/notifications', icon: Bell },
        ];
      case 'admin':
        return [
          { name: 'Dashboard', path: '/admin/dashboard', icon: LayoutDashboard },
          { name: 'Pending Applications', path: '/admin/requests', icon: CheckSquare },
          { name: 'Manage Campaigns', path: '/admin/campaigns', icon: HeartHandshake },
          { name: 'Verify Donations', path: '/admin/donations', icon: DollarSign },
          { name: 'Archive & Reports', path: '/admin/reports', icon: FileBarChart },
          { name: 'Manage Users', path: '/admin/users', icon: Users },
          { name: 'Profile Settings', path: '/profile', icon: User },
          { name: 'Private Enquiries', path: '/enquiries', icon: Bell },
          { name: 'Notifications', path: '/notifications', icon: Bell },
        ];
      default:
        return [];
    }
  };

  const links = getNavigationLinks();

  const getPageTitle = () => {
    const currentLink = links.find(link => link.path === location.pathname);
    if (currentLink) return currentLink.name;
    if (location.pathname.includes('/campaigns/')) return 'Campaign Details';
    if (location.pathname.includes('/review')) return 'Application Review';
    if (location.pathname.includes('/checklist')) return 'Verification Checklist';
    if (location.pathname.includes('/upload')) return 'Document Upload';
    return 'CampusAid Portal';
  };

  const ThemeToggle = () => (
    <button
      onClick={toggleTheme}
      className="p-2 text-slate-400 hover:text-blue-500 dark:hover:text-blue-400 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl transition-all duration-300 transform active:scale-95 active:rotate-12"
      aria-label="Toggle color theme" title={`Toggle ${theme === 'light' ? 'Dark' : 'Light'} Mode`}
    >
      {theme === 'light' ? <Moon className="h-5 w-5" /> : <Sun className="h-5 w-5" />}
    </button>
  );

  return (
    <div className="relative h-dvh bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col lg:flex-row overflow-hidden transition-colors duration-300">
      <a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:z-[100] focus:bg-white focus:p-3">Skip to main content</a>
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:h-screen lg:shrink-0 bg-white dark:bg-slate-950 text-slate-800 dark:text-slate-100 flex-col border-r border-slate-200/80 dark:border-slate-900 shadow-xl transition-all duration-300">
        <div className="p-6 flex items-center gap-3 bg-white dark:bg-slate-950 border-b border-slate-200/80 dark:border-slate-900">
          <BrandMark className="h-10 w-10" iconClassName="h-7 w-7" />
          <div>
            <h1 className="text-xl font-bold tracking-tight text-blue-600 dark:text-blue-300">CampusAid</h1>
            <p className="text-[10px] text-slate-500 dark:text-slate-400 tracking-widest uppercase">Student Welfare</p>
          </div>
        </div>

        <div className="flex-1 px-4 py-6 space-y-1.5 overflow-y-auto">
          {links.map((link) => {
            const Icon = link.icon;
            const isActive = location.pathname === link.path;
            return (
              <Link
                key={link.path}
                to={link.path}
                className={`flex items-center justify-between px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 group ${
                  isActive 
                    ? 'bg-blue-600 text-white shadow-md shadow-blue-500/10' 
                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/60 hover:text-slate-900 dark:hover:text-slate-100'
                }`}
              >
                <div className="flex items-center gap-3">
                  <Icon className={`h-5 w-5 transition-transform group-hover:scale-105 duration-200 ${isActive ? 'text-white' : 'text-slate-400 dark:text-slate-500 group-hover:text-slate-700 dark:group-hover:text-slate-200'}`} />
                  <span>{link.name}</span>{unreadBadge(link)}
                </div>
                {isActive && <ChevronRight className="h-4 w-4" />}
              </Link>
            );
          })}
        </div>

        {/* User Card */}
        <div className="p-4 border-t border-slate-200 dark:border-slate-900 bg-white dark:bg-slate-950/50 flex flex-col gap-3">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-full bg-blue-500/20 text-blue-400 flex items-center justify-center font-semibold text-sm border border-blue-500/30 uppercase">
              {user.full_name.charAt(0)}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-semibold text-slate-700 dark:text-slate-200 truncate">{user.full_name}</p>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 capitalize">{roleLabel}</p>
            </div>
          </div>
          <LogoutButton
            onConfirm={handleLogout}
            className="flex items-center justify-center gap-2 w-full px-3 py-2 bg-slate-200/50 hover:bg-red-50 hover:text-red-655 hover:border-red-200 text-slate-600 dark:bg-slate-800/80 dark:hover:bg-red-950/30 dark:hover:text-red-400 dark:hover:border-red-900/40 dark:text-slate-300 border border-slate-300/60 dark:border-slate-700/50 rounded-lg text-xs font-medium transition-all duration-200 cursor-pointer"
          >
            <LogOut className="h-3.5 w-3.5" />
            <span>Logout</span>
          </LogoutButton>
        </div>
      </aside>

      {/* Mobile Menu & Header */}
      <div className="lg:hidden shrink-0 flex items-center justify-between p-4 bg-white dark:bg-slate-950 text-slate-900 dark:text-white border-b border-slate-200 dark:border-slate-900 shadow-sm z-20 transition-colors duration-300">
        <div className="flex items-center gap-2">
          <BrandMark className="h-8 w-8" iconClassName="h-5 w-5" />
          <span className="font-bold text-lg">CampusAid</span>
        </div>
        <div className="flex items-center gap-2.5">
          <ThemeToggle />
          <button 
            aria-label="Open navigation" aria-expanded={mobileMenuOpen} aria-controls="mobile-navigation" onClick={() => setMobileMenuOpen(true)}
            className="p-1 hover:bg-slate-100 dark:hover:bg-slate-900 rounded-lg transition-colors cursor-pointer"
          >
            <Menu className="h-6 w-6 text-slate-600 dark:text-slate-300" />
          </button>
        </div>
      </div>

      {/* Mobile Drawer */}
      <div inert={!mobileMenuOpen} aria-hidden={!mobileMenuOpen} className={`fixed inset-0 z-50 flex lg:hidden transition-all duration-300 ${mobileMenuOpen ? 'pointer-events-auto' : 'pointer-events-none'}`}>
        <div 
          className={`fixed inset-0 bg-slate-950/60 backdrop-blur-sm transition-opacity duration-300 ${mobileMenuOpen ? 'opacity-100' : 'opacity-0'}`}
          onClick={() => setMobileMenuOpen(false)}
        />
        <aside ref={drawer} id="mobile-navigation" role="dialog" aria-modal="true" aria-label="Navigation" className={`relative flex flex-col w-4/5 max-w-xs bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 border-r border-slate-200 dark:border-slate-900 h-full shadow-2xl p-6 transition-transform duration-300 z-50 ${
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'
        }`}>
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center gap-2">
              <BrandMark className="h-8 w-8" iconClassName="h-5 w-5" />
              <span className="font-bold text-lg">CampusAid</span>
            </div>
            <button 
              aria-label="Close navigation" onClick={() => setMobileMenuOpen(false)}
              className="p-1 hover:bg-slate-100 dark:hover:bg-slate-900 rounded-lg transition-colors cursor-pointer"
            >
              <X className="h-6 w-6 text-slate-600 dark:text-slate-300" />
            </button>
          </div>

          <div className="flex-1 space-y-1 overflow-y-auto">
            {links.map((link) => {
              const Icon = link.icon;
              const isActive = location.pathname === link.path;
              return (
                <Link
                  key={link.path}
                  to={link.path}
                  onClick={() => setMobileMenuOpen(false)}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-all ${
                    isActive 
                      ? 'bg-blue-600 text-white shadow-md shadow-blue-500/10' 
                      : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-slate-200'
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span>{link.name}</span>{unreadBadge(link)}
                </Link>
              );
            })}
          </div>

          <div className="pt-6 border-t border-slate-200 dark:border-slate-800 mt-auto flex flex-col gap-3">
            <div className="flex items-center gap-3">
              <div className="h-9 w-9 rounded-full bg-blue-500/20 text-blue-400 flex items-center justify-center font-semibold text-sm">
                {user.full_name.charAt(0)}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-xs font-semibold text-slate-700 dark:text-slate-200 truncate">{user.full_name}</p>
                <p className="text-[10px] text-slate-500 dark:text-slate-400 capitalize">{roleLabel}</p>
              </div>
            </div>
            <LogoutButton
              onConfirm={handleLogout}
              className="flex items-center justify-center gap-2 w-full px-3 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-red-50 dark:hover:bg-red-950/40 hover:text-red-600 dark:hover:text-red-400 text-slate-600 dark:text-slate-350 border border-slate-350/60 dark:border-slate-700/50 rounded-lg text-xs font-medium transition-all cursor-pointer"
            >
              <LogOut className="h-3.5 w-3.5" />
              <span>Logout</span>
            </LogoutButton>
          </div>
        </aside>
      </div>

      {/* Main Content Area */}
      <div inert={mobileMenuOpen} className="flex-1 flex flex-col min-w-0 min-h-0 overflow-hidden">
        {/* Top Header */}
        <header className="hidden lg:flex shrink-0 items-center justify-between px-8 py-4 bg-white dark:bg-slate-900 border-b border-slate-200/80 dark:border-slate-800 shadow-sm transition-colors duration-300">
          <h2 className="text-lg font-bold text-slate-800 dark:text-slate-100 capitalize">{getPageTitle()}</h2>
          <div className="flex items-center gap-4">
            <ThemeToggle />
            <span className="text-xs font-medium px-3 py-1 bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 rounded-full border border-blue-100 dark:border-blue-800/50 uppercase tracking-wider transition-colors duration-300">
              {roleLabel} Portal
            </span>
            <div className="h-5 w-[1px] bg-slate-200 dark:bg-slate-800" />
            <div className="flex items-center gap-3">
              <div className="h-8 w-8 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 flex items-center justify-center font-bold text-xs">
                {user.full_name.charAt(0)}
              </div>
              <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">{user.full_name}</span>
            </div>
          </div>
        </header>

        {/* Dynamic page title for mobile */}
        <div className="lg:hidden shrink-0 px-4 py-3 bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between transition-colors duration-300">
          <h2 className="text-sm font-bold text-slate-800 dark:text-slate-100 capitalize">{getPageTitle()}</h2>
          <span className="text-[10px] font-bold px-2 py-0.5 bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 rounded border border-blue-100 dark:border-blue-800/50 uppercase transition-colors duration-300">
            {roleLabel}
          </span>
        </div>

        {/* Scrollable Page Body */}
        <main id="main-content" tabIndex={-1} className="relative flex-1 min-h-0 overflow-y-auto px-4 lg:px-8 py-6 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
};
export default DashboardLayout;
