import type { ComponentProps } from 'react'

export function Input({ className = '', type, ...props }: ComponentProps<'input'>) {
  return <input type={type} data-slot="input"
    className={`flex h-11 w-full min-w-0 rounded-lg border border-input bg-white px-3 py-2
      text-base shadow-xs transition-shadow selection:bg-primary selection:text-primary-foreground
      file:inline-flex file:items-center file:text-sm file:font-medium placeholder:text-muted-foreground
      disabled:cursor-not-allowed disabled:opacity-50 md:text-sm focus-visible:border-ring
      focus-visible:ring-4 focus-visible:ring-ring/25 aria-invalid:border-destructive ${className}`}
    {...props} />
}
