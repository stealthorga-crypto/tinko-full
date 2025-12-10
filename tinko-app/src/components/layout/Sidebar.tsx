"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { House, ArrowsLeftRight, Plugs, Gear } from "@phosphor-icons/react";
import { cn } from "@/lib/utils";

const navigation = [
    { name: "Dashboard", href: "/dashboard", icon: House },
    { name: "Transactions", href: "/transactions", icon: ArrowsLeftRight },
    { name: "Integration", href: "/integration", icon: Plugs },
    { name: "Settings", href: "/settings", icon: Gear },
];

export function Sidebar({ className }: { className?: string }) {
    const pathname = usePathname();

    return (
        <div className={cn("flex grow flex-col gap-y-5 overflow-y-auto border-r border-slate-200 bg-white px-6 pb-4", className)}>
            <div className="flex h-16 shrink-0 items-center justify-center border-b border-slate-100">
                <h1 className="text-2xl font-bold tracking-tight text-slate-900">
                    Tinko<span className="text-brand-500">.</span>
                </h1>
            </div>
            <nav className="flex flex-1 flex-col">
                <ul role="list" className="flex flex-1 flex-col gap-y-7">
                    <li>
                        <ul role="list" className="-mx-2 space-y-1">
                            {navigation.map((item) => {
                                const isActive = pathname.startsWith(item.href);
                                return (
                                    <li key={item.name}>
                                        <Link
                                            href={item.href}
                                            className={cn(
                                                isActive
                                                    ? "bg-brand-50 text-brand-600"
                                                    : "text-slate-700 hover:bg-slate-50 hover:text-brand-600",
                                                "group flex gap-x-3 rounded-md p-2 text-sm font-semibold leading-6 transition-colors"
                                            )}
                                        >
                                            <item.icon
                                                className={cn(
                                                    isActive ? "text-brand-600" : "text-slate-400 group-hover:text-brand-600",
                                                    "h-5 w-5 shrink-0"
                                                )}
                                                weight={isActive ? "fill" : "regular"}
                                                aria-hidden="true"
                                            />
                                            {item.name}
                                        </Link>
                                    </li>
                                );
                            })}
                        </ul>
                    </li>
                </ul>
            </nav>
        </div>
    );
}
