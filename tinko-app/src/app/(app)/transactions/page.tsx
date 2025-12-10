"use client";

import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";

const transactions = [
    { id: 1, date: "2023-10-25 14:30", customer: "l***@gmail.com", amount: "₹4,999", error: "gateway_timeout", status: "Recovered" },
    { id: 2, date: "2023-10-25 14:15", customer: "m***@yahoo.com", amount: "₹1,299", error: "insufficient_funds", status: "Failed" },
    { id: 3, date: "2023-10-25 13:45", customer: "j***@outlook.com", amount: "₹999", error: "authentication_failed", status: "Pending" },
    { id: 4, date: "2023-10-25 12:00", customer: "k***@gmail.com", amount: "₹2,499", error: "network_error", status: "Recovered" },
    { id: 5, date: "2023-10-25 11:20", customer: "s***@gmail.com", amount: "₹5,000", error: "card_declined", status: "Failed" },
];

export default function TransactionsPage() {
    return (
        <div className="space-y-6">
            <div className="sm:flex sm:items-center">
                <div className="sm:flex-auto">
                    <h1 className="text-2xl font-semibold leading-6 text-slate-900">Transactions</h1>
                    <p className="mt-2 text-sm text-slate-500">
                        A list of all failed payments and their recovery status.
                    </p>
                </div>
            </div>

            <Card className="p-0 overflow-hidden" hoverEffect={false}>
                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-slate-200">
                        <thead className="bg-slate-50">
                            <tr>
                                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Date</th>
                                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Customer</th>
                                <th scope="col" className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase tracking-wider">Amount</th>
                                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Gateway Error</th>
                                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Recovery Status</th>
                                <th scope="col" className="relative px-6 py-3">
                                    <span className="sr-only">Actions</span>
                                </th>
                            </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-slate-200">
                            {transactions.map((txn) => (
                                <tr key={txn.id}>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-500">{txn.date}</td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-900">{txn.customer}</td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-500 text-right font-mono">{txn.amount}</td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-500">
                                        <span className="inline-flex items-center rounded-md bg-slate-50 px-2 py-1 text-xs font-medium text-slate-600 ring-1 ring-inset ring-slate-500/10 font-mono">
                                            {txn.error}
                                        </span>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                                        <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${txn.status === 'Recovered' ? 'bg-green-100 text-green-800' :
                                                txn.status === 'Pending' ? 'bg-yellow-100 text-yellow-800' :
                                                    'bg-red-100 text-red-800'
                                            }`}>
                                            {txn.status === 'Recovered' || txn.status === 'Active' ? (
                                                <span className="mr-1.5 h-1.5 w-1.5 rounded-full bg-current" aria-hidden="true" />
                                            ) : null}
                                            {txn.status}
                                        </span>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                                        {txn.status !== 'Recovered' && (
                                            <Button size="sm" variant="secondary">Resend Link</Button>
                                        )}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </Card>
        </div>
    );
}
