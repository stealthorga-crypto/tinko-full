"use client";

import { Card } from "@/components/ui/Card";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { TrendUp, Warning, CheckCircle } from "@phosphor-icons/react";

const stats = [
    { name: 'Total Recovered Revenue', value: '₹4,99,000', change: '+12%', icon: TrendUp },
    { name: 'Active Failures', value: '23', change: '-5', icon: Warning, positive: true },
    { name: 'Recovery Rate', value: '68%', change: '+4.5%', icon: CheckCircle },
];

const data = [
    { name: 'Jan', value: 4000 },
    { name: 'Feb', value: 3000 },
    { name: 'Mar', value: 2000 },
    { name: 'Apr', value: 2780 },
    { name: 'May', value: 1890 },
    { name: 'Jun', value: 2390 },
    { name: 'Jul', value: 3490 },
];

const activity = [
    { id: 1, customer: "alex@example.com", amount: "₹4,999", status: "Recovered", date: "2 mins ago" },
    { id: 2, customer: "sam@example.com", amount: "₹1,299", status: "Failed", date: "15 mins ago" },
    { id: 3, customer: "lisa@example.com", amount: "₹9,999", status: "Recovered", date: "1 hour ago" },
];

export default function Dashboard() {
    return (
        <div className="space-y-8">
            {/* Stats */}
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
                {stats.map((item) => (
                    <Card key={item.name} className="flex items-center gap-4">
                        <div className="p-3 bg-brand-50 rounded-full">
                            <item.icon className="h-6 w-6 text-brand-600" />
                        </div>
                        <div>
                            <p className="text-sm font-medium text-slate-500">{item.name}</p>
                            <p className="text-2xl font-bold text-brand-500 font-mono">{item.value}</p>
                        </div>
                    </Card>
                ))}
            </div>

            {/* Chart */}
            <Card className="h-[400px]">
                <h3 className="text-lg font-medium text-slate-900 mb-6">Revenue Recovered over Time</h3>
                <ResponsiveContainer width="100%" height="85%">
                    <AreaChart data={data}>
                        <defs>
                            <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#0ea5e9" stopOpacity={0.3} />
                                <stop offset="95%" stopColor="#0ea5e9" stopOpacity={0} />
                            </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                        <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#64748b' }} style={{ fontSize: '12px', fontFamily: 'var(--font-mono)' }} />
                        <YAxis axisLine={false} tickLine={false} tick={{ fill: '#64748b' }} style={{ fontSize: '12px', fontFamily: 'var(--font-mono)' }} />
                        <Tooltip
                            contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                            itemStyle={{ color: '#0f172a' }}
                        />
                        <Area type="monotone" dataKey="value" stroke="#0ea5e9" strokeWidth={2} fillOpacity={1} fill="url(#colorValue)" />
                    </AreaChart>
                </ResponsiveContainer>
            </Card>

            {/* Recent Activity */}
            <div className="space-y-4">
                <h3 className="text-lg font-medium text-slate-900">Recent Activity</h3>
                <Card className="p-0 overflow-hidden" hoverEffect={false}>
                    <div className="overflow-x-auto">
                        <table className="min-w-full divide-y divide-slate-200">
                            <thead className="bg-slate-50">
                                <tr>
                                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Customer</th>
                                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Status</th>
                                    <th scope="col" className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase tracking-wider">Amount</th>
                                    <th scope="col" className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase tracking-wider">Date</th>
                                </tr>
                            </thead>
                            <tbody className="bg-white divide-y divide-slate-200">
                                {activity.map((row) => (
                                    <tr key={row.id}>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-900">{row.customer}</td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm">
                                            <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${row.status === 'Recovered' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                                                }`}>
                                                {row.status}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-500 text-right font-mono">{row.amount}</td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-500 text-right">{row.date}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </Card>
            </div>
        </div>
    );
}
