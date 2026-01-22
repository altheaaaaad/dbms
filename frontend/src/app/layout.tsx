import React from "react";
import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "PUP Registrar RRDMS",
  description: "Registrar Records and Document Management System",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="app-shell">
        <div className="container">{children}</div>
      </body>
    </html>
  );
}
