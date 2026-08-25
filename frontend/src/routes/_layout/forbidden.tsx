import { createFileRoute, Link } from "@tanstack/react-router"

import { Button } from "@/components/ui/button"

export const Route = createFileRoute("/_layout/forbidden")({
  component: Forbidden,
  head: () => ({
    meta: [
      {
        title: "Access denied - FastAPI Template",
      },
    ],
  }),
})

function Forbidden() {
  return (
    <div
      className="flex min-h-[50vh] items-center justify-center flex-col p-4"
      data-testid="forbidden"
    >
      <h1 className="text-4xl md:text-6xl font-bold leading-none mb-4">
        Access denied
      </h1>
      <p
        className="text-lg text-muted-foreground mb-4 text-center max-w-md"
        role="alert"
      >
        You do not have permission to view this page. If you think this is a
        mistake, contact an administrator.
      </p>
      <Link to="/">
        <Button>Go home</Button>
      </Link>
    </div>
  )
}
