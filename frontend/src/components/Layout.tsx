import { NavLink, Outlet } from "react-router-dom";
import { FlaskConical, FileText, KeyRound, MessageSquare } from "lucide-react";
import { cn } from "@/lib/utils";

const nav = [
  { to: "/", icon: MessageSquare, label: "Query" },
  { to: "/papers", icon: FileText, label: "Papers" },
  { to: "/keys", icon: KeyRound, label: "API Keys" },
];

export default function Layout() {
  return (
    <div className="flex h-screen bg-background">
      <aside className="w-56 border-r flex flex-col">
        <div className="flex items-center gap-2 px-6 py-5 border-b">
          <FlaskConical className="h-5 w-5 text-primary" />
          <span className="font-semibold text-sm tracking-tight">
            ScienceRAG
          </span>
        </div>
        <nav className="flex-1 px-3 py-4 space-y-1">
          {nav.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors",
                  isActive
                    ? "bg-secondary font-medium text-foreground"
                    : "text-muted-foreground hover:bg-secondary/50 hover:text-foreground"
                )
              }
            >
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="px-6 py-4 border-t">
          <p className="text-xs text-muted-foreground">
            Raman Spectroscopy RAG
          </p>
        </div>
      </aside>
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}
