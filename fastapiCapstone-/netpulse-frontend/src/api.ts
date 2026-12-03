export type DeviceType = 'router' | 'switch' | 'server'
export type DeviceStatus = 'online' | 'offline'

export interface Device {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
}

export interface DeviceCreate extends Omit<Device, 'status'> {
  status?: DeviceStatus
}

export interface DeviceFilters {
  search?: string
  status?: DeviceStatus
  device_type?: DeviceType
}

export interface DeviceSummary {
  total_devices: number
  online_count: number
  offline_count: number
  device_types: DeviceType[]
}

export interface DeviceAlert {
  device_id: string
  message: string
  timestamp: string
}

interface DashboardData {
  devices: Device[]
  summary: DeviceSummary
  alerts: DeviceAlert[]
  health: { status: 'ok' }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
  })

  if (!response.ok) {
    const payload = await response.json().catch(() => null) as { detail?: unknown } | null
    const detail = payload?.detail
    const message = typeof detail === 'string'
      ? detail
      : Array.isArray(detail)
        ? detail.map((issue: { loc?: unknown[]; msg?: unknown }) => `${String(issue.loc?.at(-1) ?? 'Request')}: ${String(issue.msg ?? 'Invalid value')}`).join('; ')
        : `Request failed (${response.status})`
    throw new Error(message)
  }

  return await response.json() as T
}

export const api = {
  loadDashboard(filters: DeviceFilters = {}): Promise<DashboardData> {
    const params = new URLSearchParams()
    if (filters.search?.trim()) params.set('search', filters.search.trim())
    if (filters.status) params.set('status', filters.status)
    if (filters.device_type) params.set('device_type', filters.device_type)
    const query = params.size > 0 ? `?${params.toString()}` : ''

    return Promise.all([
      request<Device[]>(`/devices${query}`),
      request<DeviceSummary>('/devices/summary'),
      request<DeviceAlert[]>('/alerts'),
      request<{ status: 'ok' }>('/health'),
    ]).then(([devices, summary, alerts, health]) => ({ devices, summary, alerts, health }))
  },

  registerDevice(device: DeviceCreate): Promise<Device> {
    return request<Device>('/devices', {
      method: 'POST',
      body: JSON.stringify(device),
    })
  },

  updateStatus(deviceId: string, status: DeviceStatus): Promise<Device> {
    return request<Device>(`/devices/${encodeURIComponent(deviceId)}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    })
  },
}