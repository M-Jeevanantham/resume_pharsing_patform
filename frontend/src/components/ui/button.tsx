import type { ComponentProps } from 'react'

// shadcn/ui New York, narrowed to native buttons and the variants used here.
const variants = {
  default: 'bg-primary text-primary-foreground shadow-xs hover:bg-primary/90',
  outline: 'border border-input bg-white text-primary hover:bg-muted shadow-xs',
  ghost: 'bg-transparent hover:bg-muted',
  link: 'text-primary underline-offset-4 hover:underline',
}

type ButtonProps = ComponentProps<'button'> & { variant?: keyof typeof variants }

export function Button({ variant = 'default', type = 'button', className = '', ...props }: ButtonProps) {
  return <button type={type} data-slot="button" data-variant={variant}
    className={`inline-flex cursor-pointer items-center justify-center gap-2 rounded-lg text-sm font-medium
      transition-colors disabled:pointer-events-none disabled:opacity-50 focus-visible:ring-4
      focus-visible:ring-ring/30 aria-invalid:ring-destructive/20
      ${variant === 'link' ? '' : 'min-h-10 px-4 py-2'} ${variants[variant]} ${className}`}
    {...props} />
}
