import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Mini Book Study · Library CRUD",
  description: "Next.js + n8n webhooks + Supabase — full CRUD library demo",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
