"use client";

import { useState, useEffect, Suspense } from "react";
import { GlassContainer } from "@/components/ui/GlassContainer";
import { FormInput } from "@/components/ui/FormInput";
import { Button } from "@/components/ui/Button";
import { getApiUrl } from "@/lib/api";
import toast from "react-hot-toast";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

function ResetPasswordContent() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const emailParam = searchParams.get("email") || "";
    const justSent = searchParams.get("sent") === "1";

    const [formData, setFormData] = useState({
        email: emailParam,
        username: "",
        otp: "",
        password: "",
        confirmPassword: "",
    });
    const [isLoading, setIsLoading] = useState(false);
    const [isResending, setIsResending] = useState(false);
    const [cooldown, setCooldown] = useState(justSent ? 60 : 0);

    useEffect(() => {
        if (emailParam) {
            setFormData((prev) => ({ ...prev, email: emailParam }));
        }
    }, [emailParam]);

    useEffect(() => {
        if (cooldown <= 0) return;
        const timer = setInterval(() => {
            setCooldown((prev) => (prev > 0 ? prev - 1 : 0));
        }, 1000);
        return () => clearInterval(timer);
    }, [cooldown]);

    const handleResendOtp = async () => {
        const normalizedEmail = formData.email.trim().toLowerCase();
        if (!normalizedEmail || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedEmail)) {
            toast.error("Please enter a valid email address first");
            return;
        }
        if (cooldown > 0) return;

        setIsResending(true);
        try {
            const res = await fetch(getApiUrl("/forgot-password"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email: normalizedEmail }),
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.detail || "Failed to resend OTP");
            }
            setCooldown(data.cooldown_seconds || 60);
            toast.success(data.message || "If registered, a new OTP has been sent.");
        } catch (error: unknown) {
            const message = error instanceof Error ? error.message : "Unknown error";
            toast.error(message);
        } finally {
            setIsResending(false);
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        const normalizedEmail = formData.email.trim().toLowerCase();
        if (!normalizedEmail || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedEmail)) {
            toast.error("Please enter a valid email address");
            return;
        }

        if (!/^\d{6}$/.test(formData.otp.trim())) {
            toast.error("Please enter the 6-digit OTP sent to your email");
            return;
        }

        if (formData.password !== formData.confirmPassword) {
            toast.error("Passwords do not match");
            return;
        }

        if (formData.password.length < 6) {
            toast.error("Password must be at least 6 characters");
            return;
        }

        setIsLoading(true);
        try {
            const res = await fetch(getApiUrl("/reset-password"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email: normalizedEmail,
                    otp: formData.otp.trim(),
                    new_password: formData.password,
                    username: formData.username.trim() || undefined,
                }),
            });

            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.detail || "Failed to reset password");
            }

            toast.success(data.message || "Password updated successfully!");
            router.push("/login");
        } catch (error: unknown) {
            const message = error instanceof Error ? error.message : "Unknown error";
            toast.error(message);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <main
            style={{
                minHeight: "calc(100vh - 64px)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                padding: "24px",
            }}
        >
            <GlassContainer
                style={{ maxWidth: "450px", width: "100%", padding: "40px" }}
            >
                <div style={{ textAlign: "center", marginBottom: "2rem" }}>
                    <h1
                        style={{
                            fontSize: "1.75rem",
                            marginBottom: "0.5rem",
                            fontWeight: 700,
                        }}
                    >
                        Reset Password
                    </h1>
                    <p style={{ color: "var(--md-sys-color-secondary)" }}>
                        Enter the 6-digit OTP sent to your email and set a new password
                    </p>
                </div>

                <form
                    onSubmit={handleSubmit}
                    style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}
                >
                    <FormInput
                        label="Email Address"
                        type="email"
                        placeholder="Enter your registered email"
                        value={formData.email}
                        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                        required
                    />

                    <FormInput
                        label="Username (optional — leave blank to update all accounts with this email)"
                        type="text"
                        placeholder="e.g. omkhapekar"
                        value={formData.username}
                        onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                    />

                    <div>
                        <FormInput
                            label="6-Digit OTP"
                            type="text"
                            inputMode="numeric"
                            maxLength={6}
                            placeholder="123456"
                            value={formData.otp}
                            onChange={(e) =>
                                setFormData({
                                    ...formData,
                                    otp: e.target.value.replace(/\D/g, "").slice(0, 6),
                                })
                            }
                            required
                            style={{ letterSpacing: "0.35em", fontWeight: 700 }}
                        />
                        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "0.35rem", fontSize: "0.8rem" }}>
                            <span style={{ color: "var(--md-sys-color-secondary)" }}>
                                Expires in 10 minutes
                            </span>
                            <button
                                type="button"
                                onClick={handleResendOtp}
                                disabled={cooldown > 0 || isResending}
                                style={{
                                    background: "none",
                                    border: "none",
                                    color: cooldown > 0 ? "var(--md-sys-color-secondary)" : "var(--md-sys-color-primary)",
                                    cursor: cooldown > 0 ? "default" : "pointer",
                                    fontWeight: 600,
                                    fontSize: "0.8rem",
                                    padding: 0,
                                }}
                            >
                                {isResending
                                    ? "Sending..."
                                    : cooldown > 0
                                        ? `Resend in ${cooldown}s`
                                        : "Resend OTP"}
                            </button>
                        </div>
                    </div>

                    <FormInput
                        label="New Password"
                        type="password"
                        placeholder="Enter new password"
                        value={formData.password}
                        onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                        required
                        minLength={6}
                    />

                    <FormInput
                        label="Confirm Password"
                        type="password"
                        placeholder="Confirm new password"
                        value={formData.confirmPassword}
                        onChange={(e) => setFormData({ ...formData, confirmPassword: e.target.value })}
                        required
                        minLength={6}
                    />

                    <Button
                        variant="filled"
                        type="submit"
                        disabled={isLoading}
                        style={{ height: "48px", fontSize: "1rem", marginTop: "0.5rem" }}
                    >
                        {isLoading ? "Updating..." : "Verify OTP & Update Password"}
                    </Button>

                    <div style={{ textAlign: "center", marginTop: "0.5rem" }}>
                        <Link
                            href="/login"
                            style={{
                                color: "var(--md-sys-color-primary)",
                                textDecoration: "none",
                                fontSize: "0.875rem",
                            }}
                        >
                            Back to Login
                        </Link>
                    </div>
                </form>
            </GlassContainer>
        </main>
    );
}

export default function ResetPasswordPage() {
    return (
        <Suspense fallback={<div style={{ minHeight: "calc(100vh - 64px)", display: "flex", alignItems: "center", justifyContent: "center" }}>Loading...</div>}>
            <ResetPasswordContent />
        </Suspense>
    );
}
