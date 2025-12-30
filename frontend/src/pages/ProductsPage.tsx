import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { productsAPI } from '@/lib/api'
import { formatPrice } from '@/lib/utils'
import { Loader2 } from 'lucide-react'

export default function ProductsPage() {
  const [filters, setFilters] = useState({
    is_organic: true,
    is_featured: false,
  })

  const { data, isLoading } = useQuery({
    queryKey: ['products', filters],
    queryFn: () => productsAPI.getAll(filters),
  })

  const products = data?.data || []

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin text-strawberry-600" />
      </div>
    )
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-4xl font-bold mb-8">Каталог продуктов</h1>

      {/* Filters */}
      <div className="mb-8 flex flex-wrap gap-4">
        <label className="flex items-center space-x-2">
          <input
            type="checkbox"
            checked={filters.is_organic}
            onChange={(e) =>
              setFilters({ ...filters, is_organic: e.target.checked })
            }
            className="rounded border-gray-300 text-strawberry-600 focus:ring-strawberry-500"
          />
          <span>Только органическая</span>
        </label>
        <label className="flex items-center space-x-2">
          <input
            type="checkbox"
            checked={filters.is_featured}
            onChange={(e) =>
              setFilters({ ...filters, is_featured: e.target.checked })
            }
            className="rounded border-gray-300 text-strawberry-600 focus:ring-strawberry-500"
          />
          <span>Рекомендуемые</span>
        </label>
      </div>

      {/* Products Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-6">
        {products.map((product: any) => (
          <Link
            key={product.id}
            to={`/products/${product.slug}`}
            className="card hover:shadow-lg transition-shadow"
          >
            <img
              src={product.main_image}
              alt={product.name}
              className="w-full h-48 object-cover rounded-lg mb-4"
            />
            <h3 className="font-semibold text-lg mb-2">{product.name}</h3>
            <p className="text-gray-600 text-sm mb-4">
              {product.short_description}
            </p>
            <div className="flex items-center justify-between">
              <span className="text-2xl font-bold text-strawberry-600">
                {formatPrice(product.price)}
              </span>
              <span className="text-sm text-gray-500">за {product.unit}</span>
            </div>
            {product.is_organic && (
              <span className="inline-block mt-2 px-2 py-1 bg-leaf-100 text-leaf-700 text-xs rounded">
                Органическая
              </span>
            )}
          </Link>
        ))}
      </div>
    </div>
  )
}

