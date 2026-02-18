import { NavLink } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Upload, 
  AlertTriangle, 
  Video,
  Settings
} from 'lucide-react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/upload', icon: Upload, label: 'Upload Video' },
  { to: '/violations', icon: AlertTriangle, label: 'Violations' },
  { to: '/videos', icon: Video, label: 'Videos' },
]

function Sidebar() {
  return (
    <aside className="fixed left-0 top-0 h-screen w-[280px] bg-primary text-white flex flex-col">
      {/* Logo */}
      <div className="p-6 border-b border-primary-light">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-accent rounded-lg flex items-center justify-center">
            <AlertTriangle className="w-6 h-6" />
          </div>
          <div>
            <h1 className="font-bold text-lg">Wrong-Way</h1>
            <p className="text-xs text-gray-300">Detector System</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4">
        <ul className="space-y-2">
          {navItems.map((item) => (
            <li key={item.to}>
              <NavLink
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                    isActive
                      ? 'bg-primary-light text-white'
                      : 'text-gray-300 hover:bg-primary-dark hover:text-white'
                  }`
                }
              >
                <item.icon className="w-5 h-5" />
                <span className="font-medium">{item.label}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-primary-light">
        <div className="flex items-center gap-3 px-4 py-3">
          <div className="w-8 h-8 bg-primary-light rounded-full flex items-center justify-center">
            <Settings className="w-4 h-4" />
          </div>
          <div>
            <p className="text-sm font-medium">Admin Panel</p>
            <p className="text-xs text-gray-400">v1.0.0</p>
          </div>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
