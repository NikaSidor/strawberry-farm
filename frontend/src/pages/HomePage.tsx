import { Link } from 'react-router-dom'
import { ShoppingBag, Calendar, Truck, Award } from 'lucide-react'

export default function HomePage() {
  return (
    <div>
      {/* Hero Section */}
      <section className="bg-gradient-to-r from-strawberry-500 to-strawberry-600 text-white">
        <div className="container mx-auto px-4 py-20">
          <div className="max-w-3xl">
            <h1 className="text-5xl font-bold mb-6">
              Свежая органическая клубника прямо с фермы
            </h1>
            <p className="text-xl mb-8">
              Выращиваем клубнику с любовью. Доставка, подписки и уникальные
              экскурсии «собери сам»
            </p>
            <div className="flex flex-wrap gap-4">
              <Link to="/products" className="btn bg-white text-strawberry-600 hover:bg-gray-100">
                Купить клубнику
              </Link>
              <Link to="/tours" className="btn border-2 border-white hover:bg-white hover:text-strawberry-600">
                Забронировать экскурсию
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-16">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-leaf-100 text-leaf-600 rounded-full mb-4">
                <Award className="h-8 w-8" />
              </div>
              <h3 className="text-lg font-semibold mb-2">100% Органика</h3>
              <p className="text-gray-600">Без химии и пестицидов</p>
            </div>
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-strawberry-100 text-strawberry-600 rounded-full mb-4">
                <Truck className="h-8 w-8" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Быстрая доставка</h3>
              <p className="text-gray-600">Доставим в день сбора</p>
            </div>
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-leaf-100 text-leaf-600 rounded-full mb-4">
                <Calendar className="h-8 w-8" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Подписки</h3>
              <p className="text-gray-600">Регулярные поставки со скидкой</p>
            </div>
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-strawberry-100 text-strawberry-600 rounded-full mb-4">
                <ShoppingBag className="h-8 w-8" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Для бизнеса</h3>
              <p className="text-gray-600">Оптовые цены и B2B сервис</p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Sections */}
      <section className="bg-gray-100 py-16">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="card">
              <h2 className="text-2xl font-bold mb-4">
                Подписка на регулярные поставки
              </h2>
              <p className="text-gray-600 mb-6">
                Получайте свежую клубнику по расписанию со скидкой до 20%.
                Бесплатная доставка и приоритетная поддержка.
              </p>
              <Link to="/subscriptions" className="btn-primary">
                Выбрать план подписки
              </Link>
            </div>
            <div className="card">
              <h2 className="text-2xl font-bold mb-4">
                Экскурсии «собери сам»
              </h2>
              <p className="text-gray-600 mb-6">
                Приезжайте к нам на ферму, соберите клубнику своими руками и
                узнайте все о выращивании гидропоники.
              </p>
              <Link to="/tours" className="btn-leaf">
                Забронировать экскурсию
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Blog Preview */}
      <section className="py-16">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold mb-8 text-center">
            Блог и рецепты
          </h2>
          <div className="text-center">
            <Link to="/blog" className="btn-secondary">
              Перейти в блог
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}

