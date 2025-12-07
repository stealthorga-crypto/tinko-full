"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export default function VerifyRazorpayPage() {
    const router = useRouter();
    const [status, setStatus] = useState<"idle" | "verifying" | "success" | "error">("idle");
    const [errorMsg, setErrorMsg] = useState("");

    const handleVerify = async () => {
        setStatus("verifying");
        try {
            const res = await fetch("/v1/onboarding/razorpay/verify");
            const data = await res.json();

            if (res.ok && data.status === "connected") {
                setStatus("success");
                setTimeout(() => router.push("/dashboard"), 2000);
            } else {
                setStatus("error");
                setErrorMsg(data.detail || "Verification failed");
            }
        } catch (err) {
            setStatus("error");
            setErrorMsg("Network error during verification");
        }
    };

    return (
        <div className="max-w-md mx-auto mt-10 p-6 bg-white rounded-xl shadow-sm border border-slate-200 text-center">
            <div className="w-16 h-16 bg-blue-50 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-4 text-2xl font-bold">
                R
            </div>
            <h1 className="text-2xl font-bold text-slate-900 mb-2">Verify Integration</h1>
            <p className="text-slate-500 mb-8">
                We'll make a test call to Razorpay to ensure your keys are working correctly.
            </p>

            {status === "idle" && (
                <button
                    onClick={handleVerify}
                    className="w-full py-2.5 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 transition"
                >
                    Verify Integration
                </button>
            )}

            {status === "verifying" && (
                <div className="flex flex-col items-center justify-center py-4">
                    <div className="w-8 h-8 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mb-2"></div>
                    <span className="text-sm text-slate-500">Checking keys...</span>
                </div>
            )}

            {status === "success" && (
                <div className="bg-green-50 text-green-700 p-4 rounded-lg border border-green-200">
                    <p className="font-bold">Success!</p>
                    <p className="text-sm">Your Razorpay account is connected.</p>
                </div>
            )}

            {status === "error" && (
                <div className="space-y-4">
                    <div className="bg-red-50 text-red-700 p-4 rounded-lg border border-red-200">
                        <p className="font-bold">Connection Failed</p>
                        <p className="text-sm">{errorMsg}</p>
                    </div>
                    <button
                        onClick={() => router.push("/onboarding/razorpay")}
                        className="text-sm text-slate-500 hover:text-slate-700 underline"
                    >
                        Go back and check keys
                    </button>
                </div>
            )}
        </div>
    );
}
