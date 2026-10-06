export const brand = {
  blue: '#4F8CFF',
  cyan: '#35C2D8',
  indigo: '#3F5CE8',
}

export const employeeColors = {
  background: '#F5F7FB',
  paper: '#FFFFFF',
  border: '#E5EAF2',
  text: '#172033',
  muted: '#64748B',
}

export const socColors = {
  background: '#080B10',
  panel: '#0D121A',
  elevated: '#121925',
  hover: '#182231',
  border: '#243044',
  text: '#E6EDF7',
  muted: '#91A0B5',
}

export const riskColors: Record<string, string> = {
  SAFE: '#2DD4A8',
  LOW: '#58A6FF',
  MEDIUM: '#F2C94C',
  HIGH: '#F2994A',
  CRITICAL: '#FF5D6C',
}

export function riskColor(level?: string | null): string {
  return riskColors[level?.toUpperCase() ?? ''] ?? socColors.muted
}
