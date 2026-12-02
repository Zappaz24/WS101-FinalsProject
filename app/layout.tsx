import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "WS101 · Library CRUD",
  description: "Next.js + n8n webhooks + Supabase — full CRUD demo",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
