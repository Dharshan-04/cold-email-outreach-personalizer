import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Cold Outreach Personaliser",
  description: "Generate evidence-led cold outreach drafts",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
