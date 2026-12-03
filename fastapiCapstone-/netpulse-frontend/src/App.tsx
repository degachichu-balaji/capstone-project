import { useEffect, useState, type FormEvent } from 'react'
import {
  Activity,
  AlertTriangle,
  ArrowDownRight,
  ArrowUpRight,
  Check,
  CircleCheck,
  LoaderCircle,
  Plus,
  RefreshCw,
  Router,
  Search,
  Server,
  Signal,
  X,
} from 'lucide-react'
import {
  api,
  type Device,
  type DeviceAlert,
  type DeviceCreate,
  type DeviceStatus,
  type DeviceSummary,
  type DeviceType,
} from './api'
import './App.css'

type View = 'devices' | 'alerts'
type FilterStatus = 'all' | DeviceStatus
type FilterType = 'all' | DeviceType

const emptySummary: DeviceSummary = {
  total_devices: 0,
  online_count: 0,
  offline_count: 0,
  device_types: [],
}

const newDevice: DeviceCreate = {
  device_id: '',
  name: '',
  device_type: 'router',
  ip_address: '',
  status: 'online',
}

const typeNames: Record<DeviceType, string> = {
  router: 'Router',
  switch: 'Switch',
  server: 'Server',
}

function DeviceGlyph({ type }: { type: DeviceType }) {
  if (type === 'server') return <Server size={17} strokeWidth={1.8} />
  if (type === 'switch') return <Signal size={17} strokeWidth={1.8} />
  return <Router size={17} strokeWidth={1.8} />
}

function formatAlertTime(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat(undefined, {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  }).format(date)
}

