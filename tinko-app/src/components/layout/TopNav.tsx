"use client";

import { List } from "@phosphor-icons/react";

interface TopNavProps {
    onMobileMenuOpen: () => void;
}

export function TopNav({ onMobileMenuOpen }: TopNavProps) {
    return (
        <div className="sticky top-0 z-40 flex h-16 shrink-0 items-center gap-x-4 border-b border-slate-200 bg-white/80 backdrop-blur-md px-4 shadow-sm sm:gap-x-6 sm:px-6 lg:px-8 lg:hidden">
            <button
                type="button"
                className="-m-2.5 p-2.5 text-slate-700 lg:hidden"
                onClick={onMobileMenuOpen}
            >
                <span className="sr-only">Open sidebar</span>
                <List className="h-6 w-6" aria-hidden="true" />
            </button>

            <div className="flex flex-1 justify-between items-center lg:hidden">
                <span className="font-bold text-lg text-slate-900">Tinko</span>
                <div className="h-8 w-8 rounded-full bg-brand-100 flex items-center justify-center text-brand-700 font-bold border border-brand-200">
                    JD
                </div>
            </div>
        </div>
    );
}

export function DesktopHeader() {
    return (
        <div className="sticky top-0 z-40 hidden lg:flex h-16 shrink-0 items-center justify-end gap-x-4 border-b border-slate-200 bg-white/80 backdrop-blur-md px-4 shadow-sm sm:gap-x-6 sm:px-6 lg:px-8">
            <div className="flex items-center gap-x-4 lg:gap-x-6">
                <ProfileMenu />
            </div>
        </div>
    )
}

import { Menu, Transition } from '@headlessui/react'
import { Fragment } from 'react'
import { CaretDown, User, Gear, Receipt, Lifebuoy, Sparkle, PaperPlaneRight, SignOut } from "@phosphor-icons/react";

