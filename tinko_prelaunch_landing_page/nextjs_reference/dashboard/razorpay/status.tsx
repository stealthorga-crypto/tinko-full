"use client";

import { useState, useEffect } from "react";

export default function RazorpayStatus() {
    const [status, setStatus] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // Mock fetch status
        // In real app: fetch("/v1/gateways/razorpay/status")
        setTimeout(() => {
            setStatus({
                connected: true,
                last_synced: new Date().toISOString(),
                payments_synced: 142,
                webhook_health: "healthy"
            });
            setLoading(false);
        }, 1000);
    }, []);

    if (loading) return <div className="p-4 text-slate-500">Loading status...</div>;

    if (!status?.connected) {
        return (
            <div className="p-6 bg-white rounded-xl border border-slate-200 text-center">
                <p className="text-slate-500 mb-4">Razorpay is not connected.</p>
                <a href="/onboarding/razorpay" className="text-blue-600 font-semibold hover:underline">
                    Connect Now
                </a>
            </div>
        );
    }

    return (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
            <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-blue-50 text-blue-600 rounded-lg flex items-center justify-center font-bold">R</div>
                    <div>
                        <h2 className="text-lg font-bold text-slate-900">Razorpay</h2>
                        <p className="text-xs text-slate-500">Manual Integration</p>
                    </div>
                </div>
                <span className="px-3 py-1 bg-green-50 text-green-700 text-xs font-bold rounded-full border border-green-100 flex items-center gap-1">
                    <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
                    Live
                </span>
            </div>

            <div className="grid grid-cols-2 gap-4 mb-6">
                <div className="p-4 bg-slate-50 rounded-lg">
                    <p className="text-xs text-slate-500 uppercase font-bold mb-1">Last Synced Event</p>
                    <p className="text-sm font-mono text-slate-800">
                        {new Date(status.last_synced).toLocaleString()}
                    </p>
                </div>
                <div className="p-4 bg-slate-50 rounded-lg">
                    <p className="text-xs text-slate-500 uppercase font-bold mb-1">Payments Processed</p>
                    <p className="text-sm font-mono text-slate-800">{status.payments_synced}</p>
                </div>
            </div>

            <div className="flex justify-end">
                <button className="text-sm text-slate-500 hover:text-red-600 transition">
                    Reconnect / Rotate Keys
                </button>
            </div>
        </div>
    );
}
