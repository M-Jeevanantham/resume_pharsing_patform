import type { ComponentProps } from 'react'

export function Card({ className = '', ...props }: ComponentProps<'div'>) {
  return <div data-slot="card"
    className={`flex min-w-0 flex-col gap-3 rounded-xl border border-input bg-white p-5 shadow-xs ${className}`}
    {...props} />
}
