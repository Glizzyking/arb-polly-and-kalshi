"use client";

import React, { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Settings2, Save, Wallet, TrendingUp, Zap, ChevronRight, Gauge } from "lucide-react";
import { cn } from "@/lib/utils";

interface AssetSetting {
    max_gap: number;
}

interface SettingsData {
    bankroll: number;
    assets: Record<string, AssetSetting>;
}

export default function GapSettings() {
    const [settings, setSettings] = useState<SettingsData | null>(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [lastSaved, setLastSaved] = useState<string | null>(null);

    const assetOrder = ["BTC", "ETH", "SOL", "XRP"];

    // Auto-save logic
    useEffect(() => {
        if (loading || !settings) return;

        const timer = setTimeout(() => {
            handleSave();
        }, 1200);

        return () => clearTimeout(timer);
    }, [settings]);

    useEffect(() => {
        fetchSettings();
    }, []);

    const fetchSettings = async () => {
        try {
            const response = await fetch("http://localhost:8000/api/settings");
            const data = await response.json();
            setSettings(data);
        } catch (error) {
            console.error("Failed to fetch settings:", error);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        if (!settings) return;
        setSaving(true);
        try {
            const response = await fetch("http://localhost:8000/api/settings", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(settings),
            });
            if (response.ok) {
                setLastSaved(new Date().toLocaleTimeString());
            }
        } catch (error) {
            console.error("Failed to save settings", error);
        } finally {
            setSaving(false);
        }
    };

    if (loading || !settings) return (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            {[1, 2, 3, 4].map(i => (
                <div key={i} className="h-48 bg-white/5 animate-pulse rounded-3xl" />
            ))}
        </div>
    );

    return (
        <div className="space-y-6 mb-12">
            {/* Header Area */}
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 px-2">
                <div className="space-y-2">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-2xl bg-blue-500/10 flex items-center justify-center text-blue-500 border border-blue-500/20">
                            <Gauge size={20} />
                        </div>
                        <h2 className="text-3xl font-black tracking-tighter text-white uppercase italic">Strategy Controller</h2>
                    </div>
                    <div className="flex items-center gap-4">
                        <p className="text-white/40 text-[10px] font-bold tracking-widest uppercase leading-none">
                            Calibration Engine
                        </p>
                        {lastSaved && (
                            <div className="flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20">
                                <span className="w-1 h-1 rounded-full bg-emerald-500 animate-pulse" />
                                <span className="text-[9px] font-black text-emerald-500 italic uppercase">Sync: {lastSaved}</span>
                            </div>
                        )}
                    </div>
                </div>

                <div className="flex items-center gap-4">
                    {/* Bankroll Mini Card */}
                    <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl p-3 flex items-center gap-3 pr-6">
                        <div className="p-2 bg-emerald-500/10 rounded-xl text-emerald-500">
                            <Wallet size={18} />
                        </div>
                        <div>
                            <p className="text-[10px] uppercase font-bold text-white/40 leading-none mb-1">Total Liquidity</p>
                            <div className="flex items-center gap-1">
                                <span className="text-white/40 text-sm font-bold">$</span>
                                <input
                                    type="number"
                                    value={settings.bankroll}
                                    onChange={(e) => setSettings({ ...settings, bankroll: parseFloat(e.target.value) })}
                                    className="bg-transparent border-none p-0 w-24 text-lg font-black text-white focus:ring-0"
                                />
                            </div>
                        </div>
                    </div>

                    <Button
                        onClick={handleSave}
                        disabled={saving}
                        className="h-14 rounded-2xl px-8 bg-blue-600 hover:bg-blue-500 text-white font-black uppercase italic tracking-widest shadow-xl shadow-blue-500/20 transition-all active:scale-95 border-none"
                    >
                        {saving ? "Syncing..." : "Update Engine"}
                    </Button>
                </div>
            </div>

            {/* Asset Grid */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                {assetOrder.map((asset) => {
                    const config = settings.assets[asset];
                    if (!config) return null;

                    return (
                        <div
                            key={asset}
                            className="group relative bg-gradient-to-br from-white/5 to-white/[0.02] backdrop-blur-2xl border border-white/5 rounded-[2rem] p-6 hover:border-blue-500/30 transition-all duration-500"
                        >
                            {/* Asset Badge */}
                            <div className="flex items-center justify-between mb-8">
                                <div className="flex items-center gap-3">
                                    <div className="w-12 h-12 rounded-2xl bg-white/5 flex items-center justify-center border border-white/10 group-hover:border-blue-500/50 group-hover:bg-blue-500/10 transition-all">
                                        <span className="text-lg font-black text-white">{asset[0]}</span>
                                    </div>
                                    <div>
                                        <h3 className="text-xl font-black text-white leading-none">{asset}</h3>
                                        <span className="text-[10px] text-white/30 font-bold uppercase tracking-widest">Active Pair</span>
                                    </div>
                                </div>
                                <Zap size={16} className="text-yellow-500/50 group-hover:text-yellow-500 transition-colors" />
                            </div>

                            {/* Gap Range Inputs */}
                            <div className="space-y-6">
                                <div className="space-y-2">
                                    <label className="text-[10px] font-black text-white/40 uppercase tracking-widest px-1">Max Strike Gap ($)</label>
                                    <div className="relative">
                                        <span className="absolute left-3 top-1/2 -translate-y-1/2 text-white/20 text-xs">$</span>
                                        <Input
                                            type="number"
                                            value={config.max_gap}
                                            onChange={(e) => {
                                                const newAssets = { ...settings.assets };
                                                newAssets[asset].max_gap = parseFloat(e.target.value) || 0;
                                                setSettings({ ...settings, assets: newAssets });
                                            }}
                                            className="bg-black/20 border-white/5 h-12 pl-6 font-bold text-white focus-visible:ring-blue-500/50 rounded-xl"
                                        />
                                    </div>
                                </div>

                                <div className="pt-2">
                                    <div className="h-1 w-full bg-white/5 rounded-full overflow-hidden">
                                        <div className="h-full bg-blue-500 w-1/3 group-hover:w-full transition-all duration-1000" />
                                    </div>
                                    <div className="flex justify-between mt-2">
                                        <span className="text-[9px] font-black text-white/20 uppercase">No Limit</span>
                                        <span className="text-[9px] font-black text-white/20 uppercase">Ceiling</span>
                                    </div>
                                </div>
                            </div>

                            {/* Background Ornament */}
                            <div className="absolute -bottom-2 -right-2 text-white/[0.02] font-black text-6xl select-none pointer-events-none group-hover:text-blue-500/[0.05] transition-colors">
                                {asset}
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
