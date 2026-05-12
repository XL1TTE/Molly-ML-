import { Dataset } from '../types'

export const parseCSV = (content: string): Dataset => {
  const lines = content.split('\n').filter(l => l.trim() !== '')
  const headers = lines[0].split(',').map(h => h.trim())
  const data = lines.slice(1).map(line => {
    const values = line.split(',').map(v => v.trim())
    const obj: Record<string, any> = {}
    headers.forEach((h, i) => {
      const val = values[i]
      obj[h] = isNaN(Number(val)) ? val : Number(val)
    })
    return obj
  })

  return {
    features: headers.slice(0, -1),
    target: headers[headers.length - 1],
    data
  }
}
