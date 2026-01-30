"use client"

import { useState, useEffect } from 'react'
import { Activity, ArrowUpRight, BarChart3, RefreshCw, ShieldAlert, ShieldCheck, TrendingUp, FlaskConical, Bell, BellOff, X } from 'lucide-react'

// Types
interface SecurityData {
    is_honeypot?: boolean
    high_risk?: boolean
    sell_tax?: number
    buy_tax?: number
}

interface AnalysisResult {
    score: number
    reasons: string[]
    meta: {
        rsi: number
        vol_z: number
        close: number
    }
    security?: SecurityData
}

interface BacktestResult {
    total_trades: number
    win_rate: number
    avg_return: number
    trades: any[]
}

interface SymbolConfig {
    id: string
    name: string
    type: 'CRYPTO' | 'DEX' | 'STOCK'
    network?: string
    address?: string
}

interface SymbolData {
    config: SymbolConfig
    analysis?: AnalysisResult
    loading: boolean
    error?: string
}

const MONITORED_ASSETS: SymbolConfig[] = [
    // Crypto
    { id: 'BTC', name: 'BTC/USDT', type: 'CRYPTO' },
    { id: 'ETH', name: 'ETH/USDT', type: 'CRYPTO' },
    { id: 'SOL', name: 'SOL/USDT', type: 'CRYPTO' },
    // Meme
    {
        id: 'PEPE',
        name: 'PEPE (ETH)',
        type: 'DEX',
        network: 'eth',
        address: '0x6982508145454ce325ddbe47a25d4ec3d2311933'
    },
    {
        id: 'TEST_SCAM',
        name: 'SCAM TOKEN (Test)',
        type: 'DEX',
        network: 'eth',
        address: '0x000000000000000000000000000000000000dead'
    },
    // Stocks
    { id: 'NVDA', name: 'NVDA', type: 'STOCK' },
    { id: 'TSLA', name: 'TSLA', type: 'STOCK' }
]

