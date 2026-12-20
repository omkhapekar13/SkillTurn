"use client";

import { useState } from "react";
import { GlassContainer } from "@/components/ui/GlassContainer";
import { FormInput } from "@/components/ui/FormInput";
import { Button } from "@/components/ui/Button";
import { getApiUrl } from "@/lib/api";
import toast from "react-hot-toast";
import Link from "next/link";
import { useRouter } from "next/navigation";

export default function ForgotPasswordPage() {
    const router = useRouter();
    const [email, setEmail] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        const normalizedEmail = email.trim().toLowerCase();

        if (!normalizedEmail || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedEmail)) {
            toast.error("Please enter a valid email address");
            return;
        }

        setIsLoading(true);
        try {
            const res = await fetch(getApiUrl("/forgot-password"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email: normalizedEmail }),
            });

            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.detail || "Failed to send OTP");
            }

            toast.success(data.message || "If that email is registered, a 6-digit OTP has been sent.");
            router.push(`/reset-password?email=${encodeURIComponent(normalizedEmail)}&sent=1`);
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
                        Forgot Password?
                    </h1>
                    <p style={{ color: "var(--md-sys-color-secondary)" }}>
                        Enter your registered email to receive a 6-digit OTP
                    </p>
                </div>

                <form
                    onSubmit={handleSubmit}
                    style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}
                >
                    <FormInput
                        label="Email Address"
                        type="email"
                        placeholder="Enter your email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />

                    <Button
                        variant="filled"
                        type="submit"
                        disabled={isLoading}
                        style={{ height: "48px", fontSize: "1rem", marginTop: "0.5rem" }}
                    >
                        {isLoading ? "Sending OTP..." : "Send OTP"}
                    </Button>

                    <div style={{ textAlign: "center", marginTop: "1rem" }}>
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