function ProfileMenu() {
    return (
        <Menu as="div" className="relative ml-3">
            <div>
                <Menu.Button className="flex max-w-xs items-center gap-2 rounded-full bg-white text-sm focus:outline-none lg:rounded-md lg:p-2 lg:hover:bg-gray-50">
                    <span className="sr-only">Open user menu</span>
                    <div className="h-8 w-8 rounded-full bg-tinko-blue/10 flex items-center justify-center text-tinko-blue font-bold border border-tinko-blue/20">
                        JD
                    </div>
                    <span className="hidden ml-2 text-sm font-semibold leading-6 text-slate-900 lg:block">John Doe</span>
                    <CaretDown className="ml-1 h-4 w-4 text-slate-400" aria-hidden="true" />
                </Menu.Button>
            </div>
            <Transition
                as={Fragment}
                enter="transition ease-out duration-100"
                enterFrom="transform opacity-0 scale-95"
                enterTo="transform opacity-100 scale-100"
                leave="transition ease-in duration-75"
                leaveFrom="transform opacity-100 scale-100"
                leaveTo="transform opacity-0 scale-95"
            >
                <Menu.Items className="absolute right-0 z-10 mt-2 w-72 origin-top-right divide-y divide-gray-100 rounded-xl bg-white shadow-lg ring-1 ring-black ring-opacity-5 focus:outline-none">
                    {/* 1. HEADER (Identity) */}
                    <div className="px-5 py-4 bg-slate-50/50 rounded-t-xl border-b border-slate-100">
                        <div className="flex items-center gap-4">
                            <div className="h-10 w-10 flex-shrink-0 rounded-full bg-white flex items-center justify-center text-tinko-blue font-bold text-sm border border-slate-200 shadow-sm">
                                JD
                            </div>
                            <div className="min-w-0 flex-1">
                                <p className="truncate text-sm font-bold text-slate-900">John Doe</p>
                                <p className="truncate text-xs text-slate-500">john@example.com</p>
                                <span className="inline-flex items-center gap-1 mt-1.5 px-2 py-0.5 rounded-full bg-blue-50 text-blue-600 text-[10px] font-bold uppercase tracking-wide border border-blue-100">
                                    Pro Member
                                </span>
                            </div>
                        </div>
                    </div>

                    {/* 2. ACCOUNT MANAGEMENT */}
                    <div className="p-1">
                        <Menu.Item>
                            {({ active }: { active: boolean }) => (
                                <a
                                    href="#"
                                    className={`${active ? 'bg-slate-50 text-slate-900' : 'text-slate-700'
                                        } group flex w-full items-center rounded-lg px-3 py-2.5 text-sm font-medium`}
                                >
                                    <User className="mr-3 h-5 w-5 text-slate-400 group-hover:text-tinko-blue" />
                                    My Profile
                                </a>
                            )}
                        </Menu.Item>
                        <Menu.Item>
                            {({ active }: { active: boolean }) => (
                                <a
                                    href="#"
                                    className={`${active ? 'bg-slate-50 text-slate-900' : 'text-slate-700'
                                        } group flex w-full items-center rounded-lg px-3 py-2.5 text-sm font-medium`}
                                >
                                    <Gear className="mr-3 h-5 w-5 text-slate-400 group-hover:text-tinko-blue" />
                                    Account Settings
                                </a>
                            )}
                        </Menu.Item>
                        <Menu.Item>
                            {({ active }: { active: boolean }) => (
                                <a
                                    href="#"
                                    className={`${active ? 'bg-slate-50 text-slate-900' : 'text-slate-700'
                                        } group flex w-full items-center rounded-lg px-3 py-2.5 text-sm font-medium`}
                                >
                                    <Receipt className="mr-3 h-5 w-5 text-slate-400 group-hover:text-tinko-blue" />
                                    Billing & Subscription
                                </a>
                            )}
                        </Menu.Item>
                    </div>

                    {/* 3. SUPPORT & RESOURCES */}
                    <div className="p-1">
                        <Menu.Item>
                            {({ active }: { active: boolean }) => (
                                <a
                                    href="#"
                                    className={`${active ? 'bg-slate-50 text-slate-900' : 'text-slate-700'
                                        } group flex w-full items-center rounded-lg px-3 py-2.5 text-sm font-medium`}
                                >
                                    <Lifebuoy className="mr-3 h-5 w-5 text-slate-400 group-hover:text-tinko-blue" />
                                    Help Center
                                </a>
                            )}
                        </Menu.Item>
                        <Menu.Item>
                            {({ active }: { active: boolean }) => (
                                <a
                                    href="#"
                                    className={`${active ? 'bg-slate-50 text-slate-900' : 'text-slate-700'
                                        } group flex w-full items-center rounded-lg px-3 py-2.5 text-sm font-medium`}
                                >
                                    <Sparkle className="mr-3 h-5 w-5 text-slate-400 group-hover:text-tinko-blue" />
                                    Product Updates
                                </a>
                            )}
                        </Menu.Item>
                        <Menu.Item>
                            {({ active }: { active: boolean }) => (
                                <a
                                    href="#"
                                    className={`${active ? 'bg-slate-50 text-slate-900' : 'text-slate-700'
                                        } group flex w-full items-center rounded-lg px-3 py-2.5 text-sm font-medium`}
                                >
                                    <PaperPlaneRight className="mr-3 h-5 w-5 text-slate-400 group-hover:text-tinko-blue" />
                                    Send Feedback
                                </a>
                            )}
                        </Menu.Item>
                    </div>

                    {/* 4. FOOTER */}
                    <div className="p-1">
                        <Menu.Item>
                            {({ active }: { active: boolean }) => (
                                <button
                                    className={`${active ? 'bg-red-50 text-red-700' : 'text-red-600'
                                        } group flex w-full items-center rounded-lg px-3 py-2.5 text-sm font-bold`}
                                >
                                    <SignOut className="mr-3 h-5 w-5 group-hover:scale-110 transition-transform" />
                                    Sign Out
                                </button>
                            )}
                        </Menu.Item>
                    </div>
                </Menu.Items>
            </Transition>
        </Menu>
    )
}
