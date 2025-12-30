import { Link } from 'react-router-dom'
import { Facebook, Instagram, Youtube, Mail, Phone, MapPin } from 'lucide-react'

export default function Footer() {
  return (
    <footer className="bg-gray-900 text-gray-300">
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* About */}
          <div>
            <h3 className="text-white text-lg font-semibold mb-4">
              Премиум ягоды
            </h3>
            <p className="text-sm mb-4">
              Свежая органическая клубника прямо с нашей фермы. 
              Доставка, подписки, экскурсии.
            </p>
            <div className="flex space-x-4">
              <a href="#" className="hover:text-white transition-colors">
                <Facebook className="h-5 w-5" />
              </a>
              <a href="#" className="hover:text-white transition-colors">
                <Instagram className="h-5 w-5" />
              </a>
              <a href="#" className="hover:text-white transition-colors">
                <Youtube className="h-5 w-5" />
              </a>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="text-white text-lg font-semibold mb-4">
              Быстрые ссылки
            </h3>
            <ul className="space-y-2">
              <li>
                <Link to="/products" className="hover:text-white transition-colors">
                  Каталог продуктов
                </Link>
              </li>
              <li>
                <Link to="/subscriptions" className="hover:text-white transition-colors">
                  Подписки
                </Link>
              </li>
              <li>
                <Link to="/tours" className="hover:text-white transition-colors">
                  Экскурсии
                </Link>
              </li>
              <li>
                <Link to="/blog" className="hover:text-white transition-colors">
                  Блог и рецепты
                </Link>
              </li>
            </ul>
          </div>

          {/* For Business */}
          <div>
            <h3 className="text-white text-lg font-semibold mb-4">
              Для бизнеса
            </h3>
            <ul className="space-y-2">
              <li>
                <Link to="/b2b" className="hover:text-white transition-colors">
                  B2B сотрудничество
                </Link>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Оптовые цены
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Для ресторанов
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Для кондитерских
                </a>
              </li>
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h3 className="text-white text-lg font-semibold mb-4">
              Контакты
            </h3>
            <ul className="space-y-3">
              <li className="flex items-start space-x-2">
                <MapPin className="h-5 w-5 mt-0.5 flex-shrink-0" />
                <span className="text-sm">
                  Московская область, Подмосковье
                </span>
              </li>
              <li className="flex items-center space-x-2">
                <Phone className="h-5 w-5 flex-shrink-0" />
                <a href="tel:+79991234567" className="text-sm hover:text-white">
                  +7 (999) 123-45-67
                </a>
              </li>
              <li className="flex items-center space-x-2">
                <Mail className="h-5 w-5 flex-shrink-0" />
                <a href="mailto:info@premiumagody.ru" className="text-sm hover:text-white">
                  info@premiumagody.ru
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-800 mt-8 pt-8 text-center text-sm">
          <p>© 2024 Премиум ягоды. Все права защищены.</p>
        </div>
      </div>
    </footer>
  )
}

