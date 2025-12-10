"use client";

import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { User, Buildings, Lock } from "@phosphor-icons/react";

export default function SettingsPage() {
    return (
        <div className="lg:grid lg:grid-cols-12 lg:gap-x-10">
            <aside className="py-6 lg:col-span-3">
                <nav className="space-y-1">
                    <a href="#" className="group flex items-center border-l-4 border-brand-500 bg-brand-50 px-3 py-2 text-sm font-medium text-brand-700 hover:bg-brand-50 hover:text-brand-700">
                        <Buildings className="mr-3 h-6 w-6 shrink-0" />
                        <span className="truncate">General</span>
                    </a>
                    <a href="#" className="group flex items-center border-l-4 border-transparent px-3 py-2 text-sm font-medium text-slate-900 hover:bg-slate-50 hover:text-slate-900">
                        <User className="mr-3 h-6 w-6 shrink-0 text-slate-400 group-hover:text-slate-500" />
                        <span className="truncate">Team members</span>
                    </a>
                    <a href="#" className="group flex items-center border-l-4 border-transparent px-3 py-2 text-sm font-medium text-slate-900 hover:bg-slate-50 hover:text-slate-900">
                        <Lock className="mr-3 h-6 w-6 shrink-0 text-slate-400 group-hover:text-slate-500" />
                        <span className="truncate">API Keys</span>
                    </a>
                </nav>
            </aside>

            <div className="space-y-6 sm:px-6 lg:col-span-9 lg:px-0">
                {/* Merchant Profile */}
                <Card>
                    <div className="space-y-6">
                        <div>
                            <h2 className="text-lg font-medium leading-6 text-slate-900">Merchant Profile</h2>
                            <p className="mt-1 text-sm text-slate-500">This information will be displayed to your customers.</p>
                        </div>
                        <div className="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6">
                            <div className="sm:col-span-3">
                                <label className="block text-sm font-medium text-slate-700">Merchant Name</label>
                                <div className="mt-1">
                                    <input type="text" className="block w-full rounded-md border-slate-300 shadow-sm focus:border-brand-500 focus:ring-brand-500 sm:text-sm p-2 border" defaultValue="Blocks and Loops" />
                                </div>
                            </div>

                            <div className="sm:col-span-3">
                                <label className="block text-sm font-medium text-slate-700">Support Email</label>
                                <div className="mt-1">
                                    <input type="email" className="block w-full rounded-md border-slate-300 shadow-sm focus:border-brand-500 focus:ring-brand-500 sm:text-sm p-2 border" defaultValue="support@tinko.in" />
                                </div>
                            </div>

                            <div className="sm:col-span-6">
                                <label className="block text-sm font-medium text-slate-700">Brand Color</label>
                                <div className="mt-1 flex items-center gap-3">
                                    <input type="color" className="h-10 w-20 p-1 border border-slate-300 rounded-md cursor-pointer" defaultValue="#0ea5e9" />
                                    <span className="text-sm text-slate-500">Pick the primary color for your recovery emails.</span>
                                </div>
                            </div>
                        </div>
                        <div className="flex justify-end pt-4 border-t border-slate-100">
                            <Button>Save Changes</Button>
                        </div>
                    </div>
                </Card>

                {/* Personal Details */}
                <Card>
                    <div className="space-y-6">
                        <div>
                            <h2 className="text-lg font-medium leading-6 text-slate-900">Personal Details</h2>
                            <p className="mt-1 text-sm text-slate-500 flex items-center gap-2">
                                Managed by Auth0 <Lock className="h-3 w-3" />
                            </p>
                        </div>
                        <div className="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6">
                            <div className="sm:col-span-3">
                                <label className="block text-sm font-medium text-slate-700">Name</label>
                                <input type="text" disabled className="mt-1 block w-full rounded-md border-slate-200 bg-slate-50 text-slate-500 shadow-sm sm:text-sm p-2 border cursor-not-allowed" value="John Doe" />
                            </div>
                            <div className="sm:col-span-3">
                                <label className="block text-sm font-medium text-slate-700">Email</label>
                                <input type="email" disabled className="mt-1 block w-full rounded-md border-slate-200 bg-slate-50 text-slate-500 shadow-sm sm:text-sm p-2 border cursor-not-allowed" value="john@blocksloops.com" />
                            </div>
                        </div>
                    </div>
                </Card>

                {/* Danger Zone */}
                <Card className="border-red-200 bg-red-50/10">
                    <div className="flex items-center justify-between">
                        <div>
                            <h3 className="text-base font-semibold leading-6 text-200 text-red-600">Delete Account</h3>
                            <p className="mt-1 max-w-2xl text-sm text-red-500">Once you delete your account, there is no going back. Please be certain.</p>
                        </div>
                        <Button variant="danger">Delete Account</Button>
                    </div>
                </Card>
            </div>
        </div>
    );
}