function App() {
  const [view, setView] = useState<View>('devices')
  const [devices, setDevices] = useState<Device[]>([])
  const [alerts, setAlerts] = useState<DeviceAlert[]>([])
  const [summary, setSummary] = useState<DeviceSummary>(emptySummary)
  const [apiOnline, setApiOnline] = useState(false)
  const [refreshing, setRefreshing] = useState(true)
  const [hasLoaded, setHasLoaded] = useState(false)
  const [reloadToken, setReloadToken] = useState(0)
  const [lastSynced, setLastSynced] = useState<Date | null>(null)
  const [query, setQuery] = useState('')
  const [filterStatus, setFilterStatus] = useState<FilterStatus>('all')
  const [filterType, setFilterType] = useState<FilterType>('all')
  const [form, setForm] = useState<DeviceCreate>(newDevice)
  const [submitting, setSubmitting] = useState(false)
  const [updatingIds, setUpdatingIds] = useState<string[]>([])
  const [notice, setNotice] = useState<{ kind: 'success' | 'error'; text: string } | null>(null)

  useEffect(() => {
    let active = true

    void api.loadDashboard({
      search: query,
      status: filterStatus === 'all' ? undefined : filterStatus,
      device_type: filterType === 'all' ? undefined : filterType,
    })
      .then((data) => {
        if (!active) return
        setDevices(data.devices)
        setSummary(data.summary)
        setAlerts(data.alerts)
        setApiOnline(data.health.status === 'ok')
        setLastSynced(new Date())
      })
      .catch((error: unknown) => {
        if (!active) return
        setApiOnline(false)
        setNotice({
          kind: 'error',
          text: error instanceof Error ? error.message : 'Could not reach the NetPulse API.',
        })
      })
      .finally(() => {
        if (active) {
          setRefreshing(false)
          setHasLoaded(true)
        }
      })

    return () => {
      active = false
    }
  }, [filterStatus, filterType, query, reloadToken])

  const hasActiveFilters = Boolean(query.trim()) || filterStatus !== 'all' || filterType !== 'all'

  function refreshDashboard() {
    setRefreshing(true)
    setReloadToken((token) => token + 1)
  }

  function clearFilters() {
    setRefreshing(true)
    setQuery('')
    setFilterStatus('all')
    setFilterType('all')
  }

  async function handleRegister(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSubmitting(true)
    setNotice(null)

    try {
      await api.registerDevice({
        ...form,
        device_id: form.device_id.trim(),
        name: form.name.trim(),
        ip_address: form.ip_address.trim(),
      })
      setForm(newDevice)
      setNotice({ kind: 'success', text: `${form.name.trim()} was added to the inventory.` })
      refreshDashboard()
    } catch (error) {
      setNotice({
        kind: 'error',
        text: error instanceof Error ? error.message : 'Device registration failed.',
      })
    } finally {
      setSubmitting(false)
    }
  }

  async function handleStatusToggle(device: Device) {
    const nextStatus: DeviceStatus = device.status === 'online' ? 'offline' : 'online'
    setUpdatingIds((current) => [...current, device.device_id])
    setNotice(null)

    try {
      await api.updateStatus(device.device_id, nextStatus)
      setNotice({ kind: 'success', text: `${device.name} is now ${nextStatus}.` })
      refreshDashboard()
    } catch (error) {
      setNotice({
        kind: 'error',
        text: error instanceof Error ? error.message : 'Could not update device status.',
      })
    } finally {
      setUpdatingIds((current) => current.filter((id) => id !== device.device_id))
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#inventory" onClick={() => setView('devices')} aria-label="NetPulse home">
          <span className="brand-mark"><Activity size={21} strokeWidth={2.2} /></span>
          <span className="brand-copy">
            <strong>netpulse</strong>
            <small>NETWORK OPERATIONS</small>
          </span>
        </a>

        <nav className="main-nav" aria-label="Main navigation">
          <button className={view === 'devices' ? 'nav-item active' : 'nav-item'} onClick={() => setView('devices')}>
            Devices <span className="nav-count">{summary.total_devices}</span>
          </button>
          <button className={view === 'alerts' ? 'nav-item active' : 'nav-item'} onClick={() => setView('alerts')}>
            Alerts <span className="nav-count">{alerts.length}</span>
          </button>
        </nav>

        <div className="topbar-tools">
          <div className={apiOnline ? 'connection-state connected' : 'connection-state'}>
            <span className="connection-dot" />
            <span>{apiOnline ? 'API connected' : 'API unavailable'}</span>
          </div>
          <button className="icon-button refresh-button" onClick={refreshDashboard} disabled={refreshing} title="Refresh dashboard" aria-label="Refresh dashboard">
            <RefreshCw size={17} className={refreshing ? 'spinning' : ''} />
          </button>
        </div>
      </header>

      <main className="workspace">
        <div className="page-heading">
          <div>
            <div className="eyebrow"><span className="eyebrow-line" /> LIVE NETWORK / 01</div>
            <h1>{view === 'devices' ? 'Device registry' : 'Alert log'}</h1>
            <p className="page-subtitle">
              {view === 'devices' ? 'A clear view of every device on your network.' : 'Events captured from device status changes.'}
            </p>
          </div>
          <div className="sync-stamp">
            <span className="sync-label">LAST SYNC</span>
            <span>{lastSynced ? lastSynced.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 'Waiting'}</span>
          </div>
        </div>

        <section className="metrics" aria-label="Network summary">
          <div className="metric metric-total">
            <div className="metric-label"><span>REGISTERED DEVICES</span><Activity size={16} /></div>
            <div className="metric-value">{summary.total_devices.toString().padStart(2, '0')}</div>
            <div className="metric-foot">Across {summary.device_types.length} device {summary.device_types.length === 1 ? 'type' : 'types'}</div>
          </div>
          <div className="metric">
            <div className="metric-label"><span>ONLINE</span><ArrowUpRight size={16} /></div>
            <div className="metric-value value-online">{summary.online_count.toString().padStart(2, '0')}</div>
            <div className="metric-foot"><span className="mini-dot online-dot" /> Operational now</div>
          </div>
          <div className="metric">
            <div className="metric-label"><span>OFFLINE</span><ArrowDownRight size={16} /></div>
            <div className="metric-value value-offline">{summary.offline_count.toString().padStart(2, '0')}</div>
            <div className="metric-foot"><span className="mini-dot offline-dot" /> Requires attention</div>
          </div>
          <div className="metric metric-uptime">
            <div className="metric-label"><span>API STATUS</span><Signal size={16} /></div>
            <div className="metric-api-value"><span className={apiOnline ? 'api-indicator on' : 'api-indicator'} />{apiOnline ? 'Operational' : 'Disconnected'}</div>
            <div className="metric-foot">{refreshing ? 'Refreshing data…' : hasLoaded ? 'Sync complete' : 'Connecting…'}</div>
          </div>
        </section>

        {notice && (
          <div className={`notice ${notice.kind}`} role="status">
            {notice.kind === 'success' ? <CircleCheck size={18} /> : <AlertTriangle size={18} />}
            <span>{notice.text}</span>
            <button className="notice-dismiss" onClick={() => setNotice(null)} aria-label="Dismiss message"><X size={16} /></button>
          </div>
        )}

        {view === 'devices' ? (
          <div className="content-grid" id="inventory">
            <section className="inventory-section" aria-labelledby="inventory-title">
              <div className="section-heading">
                <div>
                  <div className="section-kicker">INVENTORY / 01</div>
                  <h2 id="inventory-title">All devices <span className="section-total">{summary.total_devices}</span></h2>
                </div>
                <span className="table-caption">{devices.length} SHOWN</span>
              </div>

              <div className="table-tools" aria-busy={refreshing}>
                <label className="search-box">
                  <Search size={16} />
                  <input value={query} onChange={(event) => { setRefreshing(true); setQuery(event.target.value) }} placeholder="Search name, ID, or IP" aria-label="Search devices" />
                  {query && <button className="clear-search" type="button" onClick={() => { setRefreshing(true); setQuery('') }} aria-label="Clear search"><X size={14} /></button>}
                </label>
                <label className="filter-select">
                  <span className="sr-only">Filter by type</span>
                  <select value={filterType} onChange={(event) => { setRefreshing(true); setFilterType(event.target.value as FilterType) }}>
                    <option value="all">All types</option>
                    <option value="router">Routers</option>
                    <option value="switch">Switches</option>
                    <option value="server">Servers</option>
                  </select>
                </label>
                <label className="filter-select">
                  <span className="sr-only">Filter by status</span>
                  <select value={filterStatus} onChange={(event) => { setRefreshing(true); setFilterStatus(event.target.value as FilterStatus) }}>
                    <option value="all">Any status</option>
                    <option value="online">Online</option>
                    <option value="offline">Offline</option>
                  </select>
                </label>
                {hasActiveFilters && (
                  <button className="clear-filters-button" type="button" onClick={clearFilters}>
                    <X size={14} /> Clear filters
                  </button>
                )}
              </div>

              <div className="device-table-wrap">
                <table className="device-table" aria-busy={refreshing}>
                  <thead>
                    <tr>
                      <th scope="col">DEVICE</th>
                      <th scope="col">TYPE</th>
                      <th scope="col">IP ADDRESS</th>
                      <th scope="col">STATUS</th>
                      <th scope="col"><span className="sr-only">Actions</span></th>
                    </tr>
                  </thead>
                  <tbody>
                    {devices.map((device) => (
                      <tr key={device.device_id}>
                        <td data-label="Device">
                          <div className="device-name">{device.name}</div>
                          <div className="device-id">{device.device_id}</div>
                        </td>
                        <td data-label="Type">
                          <span className={`type-label type-${device.device_type}`}>
                            <DeviceGlyph type={device.device_type} />{typeNames[device.device_type]}
                          </span>
                        </td>
                        <td data-label="IP address"><span className="ip-address">{device.ip_address}</span></td>
                        <td data-label="Status">
                          <span className={`status-label ${device.status}`}><span className="status-dot" />{device.status}</span>
                        </td>
                        <td data-label="Action" className="action-cell">
                          <button
                            className="row-action"
                            onClick={() => void handleStatusToggle(device)}
                            disabled={updatingIds.includes(device.device_id)}
                            title={`Set ${device.name} ${device.status === 'online' ? 'offline' : 'online'}`}
                          >
                            {updatingIds.includes(device.device_id) ? <LoaderCircle size={15} className="spinning" /> : <Activity size={15} />}
                            <span>{device.status === 'online' ? 'Set offline' : 'Set online'}</span>
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>

                {hasLoaded && devices.length === 0 && (
                  <div className="empty-state">
                    <div className="empty-icon"><Router size={23} /></div>
                    <h3>{hasActiveFilters || summary.total_devices > 0 ? 'No matching devices' : 'No devices registered'}</h3>
                    <p>{hasActiveFilters || summary.total_devices > 0 ? 'Try a different search or filter.' : 'Register your first device to start building your inventory.'}</p>
                  </div>
                )}
                {!hasLoaded && <div className="loading-state"><LoaderCircle size={19} className="spinning" /> Loading inventory</div>}
              </div>

              <div className="table-footer">
                <span><span className="footer-pulse" /> DATA PERSISTED TO SQLITE</span>
                <span>REFRESH <kbd>↻</kbd></span>
              </div>
            </section>

            <aside className="register-panel" aria-labelledby="register-title">
              <div className="register-heading">
                <div className="register-icon"><Plus size={19} /></div>
                <div>
                  <div className="section-kicker">NEW ENTRY / 02</div>
                  <h2 id="register-title">Register device</h2>
                </div>
              </div>
              <p className="register-intro">Add a device to your network inventory.</p>

              <form className="register-form" onSubmit={(event) => void handleRegister(event)}>
                <label className="field-label" htmlFor="device-name">Device name</label>
                <input id="device-name" className="form-input" value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} placeholder="e.g. North wing router" required maxLength={120} />

                <label className="field-label" htmlFor="device-id">Device ID</label>
                <input id="device-id" className="form-input mono-input" value={form.device_id} onChange={(event) => setForm({ ...form, device_id: event.target.value })} placeholder="e.g. RTR-NORTH-01" required maxLength={80} />

                <label className="field-label" htmlFor="device-type">Device type</label>
                <select id="device-type" className="form-input form-select" value={form.device_type} onChange={(event) => setForm({ ...form, device_type: event.target.value as DeviceType })}>
                  <option value="router">Router</option>
                  <option value="switch">Switch</option>
                  <option value="server">Server</option>
                </select>

                <label className="field-label" htmlFor="device-ip">IPv4 address</label>
                <input id="device-ip" className="form-input mono-input" value={form.ip_address} onChange={(event) => setForm({ ...form, ip_address: event.target.value })} placeholder="10.0.12.8" inputMode="decimal" pattern="^(?:(?:25[0-5]|2[0-4][0-9]|1?[0-9]{1,2})\.){3}(?:25[0-5]|2[0-4][0-9]|1?[0-9]{1,2})$" title="Enter a valid IPv4 address" required />

                <fieldset className="status-choice">
                  <legend>Initial status</legend>
                  <label className={form.status === 'online' ? 'status-option selected' : 'status-option'}>
                    <input type="radio" name="initial-status" value="online" checked={form.status === 'online'} onChange={() => setForm({ ...form, status: 'online' })} />
                    <span className="status-dot" /> Online
                  </label>
                  <label className={form.status === 'offline' ? 'status-option selected' : 'status-option'}>
                    <input type="radio" name="initial-status" value="offline" checked={form.status === 'offline'} onChange={() => setForm({ ...form, status: 'offline' })} />
                    <span className="status-dot" /> Offline
                  </label>
                </fieldset>

                <button className="submit-button" type="submit" disabled={submitting}>
                  {submitting ? <LoaderCircle size={17} className="spinning" /> : <Plus size={17} />}
                  {submitting ? 'Registering…' : 'Add to inventory'}
                </button>
                <div className="form-footnote"><Check size={14} /> Duplicate IDs are blocked automatically</div>
              </form>
            </aside>
          </div>
        ) : (
          <section className="alerts-section">
            <div className="section-heading">
              <div>
                <div className="section-kicker">EVENT STREAM / 02</div>
                <h2>Recent alerts <span className="section-total">{alerts.length}</span></h2>
              </div>
              <span className="table-caption">ONLINE → OFFLINE</span>
            </div>
            {alerts.length > 0 ? (
              <div className="alert-list">
                {alerts.slice().reverse().map((alert: DeviceAlert, index) => (
                  <article className="alert-row" key={`${alert.device_id}-${alert.timestamp}-${index}`}>
                    <div className="alert-symbol"><AlertTriangle size={18} /></div>
                    <div className="alert-copy"><strong>{alert.device_id}</strong><span>{alert.message}</span></div>
                    <time>{formatAlertTime(alert.timestamp)}</time>
                  </article>
                ))}
              </div>
            ) : (
              <div className="empty-state alert-empty">
                <div className="empty-icon calm-icon"><CircleCheck size={23} /></div>
                <h3>All quiet</h3>
                <p>No offline alerts have been recorded.</p>
              </div>
            )}
          </section>
        )}

        <footer className="page-footer">
          <span>NETPULSE <span className="footer-divider">/</span> DEVICE OPERATIONS</span>
          <span>BUILT FOR A CLEARER SIGNAL</span>
        </footer>
      </main>
    </div>
  )
}

export default App
