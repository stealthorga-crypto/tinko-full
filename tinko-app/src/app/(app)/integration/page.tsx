"use client";

import { useState } from "react";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Eye, EyeSlash, CheckCircle, Warning } from "@phosphor-icons/react";

export default function IntegrationPage() {
    const [showKey, setShowKey] = useState(false);
    const [isConnected, setIsConnected] = useState(true);

    return (
        <div className="space-y-6 max-w-4xl">
            <div className="sm:flex sm:items-center justify-between">
                <div>
                    <h1 className="text-2xl font-semibold leading-6 text-slate-900">Integration Settings</h1>
                    <p className="mt-2 text-sm text-slate-500">
                        Connect your payment gateways to start recovering failed payments.
                    </p>
                </div>
                <div className="mt-4 sm:ml-16 sm:mt-0 flex items-center gap-2">
                    <span className={`inline-flex items-center gap-x-1.5 rounded-full px-2 py-1 text-xs font-medium ${isConnected ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-600"}`}>
                        <div className={`h-1.5 w-1.5 rounded-full ${isConnected ? "bg-green-500" : "bg-gray-400"}`} />
                        {isConnected ? "Connected" : "Not Connected"}
                    </span>
                </div>
            </div>

            <Card>
                <div className="space-y-6">
                    <div className="flex items-center gap-4 border-b border-slate-100 pb-4">
                        {/* Placeholder for Razorpay Logo - using text/icon if image fails but user surely wants it look real */}
                        <div className="h-10 w-10 bg-blue-600 rounded flex items-center justify-center text-white font-bold">R</div>
                        <div>
                            <h3 className="text-base font-semibold text-slate-900">Razorpay</h3>
                            <p className="text-sm text-slate-500">Read-write access to fetch failed payments.</p>
                        </div>
                    </div>

                    <div className="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6">
                        <div className="sm:col-span-4">
                            <label className="block text-sm font-medium text-slate-700">Key ID</label>
                            <div className="mt-1">
                                <input type="text" className="block w-full rounded-md border-slate-300 shadow-sm focus:border-brand-500 focus:ring-brand-500 sm:text-sm p-2 border font-mono" placeholder="rzp_live_..." defaultValue="rzp_live_XXXXXXXXXXXXXXXX" />
                            </div>
                        </div>

                        <div className="sm:col-span-4">
                            <label className="block text-sm font-medium text-slate-700">Key Secret</label>
                            <div className="mt-1 relative rounded-md shadow-sm">
                                <input
                                    type={showKey ? "text" : "password"}
                                    className="block w-full rounded-md border-slate-300 shadow-sm focus:border-brand-500 focus:ring-brand-500 sm:text-sm p-2 border font-mono pr-10"
                                    placeholder="Enter Key Secret"
                                    defaultValue="your_secret_key_here"
                                />
                                <div className="absolute inset-y-0 right-0 flex items-center pr-3">
                                    <button type="button" onClick={() => setShowKey(!showKey)} className="text-slate-400 hover:text-slate-500">
                                        {showKey ? <EyeSlash className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="flex justify-end pt-2">
                        <Button>Save & Test Connection</Button>
                    </div>
                </div>
            </Card>

            {/* Stripe Placeholder */}
            <Card className="opacity-75 relative overflow-hidden">
                <div className="absolute inset-0 bg-gray-50/50 flex items-center justify-center z-10">
                    <span className="bg-white px-3 py-1 rounded-full shadow-sm text-sm font-medium text-slate-500">Coming Soon</span>
                </div>
                <div className="space-y-6 filter blur-[1px]">
                    <div className="flex items-center gap-4 border-b border-slate-100 pb-4">
                        <div className="h-8 w-8 bg-indigo-600 rounded flex items-center justify-center text-white font-bold">S</div>
                        <div>
                            <h3 className="text-base font-semibold text-slate-900">Stripe</h3>
                            <p className="text-sm text-slate-500">Connect your Stripe account.</p>
                        </div>
                    </div>
                    <div className="grid grid-cols-1 gap-y-6 sm:grid-cols-6">
                        <div className="sm:col-span-4">
                            <label className="block text-sm font-medium text-slate-700">Publishable Key</label>
                            <input type="text" disabled className="mt-1 block w-full rounded-md border-slate-300 p-2 border" />
                        </div>
                    </div>
                </div>
            </Card>
        </div>
    );
}