export default function Home() {
    const [data, setData] = useState<Record<string, SymbolData>>({})
    const [notificationsEnabled, setNotificationsEnabled] = useState(false)
    const [backtestResult, setBacktestResult] = useState<{ symbol: string, data: BacktestResult } | null>(null)
    const [backtestLoading, setBacktestLoading] = useState(false)

    const toggleNotifications = async () => {
        const newState = !notificationsEnabled
        setNotificationsEnabled(newState)
        try {
            await fetch(`http://localhost:8000/settings?user_id=guest&enabled=${newState}`, { method: 'POST' })
        } catch (e) { console.error(e) }
    }

    const fetchData = async (config: SymbolConfig) => {
        try {
            setData(prev => ({ ...prev, [config.id]: { config, ...prev[config.id], loading: true } }))

            let url = `http://localhost:8000/analyze?symbol=${config.name}&type=${config.type}`
            if (config.type === 'DEX' && config.address) {
                url += `&network=${config.network}&address=${config.address}`
            }

            const res = await fetch(url, { method: 'POST' })
            const json = await res.json()

            if (json.error) throw new Error(json.error)

            setData(prev => ({
                ...prev,
                [config.id]: { config, analysis: json.analysis, loading: false }
            }))
        } catch (e) {
            console.error(e)
            setData(prev => ({
                ...prev,
                [config.id]: { ...prev[config.id], loading: false, error: 'Failed' }
            }))
        }
    }

    const runBacktest = async (config: SymbolConfig) => {
        setBacktestLoading(true)
        try {
            const res = await fetch(`http://localhost:8000/backtest?symbol=${config.name}&type=${config.type}`, { method: 'POST' })
            const json = await res.json()
            if (!json.error) {
                setBacktestResult({ symbol: config.name, data: json })
            }
        } catch (e) { console.error(e) }
        setBacktestLoading(false)
    }

    useEffect(() => {
        MONITORED_ASSETS.forEach(s => fetchData(s))
        const interval = setInterval(() => {
            MONITORED_ASSETS.forEach(s => fetchData(s))
        }, 60000)
        return () => clearInterval(interval)
    }, [])

    return (
        <main className="container mx-auto p-4 md:p-8 min-h-screen">
            {/* Header */}
            <header className="mb-8 flex flex-col md:flex-row items-center justify-between gap-4">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight text-primary flex items-center gap-2">
                        <Activity className="h-8 w-8" />
                        PumpPulse
                    </h1>
                    <p className="text-muted-foreground">Market Anomaly Detection System</p>
                </div>
                <div className="flex gap-2">
                    <button
                        onClick={toggleNotifications}
                        className={`p-2 rounded-full transition flex items-center gap-2 px-4 shadow-sm border ${notificationsEnabled ? 'bg-primary text-primary-foreground border-primary' : 'bg-background hover:bg-slate-100 border-slate-200'}`}
                    >
                        {notificationsEnabled ? <Bell className="h-4 w-4" /> : <BellOff className="h-4 w-4" />}
                        {notificationsEnabled ? 'On' : 'Off'}
                    </button>
                    <button
                        onClick={() => MONITORED_ASSETS.forEach(s => fetchData(s))}
                        className="p-2 rounded-full hover:bg-slate-100 dark:hover:bg-slate-800 transition border border-slate-200"
                    >
                        <RefreshCw className="h-5 w-5" />
                    </button>
                </div>
            </header>

            {/* Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {MONITORED_ASSETS.map(asset => {
                    const item = data[asset.id]
                    const score = item?.analysis?.score || 0
                    const isHigh = score >= 60
                    const security = item?.analysis?.security
                    const isHighRisk = security?.high_risk || security?.is_honeypot

                    return (
                        <div key={asset.id} className={`
                rounded-xl border bg-card text-card-foreground shadow-sm p-6 relative overflow-hidden transition hover:shadow-md
                ${isHighRisk ? 'border-red-500 border-2' : ''}
            `}>
                            {/* Risk Banner */}
                            {isHighRisk && (
                                <div className="absolute top-0 left-0 w-full bg-red-500 text-white text-xs font-bold text-center py-1 flex items-center justify-center gap-1">
                                    <ShieldAlert className="h-3 w-3" /> SECURITY ALERT
                                </div>
                            )}

                            <div className="flex justify-between items-start mb-4 mt-2">
                                <div>
                                    <h3 className="text-2xl font-bold flex items-center gap-2">
                                        {asset.name}
                                        <span className={`text-xs px-2 py-0.5 rounded ${asset.type === 'STOCK' ? 'bg-blue-100 text-blue-700' : 'bg-slate-100 text-slate-500'}`}>
                                            {asset.type}
                                        </span>
                                    </h3>
                                    <p className="text-sm text-slate-500">
                                        ${item?.analysis?.meta?.close?.toFixed(asset.type === 'CRYPTO' ? 2 : 2) ?? '---'}
                                    </p>
                                </div>
                                <div className={`
                  flex items-center justify-center h-12 w-12 rounded-full font-bold text-lg
                  ${isHighRisk ? 'bg-red-100 text-red-700' : isHigh ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-700'}
                `}>
                                    {item?.loading ? '...' : score}
                                </div>
                            </div>

                            {/* Meter Bar */}
                            <div className="w-full bg-slate-100 rounded-full h-2 mb-4 overflow-hidden">
                                <div
                                    className={`h-full transition-all duration-500 ${isHighRisk ? 'bg-red-500' : isHigh ? 'bg-green-500' : 'bg-slate-400'}`}
                                    style={{ width: `${score}%` }}
                                />
                            </div>

                            <div className="space-y-2 min-h-[80px]">
                                {item?.loading ? (
                                    <div className="animate-pulse space-y-2">
                                        <div className="h-4 bg-slate-200 rounded w-3/4"></div>
                                    </div>
                                ) : item?.error ? (
                                    <p className="text-red-500 text-sm">Offline / No Data</p>
                                ) : (
                                    <>
                                        {security && security.is_honeypot && (
                                            <div className="flex items-center gap-1 text-xs text-red-600 font-bold">
                                                <ShieldAlert className="h-3 w-3" /> HONEYPOT DETECTED
                                            </div>
                                        )}
                                        {item?.analysis?.reasons.map((r, i) => (
                                            <div key={i} className={`flex items-start gap-2 text-sm ${r.includes('🚨') ? 'text-red-600 font-bold' : 'text-slate-700'}`}>
                                                <ArrowUpRight className={`h-4 w-4 mt-0.5 ${r.includes('🚨') ? 'text-red-500' : 'text-green-500'}`} />
                                                {r}
                                            </div>
                                        ))}
                                        {(!item?.analysis?.reasons.length) && <div className="text-sm text-slate-400">No anomalies detected</div>}
                                    </>
                                )}
                            </div>

                            <div className="mt-4 pt-4 border-t flex justify-between items-center text-xs text-slate-400">
                                <div className="flex gap-4">
                                    <span>RSI: {item?.analysis?.meta?.rsi?.toFixed(0) ?? '--'}</span>
                                    <span>Z: {item?.analysis?.meta?.vol_z?.toFixed(1) ?? '--'}</span>
                                </div>
                                <button
                                    onClick={() => runBacktest(asset)}
                                    className="flex items-center gap-1 hover:text-primary transition"
                                >
                                    <FlaskConical className="h-3 w-3" /> Test
                                </button>
                            </div>
                        </div>
                    )
                })}
            </div>

            {/* Backtest Modal */}
            {backtestResult && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
                    <div className="bg-background rounded-xl p-6 max-w-md w-full shadow-2xl">
                        <div className="flex justify-between items-center mb-4">
                            <h3 className="text-xl font-bold flex items-center gap-2">
                                <FlaskConical className="h-5 w-5 text-primary" />
                                Backtest: {backtestResult.symbol}
                            </h3>
                            <button onClick={() => setBacktestResult(null)}><X className="h-5 w-5" /></button>
                        </div>

                        <div className="grid grid-cols-2 gap-4 mb-6">
                            <div className="bg-slate-50 dark:bg-slate-900 p-4 rounded-lg text-center">
                                <div className="text-sm text-slate-500">Win Rate</div>
                                <div className={`text-2xl font-bold ${backtestResult.data.win_rate > 50 ? 'text-green-600' : 'text-red-600'}`}>
                                    {backtestResult.data.win_rate}%
                                </div>
                            </div>
                            <div className="bg-slate-50 dark:bg-slate-900 p-4 rounded-lg text-center">
                                <div className="text-sm text-slate-500">Avg Return</div>
                                <div className={`text-2xl font-bold ${backtestResult.data.avg_return > 0 ? 'text-green-600' : 'text-red-600'}`}>
                                    {backtestResult.data.avg_return > 0 ? '+' : ''}{backtestResult.data.avg_return}%
                                </div>
                            </div>
                        </div>

                        <div className="space-y-2">
                            <h4 className="font-semibold text-sm">Recent Trades</h4>
                            {backtestResult.data.trades.map((t, i) => (
                                <div key={i} className="flex justify-between text-sm border-b pb-1 last:border-0">
                                    <span className={t.result === 'WIN' ? 'text-green-600' : 'text-red-600'}>{t.result}</span>
                                    <span>Hold: {t.bars}h</span>
                                    <span>{(t.pnl * 100).toFixed(2)}%</span>
                                </div>
                            ))}
                            {backtestResult.data.trades.length === 0 && <p className="text-sm text-slate-500">No trades triggered.</p>}
                        </div>
                    </div>
                </div>
            )}

            {backtestLoading && (
                <div className="fixed inset-0 bg-black/20 flex items-center justify-center z-50">
                    <div className="bg-white p-4 rounded shadow">Running Simulation...</div>
                </div>
            )}
        </main>
    )
}
