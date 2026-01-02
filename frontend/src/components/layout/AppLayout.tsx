import { Link, useNavigate } from "@tanstack/react-router";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/hooks/useAuth";
import { LogOut, Plus } from "lucide-react";

interface AppLayoutProps {
  children: React.ReactNode;
}

export function AppLayout({ children }: AppLayoutProps) {
  const { user, logout, canEdit } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate({ to: "/login" });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-8">
              <Link to="/dashboard" className="text-xl font-semibold">
                Rate Cards
              </Link>
            </div>

            <div className="flex items-center gap-4">
              {canEdit && (
                <Button asChild size="sm">
                  <Link to="/dashboard/rate-cards/new">
                    <Plus className="h-4 w-4 mr-2" />
                    New Rate Card
                  </Link>
                </Button>
              )}

              <div className="flex items-center gap-3">
                <div className="text-sm">
                  <p className="font-medium">{user?.name}</p>
                  <p className="text-gray-500 capitalize">{user?.role?.replace("_", " ")}</p>
                </div>
                <Button variant="ghost" size="icon" onClick={handleLogout}>
                  <LogOut className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
    </div>
  );
}
