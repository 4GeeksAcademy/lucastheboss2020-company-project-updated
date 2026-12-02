"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";
import { useAuth } from "./auth/AuthProvider";
import BackofficeNavigation, { backofficePage } from "../uis/backoffice/BackofficeNavigation";

export default function Navigation() {
  const pathname = usePathname();
  const { isAuthenticated, user, logout } = useAuth();
  const isWorkspace = pathname.startsWith("/uis/backoffice") || pathname.startsWith("/candidates") || pathname.startsWith("/account");
  useEffect(() => { if (isWorkspace) document.title = `${backofficePage(pathname).title} | TrackFlow`; }, [pathname, isWorkspace]);
  if (!isWorkspace || !isAuthenticated) return null;
  return <BackofficeNavigation pathname={pathname} user={user} onLogout={logout} />;
}
