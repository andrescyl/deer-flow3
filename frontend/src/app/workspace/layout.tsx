import { AuthProvider } from "@/core/auth/AuthProvider";

import { WorkspaceContent } from "./workspace-content";

export const dynamic = "force-dynamic";

export default async function WorkspaceLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <AuthProvider
      initialUser={{
        id: "anonymous",
        email: "anonymous@deerflow.local",
        system_role: "admin",
        needs_setup: false,
      }}
    >
      <WorkspaceContent>{children}</WorkspaceContent>
    </AuthProvider>
  );
}
