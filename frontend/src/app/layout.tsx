import type { Metadata } from "next";
import { Geist_Mono } from "next/font/google";
import "./globals.css";

const mono = Geist_Mono({
  variable: "--font-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Awatcher - 量化终端",
  description: "轻量级股票/ETF量化查询终端",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN" className={`${mono.variable} dark`}>
      <body className="min-h-screen bg-[#0d1117] text-[#c9d1d9] font-mono antialiased">
        {children}
      </body>
    </html>
  );
}
