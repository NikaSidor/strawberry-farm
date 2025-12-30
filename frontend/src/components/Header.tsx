import { Link } from 'react-router-dom'
import { ShoppingCart, User, Menu, Strawberry } from 'lucide-react'
import { useAuthStore } from '@/store/useAuthStore'
import { useCartStore } from '@/store/useCartStore'

export default function Header() {
  const { isAuthenticated, user } = useAuthStore()
  const { itemsCount } = useCartStore()

  return (
    <header className="bg-white shadow-md sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2">
            <Strawberry className="h-8 w-8 text-strawberry-600" />
            <span className="text-xl font-bold text-gray-900">
              Премиум ягоды
            </span>
          </Link>

          {/* Navigation */}
          <nav className="hidden md:flex items-center space-x-8">
            <Link
              to="/products"
              className="text-gray-700 hover:text-strawberry-600 transition-colors"
            >
              Продукты
            </Link>
            <Link
              to="/subscriptions"
              className="text-gray-700 hover:text-strawberry-600 transition-colors"
            >
              Подписки
            </Link>
            <Link
              to="/tours"
              className="text-gray-700 hover:text-strawberry-600 transition-colors"
            >
              Экскурсии
            </Link>
            <Link
              to="/blog"
              className="text-gray-700 hover:text-strawberry-600 transition-colors"
            >
              Блог
            </Link>
          </nav>

          {/* Actions */}
          <div className="flex items-center space-x-4">
            {/* Cart */}
            <Link
              to="/cart"
              className="relative p-2 text-gray-700 hover:text-strawberry-600 transition-colors"
            >
              <ShoppingCart className="h-6 w-6" />
              {itemsCount > 0 && (
                <span className="absolute -top-1 -right-1 bg-strawberry-600 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                  {itemsCount}
                </span>
              )}
            </Link>

            {/* User */}
            {isAuthenticated ? (
              <Link
                to="/profile"
                className="flex items-center space-x-2 text-gray-700 hover:text-strawberry-600 transition-colors"
              >
                <User className="h-6 w-6" />
                <span className="hidden md:inline">{user?.first_name || user?.username}</span>
              </Link>
            ) : (
              <Link to="/login" className="btn-primary">
                Войти
              </Link>
            )}

            {/* Mobile menu */}
            <button className="md:hidden p-2">
              <Menu className="h-6 w-6" />
            </button>
          </div>
        </div>
      </div>
    </header>
  )
}

