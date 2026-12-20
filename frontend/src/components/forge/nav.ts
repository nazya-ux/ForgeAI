import {
  Activity,
  Cpu,
  FlaskConical,
  FolderKanban,
  LayoutDashboard,
  ScanEye,
  Settings,
} from "lucide-react";

export const NAV_ITEMS = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/machine-room", label: "Machine Room", icon: Cpu },
  { to: "/vision-lab", label: "Vision Lab", icon: ScanEye },
  { to: "/experiments", label: "Experiments", icon: FlaskConical },
  { to: "/events", label: "Event Monitor", icon: Activity },
  { to: "/projects", label: "Projects", icon: FolderKanban },
  { to: "/settings", label: "Settings", icon: Settings },
] as const;
