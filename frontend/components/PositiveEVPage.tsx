"use client"

import { useEffect, useState, useRef } from "react"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Zap, TrendingUp, Info, Clock, ArrowUpRight } from "lucide-react"
import { cn } from "@/lib/utils"

interface EVOpportunity {
    asset: string
    market_title?: string
    strike: number
    side: 'yes' | 'no'
    market_price: number
    implied_prob: number
    predicted_prob: number
    ev: number
    edge: number
    signals: {
        historical?: number
        external?: number
    }
    metadata?: {
        status?: string
        clock?: string
        period?: number
        safety_hint?: string
    }
    recommendation: string
    url?: string
    strike_label?: string
}

interface PositiveEVPageProps {
    onTrack?: (data: any) => void
}

export function PositiveEVPage({ onTrack }: PositiveEVPageProps) {
    const [opportunities, setOpportunities] = useState<EVOpportunity[]>([])
    const [loading, setLoading] = useState(true)
    const [minEdge, setMinEdge] = useState(2) // 2% minimum edge
    const [lastUpdated, setLastUpdated] = useState<string | null>(null)
    const [hideCrypto, setHideCrypto] = useState(false)
    const [error, setError] = useState<string | null>(null)

    // Use a ref to track the current minEdge for the polling interval
    const minEdgeRef = useRef(minEdge)
    useEffect(() => {
        minEdgeRef.current = minEdge
    }, [minEdge])

    const fetchData = async () => {
        try {
            const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
            const url = `${apiBase}/api/positive-ev?min_edge=${minEdgeRef.current / 100}`

            const res = await fetch(url)
            if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`)

            const data = await res.json()
            setOpportunities(data.opportunities || [])
            setLastUpdated(data.last_updated)
            setLoading(false)
            setError(null)
        } catch (err) {
            console.error("Failed to fetch +EV data:", err)
            setError("Connection to backend lost. Retrying...")
        }
    }

    useEffect(() => {
        fetchData()
        const interval = setInterval(fetchData, 5000) // Reduced polling to 5s
        return () => clearInterval(interval)
    }, [])

    const cryptoAssets = ["BTC", "ETH", "SOL", "XRP"]
    const filteredOpportunities = hideCrypto
        ? opportunities.filter(opp => !cryptoAssets.includes(opp.asset))
        : opportunities

    return (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
            {/* Header Section */}
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                <div className="flex items-center gap-3">
                    <h1 className="text-3xl font-bold tracking-tight text-white">+EV Agent Dashboard</h1>
                    <Badge variant="outline" className="animate-pulse bg-emerald-500/10 text-emerald-400 border-emerald-500/20">
                        <span className="w-2 h-2 rounded-full bg-emerald-500 mr-2"></span>
                        Agent Scanning
                    </Badge>
                </div>

                <div className="flex items-center gap-4 bg-white/5 px-4 py-2 rounded-xl border border-white/5">
                    <Clock className="h-4 w-4 text-white/40" />
                    <div className="text-sm font-medium text-white/80">
                        Last Signal Check: {lastUpdated ? new Date(lastUpdated).toLocaleTimeString() : 'Updating...'}
                    </div>
                </div>
            </div>

            {/* Controls Card */}
            <Card className="bg-zinc-950 border-white/5 overflow-hidden relative">
                <div className="absolute top-0 right-0 p-6 opacity-5">
                    <TrendingUp className="h-20 w-20 text-white" />
                </div>
                <CardHeader className="flex flex-row items-center justify-between space-y-0">
                    <div>
                        <CardTitle className="text-white text-lg">Systematic Filter Controls</CardTitle>
                        <CardDescription className="text-white/40">Adjust the agent's minimum edge threshold</CardDescription>
                    </div>
                    <div className="flex items-center gap-3 bg-white/5 px-4 py-2 rounded-xl border border-white/10">
                        <span className="text-[10px] font-black uppercase tracking-widest text-white/40">Hide Crypto</span>
                        <button
                            onClick={() => setHideCrypto(!hideCrypto)}
                            className={cn(
                                "w-10 h-5 rounded-full relative transition-colors duration-200 focus:outline-none",
                                hideCrypto ? "bg-emerald-500" : "bg-zinc-700"
                            )}
                        >
                            <div className={cn(
                                "absolute top-1 w-3 h-3 bg-white rounded-full transition-transform duration-200",
                                hideCrypto ? "left-6" : "left-1"
                            )} />
                        </button>
                    </div>
                </CardHeader>
                <CardContent>
                    <div className="max-w-md space-y-4">
                        <div className="flex justify-between items-end mb-2">
                            <span className="text-sm font-bold text-white/60 uppercase tracking-widest text-[10px]">Min Edge Threshold</span>
                            <span className="text-2xl font-black text-emerald-400 tracking-tighter">{minEdge}%</span>
                        </div>
                        <input
                            type="range"
                            min="0"
                            max="20"
                            step="0.5"
                            value={minEdge}
                            onChange={(e) => setMinEdge(parseFloat(e.target.value))}
                            className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-emerald-500 hover:accent-emerald-400 transition-all"
                        />
                        <div className="flex justify-between text-[10px] text-white/20 font-bold uppercase tracking-widest">
                            <span>0% (All)</span>
                            <span>10% (High Confidence)</span>
                            <span>20% (Max Alpha)</span>
                        </div>
                    </div>
                </CardContent>
            </Card>

            {/* Error State */}
            {error && (
                <div className="bg-red-500/10 border border-red-500/20 text-red-400 px-4 py-3 rounded-2xl flex items-center gap-3 animate-pulse">
                    <Zap className="h-5 w-5" />
                    <span className="text-sm font-medium">{error}</span>
                </div>
            )}

            {/* Opportunities Table */}
            <Card className="bg-zinc-950 border-white/5">
                <CardHeader>
                    <CardTitle className="text-white">Agent Recommendations</CardTitle>
                    <CardDescription className="text-white/40 font-medium">Cross-referenced historical outcomes and external signals</CardDescription>
                </CardHeader>
                <CardContent>
                    {loading && opportunities.length === 0 ? (
                        <div className="py-20 flex flex-col items-center justify-center opacity-40">
                            <Zap className="h-10 w-10 animate-bounce mb-4 text-emerald-500" />
                            <p className="text-sm font-black uppercase tracking-widest">Waking up Agent...</p>
                        </div>
                    ) : filteredOpportunities.length === 0 ? (
                        <div className="py-20 flex flex-col items-center justify-center opacity-40 border-2 border-dashed border-white/5 rounded-2xl">
                            <TrendingUp className="h-10 w-10 mb-4" />
                            <p className="text-sm font-medium">No alpha found at {minEdge}% threshold</p>
                        </div>
                    ) : (
                        <div className="overflow-x-auto">
                            <Table>
                                <TableHeader className="bg-white/5">
                                    <TableRow className="hover:bg-transparent border-white/10">
                                        <TableHead className="text-white/60 font-bold uppercase tracking-widest text-[10px]">Asset / Side</TableHead>
                                        <TableHead className="text-white/60 font-bold uppercase tracking-widest text-[10px]">Strike</TableHead>
                                        <TableHead className="text-white/60 font-bold uppercase tracking-widest text-[10px]">Market Prob</TableHead>
                                        <TableHead className="text-white/60 font-bold uppercase tracking-widest text-[10px]">Agent Prob</TableHead>
                                        <TableHead className="text-right text-white/60 font-bold uppercase tracking-widest text-[10px]">Edge %</TableHead>
                                        <TableHead className="text-right text-white/60 font-bold uppercase tracking-widest text-[10px]">Signal Breakdown</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {filteredOpportunities.map((opp, i) => {
                                        const edgePct = (opp.edge * 100).toFixed(1)
                                        const marketPct = (opp.implied_prob * 100).toFixed(0)
                                        const agentPct = (opp.predicted_prob * 100).toFixed(0)

                                        const hasHist = opp.signals.historical !== undefined
                                        const hasExt = opp.signals.external !== undefined

                                        return (
                                            <TableRow key={`${opp.asset}-${opp.strike}-${opp.side}`} className="border-white/5 hover:bg-white/5 transition-colors group">
                                                <TableCell className="font-bold text-white">
                                                    <div className="flex flex-col gap-1">
                                                        <div className="flex items-center gap-2">
                                                            <a
                                                                href={opp.url && opp.url !== "#" ? opp.url : undefined}
                                                                target="_blank"
                                                                rel="noopener noreferrer"
                                                                onClick={(e) => {
                                                                    if (!opp.url || opp.url === "#") e.preventDefault();
                                                                    e.stopPropagation();
                                                                }}
                                                                className={cn(
                                                                    "px-2 py-0.5 rounded text-[10px] font-black uppercase transition-all flex items-center gap-1",
                                                                    opp.side === 'yes' ? "bg-emerald-500/20 text-emerald-400 hover:bg-emerald-500/30" : "bg-red-500/20 text-red-400 hover:bg-red-500/30",
                                                                    (!opp.url || opp.url === "#") && "opacity-50 cursor-not-allowed"
                                                                )}>
                                                                {opp.side}
                                                                {opp.url && opp.url !== "#" && <ArrowUpRight className="w-2.5 h-2.5" />}
                                                            </a>
                                                            <span className="font-mono">{opp.asset}</span>
                                                        </div>
                                                        {opp.market_title && (
                                                            <div className="text-[11px] text-white/60 font-medium pl-1 truncate max-w-[200px]" title={opp.market_title}>
                                                                {opp.market_title}
                                                            </div>
                                                        )}
                                                        {opp.metadata?.status && (
                                                            <div className="flex items-center gap-1.5 text-[10px] text-zinc-500 font-bold uppercase tracking-wider">
                                                                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                                                                {opp.metadata.status} • {opp.metadata.clock} • {opp.metadata.period ? `Q${opp.metadata.period}` : 'LIVE'}
                                                            </div>
                                                        )}
                                                        {opp.metadata?.safety_hint && (
                                                            <div className="mt-1">
                                                                <span className="text-[9px] bg-amber-500/10 text-amber-500 px-1.5 py-0.5 rounded border border-amber-500/20 font-black">
                                                                    ⚠️ {opp.metadata.safety_hint}
                                                                </span>
                                                            </div>
                                                        )}
                                                    </div>
                                                </TableCell>
                                                <TableCell className="font-mono text-xs text-white/80">
                                                    {opp.strike_label ? (
                                                        <span className="bg-white/5 px-1.5 py-0.5 rounded border border-white/10">
                                                            {opp.strike_label}
                                                        </span>
                                                    ) : (
                                                        <>Above {opp.strike}</>
                                                    )}
                                                </TableCell>

                                                <TableCell className="font-mono text-sm font-bold text-white/40">
                                                    {marketPct}%
                                                </TableCell>
                                                <TableCell className="font-mono text-sm font-bold text-white">
                                                    {agentPct}%
                                                </TableCell>
                                                <TableCell className="text-right">
                                                    <div className="flex flex-col items-end gap-2">
                                                        <Badge className="bg-emerald-600 hover:bg-emerald-500 text-white font-black shadow-lg shadow-emerald-600/30 border-none">
                                                            +{edgePct}%
                                                        </Badge>
                                                        {onTrack && (
                                                            <button
                                                                onClick={() => onTrack({
                                                                    asset: opp.asset,
                                                                    priceDirection: opp.side === 'yes' ? 'Up' : 'Down',
                                                                    polyPrice: opp.market_price,
                                                                    kalshiPrice: opp.market_price, // For EV, usually same side entry
                                                                    expirationHour: (() => {
                                                                        const now = new Date();
                                                                        const nextHour = new Date(now.getTime() + 60 * 60 * 1000);
                                                                        nextHour.setMinutes(0, 0, 0);
                                                                        return `${nextHour.getHours().toString().padStart(2, '0')}:00`;
                                                                    })()
                                                                })}
                                                                className="text-[10px] text-white/40 hover:text-white font-bold flex items-center gap-1 transition-colors"
                                                            >
                                                                Track Opp <TrendingUp className="w-2.5 h-2.5" />
                                                            </button>
                                                        )}
                                                    </div>
                                                </TableCell>
                                                <TableCell className="text-right">
                                                    <div className="flex justify-end gap-2">
                                                        {hasHist && (
                                                            <div className="flex flex-col items-end">
                                                                <span className="text-[8px] text-white/40 font-bold uppercase tracking-tighter">Hist</span>
                                                                <span className="text-[10px] text-white/80 font-mono">{(opp.signals.historical! * 100).toFixed(0)}%</span>
                                                            </div>
                                                        )}
                                                        {hasExt && (
                                                            <div className="flex flex-col items-end">
                                                                <span className="text-[8px] text-white/40 font-bold uppercase tracking-tighter">ESPN</span>
                                                                <span className="text-[10px] text-white/80 font-mono">{(opp.signals.external! * 100).toFixed(0)}%</span>
                                                            </div>
                                                        )}
                                                    </div>
                                                </TableCell>
                                            </TableRow>
                                        )
                                    })}
                                </TableBody>
                            </Table>
                        </div>
                    )
                    }
                </CardContent>
            </Card>
        </div>
    )
}
