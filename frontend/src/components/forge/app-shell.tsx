import { Link, useRouterState } from "@tanstack/react-router";
import { Menu } from "lucide-react";
import { useState } from "react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { useForge } from "@/context/forge-context";
import { APP_VERSION } from "@/lib/forge/backend";

import { NAV_ITEMS } from "./nav";
import { StatusDot, StatusPill, backendTone, socketTone } from "./status";

function Logo() {
  return (
    <div className="flex items-center gap-2.5">
      <svg viewBox="0 0 32 32" className="size-8 shrink-0" aria-hidden>
        <g className="stroke-primary" strokeWidth="2" strokeLinecap="round">
          <path d="M12 4v4M20 4v4M12 24v4M20 24v4M4 12h4M4 20h4M24 12h4M24 20h4" />
        </g>
        <rect
          x="8"
          y="8"
          width="16"
          height="16"
          rx="3"
          fill="none"
          strokeWidth="2"
          className="stroke-primary"
        />
        <rect x="13" y="13" width="6" height="6" rx="1" className="fill-violet" />
      </svg>
      <div className="leading-tight">
        <p className="text-base font-semibold tracking-tight text-foreground">
          Forge<span className="text-primary">AI</span>
        </p>
        <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-muted-foreground">
          Engineering lab
        </p>
      </div>
    </div>
  );
}

function SidebarBody({ onNavigate }: { onNavigate?: () => void }) {
  const { backendStatus, baseUrl } = useForge();
  const backend = backendTone(backendStatus);
  return (
    <div className="flex h-full flex-col">
      <div className="border-b border-border px-4 py-4">
        <Logo />
      </div>
      <nav aria-label="Workspaces" className="flex-1 space-y-0.5 overflow-y-auto p-2">
        {NAV_ITEMS.map((item) => (
          <Link
            key={item.to}
            to={item.to}
            {...(onNavigate ? { onClick: onNavigate } : {})}
            activeOptions={{ exact: item.to === "/" }}
            className="group relative flex items-center gap-3 rounded-md px-3 py-2 text-sm text-muted-foreground transition-colors hover:bg-elevated hover:text-foreground data-[status=active]:bg-elevated data-[status=active]:text-foreground"
          >
            <span className="absolute inset-y-1.5 left-0 w-0.5 rounded-full bg-primary opacity-0 transition-opacity group-data-[status=active]:opacity-100" />
            <item.icon className="size-4 shrink-0 group-data-[status=active]:text-primary" />
            <span className="truncate">{item.label}</span>
          </Link>
        ))}
      </nav>
      <div className="space-y-2 border-t border-border p-4">
        <div className="flex items-center gap-2 text-xs">
          <StatusDot tone={backend.tone} />
          <span className="text-muted-foreground">Backend</span>
          <span className="ml-auto font-mono text-foreground">{backend.label}</span>
        </div>
        <p className="truncate font-mono text-[11px] text-muted-foreground" title={baseUrl}>
          {baseUrl}
        </p>
        <p className="font-mono text-[11px] text-muted-foreground/70">
          v{APP_VERSION} · foundation
        </p>
      </div>
    </div>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = useRouterState({ select: (state) => state.location.pathname });
  const { backendStatus, cpuSocketStatus } = useForge();
  const [menuOpen, setMenuOpen] = useState(false);
  const current =
    NAV_ITEMS.find((item) => (item.to === "/" ? pathname === "/" : pathname.startsWith(item.to))) ??
    null;
  const backend = backendTone(backendStatus);
  const cpu = socketTone(cpuSocketStatus);

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      <aside className="sticky top-0 hidden h-screen w-60 shrink-0 border-r border-border bg-sidebar lg:block">
        <SidebarBody />
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 flex h-14 items-center gap-3 border-b border-border bg-background/90 px-4 backdrop-blur-sm lg:px-6">
          <Sheet open={menuOpen} onOpenChange={setMenuOpen}>
            <SheetTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                className="lg:hidden"
                aria-label="Open navigation"
              >
                <Menu className="size-5" />
              </Button>
            </SheetTrigger>
            <SheetContent side="left" className="w-64 border-border bg-sidebar p-0">
              <SheetTitle className="sr-only">ForgeAI navigation</SheetTitle>
              <SheetDescription className="sr-only">Choose a workspace</SheetDescription>
              <SidebarBody onNavigate={() => setMenuOpen(false)} />
            </SheetContent>
          </Sheet>
          <div className="min-w-0 flex-1">
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-muted-foreground">
              Workspace
            </p>
            <p className="truncate text-sm font-semibold">{current?.label ?? "Not found"}</p>
          </div>
          <div className="flex shrink-0 items-center gap-2">
            <StatusPill name="Backend" tone={backend.tone} label={backend.label} />
            <span className="hidden sm:inline-flex">
              <StatusPill name="CPU link" tone={cpu.tone} label={cpu.label} />
            </span>
          </div>
        </header>
        <main className="flex-1 p-4 lg:p-6">{children}</main>
      </div>
    </div>
  );
}
