import type { ComponentProps } from 'react'

export function Table({className = '', ...props}:ComponentProps<'table'>) {
  return <div data-slot="table-container" className="data-table-wrap" tabIndex={0}>
    <table data-slot="table" className={`w-full caption-bottom text-sm ${className}`} {...props}/>
  </div>
}
