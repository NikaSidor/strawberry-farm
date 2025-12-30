import { create } from 'zustand'

interface CartItem {
  id: number
  product: any
  quantity: number
  total_price: number
}

interface CartState {
  items: CartItem[]
  total: number
  itemsCount: number
  setCart: (items: CartItem[], total: number) => void
  clearCart: () => void
}

export const useCartStore = create<CartState>((set) => ({
  items: [],
  total: 0,
  itemsCount: 0,
  setCart: (items, total) =>
    set({
      items,
      total,
      itemsCount: items.reduce((sum, item) => sum + item.quantity, 0),
    }),
  clearCart: () => set({ items: [], total: 0, itemsCount: 0 }),
}))

